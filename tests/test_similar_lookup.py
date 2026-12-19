# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
"""Similar pages on request (issue 121, cycle 16): ``api.similar`` and its verb (FR-008, FR-010 to FR-012, FR-015).

The parity cases compare the lookup of a page with ``discovery.similar_pages`` on the same wiki state, and with the
hint a copy of the page gets from ``propose``. The rest check what is never listed, the lists that cannot be computed,
the refusals, the edges, the switch, and that a lookup writes only the search cache. The CLI cases check what
``wiki-studio similar`` prints on each stream, its exit codes, its help and the README's command lines. Cases that
rank skip, with the reason, without FTS5.
"""

from __future__ import annotations

import dataclasses
import inspect
import json
import os
import re
import shlex
import sqlite3
import unittest
import warnings
from typing import TYPE_CHECKING, Any
from unittest import mock

from tests.conftest import run_cli
from tests.test_similar_pages import (
    BACKOFF,
    BACKOFF_BODY,
    BASE_PAGES,
    CONCEPT,
    CREATE,
    FTS5,
    INDEX_MD,
    JITTER,
    JITTER_PAGE,
    LOG_MD,
    NO_FTS5,
    NO_FTS5_REASON,
    NOT_COMPUTED,
    REPO_ROOT,
    SUPERSEDED,
    UNLINKED,
    WARMUP,
    WARMUP_PAGE,
    _WikiCase,
    add_pages,
    concept,
    decision,
    index_line,
    snapshot,
    stem,
)
from wiki_studio import api, cli, discovery
from wiki_studio.discovery import (
    PAGE_TYPE_KEY,
    SIMILAR_PAGES_K,
    DiscoveryWarning,
    Fts5Probe,
    similar_pages,
    similar_query,
)
from wiki_studio.errors import (
    BackendNotFoundError,
    ContractViolationError,
    IngestError,
    PathOutsideRootError,
    SourceMissingError,
)
from wiki_studio.ingestor_multi import SIMILAR_PAGES_KEY
from wiki_studio.paths import ENV_SIMILAR_PAGES, WikiPaths
from wiki_studio.proposal import PageEdit
from wiki_studio.review import frontmatter_page_id, frontmatter_value, superseded_by
from wiki_studio.search_index import build_document, question_tokens

if TYPE_CHECKING:
    from pathlib import Path

    from tests.conftest import CliResult

TITLE_KEY = "title"
SLUG_KEY = "slug"
DECISION_TYPE = "decision"
MIN_OTHER_PAGES = 6

TIMEOUT = "decisions/request-timeout.md"
BREAKER = "decisions/circuit-breaker.md"
REDELIVERY = "decisions/queue-redelivery.md"
IDEMPOTENCY = "decisions/idempotency-keys.md"
# With BASE_PAGES (the looked-up page BACKOFF and two others): seven other decision pages.
MORE_PAGES = {
    JITTER: JITTER_PAGE,
    TIMEOUT: decision(TIMEOUT, "Request timeout", "A request is abandoned after a delay of ten seconds."),
    BREAKER: decision(BREAKER, "Circuit breaker", "The breaker opens after five failed calls in a row."),
    REDELIVERY: decision(REDELIVERY, "Queue redelivery", "A failed message is delivered again after a fixed delay."),
    IDEMPOTENCY: decision(IDEMPOTENCY, "Idempotency keys", "Each attempt carries the same key as the first attempt."),
}

# A create with BACKOFF's page type, title and body under another path.
COPY = "decisions/backoff-for-retries.md"
COPY_PAGE = decision(COPY, "Retry backoff", BACKOFF_BODY)

LOOSE_TEMPLATE = "---\ntitle: {title}\n---\n\n# {title}\n\nA loose note on retries.\n"
NOT_UTF8 = b"---\npage_type: decision\n---\n\n\xff\xfe\n"


class _LookupCase(_WikiCase):
    """The parity fixture (FR-010): ``_WikiCase``'s wiki with ``MORE_PAGES``, all linked from ``index.md``."""

    def setUp(self) -> None:
        super().setUp()
        add_pages(self.paths, MORE_PAGES)

    def text(self, path: str) -> str:
        return (self.paths.wiki_dir / path).read_text(encoding="utf-8")

    def lookup(self, page: str = BACKOFF, paths: WikiPaths | None = None) -> api.SimilarResult:
        return api.similar(page, self.paths if paths is None else paths)

    def listed(self, page: str = BACKOFF) -> list[str]:
        result = self.lookup(page)
        self.assertIsNone(result.error)
        return [listed.path for listed in result.pages]

    def unusable_cache(self) -> WikiPaths:
        return WikiPaths.for_root(self.root, search_cache=self.root / "no-such-directory" / "search.sqlite")

    def cache_bytes(self) -> bytes | None:
        cache = self.paths.search_cache_file()
        return cache.read_bytes() if cache.exists() else None


# ── Parity with the hint (FR-003, FR-010) ───────────────────────


@unittest.skipUnless(FTS5.available, NO_FTS5)
class ParityTest(_LookupCase):
    """The lookup is the hint's call on one wiki state, and a copy's hint without the page is a prefix of it."""

    def copy_hint(self) -> list[dict[str, str]]:
        """``plan.json``'s ``similar_pages`` for the copy of BACKOFF, proposed alone."""
        entries = self.propose([PageEdit(COPY, CREATE, COPY_PAGE, "a copy")], "copy")
        hint: list[dict[str, str]] = self.entry(entries, COPY)[SIMILAR_PAGES_KEY]
        return hint

    def test_parity_fixture_meets_its_conditions(self) -> None:
        index = self.text(INDEX_MD)
        page = self.text(BACKOFF)
        self.assertEqual(frontmatter_value(page, PAGE_TYPE_KEY), DECISION_TYPE)
        self.assertIn(f"({BACKOFF})", index)
        self.assertIsNone(superseded_by(page))

        words = set(question_tokens(similar_query(page)))
        others = [path for path in (*BASE_PAGES, *MORE_PAGES) if path != BACKOFF]
        self.assertGreaterEqual(len(others), MIN_OTHER_PAGES)
        for path in others:
            with self.subTest(path=path):
                text = self.text(path)
                self.assertIn(f"({path})", index)
                self.assertIsNone(superseded_by(text))
                self.assertEqual(frontmatter_value(text, PAGE_TYPE_KEY), DECISION_TYPE)
                self.assertTrue(words & set(question_tokens(similar_query(text))), "shares no word with the page")

        self.assertNotEqual(COPY, BACKOFF)
        self.assertFalse((self.paths.wiki_dir / COPY).exists())
        self.assertEqual(frontmatter_value(COPY_PAGE, SLUG_KEY), stem(COPY))
        self.assertIsNone(frontmatter_page_id(COPY_PAGE))
        self.assertEqual(frontmatter_value(COPY_PAGE, PAGE_TYPE_KEY), DECISION_TYPE)
        page_document, copy_document = build_document(BACKOFF, page), build_document(COPY, COPY_PAGE)
        self.assertEqual(copy_document.title, page_document.title)
        self.assertEqual(copy_document.body, page_document.body)

        self.assertEqual(len(self.listed()), SIMILAR_PAGES_K)
        self.assertEqual(len(self.copy_hint()), SIMILAR_PAGES_K)

    def test_lookup_is_similar_pages_on_one_wiki_state(self) -> None:
        for label, paths, warned in (("usable", self.paths, 0), ("unusable", self.unusable_cache(), 1)):
            with self.subTest(cache=label):
                expected, notes = similar_pages(paths, self.text(BACKOFF), exclude=frozenset({BACKOFF}))
                with (
                    warnings.catch_warnings(),
                    mock.patch.object(api, "similar_pages", wraps=discovery.similar_pages) as ranking,
                ):
                    # The cache's warnings are returned: one emitted here would raise.
                    warnings.simplefilter("error", DiscoveryWarning)
                    result = self.lookup(paths=paths)
                ranking.assert_called_once_with(paths, self.text(BACKOFF), exclude=frozenset({BACKOFF}))
                self.assertEqual(result.path, BACKOFF)
                self.assertEqual(result.page_type, DECISION_TYPE)
                self.assertTrue(result.pages)
                self.assertEqual(result.pages, expected.pages)
                self.assertIsNone(result.error)
                self.assertEqual(result.error, expected.error)
                self.assertEqual(result.warnings, notes)
                self.assertEqual(len(result.warnings), warned)

    def test_proposing_the_copy_changes_nothing_the_lookup_reads(self) -> None:
        wiki_before = snapshot(self.paths.wiki_dir)
        before = self.lookup()
        self.copy_hint()
        self.assertEqual(self.lookup(), before)
        self.assertEqual(snapshot(self.paths.wiki_dir), wiki_before)

    def test_copy_hint_without_the_page_is_a_prefix_of_the_lookup(self) -> None:
        """The rule of FR-003: it holds wherever the page itself stands in the copy's hint."""
        without_the_page = [page for page in self.copy_hint() if page["path"] != BACKOFF]
        self.assertGreaterEqual(len(without_the_page), SIMILAR_PAGES_K - 1)
        self.assertEqual(without_the_page, self.lookup().as_dict()["pages"][: len(without_the_page)])

    def test_copy_hint_lists_the_page_first_on_this_fixture(self) -> None:
        """True of this fixture only, not a rule: a denser page can outrank an identical copy (FR-003)."""
        hint = self.copy_hint()
        self.assertEqual(hint[0], {"path": BACKOFF, "title": "Retry backoff"})
        self.assertEqual(hint[1:], self.lookup().as_dict()["pages"][: SIMILAR_PAGES_K - 1])


# ── The list, the errors and the edges (FR-004, FR-005, FR-011) ─


@unittest.skipUnless(FTS5.available, NO_FTS5)
class ListTest(_LookupCase):
    """What is listed, a ranking that fails, the edge cases and the switch."""

    def add_ineligible(self) -> None:
        """Pages very like BACKOFF that may never be listed for it; ``index.md`` and ``log.md`` are linked too."""
        add_pages(
            self.paths,
            {
                SUPERSEDED: decision(SUPERSEDED, "Retry backoff", BACKOFF_BODY, extra=f"superseded_by: {BACKOFF}\n"),
                CONCEPT: concept(CONCEPT, "Retry backoff", BACKOFF_BODY),
            },
        )
        add_pages(self.paths, {UNLINKED: decision(UNLINKED, "Retry backoff", BACKOFF_BODY)}, link=False)
        self.link(INDEX_MD, LOG_MD)

    def link(self, *targets: str) -> None:
        with (self.paths.wiki_dir / INDEX_MD).open("a", encoding="utf-8") as index:
            index.write("\n" + "\n".join(index_line(target, "Link") for target in targets) + "\n")

    def test_the_page_and_ineligible_pages_are_never_listed(self) -> None:
        self.add_ineligible()
        result = self.lookup()
        self.assertIsNone(result.error)
        listed = [page.path for page in result.pages]
        for path in (BACKOFF, CONCEPT, SUPERSEDED, UNLINKED, INDEX_MD, LOG_MD):
            with self.subTest(path=path):
                self.assertNotIn(path, listed)
        self.assertEqual(len(listed), SIMILAR_PAGES_K)
        self.assertEqual(listed[0], JITTER)
        for page in result.pages:
            with self.subTest(title_of=page.path):
                self.assertEqual(page.title, frontmatter_value(self.text(page.path), TITLE_KEY))

    def test_a_ranking_error_is_not_computed(self) -> None:
        for error in (ContractViolationError("cache inside"), sqlite3.OperationalError("locked")):
            with (
                self.subTest(error=type(error).__name__),
                mock.patch.object(discovery, "rank_cached", side_effect=error),
            ):
                result = self.lookup()
                self.assertEqual(result.error, f"{NOT_COMPUTED}: {type(error).__name__}")
                self.assertEqual(result.pages, ())

    def test_a_cache_inside_the_wiki_is_not_computed(self) -> None:
        cache = self.paths.wiki_dir / "search.sqlite"
        result = self.lookup(paths=dataclasses.replace(self.paths, search_cache=cache))
        self.assertEqual(result.error, f"{NOT_COMPUTED}: ContractViolationError")
        self.assertEqual(result.pages, ())
        self.assertFalse(cache.exists())

    def test_lookup_edges(self) -> None:
        self.add_ineligible()
        with self.subTest("no other page of the type"):
            result = self.lookup(CONCEPT)
            self.assertEqual((result.page_type, result.pages, result.error), ("concept", (), None))
        with self.subTest("index.md and log.md"):
            for path, page_type in ((INDEX_MD, "index"), (LOG_MD, "log")):
                result = self.lookup(path)
                self.assertEqual((result.path, result.page_type), (path, page_type))
                self.assertEqual((result.pages, result.error), ((), None))
        with self.subTest("a superseded and an unlinked page as the query"):
            for path in (SUPERSEDED, UNLINKED):
                listed = self.listed(path)
                self.assertIn(BACKOFF, listed)
                self.assertNotIn(SUPERSEDED, listed)
                self.assertNotIn(UNLINKED, listed)
        with self.subTest("no page_type"):
            first, second = "notes/loose-one.md", "notes/loose-two.md"
            add_pages(
                self.paths,
                {first: LOOSE_TEMPLATE.format(title="Loose one"), second: LOOSE_TEMPLATE.format(title="Loose two")},
            )
            self.assertIsNone(self.lookup(first).page_type)
            self.assertEqual(self.listed(first), [second])
        with self.subTest("a link and an argument spelled with ./"):
            (self.paths.wiki_dir / WARMUP).write_text(WARMUP_PAGE, encoding="utf-8")
            self.link(f"./{WARMUP}")
            self.assertIn(WARMUP, self.listed("decisions/cache-eviction.md"))
            self.assertNotIn(WARMUP, self.listed(WARMUP))
            self.assertEqual(self.lookup(f"./{WARMUP}"), self.lookup(WARMUP))

    def test_the_switch_does_not_apply(self) -> None:
        on = self.lookup(paths=WikiPaths.for_root(self.root, similar_pages=True))
        off = self.lookup(paths=WikiPaths.for_root(self.root, similar_pages=False))
        self.assertTrue(on.pages)
        self.assertEqual(off, on)

    def test_lookup_writes_nothing_in_the_wiki_takes_no_lock_and_calls_no_model(self) -> None:
        def mtimes() -> dict[Path, int]:
            return {path: path.stat().st_mtime_ns for path in self.paths.wiki_dir.rglob("*") if path.is_file()}

        failing = BackendNotFoundError("backend resolution must not be reached by similar")
        cache = self.paths.search_cache_file()
        self.assertFalse(cache.exists())
        before, mtimes_before = snapshot(self.root), mtimes()
        with (
            mock.patch("wiki_studio.api.WikiLock", side_effect=AssertionError("similar must take no lock")),
            # On the class too, so a lock taken through any other import of WikiLock also fails.
            mock.patch(
                "wiki_studio.wikilock.WikiLock.__enter__", side_effect=AssertionError("similar must take no lock")
            ),
            mock.patch("wiki_studio.backends.resolve_backend", side_effect=failing),
            mock.patch("wiki_studio.api.resolve_backend", side_effect=failing),
            mock.patch("wiki_studio.api.prepare_backend", side_effect=failing),
        ):
            self.assertTrue(self.lookup().pages)
        after = snapshot(self.root)
        self.assertEqual(mtimes(), mtimes_before)
        # Under the root (wiki, proposals and logs included) the search cache is the only new entry.
        self.assertEqual(after.keys() - before.keys(), {cache.relative_to(self.root).as_posix()})
        self.assertEqual({path: after.get(path) for path in before}, before)


class NoFts5Test(_LookupCase):
    """Without FTS5 the list is not computed and says why; ``index-first`` is never used instead (FR-004)."""

    def test_without_fts5_the_list_is_not_computed(self) -> None:
        probe = Fts5Probe(available=False, sqlite_version="3.0.0", reason=NO_FTS5_REASON)
        with (
            mock.patch.object(discovery, "fts5_available", return_value=probe),
            mock.patch.object(discovery, "select") as select,
        ):
            result = self.lookup()
        select.assert_not_called()
        self.assertEqual(result.error, f"FTS5 not available: {NO_FTS5_REASON}")
        self.assertEqual((result.path, result.page_type), (BACKOFF, DECISION_TYPE))
        self.assertEqual((result.pages, result.warnings), ((), ()))


# ── The refusals (FR-004, FR-011) ───────────────────────────────


class RefusalTest(_LookupCase):
    """Each refusal raises an existing error with its exit code and writes nothing."""

    def assert_refused(self, page: str, error: type[IngestError], exit_code: int) -> str:
        wiki, cache = snapshot(self.paths.wiki_dir), self.cache_bytes()
        with self.assertRaises(error) as caught:
            self.lookup(page)
        self.assertEqual(caught.exception.exit_code, exit_code)
        self.assertEqual(snapshot(self.paths.wiki_dir), wiki)
        self.assertEqual(self.cache_bytes(), cache)
        return str(caught.exception)

    def test_lookup_refusals(self) -> None:
        self.lookup()  # so there is a search cache to leave unchanged (with FTS5)
        wiki = self.paths.wiki_dir
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "page.md").write_text(COPY_PAGE, encoding="utf-8")
        (wiki / "decisions" / "linked.md").symlink_to(outside / "page.md")
        (wiki / "linked").symlink_to(outside, target_is_directory=True)
        (wiki / "decisions" / "latin.md").write_bytes(NOT_UTF8)
        cases: list[tuple[str, type[IngestError], int]] = [
            ("decisions/nope.md", SourceMissingError, 5),
            (str(wiki / BACKOFF), PathOutsideRootError, 7),
            (".", PathOutsideRootError, 7),
            ("../x.md", PathOutsideRootError, 7),
            ("decisions/linked.md", PathOutsideRootError, 7),
            ("linked/page.md", PathOutsideRootError, 7),
            ("decisions/latin.md", ContractViolationError, 4),
        ]
        for page, error, exit_code in cases:
            with self.subTest(page=page):
                self.assert_refused(page, error, exit_code)

        (wiki / INDEX_MD).unlink()
        with self.subTest("the page is checked before index.md"):
            self.assertIn("decisions/nope.md", self.assert_refused("decisions/nope.md", SourceMissingError, 5))
        with self.subTest("no index.md"):
            self.assert_refused_as_find()

    def assert_refused_as_find(self) -> None:
        with self.assertRaises(SourceMissingError) as found:
            api.find("retry backoff", self.paths)
        self.assertEqual(self.assert_refused(BACKOFF, SourceMissingError, 5), str(found.exception))

    def test_an_unusable_index_is_refused_as_find_refuses_it(self) -> None:
        index = self.paths.wiki_dir / INDEX_MD
        real = self.root / "real-index.md"
        real.write_bytes(index.read_bytes())
        for label, content in (("empty", b""), ("not UTF-8", NOT_UTF8)):
            with self.subTest(index=label):
                index.write_bytes(content)
                self.assert_refused_as_find()
        with self.subTest(index="a symlink"):
            index.unlink()
            index.symlink_to(real)
            self.assert_refused_as_find()


# ── The public surface (FR-002, FR-008) ─────────────────────────


class SurfaceTest(unittest.TestCase):
    """The two parameters, the two exported names, and the frozen result's JSON object."""

    def test_signature_and_exports(self) -> None:
        self.assertEqual(list(inspect.signature(api.similar).parameters), ["page", "paths"])
        self.assertIn("similar", api.__all__)
        self.assertIn("SimilarResult", api.__all__)
        result = api.SimilarResult(
            path=BACKOFF,
            page_type=DECISION_TYPE,
            pages=(discovery.SimilarPage(JITTER, "Retry backoff jitter"),),
            error=None,
            warnings=("a note",),
        )
        with self.assertRaises(dataclasses.FrozenInstanceError):
            result.path = JITTER  # type: ignore[misc]
        data: dict[str, Any] = result.as_dict()
        self.assertEqual(list(data), ["path", "page_type", "pages", "error", "warnings"])
        self.assertEqual(data["pages"], [{"path": JITTER, "title": "Retry backoff jitter"}])
        self.assertEqual(data["warnings"], ["a note"])
        self.assertEqual(json.loads(json.dumps(data)), data)


# ── The verb (FR-012, FR-015) ───────────────────────────────────

VERB = "similar"
README_HEADING = "### `wiki-studio similar <page>`"


class _VerbCase(_LookupCase):
    """The parity fixture, looked up through ``cli.main`` in process."""

    def cli(self, *argv: str) -> CliResult:
        return run_cli("--root", str(self.root), *argv)

    def similar(self, *argv: str) -> CliResult:
        return self.cli(VERB, *argv)


@unittest.skipUnless(FTS5.available, NO_FTS5)
class VerbListTest(_VerbCase):
    """What the verb prints for a computed list, in both forms."""

    def test_text_form_numbers_each_page_with_path_and_title(self) -> None:
        result = self.similar(BACKOFF)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        pages = self.lookup().pages
        self.assertEqual(len(pages), SIMILAR_PAGES_K)
        expected = [f"{rank}. {page.path}  {page.title}" for rank, page in enumerate(pages, start=1)]
        self.assertEqual(result.stdout.splitlines(), expected)
        self.assertEqual(expected[0], f"1. {JITTER}  Retry backoff jitter")

    def test_json_form_is_the_library_object(self) -> None:
        result = self.similar(BACKOFF, "--json")
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertEqual(json.loads(result.stdout), self.lookup().as_dict())

    def test_an_empty_list_prints_one_line(self) -> None:
        add_pages(self.paths, {CONCEPT: concept(CONCEPT, "Retry backoff", BACKOFF_BODY)})
        result = self.similar(CONCEPT)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertEqual(result.stdout, f"{cli.SIMILAR_NONE_LINE}\n")

    def test_a_cache_warning_goes_to_stderr(self) -> None:
        paths = self.unusable_cache()
        [warning] = self.lookup(paths=paths).warnings
        usable = self.similar(BACKOFF)
        for form in ((), ("--json",)):
            with self.subTest(form=form):
                result = self.similar(BACKOFF, "--search-cache", str(paths.search_cache_file()), *form)
                self.assertEqual((result.returncode, result.stderr), (0, f"warning: {warning}\n"))
                if form:
                    self.assertEqual(json.loads(result.stdout)["warnings"], [warning])
                else:
                    self.assertEqual(result.stdout, usable.stdout)

    def test_the_switch_does_not_change_the_verb(self) -> None:
        expected = self.similar(BACKOFF)
        self.assertTrue(expected.stdout)
        with mock.patch.dict(os.environ, {ENV_SIMILAR_PAGES: "off"}):
            self.assertEqual(self.similar(BACKOFF), expected)
        with mock.patch.dict(os.environ, {ENV_SIMILAR_PAGES: "of"}):
            mistyped = self.similar(BACKOFF)
        self.assertEqual((mistyped.returncode, mistyped.stdout), (1, ""))
        self.assertIn(ENV_SIMILAR_PAGES, mistyped.stderr)

    def test_each_listed_path_reads_with_read(self) -> None:
        lines = self.similar(BACKOFF).stdout.splitlines()
        self.assertEqual(len(lines), SIMILAR_PAGES_K)
        for line in lines:
            path = line.split(". ", 1)[1].split("  ", 1)[0]
            with self.subTest(path=path):
                read = self.cli("read", path)
                self.assertEqual((read.returncode, read.stdout), (0, self.text(path)))


class VerbOutcomeTest(_VerbCase):
    """A list that is not computed and the refusals; neither needs FTS5."""

    def test_not_computed_prints_the_line_and_exits_0(self) -> None:
        probe = Fts5Probe(available=False, sqlite_version="3.0.0", reason=NO_FTS5_REASON)
        error = f"FTS5 not available: {NO_FTS5_REASON}"
        with mock.patch.object(discovery, "fts5_available", return_value=probe):
            text, as_json = self.similar(BACKOFF), self.similar(BACKOFF, "--json")
        for result in (text, as_json):
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stderr, f"similar: {BACKOFF}: not computed ({error})\n")
        self.assertEqual(text.stdout, "")
        data = json.loads(as_json.stdout)
        self.assertEqual((data["error"], data["pages"]), (error, []))

    def test_cli_refusal_exit_codes(self) -> None:
        (self.paths.wiki_dir / "decisions" / "latin.md").write_bytes(NOT_UTF8)
        for page, exit_code in (
            ("decisions/nope.md", 5),
            ("../x.md", 7),
            (str(self.paths.wiki_dir / BACKOFF), 7),
            ("decisions/latin.md", 4),
        ):
            with self.subTest(page=page):
                self.assert_refused(page, exit_code)
        (self.paths.wiki_dir / INDEX_MD).unlink()
        with self.subTest("no index.md"):
            self.assert_refused(BACKOFF, 5)

    def assert_refused(self, page: str, exit_code: int) -> None:
        result = self.similar(page)
        self.assertEqual((result.returncode, result.stdout), (exit_code, ""))
        self.assertTrue(result.stderr.startswith("error: "), result.stderr)


class VerbSurfaceTest(unittest.TestCase):
    """The verb's name, its help and the command lines the README shows."""

    def test_similar_is_a_verb_not_a_legacy_source(self) -> None:
        argv = [VERB, "x.md"]
        self.assertEqual(cli._inject_legacy_v1_prefix(argv), argv)

    def test_help_names_the_rule(self) -> None:
        result = run_cli(VERB, "--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = " ".join(result.stdout.split())
        for needle in (f"up to {SIMILAR_PAGES_K}", "page type", "hint", "--json"):
            with self.subTest(needle=needle):
                self.assertIn(needle, text)
        for flag in ("--ranker", "--max-pages", "--max-bytes"):
            with self.subTest(flag=flag):
                self.assertNotIn(flag, text)

    def test_readme_similar_lines_parse(self) -> None:
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        _before, heading, rest = readme.partition(f"{README_HEADING}\n")
        self.assertTrue(heading, "the README section is missing")
        section = heading + re.split(r"^#{2,3} ", rest, maxsplit=1, flags=re.MULTILINE)[0]
        commands = re.findall(r"wiki-studio similar[^`\n]*", section)
        self.assertGreaterEqual(len(commands), 3, "the heading and both forms")
        parsed = []
        for command in commands:
            with self.subTest(command=command):
                args = cli._build_arg_parser().parse_args(shlex.split(command.replace("<page>", BACKOFF))[1:])
                self.assertEqual((args.verb, args.page), (VERB, BACKOFF))
                parsed.append(args.json)
        self.assertEqual(set(parsed), {False, True})


if __name__ == "__main__":
    unittest.main()
