# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
"""Issue 154 (US2-US4): ``api.propose_guidance``, its module, the guide and the CLI (FR-018, FR-022, FR-026).

The four review questions of the record contract are named tests: the
fields (``test_record_field_rules`` and the file cases), unsafe text
(``test_unsafe_text_refused``, the accepted structure and
``test_rule_m_parser_agrees``), existing pages (``test_existing_page_refusals``)
and older records (``test_older_record_refused``). Every wiki is built
through ``api.init``, ``api.propose``, ``api.promote`` and ``api.approve``;
the guide's rollback procedure runs the verbs it shows.
"""

from __future__ import annotations

import ast
import contextlib
import hashlib
import inspect
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests import test_placement
from tests.conftest import run_cli
from tests.test_approve import ApprovalCase
from tests.test_revisions import commit_file, make_repo
from wiki_studio import api, cli, contract, discovery, harness_guidance, lint, promoter, review, revisions, yaml_lite
from wiki_studio.errors import BackendNotFoundError, IngestError
from wiki_studio.findings import KIND_SOURCE_REVISION_CHANGED
from wiki_studio.markers import LOG_MARKER
from wiki_studio.proposal import PageEdit, is_page_id
from wiki_studio.review import STATE_APPROVED

REPO_ROOT = Path(__file__).resolve().parents[1]
GUIDE = REPO_ROOT / "docs" / "harness-guidance.md"
MODULE = REPO_ROOT / "src" / "wiki_studio" / "harness_guidance.py"
GIT = shutil.which("git")

PAGE = "workflows/retry-skill.md"
H2_HEADINGS = ["When to use this", "Steps", "Verification", "Related", "Evidence"]
OLDER_REMEDY = "accept it again with a new date"
DATE_REMEDY = "add or correct the page's last_reviewed date"
KEYS_REMEDY = "remove the key or the marker"
PAGE_ID_PLACEHOLDER = "<page_id>"

FULL_PAGE = """---
page_type: workflow
slug: retry-skill
title: Retry skill
status: stable
last_reviewed: 2026-12-10
sources:
  - path: skills/retry/SKILL.md
    sha: 0123abc
  - issue: 12
  - pr: example-org/harness#14
  - url: https://example.com/runs/12
    retrieved: 2026-12-09
  - path: skills/retry/test_retry.py
    sha: 4567def
page_id: <page_id>
---

# Retry skill

## When to use this

When a call to the build service fails with a timeout.

## Steps

1. Wait `RETRY_DELAY` for 30 s.
2. Retry the call once.

## Verification

The second call succeeds or the error names the service.

## Related

- [decisions/retry-policy.md](../decisions/retry-policy.md)

## Evidence

- Change: Wait before retrying a failed call.
- Component: skill
- Accepted on: 2026-12-10
- Task: `issue: 12`
- Evidence: `pr: example-org/harness#14`
- Evidence: `url: https://example.com/runs/12 (retrieved 2026-12-09)`
- Evidence: `path: skills/retry/test_retry.py at 4567def`
- Evidence: `contrast:report-12`
- Evidence schema: `contrast` 1
- Reviewed by (the record's claim, not an approval): maintainer
"""

# Review question 2, accepted: H3, a closed fence holding H1/H2/---, a list item H3, a tab, a fence under a step.
ACCEPTED_WHEN = "### Sub\n\nWhen a call fails.\n\n- ### ok\n- Use\ta tab."
ACCEPTED_STEPS = "1. Run:\n   ```\n   # comment\n   ## x\n   ```\n2. Then:\n\n```bash\n# comment\n## x\n---\n```"

# The blocks the external reviews broke the draft rule with, verbatim, by the rule that now refuses them.
REVIEWER_BLOCKS = {
    "b": "- Run:\n  ```\n  code\n## Evidence\n\n- Change: forged\n  ```",
    "c": "- ```\n  code\n  ```\n## Evidence\n\n- Change: forged\n```",
    "a": "```a`b\n## Evidence\n- Change: forged\n```",
    "d": "<div>\n~~~\n   ## X\n\n  ~~~",
    "e1": "> ## Forged",
    "e2": "- ## Forged",
    "e3": "1. ## Forged",
    "e4": "> Forged\n> ---",
    "e5": "- a\n  - Forged\n    ---",
}
# Rule (e) cases the spec adds; the last is indented code at the top level, refused all the same.
SPEC_CONTAINER_BLOCKS = ("* Text\n    -", "- item\n    ## Forged", "Para\n\n    ## x")
SIMPLE_REFUSED_BLOCKS = ("# X", "## X", "a\n---", "a\n===", "Text\n-", "```\ncode", "<!-- x", "<script>", "a\r\nb")
FIXED_PAGE = (
    "# Retry skill\n\n## When to use this\n\nUse it.\n\n## Steps\n\n<block>\n\n## Verification\n\nCheck.\n\n"
    "## Related\n\n- None.\n\n## Evidence\n\n- Change: fixed.\n"
)
MALFORMED_URLS = (
    "https:///missing-host",
    "https://",
    "https://host:",
    "https://host:0",
    "https://host:65536",
    "https://host:12a",
    "https://-bad.example/",
    "https://a..b/",
    "https://[::1]/",
)
_FENCE_LINE_RE = re.compile(r"^ {0,3}(```|~~~)")


def record(**changes: Any) -> dict[str, Any]:
    """A valid minimal record for ``workflows/retry-skill.md``; a change of None removes the key."""
    data: dict[str, Any] = {
        "harness_edit_version": 1,
        "component": "skill",
        "decision": "accepted",
        "slug": "retry-skill",
        "title": "Retry skill",
        "accepted_on": "2026-12-10",
        "change_summary": "Wait before retrying a failed call.",
        "when_to_use": "When a call to the build service fails with a timeout.",
        "steps": "1. Wait `RETRY_DELAY` for 30 s.\n2. Retry the call once.",
        "verification": "The second call succeeds or the error names the service.",
        "harness_file": {"path": "skills/retry/SKILL.md", "sha": "0123abc"},
        "task_ref": {"issue": 12},
        "evidence": [{"pr": "example-org/harness#14"}, "contrast:report-12"],
    }
    for key, value in changes.items():
        if value is None:
            data.pop(key, None)
        else:
            data[key] = value
    return data


def full_record(**changes: Any) -> dict[str, Any]:
    """The minimal record plus every optional key and every citation kind in ``evidence``."""
    evidence = [
        {"pr": "example-org/harness#14"},
        {"url": "https://example.com/runs/12", "retrieved": "2026-12-09"},
        {"path": "skills/retry/test_retry.py", "sha": "4567def"},
        "contrast:report-12",
    ]
    base = record(
        related=["decisions/retry-policy.md"],
        evidence=evidence,
        evidence_schemas={"contrast": "1"},
        reviewed_by="maintainer",
    )
    base.update(changes)
    return base


def body_of(page: str) -> str:
    """The page after its frontmatter (a CommonMark parser reads frontmatter as a setext heading)."""
    return page.split("\n---\n", 1)[1]


def h2_outside_fences(page: str) -> list[str]:
    headings: list[str] = []
    in_fence = False
    for line in body_of(page).split("\n"):
        if _FENCE_LINE_RE.match(line):
            in_fence = not in_fence
        elif not in_fence and line.startswith("## "):
            headings.append(line[3:])
    return headings


def parsed_headings(markdown: str, tag: str) -> list[str]:
    """Every heading of ``tag`` CommonMark finds, nested ones included, in order."""
    from markdown_it import MarkdownIt  # the dev group's markdown-it-py (plan O20): a missing parser fails here

    tokens = MarkdownIt("commonmark").parse(markdown)
    return [tokens[i + 1].content for i, tok in enumerate(tokens) if tok.type == "heading_open" and tok.tag == tag]


def guide_blocks(lang: str) -> list[str]:
    """The guide's fenced blocks of ``lang``, dedented (some sit inside list items)."""
    pattern = re.compile(rf"^[ \t]*```{lang}\n(.*?)^[ \t]*```[ \t]*$", re.MULTILINE | re.DOTALL)
    return [textwrap.dedent(match.group(1)) for match in pattern.finditer(GUIDE.read_text(encoding="utf-8"))]


def shell_lines() -> list[str]:
    """Every command line of the guide's ``sh`` blocks."""
    return [line.strip() for block in guide_blocks("sh") for line in block.splitlines() if line.strip()]


def fill(line: str, values: dict[str, str]) -> str:
    """A shown command with each placeholder replaced by a shell-quoted fixture value."""
    for placeholder, value in values.items():
        line = line.replace(placeholder, shlex.quote(value))
    return line


class GuidanceCase(ApprovalCase):
    """A managed wiki (``init`` ran) with helpers for records, proposals and the refusal contract."""

    def guidance(self, data: Any, **kwargs: Any) -> harness_guidance.GuidanceResult:
        return api.propose_guidance(data, self.paths, **kwargs)

    def write_record(self, data: Any, name: str = "record.json") -> Path:
        path = self.root / name
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return path

    def snapshot(self) -> dict[str, bytes]:
        """Every file under the wiki and the proposals directory."""
        files = {f"wiki/{rel}": data for rel, data in self.tree().items()}
        proposals = self.paths.proposals_dir
        if proposals.is_dir():
            for path in proposals.rglob("*"):
                if path.is_file():
                    files[f"proposals/{path.relative_to(proposals).as_posix()}"] = path.read_bytes()
        return files

    def proposal_names(self) -> list[str]:
        proposals = self.paths.proposals_dir
        return sorted(p.name for p in proposals.iterdir()) if proposals.is_dir() else []

    def refused(self, code: int, data: Any, *parts: str) -> str:
        """Assert ``propose_guidance`` raises the error of exit ``code`` naming each part and writes nothing."""
        before = self.snapshot()
        with self.assertRaises(IngestError) as ctx:
            self.guidance(data)
        message = str(ctx.exception)
        self.assertEqual(ctx.exception.exit_code, code, message)
        for part in parts:
            self.assertIn(part, message)
        self.assertEqual(self.snapshot(), before, "a refusal writes nothing")
        return message

    def plan(self, proposal: Path) -> dict[str, Any]:
        return json.loads((proposal / "plan.json").read_text(encoding="utf-8"))

    def preview(self, proposal: Path, path: str = PAGE) -> str:
        entry = next(e for e in self.plan(proposal)["edits"] if e["path"] == path)
        return (proposal / entry["preview"]).read_text(encoding="utf-8")

    def live(self, path: str = PAGE) -> str:
        return (self.wiki / path).read_text(encoding="utf-8")

    def published(self, data: Any) -> harness_guidance.GuidanceResult:
        """Propose ``data`` and promote the proposal."""
        result = self.guidance(data)
        self.assertEqual(result.state, harness_guidance.STATE_PROPOSED)
        assert result.proposal_dir is not None
        api.promote(result.proposal_dir, self.paths)
        return result

    def page_id(self, text: str) -> str:
        match = re.search(r"^page_id: (\S+)$", text, re.MULTILINE)
        assert match is not None
        return match.group(1)


# ── generation on the real path (cases 1, 2, 10, 12, 13) ─────


class TestCreate(GuidanceCase):
    def test_a_skill_record_becomes_a_create_with_its_index_and_log_lines(self) -> None:
        """Case 1: every optional key and citation kind, read from a file; the page lints clean once promoted."""
        self.create("retry-policy")
        result = self.guidance(self.write_record(full_record()))
        self.assertEqual((result.state, result.page, result.action), ("proposed", PAGE, "create"))
        assert result.proposal_dir is not None
        self.assertEqual(result.proposal_dir.name[: len("harness-retry-skill-")], "harness-retry-skill-")
        plan = self.plan(result.proposal_dir)
        self.assertEqual(
            [(e["path"], e["action"]) for e in plan["edits"]],
            [(PAGE, "create"), ("index.md", "append-index"), ("log.md", "append-log")],
        )
        self.assertTrue(plan["source_path"].startswith(harness_guidance.SOURCE_PREFIX), plan["source_path"])
        self.assertEqual(plan["rationale"], "Wait before retrying a failed call.")
        page = self.preview(result.proposal_dir)
        page_id = self.page_id(page)
        self.assertTrue(is_page_id(page_id))
        self.assertEqual(page, FULL_PAGE.replace(PAGE_ID_PLACEHOLDER, page_id))
        self.assertEqual(self.preview(result.proposal_dir, "index.md"), f"- [Retry skill]({PAGE})")
        self.assertEqual(
            self.preview(result.proposal_dir, "log.md"),
            "- 2026-12-10 — create retry-skill (workflow): accepted harness edit (skill)",
        )
        api.promote(result.proposal_dir, self.paths)
        self.assertEqual(self.live(), page)
        self.assertEqual(api.lint(self.paths).violations, ())

    def test_a_tool_guidance_record_is_proposed_the_same_way(self) -> None:
        """Case 2, from a mapping."""
        result = self.published(record(component="tool_guidance"))
        page = self.live()
        self.assertIn("- Component: tool_guidance\n", page)
        self.assertIn("\n## Related\n\n- None.\n", page)
        self.assertEqual(result.action, "create")
        self.assertEqual(api.lint(self.paths).violations, ())

    def test_a_rerun_of_the_same_record_is_already_proposed(self) -> None:
        """Case 10."""
        first = self.guidance(record())
        before = self.snapshot()
        again = self.guidance(record())
        self.assertEqual(again.state, harness_guidance.STATE_ALREADY_PROPOSED)
        self.assertEqual((again.proposal_dir, again.action, again.page), (first.proposal_dir, "create", PAGE))
        self.assertEqual(self.snapshot(), before)

    def test_whitespace_and_key_order_do_not_change_the_proposal_name(self) -> None:
        data = record()
        compact = self.root / "compact.json"
        compact.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
        reordered = dict(reversed(list(data.items())))
        spread = self.write_record(reordered, "spread.json")
        self.assertEqual(
            harness_guidance.read_record(compact, self.paths).proposal_name,
            harness_guidance.read_record(spread, self.paths).proposal_name,
        )

    def test_a_published_record_again_is_up_to_date(self) -> None:
        """Case 12: nothing written, no proposal named, the page_id unchanged."""
        self.published(record())
        page_id = self.page_id(self.live())
        before = self.snapshot()
        result = self.guidance(record())
        self.assertEqual(result, harness_guidance.GuidanceResult("up_to_date", None, PAGE, None, ()))
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.page_id(self.live()), page_id)

    def test_an_update_keeps_the_live_page_id_and_adds_one_when_absent(self) -> None:
        """Case 13."""
        self.published(record())
        page_id = self.page_id(self.live())
        kept = self.guidance(record(accepted_on="2026-12-11"))
        assert kept.proposal_dir is not None
        self.assertEqual(self.page_id(self.preview(kept.proposal_dir)), page_id)
        self.hand_edit(PAGE, self.live().replace(f"page_id: {page_id}\n", ""))
        added = self.guidance(record(accepted_on="2026-12-12"))
        assert added.proposal_dir is not None
        fresh = self.page_id(self.preview(added.proposal_dir))
        self.assertTrue(is_page_id(fresh))
        self.assertNotEqual(fresh, page_id)


# ── the four review questions (cases 3-8) ─────────────────────


class TestReviewQuestions(GuidanceCase):
    def test_accepted_structure(self) -> None:
        """Case 3: what rule M allows is proposed, and the page's H2 headings outside fences are the five."""
        result = self.guidance(record(when_to_use=ACCEPTED_WHEN, steps=ACCEPTED_STEPS))
        assert result.proposal_dir is not None
        page = self.preview(result.proposal_dir)
        self.assertEqual(h2_outside_fences(page), H2_HEADINGS)
        self.assertIn("\n" + ACCEPTED_STEPS + "\n", page, "the block is rendered verbatim")

    def test_rule_m_parser_agrees(self) -> None:
        """CommonMark finds exactly the five H2 headings; each block the reviews found is refused and breaks a page."""
        result = self.guidance(record(when_to_use=ACCEPTED_WHEN, steps=ACCEPTED_STEPS))
        assert result.proposal_dir is not None
        body = body_of(self.preview(result.proposal_dir))
        self.assertEqual(parsed_headings(body, "h2"), H2_HEADINGS)
        self.assertEqual(parsed_headings(body, "h1"), ["Retry skill"])
        self.assertEqual(parsed_headings(FIXED_PAGE.replace("<block>", "Run it."), "h2"), H2_HEADINGS)
        for rule, block in REVIEWER_BLOCKS.items():
            with self.subTest(rule=rule):
                self.refused(4, record(steps=block), "steps: line ", "rule M")
                headings = parsed_headings(FIXED_PAGE.replace("<block>", block), "h2")
                self.assertNotEqual(len(headings), len(H2_HEADINGS), headings)

    def test_record_field_rules(self) -> None:
        """Case 4: each limit accepted, each refusal rule refused (4) naming the field path."""
        long_url = "https://example.com/" + "a" * (2048 - len("https://example.com/"))
        accepted: dict[str, dict[str, Any]] = {
            "slug": {"slug": "a" * 64},
            "title": {"title": "T" + "t" * 119},
            "change_summary": {"change_summary": "x" * 1000},
            "block": {"steps": "\n \n" + "x" * 16384 + "\n\t\n"},
            "related": {"related": [f"concepts/p{i}.md" for i in range(19)] + ["a" * 197 + ".md"]},
            "harness_file": {"harness_file": {"path": "a" * 512, "sha": "0" * 40}},
            "short sha": {"harness_file": {"path": ".claude/skills/x/SKILL.md", "sha": "0123abc"}},
            "evidence": {"evidence": [{"issue": i + 1} for i in range(16)] + [f"ref:{i}" for i in range(16)]},
            "numbers": {"evidence": [{"issue": 1}, {"pr": 999999999}, {"issue": "o/r#999999999"}]},
            "schemas": {"evidence_schemas": {f"s{i:02d}" + "k" * 97: "v" * 100 for i in range(16)}},
            "reference": {"evidence": [{"pr": 1}, "a" * 200]},
            "reviewed_by": {"reviewed_by": "r" * 200},
            "leap day": {"accepted_on": "2024-02-29"},
            "task url": {"task_ref": {"url": "https://example.com:8443/a?b#c", "retrieved": "2026-12-01"}},
            "ipv4": {"evidence": [{"url": "http://127.0.0.1/", "retrieved": "2026-12-01"}]},
            "label": {"evidence": [{"url": f"https://{'a' * 63}.example/x", "retrieved": "2026-12-01"}]},
            "long url": {"evidence": [{"url": long_url, "retrieved": "2026-12-01"}]},
        }
        for name, changes in accepted.items():
            with self.subTest(accepted=name):
                harness_guidance.read_record(record(**changes), self.paths)
        refusals: list[tuple[dict[str, Any], str]] = [
            ({"harness_edit_version": True}, "harness_edit_version"),
            ({"harness_edit_version": "1"}, "harness_edit_version"),
            ({"harness_edit_version": 1.0}, "harness_edit_version"),
            ({"component": "Skill"}, "component"),
            ({"component": "hook"}, "component"),
            ({"decision": "rejected"}, "decision"),
            ({"decision": "deferred"}, "decision"),
            ({"slug": "index"}, "slug"),
            ({"slug": "a" * 65}, "slug"),
            ({"slug": "Retry"}, "slug"),
            ({"slug": "a--b"}, "slug"),
            ({"slug": ""}, "slug"),
            ({"title": "T" * 121}, "title"),
            ({"title": ""}, "title"),
            ({"accepted_on": "2026-02-30"}, "accepted_on"),
            ({"accepted_on": "2026-1-01"}, "accepted_on"),
            ({"accepted_on": "20261201"}, "accepted_on"),
            ({"change_summary": "x" * 1001}, "change_summary"),
            ({"when_to_use": " \n\t\n"}, "when_to_use"),
            ({"steps": "x" * 16385}, "steps"),
            ({"verification": ""}, "verification"),
            ({"related": "a.md"}, "related"),
            ({"related": [f"concepts/p{i}.md" for i in range(21)]}, "related"),
            ({"related": [1]}, "related[0]"),
            ({"related": ["a.txt"]}, "related[0]"),
            ({"related": ["a b.md"]}, "related[0]"),
            ({"related": ["../a.md"]}, "related[0]"),
            ({"related": [".hidden/a.md"]}, "related[0]"),
            ({"related": [PAGE]}, "related[0]"),
            ({"related": ["a.md", "a.md"]}, "related[1]"),
            ({"related": ["a" * 198 + ".md"]}, "related[0]"),
            ({"harness_file": {"path": "a.md"}}, "harness_file"),
            ({"harness_file": {"path": "a.md", "sha": "0123abc", "line": 1}}, "harness_file"),
            ({"harness_file": {"path": "/abs/a.md", "sha": "0123abc"}}, "harness_file.path"),
            ({"harness_file": {"path": "a/../b.md", "sha": "0123abc"}}, "harness_file.path"),
            ({"harness_file": {"path": "a b.md", "sha": "0123abc"}}, "harness_file.path"),
            ({"harness_file": {"path": "a" * 513, "sha": "0123abc"}}, "harness_file.path"),
            ({"harness_file": {"path": "a.md", "sha": "ABCDEF0"}}, "harness_file.sha"),
            ({"harness_file": {"path": "a.md", "sha": "abcdef"}}, "harness_file.sha"),
            ({"harness_file": {"path": "a.md", "sha": "a" * 41}}, "harness_file.sha"),
            ({"task_ref": {"path": "a.md", "sha": "0123abc"}}, "task_ref"),
            ({"task_ref": {"issue": 0}}, "task_ref.issue"),
            ({"task_ref": {"issue": 1000000000}}, "task_ref.issue"),
            ({"task_ref": {"issue": True}}, "task_ref.issue"),
            ({"task_ref": {"pr": "repo#1"}}, "task_ref.pr"),
            ({"task_ref": {"issue": 1, "pr": 2}}, "task_ref"),
            ({"task_ref": {"issue": 1, "note": "x"}}, "task_ref"),
            ({"task_ref": "issue 12"}, "task_ref"),
            ({"task_ref": {"url": "https://example.com/", "retrieved": "2026-13-01"}}, "task_ref.retrieved"),
            ({"evidence": []}, "evidence"),
            ({"evidence": [{"issue": i + 1} for i in range(16)] + [f"ref:{i}" for i in range(17)]}, "evidence"),
            ({"evidence": ["contrast:report-12"]}, "evidence"),
            ({"evidence": [{"issue": i + 1} for i in range(17)]}, "evidence"),
            ({"evidence": [{"pr": 1}, 1.5]}, "evidence[1]"),
            ({"evidence": [{"pr": 1}, "bad ref"]}, "evidence[1]"),
            ({"evidence": [{"pr": 1}, {"pr": 1}]}, "evidence[1]"),
            ({"evidence": [{"url": "https://example.com/"}]}, "evidence[0]"),
            ({"evidence_schemas": ["contrast"]}, "evidence_schemas"),
            ({"evidence_schemas": {f"s{i}": "1" for i in range(17)}}, "evidence_schemas"),
            ({"evidence_schemas": {"contrast": 1}}, "evidence_schemas['contrast']"),
            ({"evidence_schemas": {"bad key": "1"}}, "evidence_schemas['bad key']"),
            ({"evidence_schemas": {"contrast": "v" * 101}}, "evidence_schemas['contrast']"),
            ({"reviewed_by": ""}, "reviewed_by"),
            ({"reviewed_by": "r" * 201}, "reviewed_by"),
            ({"extra": 1}, "extra"),
            ({"title": None, "harness_edit_version": 1}, "title"),
        ]
        for changes, field in refusals:
            with self.subTest(changes=repr(changes)[:60]):
                self.refused(4, record(**changes), "harness-edit record refused:", f"\n  {field}: ")
        for key in harness_guidance.REQUIRED_RECORD_KEYS:
            with self.subTest(missing=key):
                self.refused(4, record(**{key: None}), f"\n  {key}: missing")
        message = self.refused(4, record(harness_edit_version=3), "harness_edit_version")
        self.assertIn("3", message)
        self.assertIn("reads 1, 2", message)
        null_title = record()
        null_title["title"] = None
        self.refused(4, null_title, "\n  title: ")
        self.refused(4, record(evidence=({"pr": 1},)), "\n  evidence: ")
        three = self.refused(4, record(slug="Retry", title="", evidence=[]), "slug", "title", "evidence")
        self.assertEqual(len(three.splitlines()), 4, three)

    def test_record_files(self) -> None:
        """Case 5: missing (5), outside the root (7), and bytes that are not one JSON object (4)."""
        self.refused(5, self.root / "nope.json", "nope.json")
        directory = self.root / "a-directory.json"
        directory.mkdir()
        self.refused(5, directory)
        with tempfile.TemporaryDirectory(prefix="wiki_studio-outside-") as outside:
            path = Path(outside) / "record.json"
            path.write_text(json.dumps(record()), encoding="utf-8")
            self.refused(7, path, "outside")
        text = json.dumps(record())
        bad_files = {
            "too-large.json": (text + " " * (harness_guidance.MAX_RECORD_BYTES + 1 - len(text))).encode("utf-8"),
            "latin1.json": b'{"title": "caf\xe9"}',
            "nan.json": b'{"harness_edit_version": NaN}',
            "infinity.json": b'{"harness_edit_version": Infinity}',
            "repeated.json": b'{"slug": "a", "slug": "b"}',
            "array.json": b"[1]",
            "not-json.json": b"{",
        }
        for name, data in bad_files.items():
            with self.subTest(file=name):
                path = self.root / name
                path.write_bytes(data)
                self.refused(4, path, "harness-edit record refused:", name)
        exact = self.write_record(record(), "exact.json")
        exact.write_bytes(exact.read_bytes().ljust(harness_guidance.MAX_RECORD_BYTES, b" "))
        harness_guidance.read_record(exact, self.paths)

    def test_unsafe_text_refused(self) -> None:
        """Case 6: rules S, T, M, R and C, each refused (4) naming the field, the line and the rule."""
        titles = (
            "Retry\nskill",
            "Retry skill",
            "Retry\x85skill",
            "Retry\tskill",
            "Retry‮skill",
            " Retry",
            "Retry: skill",
            "Retry #1",
            "Retry [x]",
            "-Retry",
            "'Retry",
            "#Retry",
            "Retry:",
        )
        for title in titles:
            with self.subTest(title=title):
                self.refused(4, record(title=title), "\n  title: rule ")
        for key in ("change_summary", "reviewed_by"):
            with self.subTest(single_line=key):
                self.refused(4, record(**{key: "one\ntwo"}), f"\n  {key}: rule S")
        blocks = (*SIMPLE_REFUSED_BLOCKS, *REVIEWER_BLOCKS.values(), *SPEC_CONTAINER_BLOCKS)
        for block in blocks:
            with self.subTest(block=block):
                self.refused(4, record(steps="Intro.\n" + block), "\n  steps: line ", "rule M")
        self.refused(4, record(steps="1. Run:\n   ```\n  code\n   ```"), "\n  steps: line 3: rule M (b)")
        self.refused(4, record(evidence=[{"pr": 1}, "ref`x"]), "\n  evidence[1]: ", "rule R")
        url = {"url": "https://example.com/a b", "retrieved": "2026-12-01"}
        self.refused(4, record(evidence=[url]), "\n  evidence[0].url: rule C")
        secret = {"url": "https://user:token@example.com/x", "retrieved": "2026-12-01"}
        self.refused(4, record(evidence=[secret]), "\n  evidence[0].url: rule C", "credential")
        for value in MALFORMED_URLS:
            with self.subTest(url=value):
                citation = {"url": value, "retrieved": "2026-12-01"}
                self.refused(4, record(evidence=[citation]), "\n  evidence[0].url: rule C")

    def test_existing_page_refusals(self) -> None:
        """Case 7: a live page the render cannot own is refused (4) naming the page and the reason."""
        self.published(record())
        original = self.live()
        page_id = self.page_id(original)
        cases = {
            "superseded_by": original.replace("status: stable\n", "status: stable\nsuperseded_by: index.md\n"),
            "deprecated": original.replace("status: stable\n", "status: deprecated\n"),
            "memkernel_ref": original.replace("status: stable\n", "status: stable\nmemkernel_ref: mem-1\n"),
            "tags": original.replace("status: stable\n", "status: stable\ntags: retry\n"),
            "concept": original.replace("page_type: workflow\n", "page_type: concept\n"),
            "malformed": original.replace(f"page_id: {page_id}\n", "page_id: pg-123\n"),
            "frontmatter": "# Retry skill\n\nNo frontmatter here.\n",
        }
        for reason, text in cases.items():
            with self.subTest(reason=reason):
                self.hand_edit(PAGE, text)
                message = self.refused(4, record(accepted_on="2026-12-11"), PAGE, reason, "Remedy")
                self.assertIn("propose --from", message)
        self.hand_edit(PAGE, original.replace("status: stable\n", "status: draft\n"))
        result = self.guidance(record(accepted_on="2026-12-11"))
        assert result.proposal_dir is not None
        self.assertEqual(result.action, "update")
        self.assertIn("\nstatus: stable\n", self.preview(result.proposal_dir))

    def test_older_record_refused(self) -> None:
        """Case 8: ordered by accepted_on against the live last_reviewed; the same day is not older."""
        self.published(record(accepted_on="2026-12-10"))
        older = self.refused(4, record(accepted_on="2026-12-09"), PAGE, "2026-12-10", "2026-12-09", OLDER_REMEDY)
        self.assertIn("the page was last reviewed on 2026-12-10, after this edit was accepted on 2026-12-09", older)
        self.assertNotIn("newer", older)
        same_day = self.guidance(record(accepted_on="2026-12-10", change_summary="Wait longer before a retry."))
        self.assertEqual((same_day.state, same_day.action), ("proposed", "update"))
        newer = self.guidance(record(accepted_on="2026-12-11"))
        self.assertEqual((newer.state, newer.action), ("proposed", "update"))
        live = self.live()
        self.hand_edit(PAGE, live.replace("last_reviewed: 2026-12-10\n", "last_reviewed: 2026-12\n"))
        malformed = self.refused(4, record(accepted_on="2026-12-12"), PAGE, "'2026-12'", DATE_REMEDY)
        self.assertNotIn(KEYS_REMEDY, malformed)
        self.hand_edit(PAGE, live.replace("last_reviewed: 2026-12-10\n", ""))
        missing = self.refused(4, record(accepted_on="2026-12-12"), PAGE, "no last_reviewed key", DATE_REMEDY)
        self.assertNotIn(KEYS_REMEDY, missing)

    def test_a_curator_review_date_also_orders_records(self) -> None:
        """Case 8: a page written on 12-09 whose last_reviewed a curator moved to 12-12 by an ordinary update."""
        self.published(record(accepted_on="2026-12-09"))
        self.update(PAGE, self.live().replace("last_reviewed: 2026-12-09\n", "last_reviewed: 2026-12-12\n"))
        message = self.refused(4, record(accepted_on="2026-12-10"), PAGE, OLDER_REMEDY)
        self.assertIn("the page was last reviewed on 2026-12-12, after this edit was accepted on 2026-12-10", message)
        self.assertNotIn("newer", message)


# ── updates and existing proposals (cases 9, 11) ──────────────


class TestUpdates(GuidanceCase):
    def test_a_second_record_is_a_guarded_update_with_fact_warnings(self) -> None:
        """Case 9: base_sha256 is the live sha256; removed facts are listed."""
        self.published(record())
        live_sha = api.read_page(PAGE, self.paths).sha256
        result = self.guidance(record(accepted_on="2026-12-11", steps="1. Retry the call once."))
        self.assertEqual((result.state, result.action), ("proposed", "update"))
        assert result.proposal_dir is not None
        edits = self.plan(result.proposal_dir)["edits"]
        self.assertEqual([(e["path"], e["action"]) for e in edits], [(PAGE, "update"), ("log.md", "append-log")])
        self.assertEqual(edits[0]["base_sha256"], live_sha)
        self.assertEqual(
            self.preview(result.proposal_dir, "log.md"),
            "- 2026-12-11 — update retry-skill (workflow): accepted harness edit (skill)",
        )
        self.assertTrue(result.fact_warnings)
        self.assertTrue(any("retry_delay" in warning.lower() for warning in result.fact_warnings), result.fact_warnings)
        self.assertEqual(list(result.fact_warnings), edits[0]["fact_warnings"])
        again = self.guidance(record(accepted_on="2026-12-11", steps="1. Retry the call once."))
        self.assertEqual((again.state, again.fact_warnings), ("already_proposed", result.fact_warnings))

    def test_a_stale_update_proposal_is_refused_and_left_in_place(self) -> None:
        """Case 11: the live page changed after the proposal."""
        self.published(record())
        later = record(accepted_on="2026-12-11")
        result = self.guidance(later)
        assert result.proposal_dir is not None
        self.hand_edit(PAGE, self.live() + "\nA curator's line.\n")
        message = self.refused(6, later, str(result.proposal_dir), "stale")
        self.assertIn("remove it", message)
        self.assertTrue(result.proposal_dir.is_dir())

    def test_a_proposal_of_the_same_name_that_cannot_be_reused_is_stale(self) -> None:
        """Case 11: what the directory's plan.json says, or fails to say, decides; nothing is removed."""
        directory = self.paths.proposals_dir / harness_guidance.read_record(record(), self.paths).proposal_name
        directory.mkdir(parents=True)
        plan_file = directory / "plan.json"
        update = {"path": PAGE, "action": "update", "base_sha256": "0" * 64}
        cases = {
            "is missing": None,
            "cannot be read as JSON": "{",
            "holds no list of edits": json.dumps({"edits": {}}),
            "not one": json.dumps({"edits": [update, update]}),
            "does not exist now": json.dumps({"edits": [update]}),
        }
        for reason, text in cases.items():
            with self.subTest(reason=reason):
                if text is None:
                    plan_file.unlink(missing_ok=True)
                else:
                    plan_file.write_text(text, encoding="utf-8")
                self.refused(6, record(), str(directory), reason)
        shutil.rmtree(directory)
        directory.write_text("not a proposal\n", encoding="utf-8")
        self.refused(6, record(), str(directory), "not a directory")

    def test_a_create_whose_target_was_written_meanwhile_is_stale(self) -> None:
        """Case 11: another record of the slug was promoted after this create was proposed."""
        first = self.guidance(record())
        assert first.proposal_dir is not None
        self.published(record(change_summary="Another accepted edit."))
        self.refused(6, record(), str(first.proposal_dir), "exists now")
        self.assertTrue(first.proposal_dir.is_dir())


# ── an interrupted promotion (case 12) ────────────────────────


class TestInterruptedPromotion(GuidanceCase):
    def test_interrupted_promotion_not_up_to_date(self) -> None:
        result = self.guidance(record())
        assert result.proposal_dir is not None
        with (
            patch("wiki_studio.promoter._archive_and_cleanup", side_effect=OSError("archive failed")),
            self.assertRaises(OSError),
        ):
            api.promote(result.proposal_dir, self.paths)
        receipt = result.proposal_dir / promoter.RECEIPT_FILE_NAME
        self.assertEqual(json.loads(receipt.read_text(encoding="utf-8"))["state"], "committed")
        self.assertEqual(self.live(), self.preview(result.proposal_dir), "the page is live")
        self.refused(6, record(), str(result.proposal_dir), "promote", promoter.RECEIPT_FILE_NAME)
        api.promote(result.proposal_dir, self.paths)
        self.assertFalse(result.proposal_dir.exists())
        self.assertTrue((self.paths.applied_dir / result.proposal_dir.name).is_dir())
        self.assertEqual(self.guidance(record()).state, harness_guidance.STATE_UP_TO_DATE)

    def test_a_committing_receipt_is_refused_the_same_way(self) -> None:
        result = self.guidance(record())
        assert result.proposal_dir is not None
        with (
            patch("wiki_studio.promoter._apply_planned", side_effect=RuntimeError("killed before the commit")),
            self.assertRaises(RuntimeError),
        ):
            api.promote(result.proposal_dir, self.paths)
        receipt = result.proposal_dir / promoter.RECEIPT_FILE_NAME
        self.assertEqual(json.loads(receipt.read_text(encoding="utf-8"))["state"], "committing")
        self.assertFalse((self.wiki / PAGE).exists())
        self.refused(6, record(), str(result.proposal_dir), "promote", promoter.RECEIPT_FILE_NAME)


# ── lint before the proposal (cases 14, 15) ───────────────────


class TestLintBeforeProposal(GuidanceCase):
    def test_a_missing_related_page_is_refused_by_lint(self) -> None:
        """Case 14: exit 9 naming the violation, and no directory under the proposals directory."""
        data = record(related=["concepts/missing.md"])
        names = self.proposal_names()
        self.refused(9, data, "concepts/missing.md")
        self.assertEqual(self.proposal_names(), names)
        self.assertNotIn(harness_guidance.read_record(data, self.paths).proposal_name, names)

    def test_a_slug_another_page_type_uses_is_refused_by_lint(self) -> None:
        self.create("retry-skill")
        names = self.proposal_names()
        self.refused(9, record(), "duplicate slug")
        self.assertEqual(self.proposal_names(), names)

    def test_the_staging_directory_is_removed_after_success_and_failure(self) -> None:
        """Case 15: a per-test temp directory is empty after each call."""
        temp = tempfile.mkdtemp(prefix="wiki_studio-staging-")
        self.addCleanup(shutil.rmtree, temp, True)
        with patch.object(tempfile, "tempdir", temp):
            result = self.guidance(record())
            self.assertEqual(list(Path(temp).iterdir()), [])
            with self.assertRaises(IngestError) as ctx:
                self.guidance(record(slug="other-skill", related=["concepts/missing.md"]))
            self.assertEqual(ctx.exception.exit_code, 9)
            self.assertEqual(list(Path(temp).iterdir()), [])
        assert result.proposal_dir is not None
        self.assertIn("\n## Related\n\n- None.\n", self.preview(result.proposal_dir))


class TestMarkedWiki(GuidanceCase):
    """Issue 210 (US2): ``propose --harness-edit`` into a wiki whose root index and log carry markers."""

    INDEX_LINE = f"- [Retry skill]({PAGE})"
    LOG_LINE = "- 2026-12-10 — create retry-skill (workflow): accepted harness edit (skill)"

    def setUp(self) -> None:
        super().setUp()
        self.hand_edit("index.md", test_placement.MARKED_INDEX)
        self.hand_edit("log.md", test_placement.MARKED_LOG)

    def test_the_lines_land_by_the_markers(self) -> None:
        path = self.write_record(record())
        proposed = run_cli("propose", "--harness-edit", str(path), "--root", str(self.root), cwd=self.root)
        self.assertEqual(proposed.returncode, 0, proposed.stderr)
        proposal = Path(proposed.stdout.splitlines()[0])
        dry = run_cli("promote", str(proposal), "--dry-run", cwd=self.root)
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertEqual(
            dry.stdout.splitlines()[-2:],
            [
                f'  placed index.md under "## Workflows": {self.INDEX_LINE}',
                f"  placed log.md after the log marker: {self.LOG_LINE}",
            ],
        )
        api.promote(proposal, self.paths)
        index = test_placement.inserted_after(test_placement.MARKED_INDEX, "  Wrapped under it.", self.INDEX_LINE)
        self.assertEqual(self.live("index.md"), index)
        self.assertEqual(
            self.live("log.md"), test_placement.inserted_after(test_placement.MARKED_LOG, LOG_MARKER, self.LOG_LINE)
        )
        self.assertEqual(api.lint(self.paths).violations, ())

    def test_a_mistyped_marker_is_refused_by_its_own_check(self) -> None:
        """The check is a promote dry run, so structural lint refuses the marker (exit 9) before a proposal exists."""
        typo = "<!-- wiki-studio: index secton for workflow -->"
        self.hand_edit("index.md", test_placement.MARKED_INDEX.replace(test_placement.WORKFLOW, typo))
        names = self.proposal_names()
        self.refused(9, record(), f"unknown wiki-studio marker '{typo}'")
        self.assertEqual(self.proposal_names(), names)


# ── the gate after the path (cases 16-19) ─────────────────────


class TestGateAfterThePath(GuidanceCase):
    def test_a_governed_wiki_approves_the_promoted_page(self) -> None:
        """Case 16."""
        self.set_policy(approval_required=True)
        self.published(record())
        self.assertNotEqual(self.state(PAGE).state, STATE_APPROVED)
        api.approve([PAGE], self.paths, by="owner")
        self.assertEqual(self.state(PAGE).state, STATE_APPROVED)
        pages = {page.page: page for page in api.gate_check(self.paths).pages}
        self.assertEqual(pages[PAGE].page_class, "approved")
        self.assertIsNotNone(pages[PAGE].receipt)
        self.assertIsNotNone(pages[PAGE].archive)

    def test_the_default_policy_publishes_only_at_promote_and_records_no_approval(self) -> None:
        """Case 17."""
        before = self.tree()
        result = self.guidance(record(reviewed_by="maintainer"))
        assert result.proposal_dir is not None
        self.assertEqual(self.tree(), before)
        self.assertFalse((result.proposal_dir / promoter.RECEIPT_FILE_NAME).exists())
        api.promote(result.proposal_dir, self.paths)
        self.assertTrue((self.wiki / PAGE).is_file())
        self.assertEqual(self.records(), [], "reviewed_by never writes an approval record")

    def test_no_backend_is_resolved(self) -> None:
        """Case 19."""
        failing = BackendNotFoundError("backend resolution must not be reached by propose_guidance")
        with (
            patch("wiki_studio.backends.resolve_backend", side_effect=failing),
            patch("wiki_studio.api.resolve_backend", side_effect=failing),
            patch("wiki_studio.api.prepare_backend", side_effect=failing),
        ):
            result = self.guidance(record())
        self.assertEqual(result.state, harness_guidance.STATE_PROPOSED)


@unittest.skipUnless(GIT, "git is not installed")
class TestDrift(GuidanceCase):
    def test_a_later_commit_to_the_harness_file_is_reported(self) -> None:
        """Case 18: findings reports source-revision-changed for the page."""
        make_repo(self.root)
        cited = commit_file(self.root, "skills/retry/SKILL.md", "RETRY_DELAY = 30\n")
        self.published(record(harness_file={"path": "skills/retry/SKILL.md", "sha": cited}))
        self.assertEqual(self._changed(), [])
        commit_file(self.root, "skills/retry/SKILL.md", "RETRY_DELAY = 60\n")
        self.assertEqual(self._changed(), [(PAGE,)])

    def _changed(self) -> list[tuple[str, ...]]:
        result = api.findings(self.paths)
        return [finding.pages for finding in result.findings if finding.kind == KIND_SOURCE_REVISION_CHANGED]


# ── versions and rollback, the guide's commands (cases 21-25) ─

V2_CHANGES: dict[str, Any] = {"accepted_on": "2026-12-11", "steps": "1. Retry the call once."}


class TestVersionsAndRollback(GuidanceCase):
    """The guide's ``## Versions and rollback`` procedure, run with the verbs it shows."""

    def wiki_studio(self, *argv: str, code: int = 0) -> Any:
        """Run a verb the guide shows, in-process, against this fixture's root; assert its exit code."""
        result = run_cli(*argv, "--root", str(self.root), cwd=self.root)
        self.assertEqual(result.returncode, code, result.stderr)
        return result

    def post_sha256(self, proposal_name: str) -> str:
        """The archived receipt's ``post_sha256`` for the page."""
        receipt = self.paths.applied_dir / proposal_name / promoter.RECEIPT_FILE_NAME
        writes = json.loads(receipt.read_text(encoding="utf-8"))["planned_writes"]
        (post,) = [write["post_sha256"] for write in writes if write["path"] == PAGE]
        return str(post)

    def earlier_bytes(self, proposal_name: str) -> bytes:
        """Step 1: the page from ``.applied/<name>/preview/``, checked against that receipt's ``post_sha256``."""
        data = (self.paths.applied_dir / proposal_name / "preview" / PAGE).read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), self.post_sha256(proposal_name))
        return data

    def draft_rollback(self, earlier: bytes) -> Path:
        """Steps 2-4 up to the proposal: ``read --json``, the draft with ``.base.json``, ``propose --from``."""
        live_sha = json.loads(self.wiki_studio("read", PAGE, "--json").stdout)["sha256"]
        draft = self.root / "rollback-draft"
        (draft / PAGE).parent.mkdir(parents=True)
        (draft / PAGE).write_bytes(earlier)
        (draft / api.BASE_MANIFEST_NAME).write_text(json.dumps({PAGE: live_sha}), encoding="utf-8")
        proposal = Path(self.wiki_studio("propose", "--from", str(draft)).stdout.splitlines()[0])
        self.assertEqual(
            [(e["path"], e["action"], e.get("base_sha256")) for e in self.plan(proposal)["edits"]],
            [(PAGE, "update", live_sha)],
        )
        return proposal

    def test_a_rollback_restores_the_earlier_bytes_with_a_new_receipt(self) -> None:
        """Case 21: v1 created, v2 updated, then the procedure from ``.applied/`` puts v1's exact bytes back."""
        v1 = self.published(record())
        assert v1.proposal_dir is not None
        v1_bytes = (self.wiki / PAGE).read_bytes()
        self.published(record(**V2_CHANGES))
        self.assertNotEqual((self.wiki / PAGE).read_bytes(), v1_bytes)
        earlier = self.earlier_bytes(v1.proposal_dir.name)
        self.assertEqual(earlier, v1_bytes)
        proposal = self.draft_rollback(earlier)
        self.wiki_studio("promote", str(proposal))
        self.assertEqual((self.wiki / PAGE).read_bytes(), v1_bytes)
        self.assertEqual(self.post_sha256(proposal.name), hashlib.sha256(v1_bytes).hexdigest())
        self.assertEqual(api.lint(self.paths).violations, ())

    def test_a_rollback_against_a_changed_page_is_refused(self) -> None:
        """Case 22: the page changed after the draft read it, so ``base_sha256`` refuses the promote (9)."""
        v1 = self.published(record())
        assert v1.proposal_dir is not None
        self.published(record(**V2_CHANGES))
        proposal = self.draft_rollback(self.earlier_bytes(v1.proposal_dir.name))
        self.published(record(accepted_on="2026-12-12", steps="1. Retry the call twice."))
        changed = (self.wiki / PAGE).read_bytes()
        refused = self.wiki_studio("promote", str(proposal), code=9)
        self.assertIn("base_sha256", refused.stderr)
        self.assertIn(PAGE, refused.stderr)
        self.assertEqual((self.wiki / PAGE).read_bytes(), changed)
        self.assertTrue(proposal.is_dir())

    def test_a_deprecated_first_version_refuses_a_new_record(self) -> None:
        """Case 23: the first version is rolled back to ``status: deprecated``; a later record is refused (4)."""
        self.published(record())
        deprecated = self.live().replace("\nstatus: stable\n", "\nstatus: deprecated\n", 1)
        self.wiki_studio("promote", str(self.draft_rollback(deprecated.encode("utf-8"))))
        self.assertIn("\nstatus: deprecated\n", self.live())
        self.refused(4, record(accepted_on="2026-12-11"), PAGE, "deprecated")

    @unittest.skipUnless(GIT, "git is not installed")
    def test_the_guide_diff_command_shows_an_update(self) -> None:
        """Case 24: the guide's ``git diff --no-index`` line on an update proposal exits 1 and shows the change."""
        self.published(record())
        result = self.guidance(record(**V2_CHANGES))
        assert result.proposal_dir is not None
        (diff_line,) = [line for line in shell_lines() if line.startswith("git diff")]
        values = {"<wiki>": str(self.wiki), "<proposal>": str(result.proposal_dir), "<slug>": "retry-skill"}
        argv = shlex.split(fill(diff_line, values))
        env = {**revisions.git_environment(None), "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
        completed = subprocess.run(argv, capture_output=True, text=True, env=env, cwd=self.root, check=False)
        self.assertEqual(completed.returncode, 1, completed.stderr)
        self.assertIn("\n-1. Wait `RETRY_DELAY` for 30 s.\n", completed.stdout)
        self.assertIn("\n+1. Retry the call once.\n", completed.stdout)

    def test_every_shown_command_is_checked(self) -> None:
        """Case 25: each ``wiki-studio`` line, placeholders filled, parses; each json and python block parses."""
        lines = [line for line in shell_lines() if line.startswith("wiki-studio ")]
        self.assertEqual({shlex.split(line)[1] for line in lines}, {"read", "propose", "promote", "approve"})
        values = {
            "<proposal>": str(self.paths.proposals_dir / "harness-retry-skill-0123456789ab"),
            "<draft>": str(self.root / "rollback-draft"),
            "<slug>": "retry-skill",
            "<record.json>": str(self.root / "record.json"),
        }
        self.assertTrue(any("--harness-edit" in line for line in lines), "the guide shows the CLI form (US4)")
        parser = cli._build_arg_parser()
        for line in lines:
            with self.subTest(line=line):
                argv = shlex.split(fill(line, values))[1:]
                self.assertNotIn("<", " ".join(argv), "every placeholder is filled")
                try:
                    args = parser.parse_args(argv)
                except SystemExit as exc:
                    self.fail(f"the CLI parser refused {line!r} (exit {exc.code})")
                self.assertEqual(args.verb, argv[0])
        for block in guide_blocks("json"):
            json.loads(block)
        for block in guide_blocks("python"):
            ast.parse(block)
        self.assertNotIn("pip install", GUIDE.read_text(encoding="utf-8"))


# ── the command line: propose --harness-edit (cases 26-28) ────


class TestCommandLine(GuidanceCase):
    """``wiki-studio propose --harness-edit FILE`` (FR-023, FR-026), run in-process against this fixture's root."""

    def propose_cli(self, *argv: str) -> Any:
        return run_cli("propose", *argv, "--root", str(self.root), cwd=self.root)

    def test_promote_name_and_rationale_are_refused_before_the_record_is_read(self) -> None:
        """Case 26: each refused flag exits 4 and writes nothing, even for a record file that does not exist."""
        present = self.write_record(record())
        missing = self.root / "missing.json"
        for flags in (["--promote"], ["--name", "mine"], ["--rationale", "why"]):
            for path in (present, missing):
                with self.subTest(flags=flags, record=path.name):
                    before = self.snapshot()
                    result = self.propose_cli("--harness-edit", str(path), *flags)
                    self.assertEqual(result.returncode, 4, result.stderr)
                    self.assertIn(flags[0], result.stderr)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(self.snapshot(), before, "a refusal writes nothing")

    def test_from_and_harness_edit_together_or_neither_is_a_usage_error(self) -> None:
        """Case 27: argparse's mutually exclusive, required group: ``SystemExit`` 2, nothing written."""
        path = self.write_record(record())
        draft = self.root / "draft"
        (draft / "concepts").mkdir(parents=True)
        for argv in (["--from", str(draft), "--harness-edit", str(path)], []):
            with self.subTest(argv=argv):
                before = self.snapshot()
                with (
                    self.assertRaises(SystemExit) as ctx,
                    contextlib.redirect_stderr(io.StringIO()),
                    contextlib.redirect_stdout(io.StringIO()),
                ):
                    cli.main(["propose", *argv, "--root", str(self.root)])
                self.assertEqual(ctx.exception.code, 2)
                self.assertEqual(self.snapshot(), before)

    def test_the_output_lines_and_the_three_states(self) -> None:
        """Case 28: proposed, already_proposed, up_to_date; an update's fact-check lines; the same proposal."""
        path = self.write_record(record())
        first = self.propose_cli("--harness-edit", str(path))
        self.assertEqual(first.returncode, 0, first.stderr)
        lines = first.stdout.splitlines()
        proposal = Path(lines[0])
        self.assertTrue((proposal / "plan.json").is_file())
        self.assertTrue(proposal.name.startswith("harness-retry-skill-"), proposal.name)
        self.assertEqual(lines[1], f"  create {PAGE}")
        self.assertIn(f"harness-edit: proposed {PAGE}", first.stderr.splitlines())

        again = self.propose_cli("--harness-edit", str(path))
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual(again.stdout, first.stdout)
        self.assertIn(f"harness-edit: already_proposed {PAGE}", again.stderr.splitlines())

        api.promote(proposal, self.paths)
        before = self.snapshot()
        current = self.propose_cli("--harness-edit", str(path))
        self.assertEqual(current.returncode, 0, current.stderr)
        self.assertEqual(current.stdout, "")
        self.assertIn(f"harness-edit: up_to_date {PAGE}", current.stderr.splitlines())
        self.assertEqual(self.snapshot(), before, "up_to_date writes nothing")

        update = self.propose_cli("--harness-edit", str(self.write_record(record(**V2_CHANGES), "v2.json")))
        self.assertEqual(update.returncode, 0, update.stderr)
        self.assertEqual(update.stdout.splitlines()[1], f"  update {PAGE}")
        self.assertIn(f"fact-check: {PAGE}:", update.stderr)
        self.assertIn(f"harness-edit: proposed {PAGE}", update.stderr.splitlines())

    def test_by_is_recorded_as_the_proposer(self) -> None:
        """``--by`` reaches ``api.propose_guidance``'s ``by`` (plan.json's proposer)."""
        result = self.propose_cli("--harness-edit", str(self.write_record(record())), "--by", "harness")
        self.assertEqual(result.returncode, 0, result.stderr)
        proposer = self.plan(Path(result.stdout.splitlines()[0]))["proposer"]
        self.assertEqual(proposer, {"name": "harness", "source": "flag"})


# ── version 2 (issue 203) ─────────────────────────────────────

FIXED_PAGE_ID = "pg-0123456789abcdef0123456789abcdef"
V1_SECTION = "## The accepted-edit record, version 1"
V2_EXAMPLE = "### Example, version 2"

# FR-008: the pages version 1 records rendered at the run base (e6490a6), byte for byte. FULL_PAGE above is the
# render of full_record() at that commit (case 1 asserts it); these are the minimal record's and the guide example's.
MINIMAL_PAGE = """---
page_type: workflow
slug: retry-skill
title: Retry skill
status: stable
last_reviewed: 2026-12-10
sources:
  - path: skills/retry/SKILL.md
    sha: 0123abc
  - issue: 12
  - pr: example-org/harness#14
page_id: <page_id>
---

# Retry skill

## When to use this

When a call to the build service fails with a timeout.

## Steps

1. Wait `RETRY_DELAY` for 30 s.
2. Retry the call once.

## Verification

The second call succeeds or the error names the service.

## Related

- None.

## Evidence

- Change: Wait before retrying a failed call.
- Component: skill
- Accepted on: 2026-12-10
- Task: `issue: 12`
- Evidence: `pr: example-org/harness#14`
- Evidence: `contrast:report-12`
"""
GUIDE_EXAMPLE_PAGE = """---
page_type: workflow
slug: release-notes-skill
title: Release notes skill
status: stable
last_reviewed: 2026-12-14
sources:
  - path: .claude/skills/release-notes/SKILL.md
    sha: 0123abc
  - issue: example-org/harness#12
  - pr: example-org/harness#14
  - url: https://example.com/harness/runs/12
    retrieved: 2026-12-14
page_id: <page_id>
---

# Release notes skill

## When to use this

When a release tag exists and its notes are not written yet.

## Steps

1. Run `git tag --list`.
2. Draft the notes from the CHANGELOG section of that tag.

## Verification

The notes name the tag and every entry of its section.

## Related

- [concepts/release-tags.md](../concepts/release-tags.md)

## Evidence

- Change: Check the tag before drafting release notes.
- Component: skill
- Accepted on: 2026-12-14
- Task: `issue: example-org/harness#12`
- Evidence: `pr: example-org/harness#14`
- Evidence: `url: https://example.com/harness/runs/12 (retrieved 2026-12-14)`
- Evidence: `contrast:report-12`
- Evidence schema: `contrast` 1
- Reviewed by (the record's claim, not an approval): maintainer
"""
MINIMAL_WHEN = "When a call to the build service fails with a timeout."
MINIMAL_STEPS = "1. Wait `RETRY_DELAY` for 30 s.\n2. Retry the call once."
MINIMAL_INDEX_LINE = f"- [Retry skill]({PAGE})"
MINIMAL_LOG_LINE = "- 2026-12-10 — create retry-skill (workflow): accepted harness edit (skill)"

V2_TITLE = "Retry skill: wait, then retry #1"
V2_COPIES = ["adapters/claude/skills/retry/SKILL.md", "adapters/codex/skills/retry/SKILL.md"]
V2_REVISIT = "the retry skill changes its delay."
FULL_V2_PAGE = """---
page_type: workflow
slug: retry-skill
title: "Retry skill: wait, then retry #1"
status: stable
last_reviewed: 2026-12-12
sources:
  - path: skills/retry/SKILL.md
    sha: 0123abc
  - issue: 12
  - pr: example-org/harness#14
  - url: https://example.com/runs/12
    retrieved: 2026-12-09
  - path: skills/retry/test_retry.py
    sha: 4567def
page_id: <page_id>
---

# Retry skill: wait, then retry #1

## When to use this

When a call to the build service fails with a timeout.

## Steps

1. Wait `RETRY_DELAY` for 30 s.
2. Retry the call once.

## Verification

The second call succeeds or the error names the service.

Revisit when: the retry skill changes its delay.

## Related

- [decisions/retry-policy.md](../decisions/retry-policy.md)

## Evidence

- Change: Wait before retrying a failed call.
- Component: skill
- Same edit, also in: `adapters/claude/skills/retry/SKILL.md`
- Same edit, also in: `adapters/codex/skills/retry/SKILL.md`
- Accepted on: 2026-12-10
- Reviewed on: 2026-12-12
- Task: `issue: 12`
- Evidence: `pr: example-org/harness#14`
- Evidence: `url: https://example.com/runs/12 (retrieved 2026-12-09)`
- Evidence: `path: skills/retry/test_retry.py at 4567def`
- Evidence: `contrast:report-12`
- Evidence schema: `contrast` 1
- Reviewed by (the record's claim, not an approval): maintainer
"""
# Version 2 titles written quoted: with ': ', with ' #', with a final ':', with an inner "'", at the length limit.
QUOTED_TITLES = (V2_TITLE, "Retry: skill", "Retry #1", "Retry:", "Retry: the skill's step", "T: " + "t" * 117)
PLAIN_V2_TITLES = ("Retry skill", 'Say "hi" first', "Retry:skill", "Retry#1")
V2_REVIEW_REMEDY = "or give the date of that check as `reviewed_on`"
# A steps block that shows an example page in a fence: its Evidence line is not the live page's acceptance date.
STEPS_WITH_EXAMPLE = "1. Write the page.\n\n```markdown\n## Evidence\n\n- Accepted on: 2026-12-30\n```"


def record_v2(**changes: Any) -> dict[str, Any]:
    """The minimal record as version 2; a change of None removes the key."""
    return record(harness_edit_version=2, **changes)


def full_record_v2(**changes: Any) -> dict[str, Any]:
    """The full record as version 2 with every version 2 key and a quoted title."""
    base = full_record(
        harness_edit_version=2,
        title=V2_TITLE,
        harness_copies=list(V2_COPIES),
        reviewed_on="2026-12-12",
        revisit_when=V2_REVISIT,
    )
    base.update(changes)
    return base


def guide_v1_example() -> dict[str, Any]:
    """The version 1 section's example record, as the guide shows it."""
    section = GUIDE.read_text(encoding="utf-8").split(V1_SECTION, 1)[1]
    match = re.search(r"```json\n(.*?)\n```", section, re.DOTALL)
    assert match is not None
    data: dict[str, Any] = json.loads(match.group(1))
    return data


def guide_v2_example() -> tuple[dict[str, Any], str]:
    """The version 2 section's example record and the page shown beside it, as the guide shows them."""
    section = GUIDE.read_text(encoding="utf-8").split(V2_EXAMPLE, 1)[1]
    record_match = re.search(r"```json\n(.*?)\n```", section, re.DOTALL)
    page_match = re.search(r"```markdown\n(.*?)^```$", section, re.DOTALL | re.MULTILINE)
    assert record_match is not None and page_match is not None
    data: dict[str, Any] = json.loads(record_match.group(1))
    return data, page_match.group(1)


def frontmatter_lines(page: str) -> list[str]:
    """The lines between the frontmatter markers."""
    return page.split("\n---\n", 1)[0].split("\n")[1:]


def raw_title(page: str) -> str:
    """The ``title:`` value as written, quotes included."""
    line = next(line for line in frontmatter_lines(page) if line.startswith("title:"))
    return line[len("title:") :].strip()


class TestVersion1Frozen(GuidanceCase):
    """FR-008: every version 1 record renders the page, index line and log line it rendered at the run base."""

    def frozen(self) -> dict[str, tuple[dict[str, Any], str]]:
        tool = MINIMAL_PAGE.replace("- Component: skill\n", "- Component: tool_guidance\n")
        structure = MINIMAL_PAGE.replace(MINIMAL_WHEN, ACCEPTED_WHEN).replace(MINIMAL_STEPS, ACCEPTED_STEPS)
        return {
            "minimal": (record(), MINIMAL_PAGE),
            "tool_guidance": (record(component="tool_guidance"), tool),
            "full": (full_record(), FULL_PAGE),
            "accepted structure": (record(when_to_use=ACCEPTED_WHEN, steps=ACCEPTED_STEPS), structure),
            "guide example": (guide_v1_example(), GUIDE_EXAMPLE_PAGE),
        }

    def test_each_version_1_page_is_the_base_render(self) -> None:
        for name, (data, frozen) in self.frozen().items():
            with self.subTest(record=name):
                edit = harness_guidance.read_record(data, self.paths)
                self.assertEqual(edit.version, 1)
                page = harness_guidance.render_page(edit, FIXED_PAGE_ID)
                expected = frozen.replace(PAGE_ID_PLACEHOLDER, FIXED_PAGE_ID)
                self.assertEqual(page, expected)
                live = harness_guidance.LivePage(expected, hashlib.sha256(expected.encode("utf-8")).hexdigest())
                self.assertTrue(harness_guidance.plan_guidance(edit, live).up_to_date)

    def test_the_index_and_log_lines_are_the_base_lines(self) -> None:
        plan = harness_guidance.plan_guidance(harness_guidance.read_record(record(), self.paths), None)
        self.assertEqual([edit.new_content for edit in plan.edits[1:]], [MINIMAL_INDEX_LINE, MINIMAL_LOG_LINE])

    def test_a_page_promoted_before_version_2_is_up_to_date(self) -> None:
        """The base render, promoted as an ordinary create, reads up_to_date when its record is sent again."""
        frozen = MINIMAL_PAGE.replace(PAGE_ID_PLACEHOLDER, FIXED_PAGE_ID)
        edits = [
            PageEdit(PAGE, "create", frozen, "the base render"),
            PageEdit("index.md", "append-index", MINIMAL_INDEX_LINE, "index it"),
        ]
        api.promote(api.propose(edits, self.paths, name="before-version-2"), self.paths)
        self.assertEqual(self.live(), frozen)
        before = self.snapshot()
        self.assertEqual(self.guidance(record()), harness_guidance.GuidanceResult("up_to_date", None, PAGE, None, ()))
        self.assertEqual(self.snapshot(), before)


class TestVersion2Reader(GuidanceCase):
    """FR-001 to FR-005 and FR-009: each new rule accepted and refused, refusals in record order."""

    def test_the_versions_read(self) -> None:
        self.assertEqual(harness_guidance.READ_VERSIONS, (1, 2))
        self.assertEqual(max(harness_guidance.READ_VERSIONS), contract.HARNESS_EDIT_FORMAT_VERSION)
        self.assertEqual(api.info(self.paths).formats["harness_edit"], 2)
        self.assertEqual(harness_guidance.read_record(record_v2(), self.paths).version, 2)
        for version in (0, 3):
            with self.subTest(version=version):
                message = self.refused(4, record(harness_edit_version=version), "\n  harness_edit_version: ")
                self.assertIn("it reads 1, 2", message)

    def test_a_version_1_record_refuses_the_version_2_keys(self) -> None:
        for key, value in (
            ("harness_copies", list(V2_COPIES)),
            ("reviewed_on", "2026-12-12"),
            ("revisit_when", V2_REVISIT),
        ):
            with self.subTest(key=key):
                self.refused(4, record(**{key: value}), f"\n  {key}: not a key of version 1")
        self.refused(4, record_v2(extra=1), "\n  extra: not a key of version 2")
        self.refused(4, record(harness_edit_version=3, reviewed_on="2026-12-12"), "\n  reviewed_on: not a key of")

    def test_a_version_2_record_without_its_keys_renders_the_version_1_page(self) -> None:
        for v1, v2 in ((record(), record_v2()), (full_record(), full_record(harness_edit_version=2))):
            with self.subTest(slug=v1["slug"], keys=len(v1)):
                pages = [
                    harness_guidance.render_page(harness_guidance.read_record(data, self.paths), FIXED_PAGE_ID)
                    for data in (v1, v2)
                ]
                self.assertEqual(pages[0], pages[1])

    def test_version_2_titles(self) -> None:
        for title in QUOTED_TITLES:
            with self.subTest(quoted=title):
                edit = harness_guidance.read_record(record_v2(title=title), self.paths)
                page = harness_guidance.render_page(edit, FIXED_PAGE_ID)
                self.assertEqual(raw_title(page), f'"{title}"')
                self.assertIn(f"\n# {title}\n", page)
            with self.subTest(version_1=title):
                self.refused(4, record(title=title), "\n  title: rule T")
        for title in PLAIN_V2_TITLES:
            with self.subTest(plain=title):
                page = harness_guidance.render_page(
                    harness_guidance.read_record(record_v2(title=title), self.paths), FIXED_PAGE_ID
                )
                self.assertEqual(raw_title(page), title)
        refused = {
            'Retry: say "hi"': "'\"'",
            "Retry: the skills'": "end with",
            "Retry #1'": "end with",
            "Retry: [x]": "'['",
            "Retry: a\\b": "'\\\\'",
            "-Retry: x": "first character",
            "Retry\n: x": "rule S",
            "T: " + "t" * 118: "1-120",
        }
        for title, part in refused.items():
            with self.subTest(refused=title):
                self.refused(4, record_v2(title=title), "\n  title: ", part)

    def test_harness_copies(self) -> None:
        sixteen = [f"adapters/a{i}/SKILL.md" for i in range(16)]
        for copies in (V2_COPIES[:1], sixteen, [".claude/skills/retry/SKILL.md"]):
            with self.subTest(accepted=len(copies)):
                edit = harness_guidance.read_record(record_v2(harness_copies=copies), self.paths)
                self.assertEqual(edit.harness_copies, tuple(copies))
        path_evidence = [{"pr": 1}, {"path": "skills/retry/test_retry.py", "sha": "4567def"}]
        refusals: list[tuple[dict[str, Any], str, str]] = [
            ({"harness_copies": []}, "harness_copies", "1-16 entries"),
            ({"harness_copies": "a.md"}, "harness_copies", "array"),
            ({"harness_copies": [*sixteen, "adapters/x/SKILL.md"]}, "harness_copies", "got 17"),
            ({"harness_copies": [1]}, "harness_copies[0]", "rule P"),
            ({"harness_copies": ["/abs/SKILL.md"]}, "harness_copies[0]", "rule P"),
            ({"harness_copies": ["a/../b.md"]}, "harness_copies[0]", "rule P"),
            ({"harness_copies": ["a b.md"]}, "harness_copies[0]", "rule P"),
            ({"harness_copies": ["skills/retry/SKILL.md"]}, "harness_copies[0]", "harness_file.path"),
            ({"harness_copies": ["a.md", "a.md"]}, "harness_copies[1]", "repeats"),
            (
                {"harness_copies": ["skills/retry/test_retry.py"], "evidence": path_evidence},
                "harness_copies[0]",
                "findings checks",
            ),
        ]
        for changes, field, part in refusals:
            with self.subTest(changes=repr(changes)[:60]):
                self.refused(4, record_v2(**changes), f"\n  {field}: ", part)
        self.refused(4, record_v2(harness_copies=[]), "\n  harness_copies: ")

    def test_reviewed_on(self) -> None:
        for reviewed_on in ("2026-12-10", "2026-12-11", "2027-01-01"):
            with self.subTest(accepted=reviewed_on):
                edit = harness_guidance.read_record(record_v2(reviewed_on=reviewed_on), self.paths)
                self.assertEqual(
                    (edit.reviewed_on, edit.page_date, edit.accepted_on), (reviewed_on, reviewed_on, "2026-12-10")
                )
        self.assertEqual(harness_guidance.read_record(record_v2(), self.paths).page_date, "2026-12-10")
        for value, part in (
            ("2026-12-09", "not be earlier than accepted_on (2026-12-10)"),
            ("2026-02-30", "calendar date"),
            ("20261212", "calendar date"),
            (20261212, "calendar date"),
        ):
            with self.subTest(refused=value):
                self.refused(4, record_v2(reviewed_on=value), "\n  reviewed_on: ", part)
        null = record_v2()
        null["reviewed_on"] = None
        self.refused(4, null, "\n  reviewed_on: ")
        # Not compared with an accepted_on that is itself refused: only accepted_on's problem is named.
        message = self.refused(4, record_v2(accepted_on="2026-13-01", reviewed_on="2026-12-01"), "\n  accepted_on: ")
        self.assertNotIn("reviewed_on", message)

    def test_revisit_when(self) -> None:
        for value in ("x", "r" * 500):
            with self.subTest(accepted=len(value)):
                edit = harness_guidance.read_record(record_v2(revisit_when=value), self.paths)
                self.assertEqual(edit.revisit_when, value)
        for value, part in (("", "1-500"), ("r" * 501, "1-500"), ("one\ntwo", "rule S"), (" lead", "rule S")):
            with self.subTest(refused=value[:10]):
                self.refused(4, record_v2(revisit_when=value), "\n  revisit_when: ", part)
        fenced = "1. Run:\n\n```text\nRevisit when: shown in an example\n```"
        harness_guidance.read_record(record_v2(steps=fenced, revisit_when=V2_REVISIT), self.paths)
        conflicts = (
            ({"verification": "Check.\nRevisit when: x"}, "verification: line 2: "),
            ({"steps": "1. Run it.\n- Revisit when: x"}, "steps: line 2: "),
            ({"steps": "1. Run it.\n  * Revisit when: x"}, "steps: line 2: "),
            ({"when_to_use": "\nWhen it fails.\nRevisit when: x"}, "when_to_use: line 3: "),
            ({"steps": "1. Run:\n\n```text\nan example\n```\nRevisit when: x"}, "steps: line 6: "),
        )
        for changes, part in conflicts:
            with self.subTest(conflict=part):
                self.refused(4, record_v2(revisit_when=V2_REVISIT, **changes), f"\n  {part}", "'Revisit when:'")
                harness_guidance.read_record(record_v2(**changes), self.paths)

    def test_refusals_are_collected_in_record_order(self) -> None:
        data = record_v2(title='Retry: say "hi"', verification="Check.\nRevisit when: x")
        data["harness_copies"] = []
        data["reviewed_on"] = "2026-12-09"
        data["revisit_when"] = V2_REVISIT
        message = self.refused(4, data, "harness-edit record refused:")
        fields = [line.strip().split(":", 1)[0] for line in message.splitlines()[1:]]
        self.assertEqual(fields, ["title", "verification", "harness_copies", "reviewed_on"])


class TestVersion2Render(GuidanceCase):
    """FR-002 to FR-005 and FR-010: the page of a full version 2 record, through the verbs and the readers."""

    def test_a_full_version_2_record_through_the_verbs(self) -> None:
        self.create("retry-policy")
        result = self.guidance(self.write_record(full_record_v2()))
        self.assertEqual((result.state, result.page, result.action), ("proposed", PAGE, "create"))
        assert result.proposal_dir is not None
        page = self.preview(result.proposal_dir)
        self.assertEqual(page, FULL_V2_PAGE.replace(PAGE_ID_PLACEHOLDER, self.page_id(page)))
        self.assertEqual(self.preview(result.proposal_dir, "index.md"), f"- [{V2_TITLE}]({PAGE})")
        self.assertEqual(self.preview(result.proposal_dir, "log.md"), MINIMAL_LOG_LINE)
        self.assertEqual(h2_outside_fences(page), H2_HEADINGS)
        self.assertEqual(parsed_headings(body_of(page), "h2"), H2_HEADINGS)
        self.assertEqual(parsed_headings(body_of(page), "h1"), [V2_TITLE])
        self.assertEqual(revisions.revisit_when(page), f"Revisit when: {V2_REVISIT}")
        api.promote(result.proposal_dir, self.paths)
        self.assertEqual(self.live(), page)
        self.assertEqual(api.lint(self.paths).violations, ())
        health = api.lint(self.paths, health=True)
        self.assertEqual(health.violations, ())
        self.assertTrue(health.passed)
        self.assertIn(f'\ntitle: "{V2_TITLE}"\n', api.read_page(PAGE, self.paths).text, "read returns the raw page")
        found = {hit.path: hit.title for hit in api.find("retry skill wait", self.paths).pages}
        self.assertEqual(found.get(PAGE), V2_TITLE)
        self.assertEqual(self.guidance(full_record_v2()).state, harness_guidance.STATE_UP_TO_DATE)

    def test_the_quoted_title_reads_back_unquoted(self) -> None:
        for title in QUOTED_TITLES + PLAIN_V2_TITLES:
            with self.subTest(title=title):
                page = harness_guidance.render_page(
                    harness_guidance.read_record(full_record_v2(title=title), self.paths), FIXED_PAGE_ID
                )
                self.assertEqual(lint._field(frontmatter_lines(page), "title"), title)
                self.assertEqual(review.frontmatter_value(page, "title"), title)
                self.assertEqual(api._page_title(page, "fallback"), title)
                self.assertEqual(yaml_lite.unquote(raw_title(page)), title)
                self.assertEqual(yaml_lite.parse_frontmatter(page)["title"], title)

    def test_the_evidence_lines_and_their_order(self) -> None:
        edit = harness_guidance.read_record(
            record_v2(harness_copies=V2_COPIES[:1], reviewed_on="2026-12-11"), self.paths
        )
        page = harness_guidance.render_page(edit, FIXED_PAGE_ID)
        evidence = page.split("\n## Evidence\n\n", 1)[1].splitlines()
        self.assertEqual(
            evidence[:5],
            [
                "- Change: Wait before retrying a failed call.",
                "- Component: skill",
                f"- Same edit, also in: `{V2_COPIES[0]}`",
                "- Accepted on: 2026-12-10",
                "- Reviewed on: 2026-12-11",
            ],
        )
        self.assertIn("\nlast_reviewed: 2026-12-11\n", page)
        self.assertNotIn(V2_COPIES[0], page.split("\n---\n", 1)[0], "a copy is not a source")
        self.assertIsNone(revisions.revisit_when(page))

    def test_a_revisit_line_in_a_block_of_a_record_without_the_key_is_read(self) -> None:
        line = "Revisit when: the delay changes."
        for data in (record(verification=f"Check.\n\n{line}"), record_v2(verification=f"Check.\n\n{line}")):
            with self.subTest(version=data["harness_edit_version"]):
                page = harness_guidance.render_page(harness_guidance.read_record(data, self.paths), FIXED_PAGE_ID)
                self.assertEqual(revisions.revisit_when(page), line)

    @unittest.skipUnless(discovery.fts5_available().available, "this Python's SQLite has no FTS5")
    def test_similar_lists_the_quoted_title_unquoted(self) -> None:
        self.published(record_v2(title=V2_TITLE))
        other = "retry-skill-second"
        self.published(record_v2(slug=other, title="Retry skill: the second page #2"))
        result = api.similar(harness_guidance.page_path_for(other), self.paths)
        self.assertIsNone(result.error)
        listed = {hit.path: hit.title for hit in result.pages}
        self.assertEqual(listed.get(PAGE), V2_TITLE)


@unittest.skipUnless(GIT, "git is not installed")
class TestVersion2Drift(GuidanceCase):
    def test_findings_checks_the_harness_file_alone_and_quotes_the_revisit_line(self) -> None:
        make_repo(self.root)
        copy = V2_COPIES[0]
        commit_file(self.root, copy, "RETRY_DELAY = 30\n")
        cited = commit_file(self.root, "skills/retry/SKILL.md", "RETRY_DELAY = 30\n")
        harness_file = {"path": "skills/retry/SKILL.md", "sha": cited}
        self.published(record_v2(harness_file=harness_file, harness_copies=[copy], revisit_when=V2_REVISIT))
        self.assertEqual(self.changed(), [])
        commit_file(self.root, copy, "RETRY_DELAY = 60\n")
        self.assertEqual(self.changed(), [], "a copy is not checked")
        commit_file(self.root, "skills/retry/SKILL.md", "RETRY_DELAY = 60\n")
        (finding,) = self.changed()
        self.assertEqual(finding.pages, (PAGE,))
        self.assertIn(f'the page says "Revisit when: {V2_REVISIT}"', finding.description)
        self.assertFalse(any(copy in item.description for item in api.findings(self.paths).findings))

    def changed(self) -> list[Any]:
        result = api.findings(self.paths)
        return [finding for finding in result.findings if finding.kind == KIND_SOURCE_REVISION_CHANGED]


class TestVersion2OlderEdits(GuidanceCase):
    """FR-004a: version 2's two checks, version 1's one check and message unchanged, and the re-review."""

    def curator_moves_last_reviewed(self, old: str, new: str) -> None:
        self.update(PAGE, self.live().replace(f"last_reviewed: {old}\n", f"last_reviewed: {new}\n"))

    def test_a_re_review_of_the_same_edit_updates_the_page(self) -> None:
        self.published(record_v2())
        self.curator_moves_last_reviewed("2026-12-10", "2026-12-12")
        without = self.refused(4, record_v2(), PAGE, OLDER_REMEDY, V2_REVIEW_REMEDY)
        self.assertIn("the page was last reviewed on 2026-12-12, after this edit was accepted on 2026-12-10", without)
        self.assertNotIn("live guidance", without)
        earlier = self.refused(4, record_v2(reviewed_on="2026-12-11"), PAGE, V2_REVIEW_REMEDY)
        self.assertIn("the page was last reviewed on 2026-12-12, after this record's page date 2026-12-11", earlier)
        for reviewed_on in ("2026-12-12", "2026-12-13"):
            with self.subTest(reviewed_on=reviewed_on):
                result = self.guidance(record_v2(reviewed_on=reviewed_on))
                self.assertEqual((result.state, result.action), ("proposed", "update"))
                assert result.proposal_dir is not None
                self.assertIn(f"\nlast_reviewed: {reviewed_on}\n", self.preview(result.proposal_dir))

    def test_an_older_edit_reviewed_today_is_refused(self) -> None:
        self.published(record_v2())
        message = self.refused(4, record_v2(accepted_on="2026-12-09", reviewed_on="2026-12-20"), PAGE, OLDER_REMEDY)
        self.assertIn(
            "the live guidance was accepted on 2026-12-10, after this edit was accepted on 2026-12-09", message
        )
        self.assertNotIn("last reviewed", message)
        self.assertNotIn(V2_REVIEW_REMEDY, message)

    def test_both_checks_are_named_with_one_remedy(self) -> None:
        self.published(record_v2())
        message = self.refused(4, record_v2(accepted_on="2026-12-09"), PAGE)
        self.assertIn("the page was last reviewed on 2026-12-10, after this edit was accepted on 2026-12-09", message)
        self.assertIn(
            "the live guidance was accepted on 2026-12-10, after this edit was accepted on 2026-12-09", message
        )
        self.assertIn(f"Remedy: {harness_guidance.REMEDY_ORDER}. Nothing was written.", message)

    def test_the_live_acceptance_date_is_the_evidence_line(self) -> None:
        self.published(record_v2(reviewed_on="2026-12-12"))
        self.assertIn("\nlast_reviewed: 2026-12-12\n", self.live())
        later = self.guidance(record_v2(accepted_on="2026-12-11", reviewed_on="2026-12-12"))
        self.assertEqual((later.state, later.action), ("proposed", "update"))
        message = self.refused(4, record_v2(accepted_on="2026-12-09", reviewed_on="2026-12-12"), PAGE)
        self.assertIn(
            "the live guidance was accepted on 2026-12-10, after this edit was accepted on 2026-12-09", message
        )
        self.hand_edit(PAGE, self.live().replace("- Accepted on: 2026-12-10\n", ""))
        fallback = self.refused(4, record_v2(accepted_on="2026-12-11", reviewed_on="2026-12-12"), PAGE)
        self.assertIn(
            "the live guidance was accepted on 2026-12-12, after this edit was accepted on 2026-12-11", fallback
        )

    def test_an_example_page_in_a_fence_is_not_the_live_acceptance_date(self) -> None:
        self.published(record_v2(steps=STEPS_WITH_EXAMPLE))
        self.assertEqual(harness_guidance._live_accepted_on(self.live()), "2026-12-10")
        result = self.guidance(record_v2(steps=STEPS_WITH_EXAMPLE, accepted_on="2026-12-11"))
        self.assertEqual((result.state, result.action), ("proposed", "update"))
        self.assertIsNone(harness_guidance._live_accepted_on(FIXED_PAGE.replace("<block>", STEPS_WITH_EXAMPLE)))

    def test_a_line_of_backticks_too_deep_for_its_item_hides_no_evidence(self) -> None:
        """Issue 215: indented code in ``steps`` before a real fence leaves the Evidence and revisit lines readable."""
        steps = "1. Look:\n\n        ```\n\n2. Run:\n\n```\ngit tag\n```"
        self.published(record_v2(steps=steps, reviewed_on="2026-12-12", revisit_when=V2_REVISIT))
        self.assertEqual(harness_guidance._live_accepted_on(self.live()), "2026-12-10")
        self.assertEqual(revisions.revisit_when(self.live()), f"Revisit when: {V2_REVISIT}")
        result = self.guidance(record_v2(steps=steps, reviewed_on="2026-12-13", revisit_when=V2_REVISIT))
        self.assertEqual((result.state, result.action), ("proposed", "update"))

    def test_an_impossible_date_on_the_accepted_line_is_not_read(self) -> None:
        self.published(record_v2())
        live = self.live()
        self.assertEqual(harness_guidance._live_accepted_on(live), "2026-12-10")
        impossible = live.replace("- Accepted on: 2026-12-10\n", "- Accepted on: 2026-02-30\n")
        self.assertIsNone(harness_guidance._live_accepted_on(impossible))

    def test_the_accepted_line_is_read_only_inside_the_evidence_section(self) -> None:
        self.published(record_v2())
        live = self.live()
        moved = live.replace("- Accepted on: 2026-12-10\n", "") + "\n## After\n\n- Accepted on: 2026-12-09\n"
        self.assertIsNone(harness_guidance._live_accepted_on(moved))

    def test_a_version_1_record_keeps_its_one_check_and_message(self) -> None:
        self.published(record_v2(reviewed_on="2026-12-12"))
        message = self.refused(4, record(accepted_on="2026-12-11"), PAGE, OLDER_REMEDY)
        self.assertIn("the page was last reviewed on 2026-12-12, after this edit was accepted on 2026-12-11", message)
        self.assertNotIn("reviewed_on", message)
        self.assertNotIn("live guidance", message)
        result = self.guidance(record(accepted_on="2026-12-12"))
        self.assertEqual((result.state, result.action), ("proposed", "update"))
        self.hand_edit(PAGE, self.live().replace("- Accepted on: 2026-12-10\n", "- Accepted on: 2026-12-30\n"))
        self.assertEqual(self.guidance(record(accepted_on="2026-12-13")).action, "update", "version 1 has one check")


# ── the guide's example (case 20) and the invariants ──────────


class TestGuideExample(GuidanceCase):
    def test_the_example_record_of_the_guide_is_accepted(self) -> None:
        text = GUIDE.read_text(encoding="utf-8")
        section = text.split("## The accepted-edit record, version 1", 1)[1]
        match = re.search(r"```json\n(.*?)\n```", section, re.DOTALL)
        assert match is not None
        edit = harness_guidance.read_record(json.loads(match.group(1)), self.paths)
        self.assertEqual(edit.page_path, "workflows/release-notes-skill.md")

    def test_the_version_2_example_renders_the_page_the_guide_shows(self) -> None:
        """FR-014: the version 2 example uses every version 2 key and renders the page shown beside it."""
        data, page = guide_v2_example()
        self.assertLessEqual({"harness_copies", "reviewed_on", "revisit_when"}, data.keys())
        edit = harness_guidance.read_record(data, self.paths)
        self.assertEqual((edit.version, edit.page_path), (2, "workflows/release-notes-skill.md"))
        page_id = next(line for line in frontmatter_lines(page) if line.startswith("page_id:")).split(": ", 1)[1]
        self.assertTrue(is_page_id(page_id))
        self.assertEqual(harness_guidance.render_page(edit, page_id), page)


class TestInvariants(unittest.TestCase):
    ALLOWED_MODULES = frozenset(
        {"contract", "errors", "fact_diff", "paths", "proposal", "promoter", "review", "revisions", "schema"}
    )
    STANDARD_LIBRARY = frozenset(sys.stdlib_module_names) | {"__future__"}
    WRITE_NAMES = frozenset(
        {"write_text", "write_bytes", "write", "mkdir", "unlink", "rmdir", "rename", "shutil", "tempfile", "WikiLock"}
        | {"sqlite3"}
    )

    def test_the_signature(self) -> None:
        signature = inspect.signature(api.propose_guidance)
        self.assertEqual(list(signature.parameters), ["record", "paths", "by"])
        by = signature.parameters["by"]
        self.assertEqual((by.kind, by.default), (inspect.Parameter.KEYWORD_ONLY, None))

    def test_the_public_names(self) -> None:
        self.assertIn("propose_guidance", api.__all__)
        self.assertIn("GuidanceResult", api.__all__)
        self.assertIs(api.GuidanceResult, harness_guidance.GuidanceResult)

    def test_the_module_imports_and_names(self) -> None:
        """FR-009: only the standard library and the allowed modules; no write name."""
        tree = ast.parse(MODULE.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level > 0:
                self.assertIn((node.module or "").split(".")[0], self.ALLOWED_MODULES, ast.dump(node))
            elif isinstance(node, ast.ImportFrom):
                self.assertIn((node.module or "").split(".")[0], self.STANDARD_LIBRARY, ast.dump(node))
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertIn(alias.name.split(".")[0], self.STANDARD_LIBRARY, alias.name)
            elif isinstance(node, ast.Name):
                self.assertNotIn(node.id, self.WRITE_NAMES)
            elif isinstance(node, ast.Attribute):
                self.assertNotIn(node.attr, self.WRITE_NAMES)
                is_os_replace = node.attr == "replace" and isinstance(node.value, ast.Name) and node.value.id == "os"
                self.assertFalse(is_os_replace)

    def test_propose_guidance_promotes_only_as_a_dry_run_and_never_approves(self) -> None:
        tree = ast.parse(textwrap.dedent(inspect.getsource(api.propose_guidance)))
        calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
        names = [_call_name(call) for call in calls]
        promotes = [call for call in calls if _call_name(call) in ("promote", "_promote")]
        self.assertTrue(promotes)
        for call in promotes:
            keywords = {keyword.arg: keyword.value for keyword in call.keywords}
            dry_run = keywords.get("dry_run")
            self.assertTrue(isinstance(dry_run, ast.Constant) and dry_run.value is True, ast.dump(call))
        self.assertNotIn("approve", names)
        self.assertNotIn("_approve", names)


def _call_name(call: ast.Call) -> str | None:
    if isinstance(call.func, ast.Name):
        return call.func.id
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return None


if __name__ == "__main__":
    unittest.main()
