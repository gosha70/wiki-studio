---
feature_id: wiki-studio-similar-lookup-121
date: 2026-12-19
status: final
phase: build
mode: review
subject_provider: claude
peer_provider: deepseek
peer_profile: deepseek
runner_fingerprint: ae8dc147cf1264834bab35d116b6ab96b06618f438763cde3a90621d78036dba
verdict: PASS
blocking_findings_open: 0
target_ref: feature/wiki-studio-similar-lookup-121
rounds_completed: 1
attempt_count: 1
bypass: false
---

# Peer Review: wiki-studio-similar-lookup-121 — Build Phase

**Reviewer**: deepseek
**Scope**: both
**Rounds**: 1
**Verdict**: PASS

## Summary

The `similar` verb is wired cleanly into the dispatcher, the capability is advertised and tested, and the CLI tests cover the text/JSON forms, exit codes, and README command lines. The main correctness concern is that `_do_similar` returns 0 even when `api.similar` raises a refusal (exit 4/5/7) — actually it doesn't, since `api.similar` raises and `main` maps exceptions; but the `--json` path prints the error object and exits 0 while the text path also exits 0, which matches the README. One real gap: the `--json` output on a refusal is not produced (exception propagates), which is consistent with the documented exit codes. Overall the change is sound; findings below are minor.

## Findings

- [note] f-f4b2a856: When `result.error is not None` and `--json` is set, the code prints the JSON object and returns 0, but the stderr notice `similar: <path>: not computed (...)` is also printed. The README says stderr gets the notice and the exit code is 0 — consistent — but the JSON object's `error` field and the stderr line duplicate the same information; confirm this is intended for machine consumers that capture both streams. (src/wiki_studio/cli.py)
- [note] f-c2e5cfcb: Warnings are printed to stderr before the `--json` branch, so a JSON consumer sees warnings both on stderr and inside the JSON `warnings` array. This matches the test `test_a_cache_warning_goes_to_stderr`, so it is intentional, but it is worth a one-line comment in the code so a future reader does not "fix" it. (src/wiki_studio/cli.py)
- [note] f-f43d3208: The README parse test uses `re.split(r"^#{2,3} ", ...)` to bound the section; if a future README edit adds a `####` subheading inside the section, the regex will not stop there and the test may pick up commands from a later section. Low risk today. (tests/test_similar_lookup.py)
- [note] f-450f2c23: The exit-code table lists 1 for a mistyped `WIKI_STUDIO_SIMILAR_PAGES`, but the verb ignores the switch per the same section ("`WIKI_STUDIO_SIMILAR_PAGES=off` does not apply"). The test `test_the_switch_does_not_change_the_verb` confirms a mistyped value still exits 1, so the table is correct, but the prose "does not apply" could be read as "is not read at all". (README.md)
- [note] f-809793b6: The capability is advertised unconditionally, but the verb's usefulness depends on FTS5 being available at runtime (it degrades to "not computed" without it). This matches how `ranked-discovery` is advertised, so it is consistent — noting only for the record. (src/wiki_studio/contract.py)
