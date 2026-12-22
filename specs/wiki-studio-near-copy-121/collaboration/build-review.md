---
feature_id: wiki-studio-near-copy-121
date: 2026-12-05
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

The change adds a development-stage report and a test suite that verifies the report against committed JSON results and reproduces the committed bytes via a rerun. The tests are thorough and well-structured, but there are a few correctness concerns around the report's claims versus what the tests actually verify, and a potential brittleness in the rerun test's reliance on `audit.main` returning an int.

## Findings

- [warning] f-e40dbb44: The test assumes `audit.main` returns an int exit code. If `audit.main` is implemented as a `console_scripts`-style entry that calls `sys.exit()` internally or returns `None`, `exit_code` will be `None` and `assertEqual(self.exit_code, 0)` will fail spuriously (or the test will error before assertions). This is not verified anywhere in the diff. (tests/test_near_copy_development.py)
- [warning] f-391c926a: The report text says "took 0.17943 wall seconds" but the test interpolates `self.timing['seconds']` directly. If `seconds` is stored as a float like `0.17943`, `str()` yields `0.17943` and matches; but if it's stored as e.g. `0.17943000000000001` or a rounded value differs from the report's literal, the test fails. The report's literal is hardcoded prose, not derived from JSON, so this couples the test to float formatting. (tests/test_near_copy_development.py)
- [warning] f-b498af07: The report claims the flagged pair line is "as recorded" and the test `test_the_report_lists_every_flagged_pair_as_recorded` checks `self.assertIn(pair, self.lines)` — but `pair` from JSON is presumably a string; if the JSON stores the pair as a list/tuple of fields, `assertIn` against `self.lines` (list of str) will fail or silently pass on substring. The report shows a space-separated single-line format that may not equal the JSON's representation. (eval/near_copy/report.md)
- [warning] f-093e3eff: The report states "the stage says `go` only if at least one candidate finds at least 3 of the 5 `redundant` pairs with its false pairs not above the pairs it finds." The test `test_the_report_states_the_stop_rule_as_recorded` only checks the per-candidate rows, not that the prose threshold ("at least 3 of the 5") matches `protocol[development]`'s `min_found` and `true_pairs`. A drift between the prose and the frozen protocol would go undetected. (eval/near_copy/report.md)
- [note] f-357fb66e: The test asserts `stage_lines == [expected]` where `expected` comes from `protocol[development]["stage_lines"][outcome]`. This is correct, but it does not verify that the report's stage line is *not* also present in a code block or elsewhere that could confuse a reader. Minor: the check is line-prefix based, so a line like "Development stage: stop (see below)" would fail — good — but a line "  Development stage: stop" (indented) would be missed. Acceptable given the report format, but worth noting. (tests/test_near_copy_development.py)
- [note] f-4ca062cb: The test parses commands with `shlex.split(rest)` where `rest` is captured by `COMMAND_RE = r"python -m (eval\.near_copy\.\w+)([^`\n]*)"`. If a command in the report spans a line break inside a fenced block (e.g., a long `--out-dir` path), the regex stops at `\n` and the parse will fail or silently truncate. The current report's commands are single-line, so this passes, but the test is fragile to future report edits. (tests/test_near_copy_development.py)
- [note] f-624ae190: The report discloses that "the shaper counted by hand the word triples of the empty-body pair's two published titles" and that "the count set no parameter." The test `test_the_report_carries_the_caveat_and_the_leakage` checks `flat(protocol["leakage"])` is a substring of the flattened report. This is a strong check, but it means any future edit to the protocol's leakage text will break the report test even if the report's disclosure is still accurate in substance. That's arguably intentional (frozen protocol), but worth flagging as a coupling. (eval/near_copy/report.md)
- [note] f-65829d0f: Excluding `__pycache__` is correct, but the snapshot also includes any other transient files (e.g., `.pyc` outside `__pycache__`, editor swap files) that could appear during the rerun and cause `test_the_rerun_leaves_eval_unchanged` to fail spuriously. The rerun writes to a temp dir, so this is unlikely, but the test's robustness depends on `audit.main` not touching `eval/` at all. (tests/test_near_copy_development.py)
