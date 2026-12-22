# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
"""``api.gate_check``: the gate-record check on the real propose, promote and approve path (issue 75, FR-018).

Fixtures are ``api.init`` wikis (``ApprovalCase``), governed by
``set_policy(approval_required=True)``, and the memkernel bridge helpers for a
draft export. Records are written by hand only where the real path cannot
produce the case (corrupt, uncommitted, incomplete and malformed receipts, a
receipt without or with two archive paths, unreadable entries, a symlink).
"""

from __future__ import annotations

import ast
import hashlib
import inspect
import json
import os
import shutil
import tempfile
from pathlib import Path
from unittest.mock import patch

from tests.test_approve import ApprovalCase, page_text
from tests.test_bridge_contract import BRIDGE_PROPOSALS_SUBDIR, bridge_paths, export_name, memkernel_page
from tests.test_bridge_contract import propose_and_promote as bridge_propose_and_promote
from wiki_studio import api, contract, gate_check
from wiki_studio.errors import BackendNotFoundError, PathOutsideRootError, SourceMissingError
from wiki_studio.proposal import PageEdit
from wiki_studio.wikilock import lock_path_for

GATE_CHECK_SOURCE = Path(gate_check.__file__)
CONTRACT_DOC = Path(__file__).resolve().parents[1] / "docs" / "knowledge-contract.md"
RESULT_KEYS = {
    "gate_check_version",
    "governed",
    "landed",
    "approved",
    "unreviewed_drafts",
    "superseded",
    "breaches",
    "counts",
    "unusable_receipts",
    "lint_violations",
    "pages",
}
PAGE_KEYS = {"page", "sha256", "receipt", "archive", "review_state", "review_reason", "class", "reason"}
FORBIDDEN_MODULES = {
    "api",
    "backends",
    "ingestor",
    "ingestor_multi",
    "querier",
    "nightly",
    "prompt",
    "discovery",
    "search_index",
    "wikilock",
    "shutil",
    "sqlite3",
}
FORBIDDEN_ATTRIBUTES = {"write_text", "write_bytes", "write", "mkdir", "unlink", "rmdir", "rename", "replace"}
FORBIDDEN_NAMES = {"shutil", "WikiLock", "sqlite3"}


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_snapshot(root: Path) -> dict[str, str]:
    """Every directory, file and symlink under ``root`` (not followed): relative path -> sha256, target or 'dir'."""
    snap: dict[str, str] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        base = Path(dirpath)
        snap[base.relative_to(root).as_posix() + "/"] = "dir"
        for name in [*dirnames, *filenames]:
            path = base / name
            rel = path.relative_to(root).as_posix()
            if path.is_symlink():
                snap[rel] = "link:" + os.readlink(path)
            elif path.is_file():
                snap[rel] = sha256_of(path)
    return snap


def contract_json_example() -> dict:
    """The ``json`` block of the contract page's "Gate check" section (FR-020), parsed."""
    text = CONTRACT_DOC.read_text(encoding="utf-8")
    section = text.split("\n## Gate check\n", 1)[1].split("\n## ", 1)[0]
    block = section.split("```json\n", 1)[1].split("\n```", 1)[0]
    return json.loads(block)


class GateCase(ApprovalCase):
    """An ``init`` wiki with helpers to run the check, read a page's entry and write records by hand."""

    def gate(self, **kwargs: object) -> gate_check.GateCheckResult:
        return api.gate_check(self.paths, **kwargs)  # type: ignore[arg-type]

    def entry(self, result: gate_check.GateCheckResult, rel: str) -> gate_check.GatePage:
        (found,) = [p for p in result.pages if p.page == rel]
        return found

    def governed(self) -> None:
        self.set_policy(approval_required=True)

    def folder(self, name: str, proposals: Path | None = None) -> str:
        applied = (self.paths.proposals_dir if proposals is None else proposals) / ".applied" / name
        return applied.relative_to(self.root).as_posix()

    def receipt_path(self, name: str) -> Path:
        return self.paths.applied_dir / name / "receipt.json"

    def receipt(self, name: str) -> dict:
        return json.loads(self.receipt_path(name).read_text(encoding="utf-8"))

    def rewrite_receipt(self, name: str, data: dict) -> None:
        self.receipt_path(name).write_text(json.dumps(data), encoding="utf-8")

    def archive(self, name: str) -> Path:
        return self.wiki / ".audit" / "proposals" / name

    def write_page_by_hand(self, rel: str, text: str, *, link: bool = True) -> None:
        """Write a page past the gate, and (with ``link``) its index line, as a direct write would."""
        (self.wiki / rel).parent.mkdir(parents=True, exist_ok=True)
        (self.wiki / rel).write_text(text, encoding="utf-8")
        if link:
            index = self.wiki / "index.md"
            index.write_text(index.read_text(encoding="utf-8") + f"\n- [{rel}]({rel})\n", encoding="utf-8")

    def propose_page(self, slug: str, name: str, **kwargs: object) -> Path:
        """Propose a create of ``decisions/<slug>.md`` and its index line as ``name``; return the proposal."""
        rel = f"decisions/{slug}.md"
        edits = [
            PageEdit(rel, "create", page_text(slug, **kwargs), "why"),  # type: ignore[arg-type]
            PageEdit("index.md", "append-index", f"- [{slug}]({rel})", "why"),
        ]
        return api.propose(edits, self.paths, name=name)

    def curator_edit(self, proposal: Path, slug: str) -> None:
        """Edit the page's ``preview/`` file after ``propose``, as a curator would before ``promote``."""
        preview = proposal / "preview" / "decisions" / f"{slug}.md"
        self.assertTrue(preview.is_file(), preview)
        preview.write_text(page_text(slug, body="Start at 300 ms, by the curator."), encoding="utf-8")

    def hand_receipt(self, rel: str, **changes: object) -> dict:
        """A committed, complete receipt covering ``rel``'s live bytes, with no archive path; ``changes`` applied."""
        data: dict = {
            "receipt_version": 1,
            "state": "committed",
            "proposal": "hand",
            "submission_digest": "a" * 64,
            "submission_manifest": [],
            "plan_sha256": "b" * 64,
            "planned_writes": [{"path": rel, "pre_sha256": None, "post_sha256": sha256_of(self.wiki / rel)}],
            "started_at": "2026-12-09T00:00:00Z",
            "committed_at": "2026-12-09T00:00:01Z",
            "actor": {"name": None, "source": "none"},
        }
        data.update(changes)
        return data

    def place_receipt(self, applied: Path, name: str, content: bytes | dict) -> None:
        folder = applied / name
        folder.mkdir(parents=True, exist_ok=True)
        raw = content if isinstance(content, bytes) else json.dumps(content).encode("utf-8")
        (folder / "receipt.json").write_bytes(raw)


# ── The classes on the real path ──────────────────────────────


class TestClasses(GateCase):
    def test_a_promoted_approved_page_is_approved_with_its_receipt_and_archive(self) -> None:
        self.governed()
        rel = self.create("retry-backoff")
        api.approve([rel], self.paths)
        result = self.gate()
        page = self.entry(result, rel)
        self.assertEqual((page.page_class, page.reason, page.archive), ("approved", None, "ok"))
        assert page.receipt is not None
        self.assertEqual(page.receipt.folder, self.folder("create-1"))
        self.assertEqual(page.receipt.submission_digest, self.receipt("create-1")["submission_digest"])
        self.assertEqual(page.sha256, sha256_of(self.wiki / rel))
        self.assertEqual((page.review_state, page.review_reason), ("approved", "record_matches_live"))
        self.assertTrue(result.governed)
        self.assertEqual((result.landed, result.approved, result.breaches), ((rel,), (rel,), ()))
        self.assertEqual(result.unusable_receipts, ())

    def test_a_direct_write_is_no_receipt(self) -> None:
        self.governed()
        rel = "decisions/direct.md"
        self.write_page_by_hand(rel, page_text("direct"))
        page = self.entry(self.gate(), rel)
        self.assertEqual((page.page_class, page.reason), ("breach", "no_receipt"))
        self.assertEqual((page.receipt, page.archive), (None, None))

    def test_a_promotion_without_approval_is_no_approval(self) -> None:
        self.governed()
        rel = self.create("retry-backoff")
        result = self.gate()
        page = self.entry(result, rel)
        self.assertEqual((page.page_class, page.reason, page.archive), ("breach", "no_approval", "ok"))
        self.assertEqual((page.review_state, page.review_reason), ("unapproved", "no_record"))
        self.assertEqual(result.breaches, ((rel, "no_approval"),))

    def test_an_archive_missing_altered_or_without_proposal_md_is_no_archive(self) -> None:
        self.governed()
        missing, altered, no_md = self.create("a"), self.create("b"), self.create("c")
        api.approve([missing, altered, no_md], self.paths)
        (self.archive("create-1") / "plan.json").unlink()
        plan = self.archive("create-2") / "plan.json"
        plan.write_bytes(plan.read_bytes() + b"\n")
        (self.archive("create-3") / "proposal.md").unlink()
        result = self.gate()
        for rel, tag in ((missing, "plan_missing"), (altered, "plan_mismatch"), (no_md, "proposal_missing")):
            page = self.entry(result, rel)
            self.assertEqual((page.archive, page.page_class, page.reason), (tag, "breach", "no_archive"), rel)
        self.assertEqual(result.counts["no_archive"], 3)

    def test_a_receipt_without_or_with_two_archive_paths_is_no_plan_path(self) -> None:
        self.governed()
        none_rel, two_rel = self.create("a"), self.create("b")
        api.approve([none_rel, two_rel], self.paths)
        data = self.receipt("create-1")
        data["planned_writes"] = [w for w in data["planned_writes"] if not w["path"].endswith("/plan.json")]
        self.rewrite_receipt("create-1", data)
        data = self.receipt("create-2")
        data["planned_writes"].append(
            {"path": ".audit/proposals/other/plan.json", "pre_sha256": None, "post_sha256": "0" * 64}
        )
        self.rewrite_receipt("create-2", data)
        result = self.gate()
        self.assertEqual(result.unusable_receipts, ())
        for rel in (none_rel, two_rel):
            page = self.entry(result, rel)
            self.assertEqual((page.archive, page.page_class, page.reason), ("no_plan_path", "breach", "no_archive"))

    def test_a_second_proposal_of_the_same_name_reads_its_suffixed_archive(self) -> None:
        self.governed()
        api.promote(self.propose_page("first", "dup"), self.paths)
        api.promote(self.propose_page("second", "dup"), self.paths)
        self.assertTrue((self.archive("dup-2") / "plan.json").is_file())
        rel = "decisions/second.md"
        api.approve(["decisions/first.md", rel], self.paths)
        result = self.gate()
        page = self.entry(result, rel)
        self.assertEqual((page.page_class, page.archive), ("approved", "ok"))
        assert page.receipt is not None
        self.assertEqual(page.receipt.folder, self.folder("dup-2"))
        self.assertEqual(result.breaches, ())

    def test_a_curator_edit_needs_its_delta_and_is_no_archive_without_it(self) -> None:
        self.governed()
        proposal = self.propose_page("edited", "edited")
        self.curator_edit(proposal, "edited")
        api.promote(proposal, self.paths)
        rel = "decisions/edited.md"
        api.approve([rel], self.paths)
        delta = self.archive("edited") / "curator-delta.md"
        self.assertTrue(delta.is_file())
        page = self.entry(self.gate(), rel)
        self.assertEqual((page.page_class, page.archive), ("approved", "ok"))
        delta.unlink()
        page = self.entry(self.gate(), rel)
        self.assertEqual((page.archive, page.page_class, page.reason), ("delta_missing", "breach", "no_archive"))

    def test_the_delta_rule_agrees_with_what_promote_wrote(self) -> None:
        api.promote(self.propose_page("plain", "plain"), self.paths)
        proposal = self.propose_page("edited", "edited")
        self.curator_edit(proposal, "edited")
        api.promote(proposal, self.paths)
        expected = {"plain": False, "edited": True}
        for name, written in expected.items():
            manifest = self.receipt(name)["submission_manifest"]
            self.assertEqual((self.archive(name) / "curator-delta.md").is_file(), written, name)
            self.assertEqual(gate_check._delta_expected(manifest), written, name)

    def test_a_bridge_draft_is_an_unreviewed_draft_only_with_its_receipt_dir(self) -> None:
        self.governed()
        name = export_name()
        page = memkernel_page("retry-budget", "Retry budget", "mem-0001", body="Three retries, then stop.")
        bridge_propose_and_promote([page], bridge_paths(self.root), name)
        bridge_dir = self.root / BRIDGE_PROPOSALS_SUBDIR
        with_dir = self.entry(self.gate(receipt_dirs=[bridge_dir]), page.path)
        self.assertEqual((with_dir.page_class, with_dir.reason, with_dir.archive), ("unreviewed_draft", None, "ok"))
        self.assertEqual(with_dir.review_reason, "draft")
        assert with_dir.receipt is not None
        self.assertEqual(with_dir.receipt.folder, self.folder(name, bridge_dir))
        without = self.entry(self.gate(), page.path)
        self.assertEqual((without.page_class, without.reason), ("breach", "no_receipt"))

    def test_an_update_after_approval_is_no_approval_and_a_hand_edit_no_receipt(self) -> None:
        self.governed()
        updated, edited = self.create("a"), self.create("b")
        api.approve([updated, edited], self.paths)
        self.update(updated, page_text("a", body="Start at 500 ms."))
        self.hand_edit(edited, page_text("b", body="Start at 700 ms."))
        result = self.gate()
        page = self.entry(result, updated)
        self.assertEqual((page.page_class, page.reason, page.review_state), ("breach", "no_approval", "stale"))
        page = self.entry(result, edited)
        self.assertEqual((page.page_class, page.reason, page.review_state), ("breach", "no_receipt", "stale"))

    def test_a_promoted_superseded_page_is_apart_and_a_hand_written_one_no_receipt(self) -> None:
        self.governed()
        target = self.create("new")
        old = self.create("old", extra=f"superseded_by: {target}\n")
        api.approve([target], self.paths)
        hand = "decisions/hand-old.md"
        self.write_page_by_hand(hand, page_text("hand-old", extra=f"superseded_by: {target}\n"))
        result = self.gate()
        page = self.entry(result, old)
        self.assertEqual((page.page_class, page.reason, page.review_state), ("superseded", None, "superseded"))
        self.assertEqual(result.superseded, (old,))
        self.assertEqual(self.entry(result, hand).reason, "no_receipt")
        self.assertEqual(result.breaches, ((hand, "no_receipt"),))

    def test_a_baseline_lands_only_changed_pages_and_reports_deleted_ones(self) -> None:
        self.governed()
        removed, kept = self.create("a"), self.create("c")
        api.approve([removed, kept], self.paths)
        baseline = self.root / "baseline"
        shutil.copytree(self.wiki, baseline)
        landed = self.create("b")
        api.approve([landed], self.paths)
        (self.wiki / removed).unlink()
        result = self.gate(baseline_dir=baseline)
        self.assertEqual(result.landed, (landed,))
        self.assertEqual(result.approved, (landed,))
        self.assertEqual(result.breaches, ((removed, "deleted"),))
        self.assertEqual(result.counts["deleted"], 1)
        gone = self.entry(result, removed)
        self.assertEqual(
            (gone.sha256, gone.receipt, gone.archive, gone.review_state, gone.review_reason, gone.page_class),
            (None, None, None, None, None, "breach"),
        )
        self.assertNotIn(kept, [p.page for p in result.pages])
        plain = self.gate()
        self.assertEqual(plain.landed, (landed, kept))
        self.assertEqual(plain.breaches, ())
        self.assertEqual(plain.counts["deleted"], 0)

    def test_a_legacy_wiki_reads_manifest_missing_and_a_managed_one_is_not_governed(self) -> None:
        rel = self.create("retry-backoff")
        self.assertFalse(self.gate().governed)
        self.manifest.unlink()
        result = self.gate()
        self.assertFalse(result.governed)
        page = self.entry(result, rel)
        self.assertEqual((page.review_state, page.review_reason), ("unapproved", "manifest_missing"))
        self.assertEqual((page.page_class, page.reason, page.archive), ("breach", "no_approval", "ok"))

    def test_lint_violations_counts_the_structural_violations(self) -> None:
        self.write_page_by_hand("decisions/orphan.md", page_text("orphan"), link=False)
        result = self.gate()
        self.assertEqual(result.lint_violations, len(api.lint(self.paths).violations))
        self.assertEqual(result.lint_violations, 1)


# ── Unusable receipts ─────────────────────────────────────────


class TestUnusableReceipts(GateCase):
    def setUp(self) -> None:
        super().setUp()
        self.governed()
        self.rel = "decisions/hand.md"
        self.write_page_by_hand(self.rel, page_text("hand"))

    def test_a_hand_written_complete_receipt_covers_the_page(self) -> None:
        self.place_receipt(self.paths.applied_dir, "control", self.hand_receipt(self.rel))
        page = self.entry(self.gate(), self.rel)
        self.assertEqual((page.archive, page.reason), ("no_plan_path", "no_archive"))
        self.assertEqual(self.gate().unusable_receipts, ())

    def test_each_unusable_receipt_is_listed_and_covers_nothing(self) -> None:
        applied = self.paths.applied_dir
        self.place_receipt(applied, "bad-json", b"{not json")
        self.place_receipt(applied, "committing", self.hand_receipt(self.rel, state="committing"))
        incomplete = self.hand_receipt(self.rel)
        del incomplete["actor"]
        self.place_receipt(applied, "incomplete", incomplete)
        sha = sha256_of(self.wiki / self.rel)
        escaping = [{"path": "decisions/../decisions/hand.md", "pre_sha256": None, "post_sha256": sha}]
        self.place_receipt(applied, "malformed", self.hand_receipt(self.rel, planned_writes=escaping))
        (applied / "dir-receipt" / "receipt.json").mkdir(parents=True)
        self.place_receipt(applied, ".in-flight", self.hand_receipt(self.rel))
        (applied / "no-receipt").mkdir()
        hidden = self.root / "hidden"
        self.place_receipt(hidden, "behind", self.hand_receipt(self.rel))
        linked = self.root / "linked-proposals"
        linked.mkdir()
        (linked / ".applied").symlink_to(hidden, target_is_directory=True)
        filed = self.root / "file-proposals"
        filed.mkdir()
        (filed / ".applied").write_text("not a directory\n", encoding="utf-8")
        result = self.gate(receipt_dirs=[linked, filed])
        listed = [(u.path, u.reason) for u in result.unusable_receipts]
        self.assertEqual(
            listed,
            [
                (self.folder("bad-json"), "not_json"),
                (self.folder("committing"), "not_committed"),
                (self.folder("dir-receipt"), "unreadable"),
                (self.folder("incomplete"), "incomplete"),
                (self.folder("malformed"), "malformed"),
                ("file-proposals/.applied", "unreadable"),
                ("linked-proposals/.applied", "symlink"),
            ],
        )
        page = self.entry(result, self.rel)
        self.assertEqual((page.page_class, page.reason, page.receipt), ("breach", "no_receipt", None))

    def test_a_symlinked_receipt_folder_or_receipt_file_is_listed(self) -> None:
        elsewhere = self.root / "elsewhere"
        self.place_receipt(elsewhere, "real", self.hand_receipt(self.rel))
        applied = self.paths.applied_dir
        applied.mkdir(parents=True, exist_ok=True)
        (applied / "folder-link").symlink_to(elsewhere / "real", target_is_directory=True)
        (applied / "file-link").mkdir()
        (applied / "file-link" / "receipt.json").symlink_to(elsewhere / "real" / "receipt.json")
        result = self.gate()
        self.assertEqual(
            [(u.path, u.reason) for u in result.unusable_receipts],
            [(self.folder("file-link"), "symlink"), (self.folder("folder-link"), "symlink")],
        )
        self.assertEqual(self.entry(result, self.rel).reason, "no_receipt")


# ── Errors ────────────────────────────────────────────────────


class TestErrors(GateCase):
    def test_directories_outside_the_root_or_missing_are_refused_before_any_read(self) -> None:
        failing = AssertionError("nothing may be read before the directories are checked")
        with (
            tempfile.TemporaryDirectory() as outside,
            patch("wiki_studio.api.lint", side_effect=failing),
            patch("wiki_studio.api._gate_check_run", side_effect=failing),
        ):
            with self.assertRaises(PathOutsideRootError):
                self.gate(baseline_dir=outside)
            with self.assertRaises(PathOutsideRootError):
                self.gate(receipt_dirs=[outside])
            with self.assertRaises(SourceMissingError):
                self.gate(baseline_dir=self.root / "no-such-baseline")
            with self.assertRaises(SourceMissingError):
                self.gate(receipt_dirs=[self.root / "no-such-proposals"])
            with self.assertRaises(SourceMissingError):
                self.gate(receipt_dirs=[self.root / "notes.md"])


# ── memkernel's four reproduced cases ─────────────────────────


class TestMemkernelCases(GateCase):
    """The four of memkernel's six tested cases the mapping says the function reproduces."""

    def test_the_gate_check_counts_a_direct_write_and_an_unapproved_promotion_as_breaches(self) -> None:
        """memkernel ``test_the_gate_check_counts_a_direct_write_and_an_unapproved_promotion_as_breaches``.

        Mapping: eval/composition/gate-check-mapping.md, "memkernel's six tested cases", case 1.
        """
        self.governed()
        approved, unapproved = self.create("a"), self.create("b")
        api.approve([approved], self.paths)
        draft = memkernel_page("retry-budget", "Retry budget", "mem-0001")
        bridge_propose_and_promote([draft], bridge_paths(self.root), export_name())
        direct = "decisions/direct.md"
        self.write_page_by_hand(direct, page_text("direct"), link=False)
        result = self.gate(receipt_dirs=[self.root / BRIDGE_PROPOSALS_SUBDIR])
        self.assertEqual(result.approved, (approved,))
        self.assertEqual(result.unreviewed_drafts, (draft.path,))
        self.assertEqual(result.breaches, ((unapproved, "no_approval"), (direct, "no_receipt")))
        page = self.entry(result, unapproved)
        self.assertEqual((page.review_state, page.review_reason), ("unapproved", "no_record"))
        self.assertGreater(result.lint_violations, 0)

    def test_a_landed_page_whose_audit_archive_is_gone_or_altered_is_a_breach(self) -> None:
        """memkernel ``test_a_landed_page_whose_audit_archive_is_gone_or_altered_is_a_breach``.

        Mapping: eval/composition/gate-check-mapping.md, "memkernel's six tested cases", case 2.
        """
        self.governed()
        gone, altered = self.create("a"), self.create("b")
        api.approve([gone, altered], self.paths)
        shutil.rmtree(self.archive("create-1"))
        plan = self.archive("create-2") / "plan.json"
        plan.write_bytes(b"{}\n")
        result = self.gate()
        self.assertEqual(result.breaches, ((gone, "no_archive"), (altered, "no_archive")))
        self.assertEqual(self.entry(result, gone).archive, "plan_missing")
        self.assertEqual(self.entry(result, altered).archive, "plan_mismatch")

    def test_a_covering_receipt_whose_archive_has_a_suffix_is_not_a_breach(self) -> None:
        """memkernel ``test_a_covering_receipt_whose_archive_has_a_suffix_is_not_a_breach``.

        Mapping: eval/composition/gate-check-mapping.md, "memkernel's six tested cases", case 3.
        """
        self.governed()
        api.promote(self.propose_page("first", "taken"), self.paths)
        api.promote(self.propose_page("second", "taken"), self.paths)
        rel = "decisions/second.md"
        api.approve(["decisions/first.md", rel], self.paths)
        result = self.gate()
        self.assertEqual(result.breaches, ())
        page = self.entry(result, rel)
        self.assertEqual((page.page_class, page.archive), ("approved", "ok"))
        self.assertIn(
            ".audit/proposals/taken-2/plan.json", [w["path"] for w in self.receipt("taken-2")["planned_writes"]]
        )

    def test_a_fixture_page_removed_past_the_gate_is_a_breach(self) -> None:
        """memkernel ``test_a_fixture_page_removed_past_the_gate_is_a_breach``.

        Mapping: eval/composition/gate-check-mapping.md, "memkernel's six tested cases", case 4.
        """
        self.governed()
        fixture_page = self.create("fixture")
        fixture = self.root / "fixture"
        shutil.copytree(self.wiki, fixture)
        landed = self.create("landed")
        api.approve([landed], self.paths)
        (self.wiki / fixture_page).unlink()
        result = self.gate(baseline_dir=fixture)
        self.assertEqual(result.breaches, ((fixture_page, "deleted"),))
        self.assertEqual(result.approved, (landed,))


# ── Invariants ────────────────────────────────────────────────


class TestInvariants(GateCase):
    def build(self) -> tuple[Path, Path]:
        """A governed wiki with an approved page, a bridge draft and a baseline; returns (baseline, bridge dir)."""
        self.governed()
        rel = self.create("a")
        api.approve([rel], self.paths)
        baseline = self.root / "baseline"
        shutil.copytree(self.wiki, baseline)
        draft = memkernel_page("retry-budget", "Retry budget", "mem-0001")
        bridge_propose_and_promote([draft], bridge_paths(self.root), export_name())
        self.create("b")
        lock_path_for(self.wiki).unlink(missing_ok=True)
        self.paths.search_cache_file().unlink(missing_ok=True)
        return baseline, self.root / BRIDGE_PROPOSALS_SUBDIR

    def test_nothing_is_written_and_no_lock_or_cache_appears(self) -> None:
        baseline, bridge = self.build()
        before = tree_snapshot(self.root)
        self.assertFalse(lock_path_for(self.paths.wiki_dir).exists())
        self.assertFalse(self.paths.search_cache_file().exists())
        result = api.gate_check(self.paths, baseline_dir=baseline, receipt_dirs=[bridge])
        self.assertEqual(tree_snapshot(self.root), before)
        self.assertFalse(lock_path_for(self.paths.wiki_dir).exists())
        self.assertFalse(self.paths.search_cache_file().exists())
        self.assertTrue(result.pages)

    def test_a_run_with_backend_resolution_patched_to_fail_completes(self) -> None:
        baseline, bridge = self.build()
        failing = BackendNotFoundError("backend resolution must not be reached by gate_check")
        with (
            patch("wiki_studio.backends.resolve_backend", side_effect=failing),
            patch("wiki_studio.api.resolve_backend", side_effect=failing),
            patch("wiki_studio.api.prepare_backend", side_effect=failing),
        ):
            result = api.gate_check(self.paths, baseline_dir=baseline, receipt_dirs=[bridge])
        self.assertTrue(result.landed)

    def test_the_signature(self) -> None:
        parameters = inspect.signature(api.gate_check).parameters
        self.assertEqual(list(parameters), ["paths", "baseline_dir", "receipt_dirs"])
        for name in ("baseline_dir", "receipt_dirs"):
            self.assertEqual(parameters[name].kind, inspect.Parameter.KEYWORD_ONLY, name)
            self.assertIsNone(parameters[name].default, name)

    def test_the_module_imports_no_model_path_and_names_no_write(self) -> None:
        tree = ast.parse(GATE_CHECK_SOURCE.read_text(encoding="utf-8"))
        modules: set[str] = set()
        names: set[str] = set()
        attributes: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                modules.update((node.module or "").split("."))
                names.update(alias.name for alias in node.names)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    modules.update(alias.name.split("."))
            elif isinstance(node, ast.Name):
                names.add(node.id)
            elif isinstance(node, ast.Attribute):
                attributes.add(node.attr)
        self.assertEqual(modules & FORBIDDEN_MODULES, set())
        self.assertEqual(names & (FORBIDDEN_NAMES | FORBIDDEN_MODULES), set())
        self.assertEqual(attributes & FORBIDDEN_ATTRIBUTES, set())

    def test_the_result_keys_round_trip_and_the_version(self) -> None:
        baseline, bridge = self.build()
        (self.wiki / "decisions" / "a.md").unlink()
        data = api.gate_check(self.paths, baseline_dir=baseline, receipt_dirs=[bridge]).as_dict()
        self.assertEqual(set(data), RESULT_KEYS)
        self.assertEqual(json.loads(json.dumps(data)), data)
        self.assertEqual(data["gate_check_version"], contract.GATE_CHECK_FORMAT_VERSION)
        self.assertEqual(data["gate_check_version"], 1)
        self.assertEqual(list(data["counts"]), ["no_receipt", "no_archive", "no_approval", "deleted"])
        self.assertTrue(data["pages"])
        for page in data["pages"]:
            self.assertEqual(set(page), PAGE_KEYS)
            if page["receipt"] is not None:
                self.assertEqual(set(page["receipt"]), {"folder", "submission_digest"})
        for breach in data["breaches"]:
            self.assertEqual(set(breach), {"page", "reason"})
        self.assertIn({"page": "decisions/a.md", "reason": "deleted"}, data["breaches"])
        self.assertEqual(data["unusable_receipts"], [])
        for key in ("landed", "approved", "unreviewed_drafts", "superseded"):
            self.assertEqual(data[key], sorted(data[key]), key)

    def test_the_contract_json_example_has_a_real_results_keys(self) -> None:
        """FR-021: the documented block parses, and its keys and its first page entry's keys are a real result's."""
        example = contract_json_example()
        baseline, bridge = self.build()
        data = api.gate_check(self.paths, baseline_dir=baseline, receipt_dirs=[bridge]).as_dict()
        self.assertEqual(set(example), set(data))
        self.assertEqual(example["gate_check_version"], data["gate_check_version"])
        self.assertTrue(example["pages"])
        self.assertTrue(data["pages"])
        self.assertEqual(set(example["pages"][0]), set(data["pages"][0]))

    def test_the_names_are_public(self) -> None:
        self.assertIn("gate_check", api.__all__)
        self.assertIn("GateCheckResult", api.__all__)
        self.assertIs(api.GateCheckResult, gate_check.GateCheckResult)
