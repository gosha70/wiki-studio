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

This round's diff is documentation-only: it adds a `docs/consumers.md` section specifying the `api.similar` contract and updates `hill.json` to mark S1 as downhill. The contract is unusually precise and internally consistent, but a few claims in it are either unverifiable from this diff or subtly inconsistent with the stated refusal ordering and error semantics, which matters because the doc is the reviewed-before-code contract (S1).

## Findings

- [warning] f-0a06670c: The table says a missing/unusable `index.md` raises `SourceMissingError` (exit 5), but the "What it reads and writes" section says `index.md` is read "for the check above" and also "through the ranking" — the doc never states whether the `index.md` check happens before or after the page read, so the ordering claim ("Checked in this order") is ambiguous for a page that is both unreadable and has no `index.md`. (docs/consumers.md)
- [warning] f-ec0130ae: The row says a ranking `ContractViolationError` or `sqlite3.Error` yields `error = "not computed: <class>"`, but the FTS5-unavailable row yields `error = "FTS5 not available: <reason>"`. The doc does not say which wins when FTS5 is unavailable *and* the ranking would raise, nor whether `sqlite3.Error` from a missing FTS5 module is classified as the former or the latter. (docs/consumers.md)
- [warning] f-ab3eaf3a: The claim "On one wiki state ... `api.similar(page, paths)` equals that call" is stated as an equality, but the same section immediately says the page is now indexed and "dropped only after the ranking", so the lookup's ranking call includes the page in bm25 statistics while the hint's did not. The "claimed" equality is therefore only true for the *call*, not for the *hint*; the wording risks being read as claiming parity with the hint. (docs/consumers.md)
- [note] f-e99816b5: The doc correctly notes that on a case-insensitive filesystem a page can list itself first, but does not say whether the exclusion is by exact string or by normalised path comparison; the "The page itself" bullet says "left out by its normalised path", which contradicts the case bullet's implication that case differences defeat exclusion. (docs/consumers.md)
- [note] f-490872a4: The dataclass is shown with `pages: tuple[discovery.SimilarPage, ...]` but `discovery.SimilarPage` is not defined or linked in this doc; a consumer reading only `consumers.md` cannot tell its fields beyond "path and title". (docs/consumers.md)
- [note] f-5b6f143c: The doc says "Nothing new was measured for the lookup" and points to the hint's report, but the "What is not claimed" paragraph says the effect of the one difference "has not been measured" — these are consistent, but the doc does not say what a consumer should do if they need a number for the lookup (e.g., "do not quote one"). (docs/consumers.md)
- [note] f-f0ece431: The `note` field "auto-build: phase 1 started" is added only to S1 while S2/S3 have no note; if the schema expects `note` on all scopes or none, this is inconsistent. (specs/wiki-studio-similar-lookup-121/hill.json)
