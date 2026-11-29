---
cooldown_after_cycle: "12"
started: 2026-11-27
ended: 2026-11-29
duration: 3d
---

<!-- Generated at the end of a cooldown by the cooldown-report agent. -->
<!-- Summarizes bug fixes + lists pitches ready for the next betting table. -->

# Cooldown after Cycle 12

## Summary

Cycle 12 bet on `121-duplicate-audit` (issue 121): a `possible-duplicate`
findings kind, found after the fact by mutual rank over cycle 11's ranker.
Measure first.

**Measured, then stopped.** Evidence PR #157 (merge `5cbc7bf`) carries the
development stage. Build PR #159 (merge `08d6314`) ships only the switch fix.

**Measurement** (`eval/duplicate_audit/report.md`), on cycle 10's 299 frozen
pages with 8 true pairs:
- Mutual top-1 flagged 51 pairs: 4 true, 47 false.
- Mutual top-3 flagged 169 pairs: 5 true, 164 false.
- Mutual top-5 flagged 284 pairs: 6 true, 278 false.
- Verdict: development stage stop (trigger 0). No held-out set, no new kind.
  Issue 121 stays open. The external reviewer reproduced the result on their own.

**Shipped to main** (CHANGELOG `[Unreleased]`):
- `WikiPaths.for_root` now reads `WIKI_STUDIO_SIMILAR_PAGES`. A bad value
  raises in library calls. The docs say so, memkernel included.
- The external review of PR #159 checked it against memkernel main. It ran
  memkernel's bridge functions (lint, findings, review state, the manifest
  read, one export) with the variable unset, `off` and mistyped: `off`
  turned the hint off in the export, and a typo made each call fail naming
  the variable, with nothing written. (An earlier review message on PR #159,
  pasted into the build session, also reported memkernel's wiki tests, 292
  in all, passing unset and `off`; the reviewer has since described the
  check as the bridge-function run above.)

PRs in the cycle:

- #151 the pitch, two review rounds: the reviewer showed mutual rank with no
  floor flags about half of any wiki, so development stage D7 came first; the
  fourth bar condition; code-copilot-team dropped as a source; D8 strict switches.
- #152 the bet and cycle start (the owner's direct "Yes, bet").
- #153 the spec bundle. Review: the 16+4 sample everywhere, checklists allow
  the driver's chart. Owner: the switch fix cannot be cut if there is a winner,
  SQLite errors are caught.
- #155 the approval.
- #156 opened on the run branch with no description, closed unmerged.
  DeepSeek's suggestions were triaged on it.
- #157 the evidence PR.
- #158 the spec amendment: stop.
- #159 the build PR, two follow-ups: an upgrade note, a value of only spaces
  raises, `env={}` means unset; then the owner's five notes (CHANGELOG wording,
  `tests/conftest.py` clears the switch so the suite does not depend on the
  shell, a spaces case for `for_root`, memkernel's review-state call named,
  S6 done on the pitch chart).

The pitch is `bet_status: shipped`.

## Bug fixes shipped

Window: from `587c6fb`. None. Every commit on main in the window came in
through the cycle's own PRs; their fixes are review rounds, not cooldown fixes.

| Commit | Pitch / area | One-line description |
|--------|--------------|----------------------|

## Polish & follow-ups

None outside the cycle. The library off-switch gap from cycle 11 is done by
PR #159.

## Process notes

- **The spec folder carried its own `hill.json`** for the driver (owner's
  choice O10); the driver moved it each phase. The pitch chart was still
  copied by hand.
- **Run 2 was a fresh run at phase 8.**
- **The macOS crash popups** came from code-copilot-team's wts3
  `llm-mock-claude.py` crashing itself (SIGSEGV). Fixed there, uncommitted;
  that session commits it.
- **memkernel #169 merged at a head the reviewer had not reviewed**
  (`0255037`, reviewed `d362acf`). A note for memkernel.
- **PR #156 was opened by the run with no description** and closed unmerged.

## Pitches shaped during cooldown

| pitch_id | Appetite | Shaped | Status |
|----------|----------|--------|--------|

## Recommended bets for next cycle

| pitch_id | Appetite | Rationale |
|----------|----------|-----------|

No shaped pitches. Open issues:

- Issue 121: stays open; mutual rank failed the development stage.
- Issue 142: ADR-0002, register memkernel's three keys.
- Issue 150: test the governed gate against current memkernel, draft issue 75's status texts.
- Issue 154: generate and lint Harness² skill and tool-guidance pages.
- Issue 75: memkernel PR #166 merged on 2026-11-26 (the lc-correct task set and the governed-composition arm; no calibration or measured run). Left: the calibration image must run the governed arms (wiki-studio's review of #166 found its venv lacks the wiki-studio library and its CLI is 0.4.1), then a calibrated, preregistered measured run whose published report is what issue 75 waits for.

### Next-bet recommendation

**Next-bet recommendation:** none. Shape a new pitch with `/shape <topic>`
before the betting table.

<!-- author note: which topic to shape next (issues 142, 150, 154 are candidates) is the owner's call -->

## Carryover

- [x] The off switch does not reach library callers (`WikiPaths.for_root`): done by PR #159.
- [x] Issue 121's duplicate audit (PR #151 to PR #159): stopped at the development stage; the issue stays open.
- [ ] Issue 142: ADR-0002 memkernel keys.
- [ ] Issue 150: governed gate against current memkernel.
- [ ] Issue 154: Harness² guidance pages.
- [ ] The search-cache warning prints once per new page.
- [ ] The hill chart is set by hand for pitches under `specs/pitches/`. Mitigated this cycle: a chart in the spec folder let the driver move it; the pitch chart was still copied by hand.
- [ ] File the code-copilot-team issue about `--resume` and `--start-phase` (drafted; waits for the owner).
- [ ] The driver cannot open a PR that closes nothing.
- [ ] Issue 75: memkernel PR #166 merged on 2026-11-26; left: the image fix for the governed arms, then the calibrated, preregistered measured run and its published report.
- [ ] Stale memkernel CI pin: `ci.yml` `MK_VERSION` is still 0.6.0.
- [ ] Optional follow-up: code-copilot-team's own copy of the persona (not checked from here).
- [ ] The hill chart has no cut status.
