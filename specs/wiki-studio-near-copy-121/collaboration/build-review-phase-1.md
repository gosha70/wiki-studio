---
feature_id: wiki-studio-near-copy-121
date: 2026-12-04
status: final
phase: build
mode: review
subject_provider: claude
peer_provider: deepseek
peer_profile: deepseek
runner_fingerprint: ae8dc147cf1264834bab35d116b6ab96b06618f438763cde3a90621d78036dba
verdict: PASS
blocking_findings_open: 0
target_ref: feature/wiki-studio-near-copy-121-evidence
rounds_completed: 1
attempt_count: 1
bypass: false
---

# Peer Review: wiki-studio-near-copy-121 — Build Phase

**Reviewer**: deepseek
**Scope**: both
**Rounds**: 1
**Verdict**: PASS

## Summary

The change freezes the near-copy study protocol (README + protocol.json) and adds a test that pins their hashes and key constants. The protocol is detailed and internally consistent, but the freeze test has a self-referential weakness: it pins the README/protocol hashes to constants that must be updated in the same commit as any protocol change, which is fine, but the test does not verify that the README and protocol.json agree with each other on the frozen values (it only checks protocol.json against hardcoded constants). More importantly, the test's docstring claims it is "edited only by a protocol change the owner asks for at the pause after US1," but nothing enforces that the README hash and protocol hash are updated together — a partial edit could leave them inconsistent. Also, the `test_every_development_input_hashes_to_its_recorded_value` relies on `tests/test_duplicates_frozen.py` for corpus pages, but that test is not referenced or cross-checked here.

## Findings

- [warning] f-43ae642c: The test pins README and protocol.json by hash but does not assert that the README's stated values (floors, guard, bar, stop rule) match protocol.json. A future edit could change one file and update only its hash, leaving README and protocol.json divergent while the test still passes. (tests/test_near_copy_frozen.py)
- [warning] f-7893db46: The rule references `eval.duplicate_audit.audit.check_pages` "over this study's own set paths," but the freeze test only checks `development.inputs` hashes and does not verify that `corpus.json`'s page entries still hash correctly. The README claims "Every input is checked against its sha256 before anything is scored," but no test here enforces the per-page hashes; it defers to `tests/test_duplicates_frozen.py`, which is not invoked or cross-referenced. (eval/near_copy/protocol.json)
- [note] f-2d2904d7: The README states the protocol is "frozen with `protocol.json` by `tests/test_near_copy_frozen.py`," but the test only pins hashes and a subset of constants; it does not verify the README's prose claims (e.g., the exact stop-rule integer form, the selection tie-break order, the winner-line set). This is acceptable for a freeze test but the README's "frozen" claim is stronger than what the test enforces. (eval/near_copy/README.md)
- [note] f-7f1aec91: The stop rule uses `found >= 3 and false <= found` while the bar uses `4 * found >= 3 * n` and `false <= found`. Both are correct, but the stop rule's `of: 5` is a hardcoded denominator that duplicates the development set's n; if the development labels ever changed (they are pinned, so they cannot), this would silently be wrong. The freeze test pins `STOP_OF = 5`, which is good, but the coupling between `of: 5` and the actual count of `redundant` pairs in `eval/duplicates/labels.json` is not asserted. (eval/near_copy/protocol.json)
- [note] f-77267ce9: The heading rule says "fenced code is not tracked, so such a line inside a code fence is dropped too." This is a deliberate simplification, but it means a `# comment` inside a fenced block is treated as a heading and dropped, which could alter token sets for pages with code fences. The protocol acknowledges this, but the README does not flag it as a known limitation that could affect scoring on held-out pages containing code fences. (eval/near_copy/protocol.json)
- [note] f-2c3f6679: The test asserts `protocol["text_rule"]["token_pattern"] == _TOKEN_RE.pattern`, which is correct, but it does not assert that `_TOKEN_RE` is the same object/pattern the scorer will use (the scorer does not exist yet). This is fine for US1, but the freeze test should be revisited when `audit.py` lands to ensure the scorer imports `_TOKEN_RE` rather than redefining it. (tests/test_near_copy_frozen.py)
