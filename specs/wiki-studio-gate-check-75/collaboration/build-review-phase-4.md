---
feature_id: wiki-studio-gate-check-75
date: 2026-12-09
status: final
phase: build
mode: review
subject_provider: claude
peer_provider: deepseek
peer_profile: deepseek
runner_fingerprint: ae8dc147cf1264834bab35d116b6ab96b06618f438763cde3a90621d78036dba
verdict: PASS
blocking_findings_open: 0
target_ref: feature/wiki-studio-gate-check-75
rounds_completed: 1
attempt_count: 1
bypass: false
---

# Peer Review: wiki-studio-gate-check-75 — Build Phase

**Reviewer**: deepseek
**Scope**: both
**Rounds**: 1
**Verdict**: PASS

## Summary

The changes are documentation and test additions for the gate-check feature: a CHANGELOG entry, a large contract section, a design status update, and one new test that parses the contract's JSON example and compares its key set against a real result. The test is a reasonable guard against doc drift, but it has a few correctness/robustness weaknesses: it only compares top-level and first-page keys (not nested `receipt` keys or value shapes), and the doc-parsing helper will raise an unhelpful `IndexError`/`ValueError` if the section or block is renamed or reformatted, rather than failing with a clear message. The contract text itself is largely consistent, but a couple of statements are ambiguous or potentially inconsistent with the described behavior.

## Findings

- [warning] f-eeb360fa: The helper splits on exact strings `"\n## Gate check\n"` and `"```json\n"`; if the heading is renamed, the fence is `json ` with attributes, or the section is reordered, the test fails with `IndexError`/`ValueError` rather than a clear assertion message, making the failure hard to diagnose. (tests/test_gate_check.py)
- [warning] f-213ad9ef: The test only compares `set(example)` vs `set(data)` and `set(example["pages"][0])` vs `set(data["pages"][0])`. It does not check the nested `receipt` object's keys, the `counts` keys, or that `breaches` entries have `page`/`reason`. A doc example could drift in those nested shapes and the test would still pass. (tests/test_gate_check.py)
- [note] f-ba70d7cf: The test name has a grammatical slip ("has_a_real_results_keys") and the docstring says "are a real result's" — minor, but the name is what shows in test output. (tests/test_gate_check.py)
- [note] f-b39bf205: The doc says a usable receipt requires `planned_writes` entries with "a string `path` (a normalised relative path)"; it is unclear whether a non-normalised path (e.g., containing `..` or a leading `/`) makes the receipt `malformed` or merely fails to cover any page. This ambiguity matters for the `malformed` vs silent-non-cover distinction. (docs/knowledge-contract.md)
- [note] f-d7031874: The rule "the snapshot's `preview/` files and the captured `preview/` files are both non-empty and some file of either has a different sha256 in the other, a missing file counting as empty bytes" is dense and easy to misread; it also does not say what happens when `submission_manifest` lacks any `preview/` entries at all (both empty → no delta expected). (docs/knowledge-contract.md)
- [note] f-c4393f2d: The doc says `pages` is "sorted by path" and includes deleted pages, but the example lists `decisions/removed.md` (deleted) between `decisions/direct.md` and `decisions/retry-backoff.md` — consistent with path sort, but the example's `landed` list omits it while `pages` includes it; a reader could misread `pages` as landed-only. The prose does say "one entry per landed and per deleted page", so this is a clarity note only. (docs/knowledge-contract.md)
- [note] f-15a72c24: The doc notes the close condition counts a superseded page without approval as a breach while `gate_check` counts it as `superseded`. This is a real semantic divergence between the spec's close condition and the function; it is disclosed, but a reader may not realize the function therefore cannot by itself satisfy the close condition. (docs/knowledge-contract.md)
- [note] f-80d4c031: The CHANGELOG says "breaches are reported by kind (`no_receipt`, `no_archive`, `no_approval`, `deleted`)" and "`as_dict()` is a JSON object with `gate_check_version: 1`" — consistent with the contract. No issue; noting for completeness that the entry does not mention `unusable_receipts` or `lint_violations`, which are part of the result shape; acceptable for a changelog. (CHANGELOG.md)
- [note] f-457646f8: The added status line references `eval/composition/gate-check-mapping.md`, which is not part of this diff. If that file does not exist on the branch, the design doc now points at a missing artifact. (eval/composition/design.md)
