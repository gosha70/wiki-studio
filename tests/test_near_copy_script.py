# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
"""US2: the near-copy scorer on synthetic inputs (issue 121, FR-017).

The end-to-end tests write a small development corpus, a small held-out corpus with its labels, sweep list, sweep
labels, review sample and freeze file, and a protocol to a temporary directory laid out as the repository is; the
protocol is the frozen ``protocol.json`` with only its development inputs replaced, so the rules under test are the
frozen rules. The development results the held-out run reads are written by the scorer itself into the temporary
repository. Each pair of pages shares words only with its partner, so every triple count is known in advance: two
pages with the same 10-word body and one-word titles of their own hold 9 triples each and share 8 (u 10, m 9); a
10-word tail on the second page makes u 20, a 20-word tail u 30.

Covered: the text rule, tokens and triples; too short; each candidate at its exact edge; the guard; other page types;
neutral pairs apart and unlisted pairs false; the stop rule both ways and the empty candidate; selection; both
testability rules and the bar at their edges; the refusals, writing nothing; a changed token pattern refused; the
same bytes twice; ``eval/`` unchanged by a run with ``--out-dir`` elsewhere; and ``--help``. No committed result is
read here.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

from eval.near_copy import audit

REPO_ROOT = Path(__file__).resolve().parents[1]
EVAL_DIR = REPO_ROOT / "eval"
CACHE_DIR_NAME = "__pycache__"

DECISION = "decision"
CONCEPT = "concept"
REDUNDANT = "redundant"
SUPERSEDES = "supersedes"
CONFLICTING = "conflicting"
COMPANION = "companion"
UNRELATED = "unrelated"
WIKI_STUDIO = "wiki-studio"
MEMKERNEL = "memkernel"
J50, J30, C80 = "jaccard-0.50", "jaccard-0.30", "containment-0.80"
BODY_WORDS = 10

# (page, page_type, title, body, corpus.json fields)
Row = tuple[str, str, str, str, dict[str, Any]]
Triples = frozenset[tuple[str, str, str]]


# ── Helpers ───────────────────────────────────────────────────


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, document: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def read_json(path: Path) -> dict[str, Any]:
    document: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return document


def doc(page_type: str | None, title: str | None, body: str) -> str:
    """A page with frontmatter holding only the keys given, a blank line, then the body."""
    lines = ["---"]
    if page_type is not None:
        lines.append(f"page_type: {page_type}")
    if title is not None:
        lines.append(f"title: {title}")
    return "\n".join([*lines, "---", "", body]) + "\n"


def words(prefix: str, count: int) -> str:
    return " ".join(f"{prefix}w{i}" for i in range(count))


def tri(prefix: str, count: int) -> Triples:
    """``count`` triples no other prefix shares."""
    return frozenset((f"{prefix}{i}", "x", "y") for i in range(count))


def entry(repository: str, spec_path: str) -> dict[str, Any]:
    return {"repository": repository, "spec_path": spec_path}


def frozen_protocol() -> dict[str, Any]:
    return read_json(REPO_ROOT / audit.PROTOCOL_PATH)


def candidates() -> dict[str, audit.Candidate]:
    return {candidate.name: candidate for candidate in audit.candidates_of(frozen_protocol())}


def run(root: Path | None, study_set: str, out_dir: Path) -> tuple[int, str]:
    """``audit.main`` with ``--set`` and ``--out-dir``; the exit code and what it wrote to stderr."""
    stdout, stderr = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = audit.main(["--set", study_set, "--out-dir", str(out_dir)], root=root)
    return code, stderr.getvalue()


def snapshot(directory: Path) -> dict[str, str]:
    """Path and sha256 of every file under ``directory``, bytecode caches left out (they are never committed)."""
    return {
        path.relative_to(directory).as_posix(): sha256_of(path)
        for path in sorted(directory.rglob("*"))
        if path.is_file() and CACHE_DIR_NAME not in path.parts
    }


# ── The text rule, tokens and triples (FR-003) ────────────────


class TextRuleTest(unittest.TestCase):
    """The title, one newline, then the body after the frontmatter without ATX heading lines."""

    def test_the_title_then_the_body(self) -> None:
        self.assertEqual(audit.page_text(doc(DECISION, "Alpha Beta", "Gamma delta")), "Alpha Beta\n\nGamma delta")

    def test_heading_lines_are_dropped_at_each_level_and_up_to_three_spaces(self) -> None:
        dropped = [
            "# One",
            "## Two",
            "### Three",
            "#### Four",
            "##### Five",
            "###### Six",
            "   # three",
            "#",
            "##\ttab",
        ]
        kept = ["    # four spaces", "####### seven", "#hashtag", "plain words"]
        text = "---\ntitle: T\n---\n" + "\n".join([*dropped, *kept]) + "\n"
        self.assertEqual(audit.page_text(text), "\n".join(["T", *kept]))

    def test_a_page_with_no_frontmatter(self) -> None:
        self.assertEqual(audit.page_text("# Heading\nplain words here\n"), "\nplain words here")

    def test_a_page_with_no_title(self) -> None:
        self.assertEqual(audit.page_text(doc(DECISION, None, "body words")), "\n\nbody words")


class TokensAndTriplesTest(unittest.TestCase):
    """Tokens in order, hyphens kept, no stop word dropped; distinct triples across the title and the body."""

    TEXT = doc(DECISION, "The Near-Copy", "Is a rule of 3 words.")

    def test_tokens_in_order_with_hyphens_and_stop_words(self) -> None:
        self.assertEqual(audit.tokens(self.TEXT), ["the", "near-copy", "is", "a", "rule", "of", "3", "words"])

    def test_triples_span_the_title_and_the_body(self) -> None:
        found = audit.triples(self.TEXT)
        self.assertEqual(len(found), 6)
        self.assertIn(("the", "near-copy", "is"), found)
        self.assertIn(("near-copy", "is", "a"), found)

    def test_the_set_is_distinct(self) -> None:
        self.assertEqual(audit.triples(doc(DECISION, "A", "b a b a b")), frozenset({("a", "b", "a"), ("b", "a", "b")}))

    def test_heading_words_are_not_tokens(self) -> None:
        self.assertEqual(audit.triples(doc(DECISION, "T", "## Heading here\nalpha beta")), {("t", "alpha", "beta")})

    def test_under_three_tokens_there_is_no_triple(self) -> None:
        self.assertEqual(audit.triples(doc(DECISION, "Two", "words")), frozenset())
        self.assertEqual(audit.triples(doc(DECISION, "Three", "little words")), {("three", "little", "words")})


# ── The candidates and the flag (FR-004) ──────────────────────


class FlagTest(unittest.TestCase):
    """Each candidate at its exact edge, the guard, the page-type rule and pages too short to compare."""

    def setUp(self) -> None:
        self.candidates = candidates()

    def flag(
        self, first: Triples, second: Triples, name: str, types: tuple[str | None, str | None] = (DECISION, DECISION)
    ) -> list[tuple[str, str, int, int, int]]:
        return audit.flagged({"a": first, "b": second}, {"a": types[0], "b": types[1]}, self.candidates[name])

    def test_the_candidates_are_the_frozen_three(self) -> None:
        self.assertEqual(list(self.candidates), [J50, J30, C80])
        self.assertTrue(all(candidate.min_shared == 3 for candidate in self.candidates.values()))

    def test_jaccard_050_at_its_edge(self) -> None:
        # s 4, u 8: 2 * 4 == 8 flags; one more triple of its own makes u 9 and it does not.
        self.assertEqual(self.flag(tri("s", 4) | tri("a", 2), tri("s", 4) | tri("b", 2), J50), [("a", "b", 4, 8, 6)])
        self.assertEqual(self.flag(tri("s", 4) | tri("a", 2), tri("s", 4) | tri("b", 3), J50), [])

    def test_jaccard_030_at_its_edge(self) -> None:
        # s 3, u 10: 10 * 3 == 3 * 10 flags; u 11 does not.
        self.assertEqual(self.flag(tri("s", 3) | tri("a", 3), tri("s", 3) | tri("b", 4), J30), [("a", "b", 3, 10, 6)])
        self.assertEqual(self.flag(tri("s", 3) | tri("a", 3), tri("s", 3) | tri("b", 5), J30), [])

    def test_containment_080_at_its_edge(self) -> None:
        # s 4, m 5: 5 * 4 == 4 * 5 flags; m 6 does not.
        self.assertEqual(self.flag(tri("s", 4) | tri("a", 1), tri("s", 4) | tri("b", 10), C80), [("a", "b", 4, 15, 5)])
        self.assertEqual(self.flag(tri("s", 4) | tri("a", 2), tri("s", 4) | tri("b", 10), C80), [])

    def test_the_guard_two_shared_triples_never_flag(self) -> None:
        for name in (J50, J30, C80):
            with self.subTest(candidate=name):
                self.assertEqual(self.flag(tri("s", 2), tri("s", 2) | tri("b", 1), name), [])
        self.assertEqual(self.flag(tri("s", 3), tri("s", 3) | tri("b", 1), C80), [("a", "b", 3, 4, 3)])

    def test_pages_of_another_type_or_none_are_never_compared(self) -> None:
        same = tri("s", 6)
        self.assertEqual(self.flag(same, same, J50, (DECISION, CONCEPT)), [])
        self.assertEqual(self.flag(same, same, J50, (None, None)), [])
        self.assertEqual(self.flag(same, same, J50, (CONCEPT, CONCEPT)), [("a", "b", 6, 6, 6)])

    def test_a_page_with_no_triple_is_never_compared(self) -> None:
        loose = audit.Candidate("loose", audit.JACCARD, 1, 2, 0)
        types = {"a": DECISION, "b": DECISION}
        self.assertEqual(audit.flagged({"a": frozenset(), "b": frozenset()}, types, loose), [])
        self.assertEqual(audit.flagged({"a": tri("s", 1), "b": tri("s", 1)}, types, loose), [("a", "b", 1, 1, 1)])

    def test_pairs_come_sorted_with_the_smaller_key_first(self) -> None:
        sets = {"c": tri("s", 4), "a": tri("s", 4), "b": tri("t", 4), "d": tri("t", 4)}
        types = dict.fromkeys(sets, DECISION)
        self.assertEqual(audit.flagged(sets, types, self.candidates[J50]), [("a", "c", 4, 4, 4), ("b", "d", 4, 4, 4)])


# ── Counting with neutral pairs apart (FR-005) ────────────────


class CountingTest(unittest.TestCase):
    """Found, neutral and false pairs: neutral never counts as found or false; an unlisted pair is false."""

    ENTRIES = {
        "a": entry("r1", "specs/f/plan.md"),
        "b": entry("r1", "specs/f/spec.md"),
        "c": entry("r1", "specs/g/plan.md"),
        "d": entry("r1", "specs/h/plan.md"),
    }
    PAIRS = [("a", "b", 3, 4, 3), ("a", "c", 3, 4, 3), ("a", "d", 3, 4, 3), ("b", "c", 3, 4, 3), ("c", "d", 3, 4, 3)]
    LABELS = {
        frozenset(("a", "b")): REDUNDANT,
        frozenset(("a", "c")): SUPERSEDES,
        frozenset(("b", "c")): CONFLICTING,
        frozenset(("a", "d")): COMPANION,
    }

    def test_neutral_apart_and_unlisted_false(self) -> None:
        result = audit.candidate_counts(J50, self.PAIRS, self.LABELS, self.ENTRIES, frozen_protocol(), 4)
        self.assertEqual(
            {
                key: result[key]
                for key in ("candidate", "flagged", "found", "false", "neutral", "non_restatement_found")
            },
            {"candidate": J50, "flagged": 5, "found": 1, "false": 2, "neutral": 2, "non_restatement_found": 0},
        )
        self.assertEqual(
            result["pairs"],
            [
                "a b 3/4/3 redundant one-feature a",
                "a c 3/4/3 supersedes within-repository -",
                "a d 3/4/3 companion within-repository -",
                "b c 3/4/3 conflicting within-repository -",
                "c d 3/4/3 unrelated within-repository -",
            ],
        )
        readings = result["not_binding"]
        self.assertIs(readings["binding"], False)
        self.assertEqual(readings["false_by_disposition"], {COMPANION: 1, "distinct-by-precondition": 0, UNRELATED: 1})
        self.assertEqual(readings["neutral_by_disposition"], {SUPERSEDES: 1, CONFLICTING: 1})
        self.assertEqual(readings["by_scope"], {"one-feature": 1, "within-repository": 4, "cross-repository": 0})
        self.assertEqual(readings["flagged_by_restatement"], {"a": 1, "b": 0, "c": 0, "-": 4})
        self.assertEqual(readings["found_by_restatement"], {"a": 1, "b": 0, "c": 0, "-": 0})
        self.assertEqual(readings["per_100_pages"], {"flagged": 125.0, "found": 25.0, "false": 50.0, "neutral": 50.0})


# ── The stop rule and selection (FR-006) ──────────────────────


def outcome(**counts: tuple[int, int]) -> dict[str, Any]:
    """``development_outcome`` with (found, false) per candidate; j50, j30 and c80 name the three."""
    names = {"j50": J50, "j30": J30, "c80": C80}
    results = {names[key]: {"found": found, "false": false} for key, (found, false) in counts.items()}
    return audit.development_outcome(results, frozen_protocol())


class StopRuleTest(unittest.TestCase):
    """``go`` only when a candidate finds at least 3 of 5 with its false pairs not above its found pairs."""

    def test_go_at_3_of_5_with_false_equal_to_found(self) -> None:
        result = outcome(j50=(3, 3), j30=(0, 0), c80=(0, 0))
        self.assertEqual(result["stop_rule"]["outcome"], "go")
        self.assertEqual(result["stop_rule"]["line"], "Development stage: go")
        self.assertEqual(
            result["stop_rule"]["candidates"][J50],
            {"found_at_least_min_found": True, "false_not_above_found": True, "meets": True},
        )
        self.assertEqual(result["selected"], J50)
        self.assertEqual(result["selected_line"], "Selected: jaccard-0.50")

    def assert_stop(self, result: dict[str, Any]) -> None:
        self.assertEqual(result["stop_rule"]["outcome"], "stop")
        self.assertEqual(result["stop_rule"]["line"], "Development stage: stop")
        self.assertIsNone(result["selected"])
        self.assertIsNone(result["selected_line"])

    def test_stop_at_3_of_5_with_one_more_false(self) -> None:
        result = outcome(j50=(3, 4), j30=(0, 0), c80=(0, 0))
        self.assert_stop(result)
        self.assertFalse(result["stop_rule"]["candidates"][J50]["false_not_above_found"])

    def test_stop_at_2_of_5_with_no_false(self) -> None:
        result = outcome(j50=(2, 0), j30=(2, 0), c80=(2, 0))
        self.assert_stop(result)
        self.assertFalse(result["stop_rule"]["candidates"][J30]["found_at_least_min_found"])

    def test_a_candidate_that_flags_nothing_never_gives_go(self) -> None:
        result = outcome(j50=(0, 0), j30=(0, 0), c80=(0, 0))
        self.assert_stop(result)
        self.assertFalse(any(holds["meets"] for holds in result["stop_rule"]["candidates"].values()))


class SelectionTest(unittest.TestCase):
    """Among the candidates that meet the stop rule: most found, then fewest false, then the frozen order."""

    def test_the_most_found(self) -> None:
        self.assertEqual(outcome(j50=(3, 0), j30=(4, 4), c80=(3, 0))["selected"], J30)

    def test_then_the_fewest_false(self) -> None:
        self.assertEqual(outcome(j50=(4, 3), j30=(4, 1), c80=(4, 2))["selected"], J30)

    def test_then_the_order(self) -> None:
        self.assertEqual(outcome(j50=(4, 2), j30=(4, 2), c80=(4, 2))["selected"], J50)
        self.assertEqual(outcome(j50=(3, 1), j30=(4, 2), c80=(4, 2))["selected"], J30)

    def test_a_candidate_failing_the_stop_rule_is_never_selected(self) -> None:
        result = outcome(j50=(5, 6), j30=(3, 0), c80=(1, 0))
        self.assertEqual(result["selected"], J30)
        self.assertEqual(result["selected_line"], "Selected: jaccard-0.30")


# ── Testability, the bar and the verdict (FR-007) ─────────────


def redundant_labels(total: int, non_restatement: int) -> tuple[dict[frozenset[str], str], dict[str, dict[str, Any]]]:
    """``total`` redundant pairs, the first ``non_restatement`` across two directories, the rest in one; plus one
    companion pair, which never counts toward n."""
    labels: dict[frozenset[str], str] = {}
    entries: dict[str, dict[str, Any]] = {}
    for i in range(total):
        first, second = f"p{i}-a", f"p{i}-b"
        entries[first] = entry(WIKI_STUDIO, f"specs/f{i}/plan.md")
        second_directory = f"specs/other-{i}" if i < non_restatement else f"specs/f{i}"
        entries[second] = entry(WIKI_STUDIO, f"{second_directory}/spec.md")
        labels[frozenset((first, second))] = REDUNDANT
    labels[frozenset(("p0-a", "p1-a"))] = COMPANION
    return labels, entries


def verdict(
    found: int, false: int, non_restatement_found: int, total: int = 8, non_restatement: int = 2
) -> dict[str, Any]:
    labels, entries = redundant_labels(total, non_restatement)
    counts = {"candidate": J30, "found": found, "false": false, "non_restatement_found": non_restatement_found}
    return audit.bar_and_verdict(counts, labels, entries, frozen_protocol())


class TestabilityTest(unittest.TestCase):
    """Fewer than 8 redundant pairs, or fewer than 2 that are not restatements, is ``not testable``."""

    def assert_not_testable(self, result: dict[str, Any]) -> None:
        self.assertFalse(result["testability"]["testable"])
        self.assertEqual(result["verdict"], "not testable")
        self.assertEqual(result["winner"], "none")
        self.assertEqual(result["winner_line"], "Winner: none")

    def test_7_redundant_pairs_are_not_testable(self) -> None:
        result = verdict(7, 0, 7, total=7, non_restatement=7)
        self.assert_not_testable(result)
        self.assertEqual(result["testability"]["redundant_pairs"], 7)
        self.assertFalse(result["testability"]["min_true_pairs"])

    def test_8_with_1_non_restatement_are_not_testable(self) -> None:
        result = verdict(8, 0, 1, non_restatement=1)
        self.assert_not_testable(result)
        self.assertEqual(
            result["testability"],
            {
                "redundant_pairs": 8,
                "non_restatement_redundant_pairs": 1,
                "min_true_pairs": True,
                "min_non_restatement_true_pairs": False,
                "testable": False,
            },
        )

    def test_8_with_2_non_restatements_are_testable(self) -> None:
        result = verdict(6, 0, 2)
        self.assertTrue(result["testability"]["testable"])
        self.assertEqual(result["testability"]["non_restatement_redundant_pairs"], 2)
        self.assertEqual(result["verdict"], "winner")
        self.assertEqual(result["winner"], J30)
        self.assertEqual(result["winner_line"], "Winner: jaccard-0.30")


class BarTest(unittest.TestCase):
    """The bar at its edges on a testable set of 8 redundant pairs, 2 of them not restatements."""

    def assert_fails(self, result: dict[str, Any], condition: str) -> None:
        self.assertFalse(result["bar"][condition])
        self.assertFalse(result["bar"]["passes"])
        self.assertEqual(result["verdict"], "no candidate clears the bar")
        self.assertEqual(result["winner_line"], "Winner: none")

    def test_6_of_8_passes_and_5_of_8_fails(self) -> None:
        self.assertTrue(verdict(6, 0, 2)["bar"]["passes"])
        self.assert_fails(verdict(5, 0, 2), "recall")

    def test_false_equal_to_found_passes_and_one_more_fails(self) -> None:
        self.assertTrue(verdict(6, 6, 2)["bar"]["passes"])
        self.assert_fails(verdict(6, 7, 2), "false_not_above_true")

    def test_one_non_restatement_found_fails_and_two_pass(self) -> None:
        self.assert_fails(verdict(6, 0, 1), "non_restatement")
        self.assertEqual(verdict(6, 0, 2)["winner"], J30)


# ── The synthetic repository ──────────────────────────────────


def copy_pair(name: str, first: tuple[str, str, str], second: tuple[str, str, str], tail: int = 0) -> list[Row]:
    """Two decision pages with one 10-word body, titles of their own; the second adds a ``tail`` of its own words."""
    body = words(name, BODY_WORDS)
    second_body = body if tail == 0 else f"{body} {words(f'{name}d', tail)}"
    (page_a, repository_a, path_a), (page_b, repository_b, path_b) = first, second
    return [
        (page_a, DECISION, f"{name}a", body, entry(repository_a, path_a)),
        (page_b, DECISION, f"{name}b", second_body, entry(repository_b, path_b)),
    ]


# Development: P1 and P2 restate (one directory); P3 is a cross-repository copy; P4 is labelled redundant but shares
# nothing; P5 has a 10-word tail (jaccard-0.30 and containment-0.80 flag it, jaccard-0.50 does not); Q is a flagged
# supersession; R a flagged unlisted copy; S an unlisted pair with a 20-word tail only containment-0.80 flags; one page
# is too short; one concept page copies P1's body and is compared with no decision page.
DEV_ROWS: list[Row] = [
    *copy_pair("p1", ("r1/p1a.md", "r1", "specs/f1/plan.md"), ("r1/p1b.md", "r1", "specs/f1/spec.md")),
    *copy_pair("p2", ("r1/p2a.md", "r1", "specs/f2/plan.md"), ("r1/p2b.md", "r1", "specs/f2/spec.md")),
    *copy_pair("p3", ("r1/p3a.md", "r1", "specs/f3/plan.md"), ("r2/p3b.md", "r2", "specs/g3/plan.md")),
    ("r1/p4a.md", DECISION, "p4a", words("p4a", BODY_WORDS), entry("r1", "specs/f4/plan.md")),
    ("r1/p4b.md", DECISION, "p4b", words("p4b", BODY_WORDS), entry("r1", "specs/f4/spec.md")),
    *copy_pair("p5", ("r1/p5a.md", "r1", "specs/f5/plan.md"), ("r1/p5b.md", "r1", "specs/g5/plan.md"), tail=10),
    *copy_pair("q", ("r1/qa.md", "r1", "specs/fq/plan.md"), ("r1/qb.md", "r1", "specs/gq/plan.md")),
    *copy_pair("r", ("r1/ra.md", "r1", "specs/fr/plan.md"), ("r1/rb.md", "r1", "specs/gr/plan.md")),
    *copy_pair("s", ("r1/sa.md", "r1", "specs/fs/plan.md"), ("r1/sb.md", "r1", "specs/gs/plan.md"), tail=20),
    ("r1/tiny.md", DECISION, "Tiny", "", entry("r1", "specs/ft/plan.md")),
    ("r1/concept.md", CONCEPT, "p1c", words("p1", BODY_WORDS), entry("r1", "specs/fk/plan.md")),
]


def label(first: str, second: str, disposition: str) -> dict[str, Any]:
    return {"pair": [first, second], "disposition": disposition, "reason": "the same question"}


DEV_LABELS: dict[str, Any] = {
    "pairs": [
        label("r1/p1a.md", "r1/p1b.md", REDUNDANT),
        label("r1/p2a.md", "r1/p2b.md", REDUNDANT),
        label("r1/p4a.md", "r1/p4b.md", REDUNDANT),
        label("r1/p5a.md", "r1/p5b.md", REDUNDANT),
        label("r1/qa.md", "r1/qb.md", SUPERSEDES),
        label("r1/p1a.md", "r1/p2a.md", COMPANION),
    ],
    "cross_pairs": [label("r1/p3a.md", "r2/p3b.md", REDUNDANT)],
}
DEV_J50_PAIRS = [
    "r1/p1a.md r1/p1b.md 8/10/9 redundant one-feature a",
    "r1/p2a.md r1/p2b.md 8/10/9 redundant one-feature a",
    "r1/p3a.md r2/p3b.md 8/10/9 redundant cross-repository -",
    "r1/qa.md r1/qb.md 8/10/9 supersedes within-repository -",
    "r1/ra.md r1/rb.md 8/10/9 unrelated within-repository -",
]
DEV_J30_PAIRS = sorted([*DEV_J50_PAIRS, "r1/p5a.md r1/p5b.md 8/20/9 redundant within-repository -"])
DEV_C80_PAIRS = sorted([*DEV_J30_PAIRS, "r1/sa.md r1/sb.md 8/30/9 unrelated within-repository -"])


# Held-out: ten copy pairs H0-H9 and one memkernel page sharing nothing. H0-H2 restate (one directory), H3-H9 do not;
# labels.json labels H0-H6 redundant, H8 companion and H9 conflicting; sweep-labels.json labels H7 redundant.
def held(i: int, side: str) -> str:
    return f"{WIKI_STUDIO}/h{i}-{side}.md"


def held_rows() -> list[Row]:
    rows: list[Row] = []
    for i in range(10):
        first_path, second_path = (
            (f"specs/h{i}/plan.md", f"specs/h{i}/spec.md") if i < 3 else (f"specs/x{i}/plan.md", f"specs/y{i}/plan.md")
        )
        rows += copy_pair(f"h{i}", (held(i, "a"), WIKI_STUDIO, first_path), (held(i, "b"), WIKI_STUDIO, second_path))
    rows.append(
        ("memkernel/mk-solo.md", DECISION, "Quartz", words("solo", 5), entry(MEMKERNEL, "specs/memkernel-0-17/plan.md"))
    )
    for row in rows:
        row[4].update({"source_kind": "spec", "origin_issue": None})
    return rows


HELD_DISPOSITIONS = {**dict.fromkeys(range(7), REDUNDANT), 8: COMPANION, 9: CONFLICTING}
HELD_LABELS: dict[str, Any] = {
    "pairs": [label(held(i, "a"), held(i, "b"), disposition) for i, disposition in HELD_DISPOSITIONS.items()],
    "cross_pairs": [],
}
SWEEP_LABELS: dict[str, Any] = {"pairs": [label(held(7, "a"), held(7, "b"), REDUNDANT)]}


def held_pair_lines() -> list[str]:
    lines = []
    for i in range(10):
        disposition = HELD_DISPOSITIONS.get(i, REDUNDANT)
        scope, rule = ("one-feature", "a") if i < 3 else ("within-repository", "-")
        lines.append(f"{held(i, 'a')} {held(i, 'b')} 8/10/9 {disposition} {scope} {rule}")
    return sorted(lines)


def write_pages(root: Path, corpus_root: str, rows: list[Row]) -> list[dict[str, Any]]:
    entries = []
    for page, page_type, title, body, fields in rows:
        path = root / corpus_root / page
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(doc(page_type, title, body), encoding="utf-8")
        entries.append({"page": page, "title": title, "sha256": sha256_of(path), **fields})
    return entries


def write_freeze(root: Path, **overrides: Any) -> None:
    """``freeze.json`` pinning every file present (null for an absent one) and the development run's scorer hash."""
    freeze: dict[str, Any] = {
        key: sha256_of(root / rel) if (root / rel).is_file() else None for key, rel in audit.FREEZE_PINS
    }
    development = read_json(root / audit.DEVELOPMENT_RESULTS_PATH)
    freeze[audit.SCORER_SHA256_KEY] = development["inputs"][audit.SCORER_SHA256_KEY]
    freeze.update({"redundant_pairs": 8, "non_restatement_redundant_pairs": 5, "testable": True, **overrides})
    write_json(root / audit.FREEZE_PATH, freeze)


def write_study(root: Path, *, freeze: bool = True, sweep: bool = True) -> dict[str, Any]:
    """Both synthetic sets, the protocol with its development inputs replaced, the development results the scorer
    writes into the repository's results directory, and (by default) the freeze; the protocol is returned."""
    protocol = frozen_protocol()
    development = audit.study_set(audit.DEVELOPMENT, protocol)
    write_json(root / development.corpus_json, {"pages": write_pages(root, development.corpus_root, DEV_ROWS)})
    write_json(root / development.labels, DEV_LABELS)
    protocol["development"]["inputs"] = [
        {"path": rel, "sha256": sha256_of(root / rel)} for rel in (development.corpus_json, development.labels)
    ]
    write_json(root / audit.PROTOCOL_PATH, protocol)
    held_out = audit.study_set(audit.HELD_OUT, protocol)
    write_json(root / held_out.corpus_json, {"pages": write_pages(root, held_out.corpus_root, held_rows())})
    write_json(root / held_out.labels, HELD_LABELS)
    if sweep:
        write_json(root / audit.SWEEP_PATH, {"pairs": [[held(7, "a"), held(7, "b")]]})
        write_json(root / audit.SWEEP_LABELS_PATH, SWEEP_LABELS)
    write_json(root / audit.REVIEW_SAMPLE_PATH, {"seed": 121, "pairs": []})
    code, stderr = run(root, audit.DEVELOPMENT, (root / audit.DEVELOPMENT_RESULTS_PATH).parent)
    if code != 0:
        raise AssertionError(stderr)
    if freeze:
        write_freeze(root)
    return protocol


# ── End to end ────────────────────────────────────────────────


class EndToEndTest(unittest.TestCase):
    """Both synthetic sets: the results, the timing keys, the same bytes twice (FR-016)."""

    def run_set(self, study_set: str, *, sweep: bool = True) -> tuple[dict[str, Any], dict[str, Any], Path]:
        tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        root, out_dir = tmp / "repo", tmp / "results"
        write_study(root, sweep=sweep)
        code, stderr = run(root, study_set, out_dir)
        self.assertEqual(code, 0, stderr)
        self.assertEqual(
            sorted(path.name for path in out_dir.iterdir()), sorted([f"{study_set}.json", f"{study_set}-timing.json"])
        )
        results = read_json(out_dir / f"{study_set}{audit.RESULTS_SUFFIX}")
        timing = read_json(out_dir / f"{study_set}{audit.TIMING_SUFFIX}")
        return results, timing, root

    def test_the_development_set(self) -> None:
        results, timing, root = self.run_set(audit.DEVELOPMENT)
        development = audit.study_set(audit.DEVELOPMENT, frozen_protocol())
        self.assertEqual(
            results["inputs"],
            {
                development.corpus_json: sha256_of(root / development.corpus_json),
                development.labels: sha256_of(root / development.labels),
                audit.PROTOCOL_PATH: sha256_of(root / audit.PROTOCOL_PATH),
                audit.SCORER_SHA256_KEY: sha256_of(Path(audit.__file__)),
            },
        )
        self.assertEqual(results["text_rule"], {"token_pattern": "[a-z0-9][a-z0-9-]*", "shingle_size": 3})
        self.assertEqual(results["pages"], len(DEV_ROWS))
        self.assertEqual(results["too_short"], {"count": 1, "pages": ["r1/tiny.md"]})
        self.assertEqual(results["true_pairs"], 5)
        self.assertEqual(results["neutral_pairs"], {SUPERSEDES: 1, CONFLICTING: 0})
        expected = {
            J50: (5, 3, 1, 1, 1, DEV_J50_PAIRS),
            J30: (6, 4, 1, 1, 2, DEV_J30_PAIRS),
            C80: (7, 4, 2, 1, 2, DEV_C80_PAIRS),
        }
        self.assertEqual(list(results["candidates"]), sorted(expected))
        for name, (flagged, found, false, neutral, non_restatement, pairs) in expected.items():
            with self.subTest(candidate=name):
                candidate = results["candidates"][name]
                self.assertEqual(
                    [candidate[key] for key in ("flagged", "found", "false", "neutral", "non_restatement_found")],
                    [flagged, found, false, neutral, non_restatement],
                )
                self.assertEqual(candidate["pairs"], pairs)
                self.assertIs(candidate["not_binding"]["binding"], False)
        self.assertEqual(
            results["candidates"][J50]["not_binding"]["per_100_pages"],
            {"flagged": 27.78, "found": 16.67, "false": 5.56, "neutral": 5.56},
        )
        self.assertEqual(results["stop_rule"]["outcome"], "go")
        self.assertEqual(results["stop_rule"]["line"], "Development stage: go")
        self.assertTrue(all(holds["meets"] for holds in results["stop_rule"]["candidates"].values()))
        self.assertEqual(results["selected"], J30)
        self.assertEqual(results["selected_line"], "Selected: jaccard-0.30")
        for key in ("verdict", "winner", "winner_line", "testability", "recall_by_pass", "post_hoc"):
            self.assertNotIn(key, results)
        self.assertEqual(set(timing), {"study", "set", "clock", "pages", "seconds"})
        self.assertEqual(timing["pages"], len(DEV_ROWS))

    def test_the_held_out_set_runs_the_selected_candidate_alone(self) -> None:
        results, timing, root = self.run_set(audit.HELD_OUT)
        expected_inputs = {rel: sha256_of(root / rel) for _, rel in audit.FREEZE_PINS}
        expected_inputs[audit.FREEZE_PATH] = sha256_of(root / audit.FREEZE_PATH)
        expected_inputs[audit.SCORER_SHA256_KEY] = sha256_of(Path(audit.__file__))
        self.assertEqual(results["inputs"], expected_inputs)
        self.assertEqual(results["pages"], len(held_rows()))
        self.assertEqual(results["too_short"], {"count": 0, "pages": []})
        self.assertEqual(results["true_pairs"], 8)
        self.assertEqual(results["neutral_pairs"], {SUPERSEDES: 0, CONFLICTING: 1})
        self.assertEqual(results["selected"], J30)
        self.assertEqual(list(results["candidates"]), [J30])
        candidate = results["candidates"][J30]
        self.assertEqual(
            [candidate[key] for key in ("flagged", "found", "false", "neutral", "non_restatement_found")],
            [10, 8, 1, 1, 5],
        )
        self.assertEqual(candidate["pairs"], held_pair_lines())
        self.assertEqual(
            results["testability"],
            {
                "redundant_pairs": 8,
                "non_restatement_redundant_pairs": 5,
                "min_true_pairs": True,
                "min_non_restatement_true_pairs": True,
                "testable": True,
            },
        )
        self.assertEqual(
            results["bar"],
            {"testable": True, "recall": True, "false_not_above_true": True, "non_restatement": True, "passes": True},
        )
        self.assertEqual(results["verdict"], "winner")
        self.assertEqual(results["winner"], J30)
        self.assertEqual(results["winner_line"], "Winner: jaccard-0.30")
        self.assertEqual(
            results["recall_by_pass"],
            {"binding": False, "grouping": {"true_pairs": 7, "found": 7}, "sweep": {"true_pairs": 1, "found": 1}},
        )
        for key in ("stop_rule", "selected_line", "post_hoc"):
            self.assertNotIn(key, results)
        self.assertEqual(set(timing), {"study", "set", "clock", "pages", "seconds", "synthetic"})
        self.assertEqual(set(timing["synthetic"]), {"pages", "seconds"})
        self.assertEqual(timing["synthetic"]["pages"], frozen_protocol()["time_bound"]["pages"])

    def test_a_dropped_sweep_freezes_with_null_pins_and_reads_the_grouping_labels_alone(self) -> None:
        results, _timing, _root = self.run_set(audit.HELD_OUT, sweep=False)
        self.assertNotIn(audit.SWEEP_LABELS_PATH, results["inputs"])
        self.assertEqual(results["true_pairs"], 7)
        self.assertEqual(results["candidates"][J30]["false"], 2)
        self.assertEqual(results["verdict"], "not testable")
        self.assertFalse(results["testability"]["min_true_pairs"])
        self.assertTrue(results["testability"]["min_non_restatement_true_pairs"])
        self.assertEqual(results["winner_line"], "Winner: none")
        self.assertEqual(results["recall_by_pass"]["sweep"], {"true_pairs": 0, "found": 0})

    def test_two_runs_write_the_same_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            write_study(root)
            for study_set in audit.SETS:
                outputs = []
                for name in ("first", "second"):
                    code, stderr = run(root, study_set, Path(tmp) / study_set / name)
                    self.assertEqual(code, 0, stderr)
                    outputs.append((Path(tmp) / study_set / name / f"{study_set}.json").read_bytes())
                with self.subTest(study_set=study_set):
                    self.assertEqual(outputs[0], outputs[1])
                    self.assertTrue(outputs[0].endswith(b"}\n"))
                    self.assertFalse(outputs[0].endswith(b"\n\n"))


# ── Refusals (FR-015) ─────────────────────────────────────────


class RefusalTest(unittest.TestCase):
    """A changed input, a missing freeze or a development result that does not allow the run is refused, naming the
    file and both values, and nothing is written."""

    def setUp(self) -> None:
        tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.root, self.out_dir = tmp / "repo", tmp / "results"

    def assert_refused(self, study_set: str, *names: str) -> None:
        code, stderr = run(self.root, study_set, self.out_dir)
        self.assertEqual(code, audit.REFUSED)
        self.assertFalse(self.out_dir.exists())
        for name in names:
            with self.subTest(name=name):
                self.assertIn(name, stderr)

    def test_a_changed_development_input(self) -> None:
        protocol = write_study(self.root)
        labels = self.root / audit.study_set(audit.DEVELOPMENT, protocol).labels
        expected = sha256_of(labels)
        labels.write_text(labels.read_text(encoding="utf-8") + " ", encoding="utf-8")
        self.assert_refused(audit.DEVELOPMENT, expected, sha256_of(labels))

    def test_a_changed_development_page(self) -> None:
        protocol = write_study(self.root)
        page = self.root / audit.study_set(audit.DEVELOPMENT, protocol).corpus_root / "r1/p1a.md"
        expected = sha256_of(page)
        page.write_text(page.read_text(encoding="utf-8") + "changed\n", encoding="utf-8")
        self.assert_refused(audit.DEVELOPMENT, "r1/p1a.md", expected, sha256_of(page))

    def test_a_changed_token_pattern(self) -> None:
        protocol = write_study(self.root)
        protocol["text_rule"]["token_pattern"] = "[a-z]+"
        write_json(self.root / audit.PROTOCOL_PATH, protocol)
        self.assert_refused(audit.DEVELOPMENT, "token_pattern", "[a-z]+", "[a-z0-9][a-z0-9-]*")

    def test_held_out_without_the_freeze(self) -> None:
        write_study(self.root, freeze=False)
        self.assert_refused(audit.HELD_OUT, audit.FREEZE_PATH)

    def test_held_out_with_a_changed_pinned_file(self) -> None:
        write_study(self.root)
        labels = self.root / audit.LABELS_PATH
        expected = sha256_of(labels)
        labels.write_text(labels.read_text(encoding="utf-8") + " ", encoding="utf-8")
        self.assert_refused(audit.HELD_OUT, "labels_sha256", expected, sha256_of(labels))

    def test_held_out_with_a_changed_page(self) -> None:
        write_study(self.root)
        page = self.root / audit.CORPUS_ROOT / "memkernel/mk-solo.md"
        expected = sha256_of(page)
        page.write_text("changed\n", encoding="utf-8")
        self.assert_refused(audit.HELD_OUT, "memkernel/mk-solo.md", expected, sha256_of(page))

    def test_held_out_after_a_stop(self) -> None:
        write_study(self.root, freeze=False)
        path = self.root / audit.DEVELOPMENT_RESULTS_PATH
        development = read_json(path)
        development["stop_rule"]["outcome"] = "stop"
        development["selected"] = None
        write_json(path, development)
        write_freeze(self.root)
        self.assert_refused(audit.HELD_OUT, "stop_rule outcome is stop", "selected is None")

    def test_held_out_without_a_development_result(self) -> None:
        write_study(self.root)
        (self.root / audit.DEVELOPMENT_RESULTS_PATH).unlink()
        self.assert_refused(audit.HELD_OUT, f"{audit.DEVELOPMENT_RESULTS_PATH} does not exist")

    def test_held_out_with_another_scorer(self) -> None:
        write_study(self.root, freeze=False)
        write_freeze(self.root, scorer_sha256="0" * 64)
        self.assert_refused(audit.HELD_OUT, audit.SCORER_PATH, "0" * 64, sha256_of(Path(audit.__file__)))

    def test_held_out_when_the_freeze_and_the_development_result_disagree_on_the_scorer(self) -> None:
        write_study(self.root, freeze=False)
        path = self.root / audit.DEVELOPMENT_RESULTS_PATH
        development = read_json(path)
        development[audit.INPUTS_KEY][audit.SCORER_SHA256_KEY] = "1" * 64
        write_json(path, development)
        write_freeze(self.root, scorer_sha256=sha256_of(Path(audit.__file__)))
        self.assert_refused(
            audit.HELD_OUT, f"{audit.DEVELOPMENT_RESULTS_PATH} {audit.INPUTS_KEY}.{audit.SCORER_SHA256_KEY} {'1' * 64}"
        )

    def test_held_out_with_a_null_sweep_pin_and_the_file_present(self) -> None:
        write_study(self.root, freeze=False)
        write_freeze(self.root, sweep_labels_sha256=None)
        self.assert_refused(audit.HELD_OUT, f"{audit.SWEEP_LABELS_PATH} exists")


# ── The repository, and the parser ────────────────────────────


class RepositoryUnchangedTest(unittest.TestCase):
    """A run on the study's own inputs with ``--out-dir`` elsewhere leaves ``eval/`` as it was; nothing is read back."""

    def test_eval_is_unchanged_by_a_run_elsewhere(self) -> None:
        before = snapshot(EVAL_DIR)
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "results"
            code, stderr = run(None, audit.DEVELOPMENT, out_dir)
            self.assertEqual(code, 0, stderr)
            written = sorted(path.name for path in out_dir.iterdir())
        self.assertEqual(snapshot(EVAL_DIR), before)
        self.assertEqual(written, sorted([f"{audit.DEVELOPMENT}.json", f"{audit.DEVELOPMENT}-timing.json"]))


class HelpTest(unittest.TestCase):
    def test_help_exits_zero(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(audit.main(["--help"]), 0)


if __name__ == "__main__":
    unittest.main()
