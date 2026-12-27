# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
"""Issue 210 (US1): the layout markers of ``index.md`` and ``log.md`` are read and checked (FR-001 - FR-003)."""

from __future__ import annotations

import ast
import random
import re
import tempfile
import unittest
from pathlib import Path

from tests import test_fact_diff
from tests.conftest import PACKAGE_ROOT, make_repo_layout, run_cli
from tests.test_cli_contract import _proposals_dir
from wiki_studio import api
from wiki_studio.markers import LOG_MARKER, MarkerAt, headings, index_markers, log_marker, marker_problems
from wiki_studio.paths import WikiPaths

FRONTMATTER = "---\npage_type: index\nslug: index\n---\n"
CONCEPT = "<!-- wiki-studio: index section for concept -->"
WORKFLOW = "<!-- wiki-studio: index section for workflow -->"
TYPO = "<!-- wiki-studio: index secton for concept -->"


def _heading_texts(text: str) -> list[str]:
    return [heading.text for heading in headings(text)]


def _index_problems(text: str) -> list[str]:
    return marker_problems("index.md", text, root_file=True)


def _log_problems(text: str) -> list[str]:
    return marker_problems("log.md", text, root_file=True)


class TestMarkerForms(unittest.TestCase):
    def test_every_type_with_a_directory_has_an_index_marker(self) -> None:
        for page_type in ("concept", "workflow", "incident", "decision", "playbook", "glossary", "open-question"):
            with self.subTest(page_type):
                text = f"## H\n\n  <!-- wiki-studio: index section for {page_type} -->\t\n"
                self.assertEqual(index_markers(text), {page_type: MarkerAt(3, "## H", 3)})
                self.assertEqual(_index_problems(text), [])

    def test_the_log_marker(self) -> None:
        text = f"{FRONTMATTER}\n# Log\n\n{LOG_MARKER}\n\n- entry\n"
        self.assertEqual(log_marker(text), 8)
        self.assertEqual(_log_problems(text), [])
        self.assertIsNone(log_marker("# Log\n\n- entry\n"))

    def test_line_numbers_count_the_frontmatter_and_its_lines_are_not_read(self) -> None:
        text = f"---\nslug: index\n{CONCEPT}\n{TYPO}\n---\n## C\n{CONCEPT}\n"
        self.assertEqual(index_markers(text), {"concept": MarkerAt(7, "## C", 7)})
        self.assertEqual(_index_problems(text), [])

    def test_a_marker_in_fenced_code_or_backticks_is_not_a_marker(self) -> None:
        fenced = f"## C\n\n```\n{CONCEPT}\n{TYPO}\n```\n"
        quoted = f"## C\n\n- added `{CONCEPT}` and ``{TYPO}``\n"
        for text in (fenced, quoted):
            with self.subTest(text):
                self.assertEqual(index_markers(text), {})
                self.assertEqual(_index_problems(text), [])
        log = f"# Log\n\n- 2026-12-26 — added `{LOG_MARKER}`\n\n~~~\n{LOG_MARKER}\n~~~\n"
        self.assertIsNone(log_marker(log))
        self.assertEqual(_log_problems(log), [])


class TestSections(unittest.TestCase):
    def test_a_subsection_ends_the_section(self) -> None:
        text = f"# W\n\n## C\n{CONCEPT}\n\n- a\n\n### Old\n\n- b\n\n## W\n{WORKFLOW}\n- c\n"
        self.assertEqual(index_markers(text), {"concept": MarkerAt(4, "## C", 7), "workflow": MarkerAt(13, "## W", 14)})

    def test_a_setext_heading_starts_and_ends_a_section(self) -> None:
        text = f"Concepts\nand ideas\n---\n{CONCEPT}\n\n- a\n\nWorkflows\n===\n\n{WORKFLOW}\n"
        self.assertEqual(
            index_markers(text),
            {"concept": MarkerAt(4, "Concepts and ideas", 7), "workflow": MarkerAt(11, "Workflows", 11)},
        )

    def test_a_dash_line_after_a_list_item_or_a_marker_is_a_thematic_break(self) -> None:
        self.assertEqual(_heading_texts("## C\n\n- a\n---\n- b\n"), ["## C"])
        for comment in (CONCEPT, LOG_MARKER, "<!-- note -->", "<!-- note --> tail"):
            for underline in ("---", "==="):
                with self.subTest(comment=comment, underline=underline):
                    self.assertEqual(_heading_texts(f"## C\ntext\n{comment}\n{underline}\n- b\n"), ["## C"])
        self.assertEqual(index_markers(f"## C\n{CONCEPT}\n---\n- b\n"), {"concept": MarkerAt(2, "## C", 4)})

    def test_a_commented_out_heading_does_not_end_the_section(self) -> None:
        """A multi-line HTML comment is one block, as CommonMark reads it: ``## Old`` inside it is no heading."""
        text = f"## C\n{CONCEPT}\n\n- a\n<!--\n## Old\n- old\n-->\n- b\n\n## W\n{WORKFLOW}\n"
        self.assertEqual(_heading_texts(text), ["## C", "## W"])
        expected = {"concept": MarkerAt(2, "## C", 10), "workflow": MarkerAt(12, "## W", 12)}
        self.assertEqual(index_markers(text), expected)
        in_item = f"## C\n{CONCEPT}\n- a\n  <!-- dropped\n  ## Old\n  -->\n- b\n"
        self.assertEqual(index_markers(in_item), {"concept": MarkerAt(2, "## C", 7)})
        unclosed = f"## C\n{CONCEPT}\n<!-- never closed\n## Old\n```\n"
        self.assertEqual(index_markers(unclosed), {"concept": MarkerAt(2, "## C", 5)})

    def test_a_comment_after_text_on_its_line_is_text(self) -> None:
        self.assertEqual(_heading_texts("Concepts <!-- note -->\n---\n"), ["Concepts <!-- note -->"])

    def test_a_marker_that_ends_a_list_item_leaves_the_next_fence_at_the_margin(self) -> None:
        text = f"## C\n- a\n{CONCEPT}\n   ```\n# not a heading\n```\n## W\n{WORKFLOW}\n"
        self.assertEqual(index_markers(text), {"concept": MarkerAt(3, "## C", 6), "workflow": MarkerAt(8, "## W", 8)})


class TestHeadingsAgainstCommonMark(unittest.TestCase):
    """``headings`` finds exactly markdown-it's headings, over random blocks (FR-002).

    The scope is that of ``test_fact_diff.TestFencesAgainstCommonMark``, whose
    line generator is reused (list items, fences, ATX headings, setext
    underlines, thematic breaks, text, lazy lines, indents with tabs), plus
    HTML comments of one line, the markers among them, alone, with a tail or
    after a list marker, next to more text, ``---`` and ``===`` lines, and
    multi-line HTML comments: an opening line (alone, after a list marker, or
    a marker left unclosed), lines that would be a heading, a fence, a list
    item, an underline or text outside a comment, blank lines, and closing
    lines, so comments open and close inside list items, across blank lines
    and at the end of the block. Left out by name, because ``headings`` does
    not read them: blockquotes, link reference definitions, and every HTML
    block but the comment.
    """

    COMMENTS = (CONCEPT, LOG_MARKER, "<!-- note -->", "<!-- note --> tail")
    OPENINGS = ("<!--", "<!-- start", "<!-- wiki-studio: index section for concept")
    INSIDE = ("## Old", "# Gone", "```", "text", "---", "", "- item", "Old", "===")
    CLOSINGS = ("-->", "end -->", "  -->", "x --> tail")
    SEEDS = range(8)
    BLOCKS_PER_SEED = 2500

    @classmethod
    def line(cls, rng: random.Random) -> str:
        kind = rng.random()
        if kind < 0.5:
            return test_fact_diff.TestFencesAgainstCommonMark.line(rng)
        indent = " " * rng.choice([0, 0, 0, 1, 2, 3, 4, 6])
        if kind < 0.6:
            return indent + rng.choice(["", "", "- ", "* ", "1. "]) + rng.choice(cls.COMMENTS)
        if kind < 0.68:
            return indent + rng.choice(["", "- ", "1. "]) + rng.choice(cls.OPENINGS)
        if kind < 0.76:
            return indent + rng.choice(cls.INSIDE)
        if kind < 0.82:
            return indent + rng.choice(cls.CLOSINGS)
        return indent + rng.choice(["---", "---", "===", "text", "more words"])

    def test_random_blocks_match_markdown_it(self) -> None:
        from markdown_it import MarkdownIt  # the dev group's markdown-it-py: a missing parser fails here

        parser = MarkdownIt("commonmark")
        for seed in self.SEEDS:
            rng = random.Random(seed)
            for _ in range(self.BLOCKS_PER_SEED):
                # The leading blank line keeps a first `---` from opening a frontmatter.
                block = "\n" + "\n".join(self.line(rng) for _ in range(rng.randint(1, 20))) + rng.choice(["\n", ""])
                tokens = parser.parse(block)
                expected = [
                    (token.map, token.markup, tokens[index + 1].content)
                    for index, token in enumerate(tokens)
                    if token.type == "heading_open"
                ]
                found = headings(block)
                message = f"seed {seed}: {block!r}: headings found, then markdown-it's"
                self.assertEqual([[h.start, h.end] for h in found], [span for span, _, _ in expected], message)
                for heading, (_, markup, content) in zip(found, expected, strict=True):
                    if markup in ("-", "="):
                        joined = " ".join(part.strip() for part in content.split("\n"))
                        self.assertEqual(heading.text, joined, message)
                    else:
                        self.assertTrue(heading.text.startswith(markup), message)


class TestRefusals(unittest.TestCase):
    def test_unknown_markers_and_near_misses(self) -> None:
        cases = (
            TYPO,
            "<!--wiki-studio: index section for concept -->",
            "<!-- Wiki-Studio: index section for concept -->",
            "<!-- wiki-studio : index section for concept -->",
            "<!-- wiki-studio: index section for  concept -->",
            "<!-- wiki-studio: index section for concept-->",
            "<!-- wiki-studio: index section for recipe -->",
            "<!-- wiki-studio: index section for index -->",
            "<!-- wiki-studio: index section for overview -->",
            f"- {CONCEPT}",
            f"{CONCEPT} tail",
            LOG_MARKER,
        )
        for line in cases:
            with self.subTest(line):
                text = f"## C\n\n  {line}\n"
                self.assertEqual(_index_problems(text), [f"index.md:3: unknown wiki-studio marker '{line}'"])
                self.assertEqual(index_markers(text), {})

    def test_an_index_marker_in_the_log_is_unknown(self) -> None:
        self.assertEqual(_log_problems(f"# Log\n{CONCEPT}\n"), [f"log.md:2: unknown wiki-studio marker '{CONCEPT}'"])

    def test_a_marker_outside_the_root_files(self) -> None:
        self.assertEqual(
            marker_problems("glossary/index.md", f"# G\n{CONCEPT}\n", root_file=False),
            ["glossary/index.md:2: wiki-studio marker outside the root index.md and log.md"],
        )
        self.assertEqual(
            marker_problems("concepts/log.md", f"# L\n{LOG_MARKER}\n", root_file=False),
            ["concepts/log.md:2: wiki-studio marker outside the root index.md and log.md"],
        )

    def test_an_index_marker_with_no_heading_above_it(self) -> None:
        text = f"{FRONTMATTER}\n{CONCEPT}\n\n## C\n"
        self.assertEqual(_index_problems(text), ["index.md:6: index marker for 'concept' has no heading above it"])
        self.assertEqual(index_markers(text), {})

    def test_second_markers(self) -> None:
        text = f"## C\n{CONCEPT}\n## D\n{CONCEPT}\n"
        self.assertEqual(_index_problems(text), ["index.md:4: second index marker for 'concept' (first at line 2)"])
        self.assertEqual(index_markers(text), {"concept": MarkerAt(2, "## C", 2)})
        log = f"{LOG_MARKER}\n- a\n{LOG_MARKER}\n"
        self.assertEqual(_log_problems(log), ["log.md:3: second log marker (first at line 1)"])
        self.assertEqual(log_marker(log), 1)

    def test_a_backtick_on_another_line_hides_nothing(self) -> None:
        stray = f"## C\n\nA stray ` here\n{TYPO}\nand ` there.\n"
        self.assertEqual(_index_problems(stray), [f"index.md:4: unknown wiki-studio marker '{TYPO}'"])
        wrapped = f"## C\n\nA span `opened here\nand {TYPO} closed` there.\n"
        self.assertEqual(
            _index_problems(wrapped), [f"index.md:4: unknown wiki-studio marker 'and {TYPO} closed` there.'"]
        )

    def test_code_spans_pair_backtick_runs_of_one_length(self) -> None:
        between = f"``a`` {TYPO} ``b``"
        self.assertEqual(_index_problems(f"{between}\n"), [f"index.md:1: unknown wiki-studio marker '{between}'"])
        self.assertEqual(_index_problems(f"Quote ``a ` {TYPO}`` here.\n"), [])

    def test_a_line_that_starts_with_a_comment_has_no_code_spans(self) -> None:
        line = f"<!-- note --> `{TYPO}`"
        self.assertEqual(_index_problems(f"  {line}\n"), [f"index.md:1: unknown wiki-studio marker '{line}'"])

    def test_text_without_a_wiki_studio_comment_is_fine(self) -> None:
        self.assertEqual(_index_problems("wiki-studio: a tool\n\n<!-- see wiki-studio: docs -->\n<!-- note -->\n"), [])


class TestCallers(unittest.TestCase):
    """The callers of structural lint refuse a bad marker (FR-003)."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="wiki_studio-markers-")
        self.root = make_repo_layout(Path(self._tmp.name), with_sample=False)
        self.paths = WikiPaths.for_root(self.root)
        self.index = self.paths.wiki_dir / "index.md"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def add_to_index(self, line: str) -> str:
        """Append ``line`` to the index and return where lint reports it: ``index.md:<line>``."""
        text = self.index.read_text(encoding="utf-8") + f"{line}\n"
        self.index.write_text(text, encoding="utf-8")
        return f"index.md:{len(text.splitlines())}"

    def test_lint_exits_1(self) -> None:
        where = self.add_to_index(TYPO)
        result = run_cli("lint", cwd=self.root)
        self.assertEqual(result.returncode, 1)
        self.assertIn(f"{where}: unknown wiki-studio marker '{TYPO}'", result.stdout + result.stderr)

    def test_a_promote_dry_run_exits_9(self) -> None:
        prop = _proposals_dir(self.root)
        where = self.add_to_index(TYPO)
        result = run_cli("promote", str(prop), "--dry-run", cwd=self.root)
        self.assertEqual(result.returncode, 9)
        self.assertIn(f"{where}: unknown wiki-studio marker '{TYPO}'", result.stderr)

    def test_a_promote_dry_run_accepts_valid_markers(self) -> None:
        prop = _proposals_dir(self.root)
        self.add_to_index("<!-- wiki-studio: index section for incident -->")
        result = run_cli("promote", str(prop), "--dry-run", cwd=self.root)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_nightly_reports_it_and_drafts_nothing(self) -> None:
        api.init(self.paths)
        where = self.add_to_index(TYPO)
        result = api.nightly(self.paths)
        self.assertEqual(result.exit_code, 1)
        self.assertEqual(result.lint.violations, (f"{where}: unknown wiki-studio marker '{TYPO}'",))
        self.assertEqual(sorted(self.paths.proposals_dir.iterdir()), [])


REPO_ROOT = PACKAGE_ROOT.parents[1]
# A whole wiki-studio comment as a page shows it: in a code span, a fenced block or prose, on one line.
_SHOWN_MARKER_RE = re.compile(r"<!--\s*wiki-studio\s*:[^`\n]*?-->", re.IGNORECASE)
# The pages that show the markers (US3); each must show at least one.
_MARKER_PAGES = (
    "src/wiki_studio/schema/page-types.md",
    "src/wiki_studio/schema/WIKI_MAINTAINER.md",
    "docs/patch-set-format.md",
    "docs/adr/0006-index-and-log-placement.md",
    "CHANGELOG.md",
)
# A page may show the index form as a template; each type with a directory (FR-001) stands in for it.
_TYPE_PLACEHOLDER = "<type>"
_DIRECTORY_TYPES = ("concept", "workflow", "incident", "decision", "playbook", "glossary", "open-question")


def _shown_pages() -> list[Path]:
    pages = [REPO_ROOT / "README.md", REPO_ROOT / "CHANGELOG.md"]
    pages += sorted((PACKAGE_ROOT / "schema").glob("*.md"))
    pages += sorted((REPO_ROOT / "docs").rglob("*.md"))
    return pages


class TestShownMarkers(unittest.TestCase):
    """US3's checkpoint: every marker the docs show is one ``lint`` accepts where it belongs."""

    def test_every_shown_marker_passes_marker_problems(self) -> None:
        shown = {
            page.relative_to(REPO_ROOT).as_posix(): _SHOWN_MARKER_RE.findall(page.read_text(encoding="utf-8"))
            for page in _shown_pages()
        }
        for page in _MARKER_PAGES:
            with self.subTest(page=page):
                self.assertTrue(shown[page], f"{page} shows no marker")
        for page, found in shown.items():
            markers = [
                shown_marker.replace(_TYPE_PLACEHOLDER, page_type)
                for shown_marker in found
                for page_type in (_DIRECTORY_TYPES if _TYPE_PLACEHOLDER in shown_marker else (_TYPE_PLACEHOLDER,))
            ]
            for marker in markers:
                with self.subTest(page=page, marker=marker):
                    if "index section" in marker:
                        self.assertEqual(_index_problems(f"{FRONTMATTER}\n## Section\n{marker}\n"), [])
                    else:
                        self.assertEqual(_log_problems(f"{FRONTMATTER}\n# Log\n\n{marker}\n"), [])


class TestImports(unittest.TestCase):
    def test_markers_imports_only_fact_diff_and_schema(self) -> None:
        tree = ast.parse((PACKAGE_ROOT / "markers.py").read_text(encoding="utf-8"))
        modules = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.level}
        self.assertEqual(modules, {"fact_diff", "schema"})


if __name__ == "__main__":
    unittest.main()
