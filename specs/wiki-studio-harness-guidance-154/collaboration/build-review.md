---
feature_id: wiki-studio-harness-guidance-154
date: 2026-12-16
status: final
phase: build
mode: review
subject_provider: claude
peer_provider: deepseek
peer_profile: deepseek
runner_fingerprint: ae8dc147cf1264834bab35d116b6ab96b06618f438763cde3a90621d78036dba
verdict: PASS
blocking_findings_open: 0
target_ref: feature/wiki-studio-harness-guidance-154
rounds_completed: 1
attempt_count: 1
bypass: false
---

# Peer Review: wiki-studio-harness-guidance-154 — Build Phase

**Reviewer**: deepseek
**Scope**: both
**Rounds**: 1
**Verdict**: PASS

## Summary

The change adds the `propose --harness-edit FILE` CLI path, the `harness_edit` format and `harness-guidance` capability advertisements, and tests for the three states and refusals. The implementation is mostly sound, but the `--rationale` default change to `None` and the refusal check ordering have a subtle interaction worth verifying, and the `--by` handling and warning filter deserve a closer look.

## Findings

- [warning] f-03318144: The `--rationale` default was changed from `""` to `None` so the refusal check can distinguish "given" from "not given". This is correct for the harness-edit path, but it changes the semantics for the `--from` path: previously `args.rationale` was always a string, now `_do_propose` normalizes it with `rationale = args.rationale if args.rationale is not None else ""`. That normalization is present, so the `--from` path is fine — but any other caller of `_do_propose` or code reading `args.rationale` directly (e.g. help text, logging) now sees `None`. Verify no other consumer of `args.rationale` assumes a string. (src/wiki_studio/cli.py)
- [warning] f-89a9a9ed:  discovery.DiscoveryWarning)` (src/wiki_studio/cli.py)
- [warning] f-960fefa7: The `catch_warnings` block records warnings but the `simplefilter("always", ...)` calls only affect the two specified categories; other warnings raised inside `api.propose_guidance` are still subject to the default filter and may be suppressed or shown depending on prior state. More importantly, `catch_warnings` is not thread-safe and mutates global warning state; if `propose_guidance` emits warnings from a different category that the user expects to see, they are silently swallowed because `record=True` captures all warnings and only the two categories are re-printed. (src/wiki_studio/cli.py)
- [note] f-192e10fc: The output format `  <action> <page path>` is asserted in tests and documented, but `result.action` is printed verbatim. If `action` is ever `None` or an unexpected value for a future state, the line becomes `  None <page>`. The three states are covered, but there is no guard that `proposal_dir is not None` implies `action` is set. (src/wiki_studio/cli.py)
- [note] f-e630ac3f: This asserts the second run's stdout is byte-identical to the first, including the proposal directory path. That holds only because `already_proposed` returns the same proposal dir. If the implementation ever changes to print a different line for `already_proposed` (e.g. a note), this test becomes brittle. It is correct today but couples the test to an incidental detail. (tests/test_harness_guidance.py)
- [note] f-83846f0a: The doc says stdout is empty for `up_to_date`, and the test confirms it. However, the doc does not state what happens to stderr in that case beyond the state line — it says "The state always goes to stderr", which is consistent. No issue, but the doc could clarify that no fact-check lines are printed for `up_to_date` (since there is no proposal dir). (docs/harness-guidance.md)
- [note] f-4de80a6e: The new `harness_edit` format and `harness-guidance` capability are appended at the end of the mappings/tuples, preserving order for existing consumers. This is correct and matches the pattern of prior additions (nightly, gate_check). No issue. (src/wiki_studio/contract.py)
