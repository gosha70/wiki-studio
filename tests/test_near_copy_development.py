# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
"""US3: the near-copy study's development stage, committed and reported (issue 121, FR-019, FR-020).

The scorer, rerun on the development set into a temporary directory, writes a ``development.json`` equal to the
committed one byte for byte and leaves ``eval/`` unchanged; that is a reproduction of the committed bytes, not a
reading. ``development-timing.json`` has its keys (its values are never compared with a rerun's). ``report.md`` holds
exactly one development stage line, equal to ``development.json``'s outcome; with ``go`` exactly one ``Selected:``
line equal to ``selected``, with ``stop`` none; its tables, the flagged pairs and the set's counts state the committed
numbers; the caveat and the leakage are the protocol's; every ``python -m eval.near_copy.…`` line in the report parses
with the script's parser.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import re
import shlex
import tempfile
import unittest
from pathlib import Path
from typing import Any, ClassVar

from eval.near_copy import audit

REPO_ROOT = Path(__file__).resolve().parents[1]
EVAL_DIR = REPO_ROOT / "eval"
STUDY_DIR = REPO_ROOT / audit.STUDY_DIR
RESULTS_DIR = STUDY_DIR / "results"
REPORT = STUDY_DIR / "report.md"
CACHE_DIR_NAME = "__pycache__"
RESULTS_NAME = f"{audit.DEVELOPMENT}{audit.RESULTS_SUFFIX}"
TIMING_NAME = f"{audit.DEVELOPMENT}{audit.TIMING_SUFFIX}"

STAGE_PREFIX = "Development stage: "
COMMAND_RE = re.compile(r"python -m (eval\.near_copy\.\w+)([^`\n]*)")
SCRIPTS = {"eval.near_copy.audit": audit}
TIMING_KEYS = {"clock", "pages", "seconds", "set", "study"}
PER_100_KEYS = ("flagged", "found", "false", "neutral")
PER_100_FORMAT = "{:.2f}"
STOP_RULE_KEYS = ("found_at_least_min_found", "false_not_above_found", "meets")
YES, NO = "yes", "no"
HELD_OUT_NOT_RUN = "The held-out stage has not run"
STOP_SENTENCES = ("the bet stops here (trigger 0)", "no held-out set is built", "issue 121 stays open")


def load_json(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot_tree(root: Path) -> dict[str, str]:
    """Every file under ``root`` with its sha256, keyed by POSIX relative path (bytecode excluded)."""
    return {
        path.relative_to(root).as_posix(): sha256_of(path)
        for path in sorted(root.rglob("*"))
        if path.is_file() and CACHE_DIR_NAME not in path.parts
    }


def flat(text: str) -> str:
    """The text on one line with single spaces and no backticks, so wrapped prose compares with a JSON string."""
    return " ".join(text.replace("`", "").split())


def row(*cells: object) -> str:
    return "| " + " | ".join(str(cell) for cell in cells) + " |"


def code(text: str) -> str:
    return f"`{text}`"


def candidate_row(name: str, counts: dict[str, Any], n: int, false_dispositions: list[str], too_short: int) -> str:
    """The development table's row for one candidate, from ``development.json``'s counts."""
    readings = counts["not_binding"]
    return row(
        code(name),
        counts["flagged"],
        f"{counts['found']} of {n}",
        counts["false"],
        counts["neutral"],
        *(readings["false_by_disposition"][label] for label in false_dispositions),
        *(PER_100_FORMAT.format(readings["per_100_pages"][key]) for key in PER_100_KEYS),
        too_short,
    )


def stop_rule_row(name: str, counts: dict[str, Any], holds: dict[str, bool]) -> str:
    return row(code(name), counts["found"], counts["false"], *(YES if holds[key] else NO for key in STOP_RULE_KEYS))


def assert_timing_keys(case: unittest.TestCase, timing: dict[str, Any], results: dict[str, Any]) -> None:
    """``development-timing.json``'s keys and page count; its wall seconds are never compared with a rerun's."""
    case.assertEqual(set(timing), TIMING_KEYS)
    case.assertEqual(timing["set"], audit.DEVELOPMENT)
    case.assertEqual(timing["pages"], results["pages"])
    case.assertIsInstance(timing["seconds"], float)


class CommittedDevelopmentAndReportTest(unittest.TestCase):
    """The committed development files and the report agree; nothing here scores (FR-019, FR-020)."""

    committed: ClassVar[dict[str, Any]]
    timing: ClassVar[dict[str, Any]]
    protocol: ClassVar[dict[str, Any]]
    text: ClassVar[str]
    lines: ClassVar[list[str]]

    @classmethod
    def setUpClass(cls) -> None:
        cls.committed = load_json(RESULTS_DIR / RESULTS_NAME)
        cls.timing = load_json(RESULTS_DIR / TIMING_NAME)
        cls.protocol = load_json(REPO_ROOT / audit.PROTOCOL_PATH)
        cls.text = REPORT.read_text(encoding="utf-8")
        cls.lines = cls.text.splitlines()

    def test_the_report_has_exactly_one_stage_line_equal_to_the_outcome(self) -> None:
        stage_lines = [line for line in self.lines if line.startswith(STAGE_PREFIX)]
        stop_rule = self.committed["stop_rule"]
        expected = self.protocol[audit.DEVELOPMENT]["stage_lines"][stop_rule["outcome"]]
        self.assertEqual(stage_lines, [expected])
        self.assertEqual(stop_rule["line"], expected)

    def test_the_selected_line_appears_once_with_go_and_never_with_stop(self) -> None:
        template = str(self.protocol[audit.DEVELOPMENT]["selected_line"])
        prefix = template.split(audit.CANDIDATE_PLACEHOLDER, 1)[0]
        selected_lines = [line for line in self.lines if line.startswith(prefix)]
        if self.committed["stop_rule"]["outcome"] == audit.GO:
            expected = template.replace(audit.CANDIDATE_PLACEHOLDER, self.committed["selected"])
            self.assertEqual(self.committed["selected_line"], expected)
            self.assertEqual(selected_lines, [expected])
        else:
            self.assertIsNone(self.committed["selected"])
            self.assertIsNone(self.committed["selected_line"])
            self.assertEqual(selected_lines, [])

    def test_the_results_were_written_from_the_frozen_protocol(self) -> None:
        self.assertEqual(self.committed["set"], audit.DEVELOPMENT)
        self.assertEqual(self.committed["inputs"][audit.PROTOCOL_PATH], sha256_of(REPO_ROOT / audit.PROTOCOL_PATH))
        names = [candidate["name"] for candidate in self.protocol["candidates"]]
        self.assertEqual(sorted(self.committed["candidates"]), sorted(names))

    def test_timing_has_its_keys(self) -> None:
        assert_timing_keys(self, self.timing, self.committed)

    def test_the_report_states_each_candidate_as_recorded(self) -> None:
        n = self.committed["true_pairs"]
        false_dispositions = list(self.protocol["dispositions"]["false"])
        too_short = self.committed["too_short"]["count"]
        for name, counts in self.committed["candidates"].items():
            with self.subTest(candidate=name):
                self.assertIn(candidate_row(name, counts, n, false_dispositions, too_short), self.lines)

    def test_the_report_states_the_stop_rule_as_recorded(self) -> None:
        holds = self.committed["stop_rule"]["candidates"]
        for name, counts in self.committed["candidates"].items():
            with self.subTest(candidate=name):
                self.assertIn(stop_rule_row(name, counts, holds[name]), self.lines)

    def test_the_report_states_the_stop_threshold_from_the_protocol(self) -> None:
        stop_rule = self.protocol[audit.DEVELOPMENT]["stop_rule"]
        self.assertIn(f"finds at least {stop_rule['min_found']} of the {stop_rule['of']}", flat(self.text))

    def test_the_stop_rule_denominator_is_the_pinned_labels_redundant_count(self) -> None:
        labels = load_json(REPO_ROOT / audit.study_set(audit.DEVELOPMENT, self.protocol).labels)
        redundant = [
            entry
            for key in ("pairs", "cross_pairs")
            for entry in labels.get(key, [])
            if entry["disposition"] == "redundant"
        ]
        of = self.protocol[audit.DEVELOPMENT]["stop_rule"]["of"]
        self.assertEqual(len(redundant), of)
        self.assertEqual(self.committed["true_pairs"], of)

    def test_the_report_lists_every_flagged_pair_as_recorded(self) -> None:
        for name, counts in self.committed["candidates"].items():
            for pair in counts["pairs"]:
                with self.subTest(candidate=name, pair=pair):
                    self.assertIn(pair, self.lines)

    def test_the_report_states_the_set_counts_and_the_wall_time_as_recorded(self) -> None:
        text = flat(self.text)
        neutral = self.committed["neutral_pairs"]
        self.assertIn(
            f"holds {self.committed['pages']} decision pages, {self.committed['too_short']['count']} of them too short",
            text,
        )
        self.assertIn(
            f"{self.committed['true_pairs']} redundant pairs (n), and {neutral['supersedes']} supersedes and "
            f"{neutral['conflicting']} conflicting pairs",
            text,
        )
        self.assertIn(f"took {self.timing['seconds']} wall seconds", text)

    def test_the_report_carries_the_caveat_and_the_leakage(self) -> None:
        text = flat(self.text)
        for key in ("caveat", "leakage"):
            with self.subTest(key=key):
                self.assertIn(flat(self.protocol[key]), text)

    def test_the_report_says_the_held_out_stage_has_not_run(self) -> None:
        text = flat(self.text)
        self.assertIn(HELD_OUT_NOT_RUN, text)
        if self.committed["stop_rule"]["outcome"] == audit.STOP:
            for sentence in STOP_SENTENCES:
                with self.subTest(sentence=sentence):
                    self.assertIn(sentence, text)


class ShownCommandsTest(unittest.TestCase):
    """Every ``python -m eval.near_copy.…`` line in the report parses with the script's parser (FR-020)."""

    def test_every_shown_command_parses(self) -> None:
        matches = list(COMMAND_RE.finditer(REPORT.read_text(encoding="utf-8")))
        self.assertTrue(matches, "the report shows how to rerun the script")
        for match in matches:
            module, rest = match.group(1), match.group(2)
            with self.subTest(command=match.group(0)):
                self.assertIn(module, SCRIPTS)
                with contextlib.redirect_stderr(io.StringIO()):
                    SCRIPTS[module].build_parser().parse_args(shlex.split(rest))


class RerunTest(unittest.TestCase):
    """``audit.py --set development`` rerun into a temporary directory reproduces the committed bytes (FR-020)."""

    rerun_dir: ClassVar[Path]
    before: ClassVar[dict[str, str]]
    after: ClassVar[dict[str, str]]
    exit_code: ClassVar[int]
    _tmp: ClassVar[tempfile.TemporaryDirectory[str]]

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.rerun_dir = Path(cls._tmp.name) / "results"
        cls.before = snapshot_tree(EVAL_DIR)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            cls.exit_code = audit.main(["--set", audit.DEVELOPMENT, "--out-dir", str(cls.rerun_dir)])
        cls.after = snapshot_tree(EVAL_DIR)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def test_the_rerun_equals_the_committed_development_results_byte_for_byte(self) -> None:
        self.assertEqual(self.exit_code, 0)
        self.assertEqual((self.rerun_dir / RESULTS_NAME).read_bytes(), (RESULTS_DIR / RESULTS_NAME).read_bytes())

    def test_the_rerun_writes_timing_with_its_keys(self) -> None:
        self.assertEqual(self.exit_code, 0)
        results = load_json(self.rerun_dir / RESULTS_NAME)
        assert_timing_keys(self, load_json(self.rerun_dir / TIMING_NAME), results)

    def test_the_rerun_leaves_eval_unchanged(self) -> None:
        self.assertEqual(self.after, self.before)


if __name__ == "__main__":
    unittest.main()
