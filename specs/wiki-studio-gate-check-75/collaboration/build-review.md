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

The implementation is well-structured, read-only, and carefully mirrors the promoter's delta rule. I found one correctness concern around the `_newest` tie-break when multiple covering receipts exist (which can silently pick a receipt whose archive is fine over one whose archive is broken, or vice versa, in a way that may not match the spec's "first rule that applies" intent), plus a few smaller notes on error handling and edge cases. Overall the code is solid and the tests are thorough.

## Findings

- [warning] f-c6b12573: When multiple receipts cover a page, `_classify` prefers any receipt with `ARCHIVE_OK` over one with a failing archive verdict, then picks the newest among that subset. This means a page covered by both an older receipt with a broken archive and a newer receipt with a good archive is reported `approved`, while the spec's "first rule that applies" ordering (no_receipt → no_archive → …) arguably intends the newest covering receipt's verdict to govern. Conversely, if the newest covering receipt has a broken archive but an older one is fine, the page is reported `approved` even though the most recent landing's archive is incomplete. This is a semantic ambiguity that should be pinned down explicitly. (src/wiki_studio/gate_check.py)
- [warning] f-44b76331: `_read_applied` treats a non-directory, non-symlink entry under `.applied/` as silently skipped (`if not stat.S_ISDIR(child_mode): continue`), but a regular file named like a receipt folder is arguably an unusable receipt worth listing. More importantly, `_read_receipt` catches `FileNotFoundError` and returns `(None, None)` — so a receipt folder that exists but whose `receipt.json` was deleted is silently ignored rather than reported as unusable, which could mask a tampering signal the check is meant to surface. (src/wiki_studio/gate_check.py)
- [note] f-07a31b1f: `default_review_pages` is called with a `WikiPaths` whose wiki_dir is the baseline, but `_read_regular(rel, baseline_dir)` reads relative to `baseline_dir` directly. If `with_wiki_dir` normalizes or resolves the path differently than `baseline_dir` (e.g., trailing slash, symlink), the two could disagree. Worth a quick assertion or a comment that `with_wiki_dir` preserves the directory identity used for reads. (src/wiki_studio/gate_check.py)
- [note] f-3e8b93e8: Using `_EMPTY_SHA256` as the "missing file" sentinel means a file that legitimately hashes to the empty-string sha256 (i.e., an empty file) is indistinguishable from a missing file. In practice this only affects the delta heuristic, but it is a subtle correctness edge: an empty `preview/x.md` in the snapshot vs. a missing `preview/x.md` in live would compare equal. (src/wiki_studio/gate_check.py)
- [note] f-04dcd2d0: The validation loop builds `checked` as a list of `(kind, directory)` tuples and raises on the first failure. This is fine, but the error message for `receipt_dirs` entries does not include the index, so with multiple receipt dirs a user cannot tell which one failed beyond the path itself. Minor UX note. (src/wiki_studio/api.py)
- [note] f-3c63e3e0: The test asserts a specific ordering of unusable receipts but does not exercise the case where the same page is covered by both a usable and an unusable receipt (the "unusable never covers" invariant is only tested via the page having no usable receipt at all). Adding a case where a usable receipt and an unusable receipt both reference the same page would strengthen the invariant. (tests/test_gate_check.py)
- [note] f-7f951a15: The docstring says "no usable committed receipt has a planned write for the page at its live sha256" for `no_receipt`, and "no covering receipt has a complete audit archive" for `no_archive`. The latter phrasing ("no covering receipt") matches the current "any good archive wins" logic, but the former ("no usable committed receipt") is ambiguous about which receipt is reported when several cover. Clarify in the docstring which covering receipt is reported (newest with a good archive, else newest overall). (src/wiki_studio/gate_check.py)
