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

The scorer is well-structured and the test suite is unusually thorough, exercising the text rule, candidate edges, stop rule, selection, testability, bar, refusals, and byte-stability. I found a few correctness concerns around the held-out freeze integrity check (the scorer's own hash is verified against `freeze.json` but the freeze file itself is not pinned by anything the scorer trusts), a subtle issue in `check_held_out` where a missing corpus file silently skips page checks, and a couple of smaller robustness/design notes. None appear to be outright blockers, but the freeze-integrity gap deserves attention before this is relied upon as evidence.

## Findings

- [warning] f-c8d512a4: When `corpus.json` is missing, `check_pages` is silently skipped rather than reported as a problem, so a held-out run could proceed past the freeze check with no page verification if the corpus file were absent (the freeze pin would catch it only if `corpus_sha256` is non-null and the file is missing — but the guard here means the page-level check is skipped even when the pin passes on a stale/empty file). (eval/near_copy/audit.py)
- [warning] f-bac87f7f: The scorer verifies its own bytes against `freeze.json`, but `freeze.json` itself is not pinned by any hash the scorer trusts (it is read directly from disk). An attacker or accidental edit that rewrites both `freeze.json`'s `scorer_sha256` and the scorer file would pass. This is inherent to a self-checking design, but the docstring claims "this file's own bytes must hash to freeze.json's scorer_sha256, which must equal the one development.json recorded" — the chain is only as strong as `freeze.json`'s integrity, which is not itself pinned. (eval/near_copy/audit.py)
- [warning] f-9c79be01: If `selected` names a candidate not in `candidates_of(protocol)` (e.g. protocol edited after development run), the filtered list is empty and `candidates[0]` later raises `IndexError`, which is not caught by the `except (OSError, ValueError, KeyError, TypeError)` in `run()` — it would surface as an uncaught traceback rather than a clean refusal. `check_development_results` does validate `selected` against candidates, but only when `check_held_out` runs it; if the ordering ever changes or the check is bypassed, this is fragile. (eval/near_copy/audit.py)
- [note] f-00f6e38a: `labels` keys are `frozenset`s; `sorted(pair)` on a 2-element frozenset yields a list, and `is_restatement(entries[first], entries[second])` unpacks it — fine, but the `len(pair) == 2` filter is redundant since `pair_labels` presumably always yields 2-element frozensets. Minor: the `sorted` is unnecessary for correctness (only used for unpacking) and could mask a malformed 1- or 3-element key silently. (eval/near_copy/audit.py)
- [note] f-069b6f2e: The sweep labels are loaded with `CROSS_PAIRS_KEY: []` hardcoded, so any cross-repository pairs in `sweep-labels.json` are silently dropped. If the sweep is meant to cover cross-repo pairs (as `labels.json` does), this loses them without warning. (eval/near_copy/audit.py)
- [note] f-f11dbd1b: Timing is measured with `time.perf_counter` and rounded to 6 digits, but the timing file is written alongside the results file and the docstring says results are "the same bytes on every run" — the timing file is explicitly not byte-stable (wall clock varies). This is fine given the docstring distinguishes them, but the test `test_two_runs_write_the_same_bytes` only checks the results file, not timing — worth a comment in the test or a note that timing is intentionally non-deterministic. (eval/near_copy/audit.py)
- [note] f-20ee2dd9: The test overrides `scorer_sha256` in `freeze.json` but does not also update `development.json`'s recorded `inputs.scorer_sha256`, so the failure could be attributed to either mismatch. The assertion checks for `audit.SCORER_PATH`, `"0"*64`, and the actual hash — good — but a test that isolates the "freeze vs development.json disagree" branch (both non-null, different) would strengthen coverage of `check_development_results`'s second mismatch branch. (tests/test_near_copy_script.py)
- [note] f-7d8296fe: `_body_lines` is imported from `wiki_studio.conflicts` (a private helper). If its contract changes (e.g. returns lines with trailing newlines, or includes frontmatter), `page_text` silently changes behavior. The test `test_a_page_with_no_frontmatter` covers the no-frontmatter case, but the coupling to a private function is a maintenance risk for a frozen protocol. (eval/near_copy/audit.py)
- [note] f-a9f8e7bf: If `measure` is neither `JACCARD` nor `CONTAINMENT`, `candidates_of` raises, so this is safe — but `flags` itself silently treats any non-jaccard measure as containment. Defensive: assert or raise in `flags` too, or rely on the constructor invariant being documented. (eval/near_copy/audit.py)
