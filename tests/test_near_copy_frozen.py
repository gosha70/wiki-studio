# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
"""US1 freeze: the near-copy study's README and protocol pinned before any scoring code exists (FR-013).

The constants below are the sha256 of the committed files, computed in a shell, not in Python. Every
``development.inputs`` entry of ``protocol.json`` must still hash to its recorded value (the corpus pages stay
pinned through ``corpus.json`` by ``tests/test_duplicates_frozen.py``); the candidates must be the three frozen
floors in order; w, the guard, the token pattern, the bar, both testability rules and the development stop rule
must hold their frozen values. This module is edited only by a protocol change the owner asks for at the pause
after US1, in the same commit as that change and before ``audit.py`` exists.
"""

from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path
from typing import Any

from wiki_studio.wiki_state import _TOKEN_RE

REPO_ROOT = Path(__file__).resolve().parents[1]
STUDY_DIR = REPO_ROOT / "eval" / "near_copy"
README = STUDY_DIR / "README.md"
PROTOCOL = STUDY_DIR / "protocol.json"

README_SHA256 = "4f51135189f578c07060289c2edf564e4ebf0534a2e846cb4eda4d9afe822dd8"
PROTOCOL_SHA256 = "d4f671e377082e05ecc9ce2070766af64804ff2463d486de8b6b2430c5afc381"

# (name, measure, floor_numerator, floor_denominator), in the frozen order.
CANDIDATES = [
    ("jaccard-0.50", "jaccard", 1, 2),
    ("jaccard-0.30", "jaccard", 3, 10),
    ("containment-0.80", "containment", 4, 5),
]
MIN_SHARED = 3
SHINGLE_SIZE = 3
MIN_TRUE_PAIRS = 8
RECALL_NUMERATOR = 3
RECALL_DENOMINATOR = 4
MIN_NON_RESTATEMENT = 2
STOP_MIN_FOUND = 3
STOP_OF = 5


def sha256_of(path: Path) -> str:
    """The file's sha256, lowercase hex."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    """The file's JSON object; anything else is a failure of the freeze."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise AssertionError(f"{path.name} is not a JSON object")
    return data


class FrozenNearCopyProtocolTest(unittest.TestCase):
    """The README and protocol still hash to their pins, the inputs to theirs, and every frozen value holds."""

    protocol: dict[str, Any]

    @classmethod
    def setUpClass(cls) -> None:
        cls.protocol = load_json(PROTOCOL)

    def test_readme_still_hashes_to_its_pinned_value(self) -> None:
        self.assertEqual(sha256_of(README), README_SHA256)

    def test_protocol_still_hashes_to_its_pinned_value(self) -> None:
        self.assertEqual(sha256_of(PROTOCOL), PROTOCOL_SHA256)

    def test_every_development_input_hashes_to_its_recorded_value(self) -> None:
        inputs = self.protocol["development"]["inputs"]
        self.assertTrue(inputs)
        paths = [entry["path"] for entry in inputs]
        self.assertEqual(len(paths), len(set(paths)))
        for entry in inputs:
            with self.subTest(path=entry["path"]):
                self.assertEqual(sha256_of(REPO_ROOT / entry["path"]), entry["sha256"])

    def test_candidates_are_the_three_frozen_floors_in_order(self) -> None:
        actual = [
            (entry["name"], entry["measure"], entry["floor_numerator"], entry["floor_denominator"])
            for entry in self.protocol["candidates"]
        ]
        self.assertEqual(actual, CANDIDATES)

    def test_guard_and_shingle_size(self) -> None:
        self.assertEqual(self.protocol["min_shared"], MIN_SHARED)
        self.assertEqual(self.protocol["text_rule"]["shingle_size"], SHINGLE_SIZE)

    def test_token_pattern_is_the_package_tokeniser(self) -> None:
        self.assertEqual(self.protocol["text_rule"]["token_pattern"], _TOKEN_RE.pattern)

    def test_bar_holds_its_four_frozen_values(self) -> None:
        bar = self.protocol["bar"]
        self.assertEqual(bar["min_true_pairs"], MIN_TRUE_PAIRS)
        self.assertEqual((bar["recall_numerator"], bar["recall_denominator"]), (RECALL_NUMERATOR, RECALL_DENOMINATOR))
        self.assertIs(bar["false_not_above_found"], True)
        self.assertEqual(bar["min_non_restatement_found"], MIN_NON_RESTATEMENT)

    def test_testability_holds_both_frozen_minimums(self) -> None:
        testability = self.protocol["testability"]
        self.assertEqual(testability["min_true_pairs"], MIN_TRUE_PAIRS)
        self.assertEqual(testability["min_non_restatement_true_pairs"], MIN_NON_RESTATEMENT)

    def test_development_stop_rule_holds_its_frozen_values(self) -> None:
        stop_rule = self.protocol["development"]["stop_rule"]
        self.assertEqual((stop_rule["min_found"], stop_rule["of"]), (STOP_MIN_FOUND, STOP_OF))
        self.assertIs(stop_rule["false_not_above_found"], True)


if __name__ == "__main__":
    unittest.main()
