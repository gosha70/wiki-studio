# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
"""The near-copy study's scorer: shared word triples on one set (issue 121, FR-015, FR-016).

``python -m eval.near_copy.audit --set {development,held-out} [--out-dir DIR]`` first checks the set's frozen inputs
and writes nothing, exiting 1 with the file and both values, on any difference. Both sets: ``_TOKEN_RE.pattern`` must
equal ``protocol.json``'s ``token_pattern`` and w its ``shingle_size``. ``development``: every ``development.inputs``
hash and every page of cycle 10's corpus against its ``corpus.json`` entry. ``held-out``: ``held-out/freeze.json``
must exist, every file it pins must hash to its value (a null sweep pin means the file is absent), every page must
match its ``corpus.json`` entry, the committed ``results/development.json`` must say ``go`` and name a selected
candidate, and this file's own bytes must hash to ``freeze.json``'s ``scorer_sha256``, which must equal the one
``development.json`` recorded. So no candidate runs on the held-out set before the freeze, and only the selected one
runs on it, with the bytes that made the selection.

The rule is ``protocol.json``'s: :func:`page_text` (FR-003's text), :func:`triples` (its distinct word triples),
:func:`flagged` (FR-004's candidates, the guard and the same page type), counting with neutral pairs apart
(:func:`candidate_counts`, FR-005, through cycle 12's imported label, restatement and scope helpers),
:func:`development_outcome` (FR-006's stop and selection rules) and :func:`bar_and_verdict` (FR-007's testability
rules, bar, verdict and winner line, on the selected candidate only).

Two files are written under ``--out-dir`` (default ``eval/near_copy/results/``): ``<set>.json``, the same bytes on
every run, recording ``inputs.scorer_sha256``, this file's sha256 read at run time; and ``<set>-timing.json``, the
wall seconds of the pass and, for the held-out set, of the selected candidate's pass over FR-010's synthetic wiki.
The script runs no git, calls no model, opens no network connection, uses no FTS5, reads only files under the
repository and writes only ``--out-dir``.
"""

from __future__ import annotations

import argparse
import re
import sys
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from eval.duplicate_audit.audit import (
    Page,
    StudySet,
    bar_conditions,
    check_pages,
    is_restatement,
    load_json,
    pair_labels,
    pair_scope,
    render,
    sha256_of,
    synthetic_pages,
)
from eval.similar.rank import slug_paths
from wiki_studio.conflicts import _body_lines
from wiki_studio.review import frontmatter_value
from wiki_studio.wiki_state import _TOKEN_RE

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence

REPO_ROOT = Path(__file__).resolve().parents[2]
SCORER_FILE = Path(__file__).resolve()
DEFAULT_OUT_DIR = REPO_ROOT / "eval" / "near_copy" / "results"

# The study's files, relative to the repository root.
STUDY_DIR = "eval/near_copy"
SCORER_PATH = f"{STUDY_DIR}/audit.py"
PROTOCOL_PATH = f"{STUDY_DIR}/protocol.json"
DEVELOPMENT_RESULTS_PATH = f"{STUDY_DIR}/results/development.json"
HELD_OUT_DIR = f"{STUDY_DIR}/held-out"
FREEZE_PATH = f"{HELD_OUT_DIR}/freeze.json"
CORPUS_JSON_PATH = f"{HELD_OUT_DIR}/corpus.json"
CORPUS_ROOT = f"{HELD_OUT_DIR}/corpus"
LABELS_PATH = f"{HELD_OUT_DIR}/labels.json"
SWEEP_PATH = f"{HELD_OUT_DIR}/sweep.json"
SWEEP_LABELS_PATH = f"{HELD_OUT_DIR}/sweep-labels.json"
REVIEW_SAMPLE_PATH = f"{HELD_OUT_DIR}/review-sample.json"

DEVELOPMENT = "development"
HELD_OUT = "held-out"
SETS = (DEVELOPMENT, HELD_OUT)
RESULTS_SUFFIX = ".json"
TIMING_SUFFIX = "-timing.json"

# freeze.json keys and the file each pins (FR-033); the sweep pins are null when trigger 2 dropped the sweep.
FREEZE_PINS = (
    ("protocol_sha256", PROTOCOL_PATH),
    ("corpus_sha256", CORPUS_JSON_PATH),
    ("labels_sha256", LABELS_PATH),
    ("sweep_sha256", SWEEP_PATH),
    ("sweep_labels_sha256", SWEEP_LABELS_PATH),
    ("review_sample_sha256", REVIEW_SAMPLE_PATH),
    ("development_results_sha256", DEVELOPMENT_RESULTS_PATH),
)
OPTIONAL_PINS = frozenset({"sweep_sha256", "sweep_labels_sha256"})
SCORER_SHA256_KEY = "scorer_sha256"

STUDY = "issue 121 near-copy study: shared word triples on one set"
TIMING_STUDY = "issue 121 near-copy study: the wall seconds of each pass"
CLOCK = "time.perf_counter"
SECONDS_DIGITS = 6
PER_100_DIGITS = 2
PER_100 = 100

# The text rule (FR-003): w, the title key, and an ATX heading line.
SHINGLE_SIZE = 3
TITLE_KEY = "title"
PAGE_TYPE_KEY = "page_type"
_HEADING_LINE = re.compile(r" {0,3}#{1,6}(?:[ \t]|$)")

# The two measures a candidate may name (FR-004).
JACCARD = "jaccard"
CONTAINMENT = "containment"
MEASURES = (JACCARD, CONTAINMENT)

# corpus.json, labels and development.json keys.
PAGES_KEY = "pages"
PAGE_KEY = "page"
PAIRS_KEY = "pairs"
CROSS_PAIRS_KEY = "cross_pairs"
INPUTS_KEY = "inputs"
STOP_RULE_KEY = "stop_rule"
OUTCOME_KEY = "outcome"
SELECTED_KEY = "selected"
CANDIDATE_PLACEHOLDER = "<candidate>"
GO = "go"
STOP = "stop"

# The label of a pair the labels do not list, and the labelling passes (FR-009).
UNRELATED = "unrelated"
GROUPING = "grouping"
SWEEP = "sweep"
PASSES = (GROUPING, SWEEP)

# A pair that meets no restatement rule, and the scopes, in the order the results list them.
NOT_RESTATEMENT = "-"
RESTATEMENT_RULES = ("a", "b", "c")
PAIR_SCOPES = ("one-feature", "within-repository", "cross-repository")

MISSING = "missing"
NONE = "none"
REFUSED = 1

Triple = tuple[str, str, str]


@dataclass(frozen=True)
class Candidate:
    """One frozen candidate: its measure, its floor as a fraction, and the guard every candidate shares."""

    name: str
    measure: str
    floor_numerator: int
    floor_denominator: int
    min_shared: int

    def flags(self, shared: int, union: int, smaller: int) -> bool:
        """``s >= min_shared`` and ``floor_denominator * s >= floor_numerator * (u or m)``."""
        if shared < self.min_shared:
            return False
        base = union if self.measure == JACCARD else smaller
        return self.floor_denominator * shared >= self.floor_numerator * base


@dataclass(frozen=True)
class FlaggedPair:
    """One flagged pair: s, u and m, its label, its scope and the restatement rule it meets."""

    first: str
    second: str
    shared: int
    union: int
    smaller: int
    label: str
    scope: str
    rule: str | None

    def line(self) -> str:
        return (
            f"{self.first} {self.second} {self.shared}/{self.union}/{self.smaller} {self.label} {self.scope} "
            f"{self.rule or NOT_RESTATEMENT}"
        )


# ── The text rule and the triple set (FR-003) ─────────────────


def page_text(text: str) -> str:
    """The title (empty when absent), one newline, then the body after the frontmatter without heading lines."""
    title = frontmatter_value(text, TITLE_KEY) or ""
    body = [line for _, line in _body_lines(text) if _HEADING_LINE.match(line) is None]
    return "\n".join([title, *body])


def tokens(text: str) -> list[str]:
    """``_TOKEN_RE.findall`` over the page's lowercased text, in order, no stop word dropped."""
    found: list[str] = _TOKEN_RE.findall(page_text(text).lower())
    return found


def triples(text: str) -> frozenset[Triple]:
    """The distinct word triples of the page's token list; empty under 3 tokens."""
    words = tokens(text)
    return frozenset(zip(words, words[1:], words[2:], strict=False))


def candidates_of(protocol: Mapping[str, Any]) -> list[Candidate]:
    """The candidates in ``protocol.json``'s order, each with the shared guard."""
    candidates: list[Candidate] = []
    for entry in protocol["candidates"]:
        measure = str(entry["measure"])
        if measure not in MEASURES:
            raise ValueError(f"{PROTOCOL_PATH} candidate {entry['name']} has an unknown measure {measure}")
        candidates.append(
            Candidate(
                str(entry["name"]),
                measure,
                int(entry["floor_numerator"]),
                int(entry["floor_denominator"]),
                int(protocol["min_shared"]),
            )
        )
    return candidates


def flagged(
    sets: Mapping[str, frozenset[Triple]], page_types: Mapping[str, str | None], candidate: Candidate
) -> list[tuple[str, str, int, int, int]]:
    """Every pair the candidate flags, sorted: (a, b, s, u, m), a < b.

    Only pages that carry the same page type and at least one triple are
    compared; s is the shared triples, u the union and m the smaller set.
    """
    by_type: dict[str, list[str]] = {}
    for key in sorted(sets):
        page_type = page_types.get(key)
        if page_type is not None and sets[key]:
            by_type.setdefault(page_type, []).append(key)
    pairs: list[tuple[str, str, int, int, int]] = []
    for keys in by_type.values():
        for index, first in enumerate(keys):
            first_set = sets[first]
            for second in keys[index + 1 :]:
                second_set = sets[second]
                shared = len(first_set & second_set)
                union = len(first_set) + len(second_set) - shared
                smaller = min(len(first_set), len(second_set))
                if candidate.flags(shared, union, smaller):
                    pairs.append((first, second, shared, union, smaller))
    return sorted(pairs)


# ── Reading and checking the inputs (FR-015) ──────────────────


def _sha256_or_missing(path: Path) -> str:
    try:
        return sha256_of(path)
    except OSError:
        return MISSING


def _mismatch(rel: str, actual: str, source: str, expected: str) -> str:
    return f"{rel} sha256 {actual} does not match {source} {expected}"


def study_set(name: str, protocol: Mapping[str, Any]) -> StudySet:
    """The set's paths: cycle 10's corpus for ``development`` (from ``protocol.json``), ``held-out/`` otherwise."""
    if name == DEVELOPMENT:
        development = protocol[DEVELOPMENT]
        pages = development["corpus_pages"]
        return StudySet(name, str(pages["corpus_json"]), str(pages["root"]), str(development["labels"]))
    return StudySet(name, CORPUS_JSON_PATH, CORPUS_ROOT, LABELS_PATH)


def check_text_rule(protocol: Mapping[str, Any]) -> list[str]:
    """A message when the package tokeniser or w is not what ``protocol.json`` records; empty when they are."""
    rule = protocol["text_rule"]
    problems: list[str] = []
    if _TOKEN_RE.pattern != str(rule["token_pattern"]):
        problems.append(
            f"wiki_studio.wiki_state._TOKEN_RE pattern {_TOKEN_RE.pattern} does not match "
            f"{PROTOCOL_PATH} token_pattern {rule['token_pattern']}"
        )
    if int(rule["shingle_size"]) != SHINGLE_SIZE:
        problems.append(
            f"{SCORER_PATH} w {SHINGLE_SIZE} does not match {PROTOCOL_PATH} shingle_size {rule['shingle_size']}"
        )
    return problems


def check_development(root: Path, protocol: Mapping[str, Any], chosen: StudySet) -> list[str]:
    """Every ``development.inputs`` hash and every page; empty when frozen."""
    problems: list[str] = []
    for entry in protocol[DEVELOPMENT]["inputs"]:
        rel, expected = str(entry["path"]), str(entry["sha256"])
        actual = _sha256_or_missing(root / rel)
        if actual != expected:
            problems.append(_mismatch(rel, actual, PROTOCOL_PATH, expected))
    return problems + check_pages(root, chosen)


def check_development_results(root: Path, protocol: Mapping[str, Any], freeze: Mapping[str, Any]) -> list[str]:
    """``development.json`` says ``go``, names a candidate, and recorded the scorer bytes ``freeze.json`` pins."""
    path = root / DEVELOPMENT_RESULTS_PATH
    if not path.is_file():
        return [f"{DEVELOPMENT_RESULTS_PATH} does not exist: no candidate has been selected"]
    development = load_json(path)
    problems: list[str] = []
    stop_rule = development.get(STOP_RULE_KEY)
    outcome = stop_rule.get(OUTCOME_KEY) if isinstance(stop_rule, dict) else None
    if outcome != GO:
        problems.append(f"{DEVELOPMENT_RESULTS_PATH} stop_rule outcome is {outcome}, not {GO}: the bet stopped")
    selected = development.get(SELECTED_KEY)
    if selected not in [candidate.name for candidate in candidates_of(protocol)]:
        problems.append(f"{DEVELOPMENT_RESULTS_PATH} selected is {selected}, not a candidate of {PROTOCOL_PATH}")
    own, frozen = sha256_of(SCORER_FILE), freeze.get(SCORER_SHA256_KEY)
    inputs = development.get(INPUTS_KEY)
    recorded = inputs.get(SCORER_SHA256_KEY) if isinstance(inputs, dict) else None
    if own != frozen:
        problems.append(_mismatch(SCORER_PATH, own, f"{FREEZE_PATH} {SCORER_SHA256_KEY}", str(frozen)))
    if frozen != recorded:
        problems.append(
            f"{FREEZE_PATH} {SCORER_SHA256_KEY} {frozen} does not match "
            f"{DEVELOPMENT_RESULTS_PATH} {INPUTS_KEY}.{SCORER_SHA256_KEY} {recorded}"
        )
    return problems


def check_held_out(root: Path, protocol: Mapping[str, Any], chosen: StudySet) -> list[str]:
    """``freeze.json`` present, every file it pins at its value, every page, the development results and the scorer."""
    freeze_file = root / FREEZE_PATH
    if not freeze_file.is_file():
        return [f"{FREEZE_PATH} does not exist: no candidate runs on the held-out set before the freeze"]
    freeze = load_json(freeze_file)
    problems: list[str] = []
    for key, rel in FREEZE_PINS:
        expected = freeze[key]
        if expected is None and key in OPTIONAL_PINS:
            if (root / rel).exists():
                problems.append(f"{rel} exists but {FREEZE_PATH} {key} is null")
            continue
        actual = _sha256_or_missing(root / rel)
        if actual != str(expected):
            problems.append(_mismatch(rel, actual, f"{FREEZE_PATH} {key}", str(expected)))
    if (root / chosen.corpus_json).is_file():
        problems += check_pages(root, chosen)
    return problems + check_development_results(root, protocol, freeze)


def check_inputs(root: Path, protocol: Mapping[str, Any], chosen: StudySet) -> list[str]:
    """Every check of the chosen set and the text rule; empty when the run may go ahead."""
    if chosen.name == DEVELOPMENT:
        return check_text_rule(protocol) + check_development(root, protocol, chosen)
    return check_text_rule(protocol) + check_held_out(root, protocol, chosen)


def checked_hashes(root: Path, protocol: Mapping[str, Any], chosen: StudySet) -> dict[str, str]:
    """The hashes the run was checked against, ``protocol.json``'s own, and ``scorer_sha256`` read at run time."""
    if chosen.name == DEVELOPMENT:
        inputs = {str(entry["path"]): str(entry["sha256"]) for entry in protocol[DEVELOPMENT]["inputs"]}
    else:
        freeze = load_json(root / FREEZE_PATH)
        inputs = {rel: sha256_of(root / rel) for key, rel in FREEZE_PINS if freeze[key] is not None}
        inputs[FREEZE_PATH] = sha256_of(root / FREEZE_PATH)
    inputs[PROTOCOL_PATH] = sha256_of(root / PROTOCOL_PATH)
    inputs[SCORER_SHA256_KEY] = sha256_of(SCORER_FILE)
    return inputs


# ── Labels, counting, the stop rule, selection and the bar (FR-005 to FR-007) ──


def dispositions(protocol: Mapping[str, Any]) -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
    """The true, neutral and false dispositions, as ``protocol.json`` lists them."""
    recorded = protocol["dispositions"]
    return tuple(recorded["true"]), tuple(recorded["neutral"]), tuple(recorded["false"])


def set_labels(
    root: Path, chosen: StudySet, protocol: Mapping[str, Any]
) -> tuple[dict[frozenset[str], str], dict[frozenset[str], str]]:
    """Every labelled pair with its disposition, and the labelling pass that labelled it.

    The held-out set adds ``sweep-labels.json``'s pairs when it exists; a pair
    both files label, or a disposition outside the six, is refused.
    """
    labels = pair_labels(load_json(root / chosen.labels))
    passes = dict.fromkeys(labels, GROUPING)
    if chosen.name == HELD_OUT and (root / SWEEP_LABELS_PATH).is_file():
        swept = pair_labels({PAIRS_KEY: load_json(root / SWEEP_LABELS_PATH)[PAIRS_KEY], CROSS_PAIRS_KEY: []})
        both = sorted(" ".join(sorted(pair)) for pair in swept if pair in labels)
        if both:
            raise ValueError(f"{SWEEP_LABELS_PATH} labels pairs {LABELS_PATH} already labels: {', '.join(both)}")
        labels.update(swept)
        passes.update(dict.fromkeys(swept, SWEEP))
    known = {label for group in dispositions(protocol) for label in group}
    unknown = sorted({label for label in labels.values() if label not in known})
    if unknown:
        raise ValueError(f"{chosen.labels} holds dispositions outside {PROTOCOL_PATH}'s: {', '.join(unknown)}")
    return labels, passes


def _per_100(count: int, pages: int) -> float:
    return round(count * PER_100 / pages, PER_100_DIGITS) if pages else 0.0


def _by_rule(pairs: Sequence[FlaggedPair]) -> dict[str, int]:
    counts = Counter(pair.rule or NOT_RESTATEMENT for pair in pairs)
    return {rule: counts.get(rule, 0) for rule in (*RESTATEMENT_RULES, NOT_RESTATEMENT)}


def _tally(pairs: Sequence[FlaggedPair], names: Sequence[str]) -> dict[str, int]:
    counts = Counter(pair.label for pair in pairs)
    return {name: counts.get(name, 0) for name in names}


def candidate_counts(
    name: str,
    pairs: Sequence[tuple[str, str, int, int, int]],
    labels: Mapping[frozenset[str], str],
    entries: Mapping[str, Mapping[str, Any]],
    protocol: Mapping[str, Any],
    pages: int,
) -> dict[str, Any]:
    """One candidate's counts, neutral pairs apart, its pair lines, and the readings that are not binding."""
    true, neutral, false = dispositions(protocol)
    described: list[FlaggedPair] = []
    for first, second, shared, union, smaller in pairs:
        rule = is_restatement(entries[first], entries[second])
        scope = pair_scope(entries[first], entries[second], rule)
        label = labels.get(frozenset((first, second)), UNRELATED)
        described.append(FlaggedPair(first, second, shared, union, smaller, label, scope, rule))
    found = [pair for pair in described if pair.label in true]
    neutral_pairs = [pair for pair in described if pair.label in neutral]
    false_pairs = [pair for pair in described if pair.label not in true and pair.label not in neutral]
    scopes = Counter(pair.scope for pair in described)
    return {
        "candidate": name,
        "flagged": len(described),
        "found": len(found),
        "false": len(false_pairs),
        "neutral": len(neutral_pairs),
        "non_restatement_found": sum(1 for pair in found if pair.rule is None),
        "pairs": sorted(pair.line() for pair in described),
        "not_binding": {
            "binding": False,
            "per_100_pages": {
                "flagged": _per_100(len(described), pages),
                "found": _per_100(len(found), pages),
                "false": _per_100(len(false_pairs), pages),
                "neutral": _per_100(len(neutral_pairs), pages),
            },
            "false_by_disposition": _tally(false_pairs, false),
            "neutral_by_disposition": _tally(neutral_pairs, neutral),
            "by_scope": {scope: scopes.get(scope, 0) for scope in PAIR_SCOPES},
            "flagged_by_restatement": _by_rule(described),
            "found_by_restatement": _by_rule(found),
        },
    }


def development_outcome(results: Mapping[str, Mapping[str, Any]], protocol: Mapping[str, Any]) -> dict[str, Any]:
    """FR-006: each candidate's stop rule, ``go`` or ``stop`` with its line, and the selected candidate with its line.

    A candidate meets the stop rule with ``found >= min_found`` and
    ``false <= found``. Among those that meet it: the most found, then the
    fewest false pairs, then the first in ``protocol.json``'s order.
    """
    development = protocol[DEVELOPMENT]
    min_found = int(development["stop_rule"]["min_found"])
    per_candidate: dict[str, dict[str, bool]] = {}
    meeting: list[tuple[int, int, int, str]] = []
    for order, candidate in enumerate(candidates_of(protocol)):
        if candidate.name not in results:
            continue
        found, false = int(results[candidate.name]["found"]), int(results[candidate.name]["false"])
        holds = {"found_at_least_min_found": found >= min_found, "false_not_above_found": false <= found}
        per_candidate[candidate.name] = {**holds, "meets": all(holds.values())}
        if all(holds.values()):
            meeting.append((-found, false, order, candidate.name))
    outcome = GO if meeting else STOP
    selected = min(meeting)[3] if meeting else None
    selected_line = (
        None if selected is None else str(development["selected_line"]).replace(CANDIDATE_PLACEHOLDER, selected)
    )
    return {
        STOP_RULE_KEY: {
            "candidates": per_candidate,
            OUTCOME_KEY: outcome,
            "line": str(development["stage_lines"][outcome]),
        },
        SELECTED_KEY: selected,
        "selected_line": selected_line,
    }


def bar_and_verdict(
    counts: Mapping[str, Any],
    labels: Mapping[frozenset[str], str],
    entries: Mapping[str, Mapping[str, Any]],
    protocol: Mapping[str, Any],
) -> dict[str, Any]:
    """FR-007 for the selected candidate's counts: both testability rules, the bar, the verdict and the winner line."""
    true, _, _ = dispositions(protocol)
    redundant = [sorted(pair) for pair, label in labels.items() if label in true and len(pair) == 2]
    non_restatement = sum(1 for first, second in redundant if is_restatement(entries[first], entries[second]) is None)
    rule = protocol["testability"]
    min_true = len(redundant) >= int(rule["min_true_pairs"])
    min_non_restatement = non_restatement >= int(rule["min_non_restatement_true_pairs"])
    found, false = int(counts["found"]), int(counts["false"])
    bar = bar_conditions(
        {"found": found, "true": found, "false": false, "non_restatement_found": int(counts["non_restatement_found"])},
        len(redundant),
        protocol["bar"],
    )
    winner_verdict, no_candidate, not_testable = (str(verdict) for verdict in protocol["verdicts"])
    if not (min_true and min_non_restatement):
        verdict = not_testable
    elif bar["passes"]:
        verdict = winner_verdict
    else:
        verdict = no_candidate
    winner = str(counts["candidate"]) if verdict == winner_verdict else NONE
    return {
        "testability": {
            "redundant_pairs": len(redundant),
            "non_restatement_redundant_pairs": non_restatement,
            "min_true_pairs": min_true,
            "min_non_restatement_true_pairs": min_non_restatement,
            "testable": min_true and min_non_restatement,
        },
        "bar": bar,
        "verdict": verdict,
        "winner": winner,
        "winner_line": str(protocol["winner_lines"][winner]),
    }


def recall_by_pass(
    pairs: Sequence[tuple[str, str, int, int, int]],
    labels: Mapping[frozenset[str], str],
    passes: Mapping[frozenset[str], str],
    true: Sequence[str],
) -> dict[str, Any]:
    """Per labelling pass, its true pairs and how many of them the candidate flagged (not binding)."""
    flagged_pairs = {frozenset((first, second)) for first, second, *_ in pairs}
    reading: dict[str, Any] = {"binding": False}
    for name in PASSES:
        redundant = [pair for pair, label in labels.items() if label in true and passes[pair] == name]
        reading[name] = {"true_pairs": len(redundant), "found": sum(1 for pair in redundant if pair in flagged_pairs)}
    return reading


# ── The audit ─────────────────────────────────────────────────


def load_pages(root: Path, chosen: StudySet, entries: Sequence[Mapping[str, Any]]) -> list[Page]:
    """Every page in ``corpus.json`` order, keyed by its corpus path, at its title-slug path."""
    paths = slug_paths(entries)
    pages: list[Page] = []
    for entry in entries:
        key = str(entry[PAGE_KEY])
        text = (root / chosen.corpus_root / key).read_text(encoding="utf-8")
        pages.append(Page(key, paths[key], text, frontmatter_value(text, PAGE_TYPE_KEY)))
    return pages


def page_sets(pages: Sequence[Page]) -> tuple[dict[str, frozenset[Triple]], dict[str, str | None]]:
    """Each page's triple set, built once, and its page type."""
    return {page.key: triples(page.text) for page in pages}, {page.key: page.page_type for page in pages}


def _timed(action: Callable[[], object]) -> float:
    start = time.perf_counter()
    action()
    return round(time.perf_counter() - start, SECONDS_DIGITS)


def audit(root: Path, protocol: Mapping[str, Any], chosen: StudySet) -> tuple[dict[str, Any], dict[str, Any]]:
    """The results and timing documents for the chosen set, its inputs already checked."""
    entries = load_json(root / chosen.corpus_json)[PAGES_KEY]
    by_key = {str(entry[PAGE_KEY]): entry for entry in entries}
    pages = load_pages(root, chosen, entries)
    labels, passes = set_labels(root, chosen, protocol)
    true, neutral, _ = dispositions(protocol)
    candidates = candidates_of(protocol)
    if chosen.name == HELD_OUT:
        selected = load_json(root / DEVELOPMENT_RESULTS_PATH)[SELECTED_KEY]
        candidates = [candidate for candidate in candidates if candidate.name == selected]

    flags: dict[str, list[tuple[str, str, int, int, int]]] = {}
    sets: dict[str, frozenset[Triple]] = {}

    def score() -> None:
        built, page_types = page_sets(pages)
        sets.update(built)
        flags.update({candidate.name: flagged(built, page_types, candidate) for candidate in candidates})

    seconds = _timed(score)
    results = {
        candidate.name: candidate_counts(candidate.name, flags[candidate.name], labels, by_key, protocol, len(pages))
        for candidate in candidates
    }
    too_short = sorted(key for key, triple_set in sets.items() if not triple_set)
    label_counts = Counter(labels.values())
    document: dict[str, Any] = {
        "study": STUDY,
        "set": chosen.name,
        INPUTS_KEY: checked_hashes(root, protocol, chosen),
        "text_rule": {"token_pattern": _TOKEN_RE.pattern, "shingle_size": SHINGLE_SIZE},
        "pages": len(pages),
        "too_short": {"count": len(too_short), "pages": too_short},
        "true_pairs": sum(label_counts.get(label, 0) for label in true),
        "neutral_pairs": {label: label_counts.get(label, 0) for label in neutral},
        "candidates": results,
    }
    timing: dict[str, Any] = {
        "study": TIMING_STUDY,
        "set": chosen.name,
        "clock": CLOCK,
        "pages": len(pages),
        "seconds": seconds,
    }

    if chosen.name == DEVELOPMENT:
        document.update(development_outcome(results, protocol))
        return document, timing

    candidate = candidates[0]
    document[SELECTED_KEY] = candidate.name
    document.update(bar_and_verdict(results[candidate.name], labels, by_key, protocol))
    document["recall_by_pass"] = recall_by_pass(flags[candidate.name], labels, passes, true)
    synthetic = synthetic_pages(pages, int(protocol["time_bound"]["pages"]))
    synthetic_seconds = _timed(lambda: flagged(*page_sets(synthetic), candidate))
    timing["synthetic"] = {"pages": len(synthetic), "seconds": synthetic_seconds}
    return document, timing


def run(root: Path, name: str, out_dir: Path) -> int:
    """Check, score and write both files; 1, writing nothing, when an input does not match its pin."""
    try:
        protocol = load_json(root / PROTOCOL_PATH)
        chosen = study_set(name, protocol)
        problems = check_inputs(root, protocol, chosen)
        if problems:
            sys.stderr.write("".join(f"{problem}\n" for problem in problems))
            sys.stderr.write("the inputs are not the frozen inputs, so nothing was scored and nothing was written\n")
            return REFUSED
        document, timing = audit(root, protocol, chosen)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        sys.stderr.write(f"{type(exc).__name__}: {exc}; nothing was written\n")
        return REFUSED
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{name}{RESULTS_SUFFIX}").write_bytes(render(document))
    (out_dir / f"{name}{TIMING_SUFFIX}").write_bytes(render(timing))
    if name == DEVELOPMENT:
        lines = [document[STOP_RULE_KEY]["line"], document["selected_line"]]
    else:
        lines = [document["winner_line"]]
    sys.stdout.write("".join(f"{line}\n" for line in lines if line) + f"written to {out_dir}\n")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m eval.near_copy.audit",
        description="Run the frozen near-copy protocol once on one set (issue 121).",
    )
    parser.add_argument(
        "--set",
        dest="study_set",
        choices=SETS,
        required=True,
        help="the development set (cycle 10's frozen corpus) or the held-out set (only after its freeze, with go)",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help=f"where both result files are written (default: {DEFAULT_OUT_DIR.relative_to(REPO_ROOT)})",
    )
    return parser


def main(argv: Sequence[str] | None = None, *, root: Path | None = None) -> int:
    """Parse ``argv`` and run against ``root`` (default: this repository)."""
    try:
        args = build_parser().parse_args(list(argv) if argv is not None else None)
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 1
    return run(REPO_ROOT if root is None else root, args.study_set, args.out_dir)


if __name__ == "__main__":
    sys.exit(main())
