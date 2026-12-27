# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
"""Issue 210 (US2): promote places appended index and log lines where the wiki's markers say (FR-004 - FR-009)."""

from __future__ import annotations

import dataclasses
import posixpath
import random
import tempfile
import unittest
from pathlib import Path

from tests.conftest import run_cli
from wiki_studio import api
from wiki_studio.api import PageAction, PageEdit, Placement
from wiki_studio.errors import PromoteApplyError
from wiki_studio.markers import LOG_MARKER, headings
from wiki_studio.paths import WikiPaths
from wiki_studio.placement import (
    WHERE_AFTER_LOG_MARKER,
    WHERE_END_OF_FILE,
    WHERE_UNDER,
    Entry,
    edit_lines,
    entry_type,
    place_index,
    place_log,
    split_entries,
)

APPEND_ACTIONS = ("append-index", "append-log")
SEED_PAGE = "decisions/seed.md"
CONCEPT = "<!-- wiki-studio: index section for concept -->"
WORKFLOW = "<!-- wiki-studio: index section for workflow -->"
DECISION = "<!-- wiki-studio: index section for decision -->"
INDEX_FRONTMATTER = "---\npage_type: index\nslug: index\ntitle: Wiki\nstatus: stable\nlast_reviewed: 2026-12-26\n---\n"
LOG_FRONTMATTER = "---\npage_type: log\nslug: log\ntitle: Wiki log\nstatus: stable\nlast_reviewed: 2026-12-26\n---\n"
# US2's wiki: an empty concept section, a workflow section a subsection ends, and a section with no marker.
MARKED_INDEX = (
    f"{INDEX_FRONTMATTER}\n# Wiki\n\n## Concepts\n\n{CONCEPT}\n\n## Workflows\n\n{WORKFLOW}\n"
    "- First workflow, not linked.\n  Wrapped under it.\n\n### Archived\n\n- Old workflow, not linked.\n\n"
    "## Schema\n\n- Rules.\n"
)
MARKED_LOG = (
    f"{LOG_FRONTMATTER}\n# Wiki log\n\nNewest first.\n\n{LOG_MARKER}\n\n- 2026-12-20 — create old (workflow): older.\n"
)
WRAPPED_ENTRY = ["- [X](workflows/x.md) — does a thing", "and wraps onto", "a third line."]
LOG_LINE = "- 2026-12-27 — create x (workflow): why"
NO_LINK_ENTRY = "- See the schema rules."


def decision_page(slug: str) -> str:
    return (
        f"---\npage_type: decision\nslug: {slug}\ntitle: {slug.title()}\nstatus: draft\nlast_reviewed: 2026-12-27\n"
        f"sources:\n  - path: notes.md\n---\n\n# {slug.title()}\n\n## Decision\n\nKeep it.\n"
    )


def workflow_page(slug: str) -> str:
    return (
        f"---\npage_type: workflow\nslug: {slug}\ntitle: {slug.title()}\nstatus: draft\nlast_reviewed: 2026-12-27\n"
        f"sources:\n  - path: notes.md\n---\n\n# {slug.title()}\n\n## When to use this\n\nAlways.\n\n"
        "## Steps\n\n1. Do it.\n\n## Verification\n\nIt is done.\n\n## Related\n\n- None.\n"
    )


def concept_page(slug: str) -> str:
    return (
        f"---\npage_type: concept\nslug: {slug}\ntitle: {slug.title()}\nstatus: draft\nlast_reviewed: 2026-12-27\n"
        f"sources:\n  - path: notes.md\n---\n\n# {slug.title()}\n\n## Summary\n\nA thing.\n"
    )


def inserted_after(text: str, line: str, *new: str) -> str:
    """``text`` with ``new`` lines inserted after its only line ``line``."""
    assert text.count(f"{line}\n") == 1, line
    return text.replace(f"{line}\n", "".join(f"{x}\n" for x in (line, *new)), 1)


def today_append(existing: str, contents: list[str]) -> str:
    """A copy of the append branch of ``promoter._apply_edit`` at ``30fd59b``, applied once per edit in order."""
    for content in contents:
        suffix = content if content.endswith("\n") else content + "\n"
        prefix = existing if existing.endswith("\n") else existing + "\n"
        existing = prefix + suffix
    return existing


class WikiCase(unittest.TestCase):
    """A fresh wiki (``init`` ran) under a temporary root that holds ``notes.md``, the pages' source."""

    def setUp(self) -> None:
        self.new_wiki()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def new_wiki(self) -> None:
        """Start over in a new temporary root (the previous one, if any, is removed by the caller)."""
        self._tmp = tempfile.TemporaryDirectory(prefix="wiki_studio-placement-")
        self.root = Path(self._tmp.name).resolve()
        (self.root / "notes.md").write_text("# notes\n", encoding="utf-8")
        self.paths = dataclasses.replace(WikiPaths.for_root(self.root), similar_pages=False)
        self.wiki = self.paths.wiki_dir
        api.init(self.paths)
        self._count = 0

    def read(self, rel: str) -> str:
        return (self.wiki / rel).read_bytes().decode("utf-8")

    def write(self, rel: str, text: str) -> None:
        target = self.wiki / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def propose(self, edits: list[PageEdit]) -> Path:
        self._count += 1
        return api.propose(edits, self.paths, name=f"p-{self._count}")


class TestNoMarkersKeepsTodaysBytes(WikiCase):
    """SC-1 (FR-007): with no marker, the root index and log get exactly the bytes today's append gives.

    Generated wikis: the root ``index.md`` and ``log.md`` get random body
    lines (headings ATX and setext, list items, wrapped lines, comments,
    blank lines), sometimes without a final newline; proposals of
    ``append-index`` and ``append-log`` edits of one or more lines each,
    ending with no newline, one or two, to ``index.md`` / ``./index.md`` and
    ``log.md`` / ``./log.md``, some beside a ``create``, are promoted through
    ``api.promote``. Each file is compared with :func:`today_append` over the
    file as it was before the promote.
    """

    SEEDS = range(10)
    PROPOSALS_PER_SEED = 4
    INDEX_BODY = (
        "",
        "## Decisions",
        "Decisions",
        "===",
        "### Older",
        f"- [Seed]({SEED_PAGE}) — seeded.",
        "  wrapped under the seed",
        f"1. [Seed]({SEED_PAGE})",
        "<!-- note -->",
        "Some text.",
    )
    LOG_BODY = ("", "## Entries", "Newest first.", "- 2026-12-01 — create seed (decision): seeded", "<!-- note -->")
    INDEX_LINES = (
        f"- [Seed]({SEED_PAGE}) — again",
        "  continued",
        "more text",
        f"* [Seed]({SEED_PAGE})",
        f"2) [Seed]({SEED_PAGE})",
        "",
        "- no link at all",
        f"[Seed]({SEED_PAGE}) without a list marker",
    )
    LOG_LINES = ("- 2026-12-27 — create x (decision): why", "  wrapped", "", "- 2026-12-27 — link seed")
    ENDINGS = ("", "\n", "\n\n")

    def content(self, rng: random.Random, pool: tuple[str, ...]) -> str:
        lines = [rng.choice([line for line in pool if line.strip()])]
        lines += [rng.choice(pool) for _ in range(rng.randint(0, 3))]
        return "\n".join(lines) + rng.choice(self.ENDINGS)

    def maybe_without_final_newline(self, rng: random.Random, rel: str) -> None:
        if rng.random() < 0.4:
            self.write(rel, self.read(rel).rstrip("\n"))

    def edits(self, rng: random.Random, seed: int, number: int) -> list[PageEdit]:
        edits: list[PageEdit] = []
        appends: list[PageEdit] = []
        if rng.random() < 0.5:
            slug = f"made-{seed}-{number}"
            edits.append(PageEdit(f"decisions/{slug}.md", "create", decision_page(slug), "r"))
            appends.append(PageEdit("index.md", "append-index", f"- [{slug}](decisions/{slug}.md)", "r"))
        for _ in range(rng.randint(1, 5)):
            if rng.random() < 0.55:
                path = rng.choice(["index.md", "index.md", "./index.md"])
                appends.append(PageEdit(path, "append-index", self.content(rng, self.INDEX_LINES), "r"))
            else:
                path = rng.choice(["log.md", "log.md", "./log.md"])
                appends.append(PageEdit(path, "append-log", self.content(rng, self.LOG_LINES), "r"))
        rng.shuffle(appends)
        return edits + appends

    def test_generated_wikis_promote_to_todays_bytes(self) -> None:
        for seed in self.SEEDS:
            with self.subTest(seed=seed):
                self._tmp.cleanup()
                self.new_wiki()
                rng = random.Random(seed)
                self.write(SEED_PAGE, decision_page("seed"))
                for rel, pool in (("index.md", self.INDEX_BODY), ("log.md", self.LOG_BODY)):
                    body = "\n".join(rng.choice(pool) for _ in range(rng.randint(0, 12)))
                    self.write(rel, self.read(rel) + body + "\n")
                index = self.read("index.md")
                if SEED_PAGE not in index:
                    self.write("index.md", index + f"- [Seed]({SEED_PAGE})\n")
                for number in range(self.PROPOSALS_PER_SEED):
                    self.maybe_without_final_newline(rng, "index.md")
                    self.maybe_without_final_newline(rng, "log.md")
                    edits = self.edits(rng, seed, number)
                    before = {rel: (self.wiki / rel).read_text(encoding="utf-8") for rel in ("index.md", "log.md")}
                    api.promote(self.propose(edits), self.paths)
                    for rel, text in before.items():
                        contents = [
                            e.new_content
                            for e in edits
                            if e.action in APPEND_ACTIONS and posixpath.normpath(e.path) == rel
                        ]
                        self.assertEqual(self.read(rel), today_append(text, contents), f"seed {seed}, {rel}")


# ── the pure functions (FR-004 to FR-007) ─────────────────────

# Concepts: a section a subsection ends, with blank lines before it; Workflows: an empty
# section; Decisions: a section that runs to the end of a file with no final newline.
SECTIONS = (
    f"{INDEX_FRONTMATTER}\n# Wiki\n\n## Concepts\n{CONCEPT}\n\n- [A](concepts/a.md)\n  wrapped.\n\n\n"
    f"### Old concepts\n\n- [Z](concepts/z.md)\n\n## Workflows\n\n{WORKFLOW}\n\n## Decisions\n{DECISION}\n"
    "- [D](decisions/d.md)"
)
LOG = f"{LOG_FRONTMATTER}\n# Log\n\nNewest first.\n\n{LOG_MARKER}\n\n- 2026-12-01 — old\n"


def under(heading: str, first_line: str, line_count: int = 1) -> Placement:
    return Placement("index.md", WHERE_UNDER, heading, first_line, line_count)


def index_end(first_line: str, line_count: int = 1) -> Placement:
    return Placement("index.md", WHERE_END_OF_FILE, None, first_line, line_count)


class TestEntries(unittest.TestCase):
    def test_an_entry_starts_at_each_list_marker(self) -> None:
        lines = ["- a", "  wrapped", "* b", "+ c", "1. d", "12) e", "123456789. f", "1234567890. g", "-no space"]
        lines += ["---", "-", "-\tx", "plain"]
        self.assertEqual(
            split_entries(lines),
            [
                Entry(("- a", "  wrapped")),
                Entry(("* b",)),
                Entry(("+ c",)),
                Entry(("1. d",)),
                Entry(("12) e",)),
                Entry(("123456789. f", "1234567890. g", "-no space", "---")),
                Entry(("-",)),
                Entry(("-\tx", "plain")),
            ],
        )

    def test_a_first_line_without_a_list_marker_is_an_entry_and_no_line_is_dropped(self) -> None:
        self.assertEqual(
            split_entries(["text", "more", "- a", "", "- b"]),
            [Entry(("text", "more")), Entry(("- a", "")), Entry(("- b",))],
        )
        self.assertEqual(split_entries([]), [])

    def test_the_type_of_the_first_local_link(self) -> None:
        cases = {
            "- [X](workflows/x.md) — d": "workflow",
            "- [X](./concepts/../workflows/x.md)": "workflow",
            "- [X](concepts/x.md#part)": "concept",
            "- [W](https://example.com/workflows/x.md) then [Y](decisions/y.md)": "decision",
            "- [G](glossary/index.md)": "glossary",
            "- [Q](open-questions/q.md)": "open-question",
            "- [O](overview.md)": None,
            "- [U](../workflows/x.md)": None,
            "- [R](recipes/x.md)": None,
            "- no link": None,
        }
        for line, expected in cases.items():
            with self.subTest(line):
                self.assertEqual(entry_type(Entry((line,))), expected)

    def test_the_reviewers_wrapped_entry_takes_its_first_link(self) -> None:
        entry = Entry(("- [X](concepts/x.md) — replaces the old", "[Y](decisions/y.md) approach."))
        self.assertEqual(entry_type(entry), "concept")

    def test_edit_lines_end_each_edit_with_a_newline_as_today(self) -> None:
        self.assertEqual(edit_lines(["a", "b\n", "c\n\n", "d\ne", "\n"]), ["a", "b", "c", "", "d", "e", ""])


class TestPlaceIndex(unittest.TestCase):
    def test_after_the_last_non_blank_line_before_a_subsection(self) -> None:
        line = "- [B](concepts/b.md)"
        self.assertEqual(
            place_index(SECTIONS, [line]), (inserted_after(SECTIONS, "  wrapped.", line), [under("## Concepts", line)])
        )

    def test_an_empty_section_takes_the_entry_directly_after_its_marker(self) -> None:
        line = "- [W](workflows/w.md)"
        self.assertEqual(
            place_index(SECTIONS, [line]), (inserted_after(SECTIONS, WORKFLOW, line), [under("## Workflows", line)])
        )

    def test_a_section_at_the_end_of_a_file_without_a_final_newline(self) -> None:
        line = "- [E](decisions/e.md)"
        self.assertEqual(place_index(SECTIONS, [line]), (f"{SECTIONS}\n{line}\n", [under("## Decisions", line)]))

    def test_entries_keep_their_order_in_each_place(self) -> None:
        lines = ["- [B](concepts/b.md) — one", "continued", "- [I](incidents/i.md)", "- [C](concepts/c.md)"]
        lines += ["- [E](decisions/e.md)", "- see the README"]
        expected = inserted_after(
            SECTIONS, "  wrapped.", "- [B](concepts/b.md) — one", "continued", "- [C](concepts/c.md)"
        )
        expected += "\n- [E](decisions/e.md)\n- [I](incidents/i.md)\n- see the README\n"
        placements = [
            under("## Concepts", "- [B](concepts/b.md) — one", 2),
            index_end("- [I](incidents/i.md)"),
            under("## Concepts", "- [C](concepts/c.md)"),
            under("## Decisions", "- [E](decisions/e.md)"),
            index_end("- see the README"),
        ]
        self.assertEqual(place_index(SECTIONS, lines), (expected, placements))

    def test_the_reviewers_wrapped_entry_lands_whole_under_its_first_link(self) -> None:
        lines = ["- [X](concepts/x.md) — replaces the old", "[Y](decisions/y.md) approach."]
        self.assertEqual(
            place_index(SECTIONS, lines),
            (inserted_after(SECTIONS, "  wrapped.", *lines), [under("## Concepts", lines[0], 2)]),
        )

    def test_a_first_line_without_a_list_marker(self) -> None:
        lines = ["[W](workflows/w.md) — no list marker", "  more of it", "- [B](concepts/b.md)"]
        expected = inserted_after(inserted_after(SECTIONS, WORKFLOW, *lines[:2]), "  wrapped.", lines[2])
        placements = [under("## Workflows", lines[0], 2), under("## Concepts", lines[2])]
        self.assertEqual(place_index(SECTIONS, lines), (expected, placements))
        self.assertEqual(place_index(SECTIONS, ["just text"]), (f"{SECTIONS}\njust text\n", [index_end("just text")]))

    def test_a_setext_heading_and_two_markers_in_one_section(self) -> None:
        text = f"Pages\nof the wiki\n---\n{CONCEPT}\n{WORKFLOW}\n- a\n\nOther\n===\n- b\n"
        lines = ["- [W](workflows/w.md)", "- [C](concepts/c.md)"]
        self.assertEqual(
            place_index(text, lines),
            (
                inserted_after(text, "- a", *lines),
                [under("Pages of the wiki", lines[0]), under("Pages of the wiki", lines[1])],
            ),
        )

    def test_without_a_marker_the_lines_go_where_today_puts_them(self) -> None:
        text = "# Wiki\n\n## W\n- a"
        contents = ["- [W](workflows/w.md)", "x\n\n"]
        new_text, placements = place_index(text, edit_lines(contents))
        self.assertEqual(new_text, today_append(text, contents))
        self.assertEqual(placements, [index_end("- [W](workflows/w.md)", 3)])
        fenced = f"## W\n```\n{WORKFLOW}\n```\n"
        self.assertEqual(place_index(fenced, ["- [W](workflows/w.md)"])[0], f"{fenced}- [W](workflows/w.md)\n")
        self.assertEqual(place_index(SECTIONS, []), (SECTIONS, []))


class TestBlankLineBeforeText(unittest.TestCase):
    """Inserted lines get one blank line after them when the next line would otherwise join the new entry."""

    def test_an_underlined_heading_directly_after_the_index_marker_stays_a_heading(self) -> None:
        index = f"# W\n\n## Concepts\n{CONCEPT}\nSchema\n------\nText.\n"
        placed, _ = place_index(index, ["- [X](concepts/x.md)"])
        self.assertEqual(placed, f"# W\n\n## Concepts\n{CONCEPT}\n- [X](concepts/x.md)\n\nSchema\n------\nText.\n")
        self.assertEqual([h.text for h in headings(placed)], ["# W", "## Concepts", "Schema"])

    def test_an_underlined_heading_directly_after_the_log_marker_stays_a_heading(self) -> None:
        log = f"# Log\n{LOG_MARKER}\nOlder\n-----\n- 2026-01-01 — old\n"
        placed, _ = place_log(log, ["- 2026-12-27 — new"])
        self.assertEqual(placed, f"# Log\n{LOG_MARKER}\n- 2026-12-27 — new\n\nOlder\n-----\n- 2026-01-01 — old\n")
        self.assertEqual([h.text for h in headings(placed)], ["# Log", "Older"])

    def test_plain_text_directly_after_the_log_marker_does_not_join_the_entry(self) -> None:
        placed, _ = place_log(f"# Log\n{LOG_MARKER}\nSome plain text.\n", ["- 2026-12-27 — new"])
        self.assertEqual(placed, f"# Log\n{LOG_MARKER}\n- 2026-12-27 — new\n\nSome plain text.\n")

    def test_no_blank_line_before_a_list_item_an_atx_heading_or_a_blank_line(self) -> None:
        for after in ("- 2026-01-01 — old", "1. old", "## Older", ""):
            with self.subTest(after=after):
                placed, _ = place_log(f"# Log\n{LOG_MARKER}\n{after}\n", ["- new"])
                self.assertEqual(placed, f"# Log\n{LOG_MARKER}\n- new\n{after}\n")


class TestPlaceLog(unittest.TestCase):
    def test_one_block_directly_after_the_marker(self) -> None:
        lines = ["- new 1", "  wrapped", "- new 2"]
        self.assertEqual(
            place_log(LOG, lines),
            (
                inserted_after(LOG, LOG_MARKER, *lines),
                [Placement("log.md", WHERE_AFTER_LOG_MARKER, None, "- new 1", 3)],
            ),
        )

    def test_a_marker_on_the_last_line_without_a_newline(self) -> None:
        self.assertEqual(
            place_log(f"# Log\n{LOG_MARKER}", ["- new"]),
            (f"# Log\n{LOG_MARKER}\n- new\n", [Placement("log.md", WHERE_AFTER_LOG_MARKER, None, "- new", 1)]),
        )

    def test_without_a_marker_the_block_goes_to_the_end(self) -> None:
        at_end = [Placement("log.md", WHERE_END_OF_FILE, None, "- new", 1)]
        self.assertEqual(place_log("# Log\n\n- old", ["- new"]), ("# Log\n\n- old\n- new\n", at_end))
        quoted = f"# Log\n\n- added `{LOG_MARKER}`\n"
        self.assertEqual(place_log(quoted, ["- new"]), (f"{quoted}- new\n", at_end))
        self.assertEqual(place_log(LOG, []), (LOG, []))


# ── through api.promote and the CLI (FR-008, FR-009) ──────────

US2_PLACEMENTS = [
    under("## Workflows", WRAPPED_ENTRY[0], 3),
    index_end(NO_LINK_ENTRY),
    Placement("log.md", WHERE_AFTER_LOG_MARKER, None, LOG_LINE, 1),
]
US2_INDEX = inserted_after(MARKED_INDEX, "  Wrapped under it.", *WRAPPED_ENTRY) + f"{NO_LINK_ENTRY}\n"
US2_LOG = inserted_after(MARKED_LOG, LOG_MARKER, LOG_LINE)
GLOSSARY_PAGE = (
    "---\npage_type: glossary\nslug: glossary\ntitle: Glossary\nstatus: draft\nlast_reviewed: 2026-12-27\n"
    "sources:\n  - path: notes.md\n---\n\n# Glossary\n\n## Definition\n\nTerms.\n"
)


def us2_edits() -> list[PageEdit]:
    """US2's proposal: a workflow page, its index entry wrapped over three edits, an entry with no link, a log line."""
    return [
        PageEdit("workflows/x.md", "create", workflow_page("x"), "r"),
        *(PageEdit("index.md", "append-index", line, "r") for line in WRAPPED_ENTRY),
        PageEdit("index.md", "append-index", NO_LINK_ENTRY, "r"),
        PageEdit("log.md", "append-log", LOG_LINE, "r"),
    ]


class TestPromote(WikiCase):
    """US2's scenario and the cases around it, in a wiki whose root index and log carry markers."""

    def setUp(self) -> None:
        super().setUp()
        self.write("index.md", MARKED_INDEX)
        self.write("log.md", MARKED_LOG)

    def test_the_dry_run_and_the_real_run_report_the_same_placements(self) -> None:
        proposal = self.propose(us2_edits())
        dry = api.promote(proposal, self.paths, dry_run=True)
        self.assertEqual(dry.placements, US2_PLACEMENTS)
        self.assertEqual((self.read("index.md"), self.read("log.md")), (MARKED_INDEX, MARKED_LOG), "a dry run writes")
        real = api.promote(proposal, self.paths)
        self.assertEqual(real.placements, US2_PLACEMENTS)
        self.assertEqual((self.read("index.md"), self.read("log.md")), (US2_INDEX, US2_LOG))
        self.assertEqual(api.lint(self.paths).violations, ())
        assert real.archived_dir is not None
        self.assertEqual(api.promote(real.archived_dir, self.paths).placements, [], "nothing applied anew")

    def test_the_cli_dry_run_prints_where_and_the_real_run_does_not(self) -> None:
        proposal = self.propose(us2_edits())
        dry = run_cli("promote", str(proposal), "--dry-run", cwd=self.root)
        self.assertEqual(dry.returncode, 0, dry.stderr)
        lines = dry.stdout.splitlines()
        self.assertEqual(
            lines[-3:],
            [
                f'  placed index.md under "## Workflows": {WRAPPED_ENTRY[0]}',
                f"  placed index.md at the end of the file: {NO_LINK_ENTRY}",
                f"  placed log.md after the log marker: {LOG_LINE}",
            ],
        )
        self.assertTrue(lines[-4].startswith("  + "), lines)
        real = run_cli("promote", str(proposal), cwd=self.root)
        self.assertEqual(real.returncode, 0, real.stderr)
        self.assertNotIn("placed", real.stdout)
        self.assertEqual((self.read("index.md"), self.read("log.md")), (US2_INDEX, US2_LOG))

    def test_a_wiki_without_markers_prints_the_end_of_the_file(self) -> None:
        index, log = f"{INDEX_FRONTMATTER}\n# Wiki\n", f"{LOG_FRONTMATTER}\n# Wiki log\n"
        self.write("index.md", index)
        self.write("log.md", log)
        proposal = self.propose(us2_edits())
        dry = run_cli("promote", str(proposal), "--dry-run", cwd=self.root)
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertEqual(
            dry.stdout.splitlines()[-3:],
            [
                f"  placed index.md at the end of the file: {WRAPPED_ENTRY[0]}",
                f"  placed index.md at the end of the file: {NO_LINK_ENTRY}",
                f"  placed log.md at the end of the file: {LOG_LINE}",
            ],
        )
        self.assertEqual(run_cli("promote", str(proposal), cwd=self.root).returncode, 0)
        self.assertEqual(self.read("index.md"), today_append(index, [*WRAPPED_ENTRY, NO_LINK_ENTRY]))
        self.assertEqual(self.read("log.md"), today_append(log, [LOG_LINE]))

    def test_memkernels_one_edit_of_many_lines(self) -> None:
        index_lines = [
            "- [A](concepts/a.md) — draft compiled from memkernel (concept).",
            "- [B](workflows/b.md) — draft compiled from memkernel (workflow).",
        ]
        log_lines = [
            "- 2026-12-27 — created `a` (concept): compiled.",
            "- 2026-12-27 — created `b` (workflow): compiled.",
        ]
        edits = [
            PageEdit("concepts/a.md", "create", concept_page("a"), "r"),
            PageEdit("workflows/b.md", "create", workflow_page("b"), "r"),
            PageEdit("index.md", "append-index", "\n".join(index_lines), "r"),
            PageEdit("log.md", "append-log", "\n".join(log_lines), "r"),
        ]
        result = api.promote(self.propose(edits), self.paths)
        self.assertEqual(
            result.placements,
            [
                under("## Concepts", index_lines[0]),
                under("## Workflows", index_lines[1]),
                Placement("log.md", WHERE_AFTER_LOG_MARKER, None, log_lines[0], 2),
            ],
        )
        expected = inserted_after(
            inserted_after(MARKED_INDEX, CONCEPT, index_lines[0]), "  Wrapped under it.", index_lines[1]
        )
        self.assertEqual(self.read("index.md"), expected)
        self.assertEqual(self.read("log.md"), inserted_after(MARKED_LOG, LOG_MARKER, *log_lines))
        self.assertEqual(api.lint(self.paths).violations, ())

    def test_an_append_to_a_directory_index_is_unchanged(self) -> None:
        self.write("glossary/index.md", GLOSSARY_PAGE)
        self.write("index.md", f"{MARKED_INDEX}- [Glossary](glossary/index.md)\n")
        index = self.read("index.md")
        line = "- Backoff: waiting longer after each failure."
        result = api.promote(self.propose([PageEdit("glossary/index.md", "append-index", line, "r")]), self.paths)
        self.assertEqual(result.placements, [])
        self.assertEqual(self.read("glossary/index.md"), today_append(GLOSSARY_PAGE, [line]))
        self.assertEqual(self.read("index.md"), index)

    def test_an_append_to_a_missing_root_file_fails_as_today(self) -> None:
        cases: tuple[tuple[str, PageAction], ...] = (("index.md", "append-index"), ("log.md", "append-log"))
        for rel, action in cases:
            with self.subTest(rel):
                proposal = self.propose([PageEdit(rel, action, "- an entry", "r")])
                (self.wiki / rel).unlink()
                with self.assertRaises(PromoteApplyError) as ctx:
                    api.promote(proposal, self.paths, dry_run=True)
                self.assertIn(f"{action} edit to {rel}: {rel} does not exist in staged tree.", str(ctx.exception))
                self.assertEqual(run_cli("promote", str(proposal), cwd=self.root).returncode, 10)
                self.assertFalse((self.wiki / rel).exists())
                self.write(rel, MARKED_INDEX if rel == "index.md" else MARKED_LOG)


if __name__ == "__main__":
    unittest.main()
