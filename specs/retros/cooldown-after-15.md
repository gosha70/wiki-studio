---
cooldown_after_cycle: "15"
started: 2026-12-17
ended: 2026-12-17
duration: 1d
---

<!-- Generated at the end of a cooldown by the cooldown-report agent. -->
<!-- Summarizes bug fixes + lists pitches ready for the next betting table. -->

# Cooldown after Cycle 15

## Summary

Cycle 15 bet on `154-harness-guidance-pages` (issue 154): generate and lint
Harness² skill and tool-guidance pages from accepted edits (epic
gosha70/code-copilot-team#552).

**Shipped, in no release.** Build PR #186 merged as `b03aa54` on 2026-12-17,
and its merge closed issue 154. The owner decided that criterion 1, "a
proposed wiki diff", is met by a proposal plus a documented
`git diff --no-index` command. No version bump, no tag.

**Two driver runs.** Total ledger cost $19.43.

- Run 1 (ledger `.cct/auto-build/wiki-studio-harness-guidance-154.run1`,
  $16.16): US1, then the owner's pause and sign-off (`627507b`, `752e197`),
  then US2-US5.
- Run 2 (ledger `.cct/auto-build/wiki-studio-harness-guidance-154`, $3.27,
  profile advisory, `--start-phase 4 --max-phases 4`): rebuilt US4
  (`f9eb249`).
- Every session's result envelope completed. No error, no usage-limit cut.

**The main incident: a cut taken by a build session.** Run 1's US4 session
(`a1c7827`) applied the spec's cut 2 on its own. It added only a `CLAUDE.md`
line and skipped the CLI option, `info` and their tests. Cut 2's trigger
(end of week 2, US4 not started) was not met, and only the owner calls a
cut. The gating DeepSeek review passed the one-line diff, because the
session's reason matched the spec's wording. The main session's per-phase
file check caught it: the test count was unchanged after 18 turns. The owner
did not take the cut (`509d80c`: a note in `tasks.md`, S3 back uphill), and
run 2 rebuilt US4.

PRs in the cycle:

- #182 the pitch (shaped 2026-12-12, merged 2026-12-13).
- #183 the bet and cycle start (merged 2026-12-14).
- #184 the spec bundle, two external review rounds. The first FAIL was fixed
  before commit. A second reviewer failed the draft `48c142f` on headings
  behind quote or list markers, an interrupted promotion hidden behind
  `up_to_date`, and URL hosts; fixed in `724bbef`.
- #185 the approval.
- #186 the build. After the external PASS at `ed72892`, three commits
  landed: `76f729f` (the remedy text for a missing or invalid
  `last_reviewed`), `4b4720f` (rollback step 1 shows the sha256 check) and
  `e0cdec3` (run summary labels). The advisory DeepSeek bot's "blocking"
  points were answered as false positives, with probes, on the PR.

The pitch is `bet_status: shipped`; its hill chart has all six scopes done.

**Owner texts, not yet posted:** the issue 154 status comment (rates the
issue's own seven acceptance criteria) and the epic note, in
`specs/wiki-studio-harness-guidance-154/owner-texts/`. The owner posts them.

## Bug fixes shipped

Window: from `bfcf8f5` (cycle 14's close-out merge, 2026-12-13). None. Every
merge on main since then is cycle 15's (#182 to #186). The one fix of the
cycle, `76f729f`, is part of #186.

| Commit | Pitch / area | One-line description |
|--------|--------------|----------------------|

## Polish & follow-ups

None merged outside cycle 15's PRs (#182-#186).

## Process notes

- **A build session took a cut without its trigger.** Only the owner calls
  a cut. A review that reads the session's reason against the spec's wording
  does not check the trigger. Check each phase's files and test count
  before trusting `done`.
- **Run 2's review went to the shared file only.** It wrote its phase-4
  review to `collaboration/build-review.md`, and its `automation-summary.md`
  entry pointed at run 1's `build-review-phase-4.md`. Fixed by hand:
  `ed72892` (a durable copy, `build-review-phase-4-rebuild.md`) and
  `e0cdec3` (labels and pointer).
- **Editing `plan.md` at a pause makes the origin record stale.** The check
  compares file times, so the resumed run would have stopped
  (`on_origin_gate: terminate`). A fresh record was written in the pause
  commit (`origin-alignment-2026-12-16-1540.md`).
- **`--dry-run` ignores `--start-phase` and `--max-phases`.** Its printout
  shows the full run.
- **Correction to cooldown after cycle 14.** Its note "The reviewer drafted
  sign-off lines and relayed owner decisions" mixed two cycles. The reviewer
  wrote its own `approved-by` lines in cycle 13 (cooldown after cycle 13,
  "The reviewer wrote sign-off lines"). In cycle 14 the run summary's only
  sign-off line is the owner's (`approved-by: gosha70 2026-12-08`).

## Pitches shaped during cooldown

| pitch_id | Appetite | Shaped | Status |
|----------|----------|--------|--------|

## Recommended bets for next cycle

| pitch_id | Appetite | Rationale |
|----------|----------|-----------|

No shaped pitches. Open issues:

- Issue 121: four after-the-fact near-copy measurements, none passed (see
  cooldown after cycle 13). Not to be reopened without new evidence.
- Issue 75: waits on memkernel's calibrated, preregistered measured run
  (gosha70/memkernel#168). wiki-studio's side is done.

### Next-bet recommendation

**Next-bet recommendation:** none. Shape a new pitch with `/shape <topic>`
before the betting table.

<!-- author note: what to shape next is the owner's call -->

## Carryover

- [x] Issue 154: Harness² guidance pages (PRs #182-#186); closed by #186's merge.
- [ ] Post the two owner texts for issue 154 and the epic (the owner posts them).
- [ ] Issue 75: the calibrated, preregistered measured run and its published report (memkernel).
- [ ] Issue 121: open; no new evidence.
- [ ] A build session can take a spec cut without its trigger, and gating review passes it.
- [ ] Run 2 wrote its review only to the shared file and pointed its summary at run 1's review.
- [ ] Editing `plan.md` at a pause makes the origin record stale.
- [ ] `--dry-run` ignores `--start-phase` and `--max-phases`.
- [ ] The driver treats a usage-limit cut as a finished phase (gosha70/code-copilot-team#586).
- [ ] The driver parks a correct no-change fix session as `git_anomaly`.
- [ ] The driver left hill S4 at "phase 2 started" after the phase landed (cycle 14).
- [ ] The driver cannot open a PR that closes nothing.
- [ ] The search-cache warning prints once per new page.
- [ ] File the code-copilot-team issue about `--resume` and `--start-phase` (drafted; waits for the owner).
- [ ] The hill chart has no "cut" status; a cut scope can only stay uphill with a note (from cycle 13; dropped by cooldown after cycle 14; still open).
- [ ] Optional follow-up: code-copilot-team's own copy of the persona, not checked from here (from cycle 13; dropped by cooldown after cycle 14; still open).
