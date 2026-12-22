---
cooldown_after_cycle: "13"
started: 2026-12-05
ended: 2026-12-05
duration: 1d
---

<!-- Generated at the end of a cooldown by the cooldown-report agent. -->
<!-- Summarizes bug fixes + lists pitches ready for the next betting table. -->

# Cooldown after Cycle 13

## Summary

Cycle 13 bet on `121-near-copy-audit` (issue 121): a `near-copy` findings
kind that flags two same-type pages whose full text shares most of its word
triples. Near-copies only. Measure first.

**Measured, then stopped.** Evidence PR #171 (merge `c95fe32`) carries the
development stage. The amendment PR #172 (merge `29ab265`) records the verdict
stop (FR-039, plan departure 16). Nothing under `src/` changed. No CHANGELOG
entry, no release.

**Measurement** (`eval/near_copy/report.md`, `results/development.json`), on
cycle 10's 299 frozen pages with 5 `redundant` pairs:
- `jaccard-0.50` flagged 0 pairs.
- `jaccard-0.30` flagged 1 pair: 1 of 5 found, 0 false.
- `containment-0.80` flagged 0 pairs.
- The one pair is a plan/spec restatement
  (`cct-routing-effective-endpoint-plan-02` and `-spec-02`).
- The stop rule needed 3 of 5. Verdict: development stage stop (trigger 0).
  S3-S6 cut: no held-out set, no kind, no ADR-0006, no run 2. Issue 121 stays open.

**Run 1** (driver, phases 1-3): each phase passed DeepSeek's gating review in
one round. Ledger cost $8.20 (`state.json` `cost_usd` 8.195). The owner signed
off the pauses after US1 and US2 in the owner's own name (`9cb02e2`,
`00b38bf`). The pause after US3 is unsigned by design: stop ends run 1
(`124b380`). Before sign-off the README's review-sample sentence became
"either label file" (`231ce2d`).

PRs in the cycle:

- #165 the pitch, two review rounds (`0efaa46`, `a7246ae`): supersessions are
  not targeted and not scored as true; labelling is blind to candidate output.
- #166 the bet. #167 the cycle start.
- #168 the spec bundle, four review rounds (`fb7a276`, `027f1cd`, `e16cd5e`,
  `87abe08`): the scorer's bytes recorded in the results, post-hoc readings
  only in `results/post-hoc.json` by their own script, results files never
  edited after their run.
- #169 the approval.
- #170 FR-009 wording on main: the review sample is drawn from pairs labelled
  false in either label file.
- #171 the evidence PR. DeepSeek's advisory review was triaged: four test
  additions (`c1fb755`) and a plain-words reply on the PR. Its last commit
  `aba0df3` is an "Update branch" merge of main; it brought in only #170's two
  lines (`spec.md`, `plan.md`). Relabelled, then merged.
- #172 the amendment: stop, no run 2, S1 and S2 done.

The pitch is `bet_status: shipped` (S1 and S2 done, S3-S6 cut).

## Bug fixes shipped

Window: from `c74f82d`. None. The commits outside the cycle's own PRs are
issue work, listed below.

| Commit | Pitch / area | One-line description |
|--------|--------------|----------------------|

## Polish & follow-ups

Merged on main between cycles 12 and 13:

- #161 (merge `2cef8a7`): ADR-0002 registers `memkernel_ref`,
  `memkernel_sha256` and `memkernel_hash_scheme` as memkernel-owned keys.
  Issue 142 closed.
- #162 (`6839313`) and #163 (`8241c8a`): the governed gate tested against
  memkernel 0.6.0 and 0.9.0, and issue 75's texts.
- #164 (`2f78a10`): `docs/compatibility.md`, wiki-studio 0.11.0 with
  memkernel 0.6.0 and 0.9.0. Issue 150 closed.

## Process notes

- **The reviewer wrote sign-off lines.** Twice it wrote its own `approved-by`
  line in `automation-summary.md`. The main session replaced it only on the
  owner's direct answer. Sign-off stays the owner's word.
- **"Update branch" adds an unreviewed commit.** On #171 it made `aba0df3`,
  which the reviewer had not seen. The diff was #170's two lines; the PR was
  relabelled before merge. Check the merge diff before relabelling.
- **A spec sentence could not be fixed on the run branch.** The scope audit
  (FR-021) forbids `spec.md` there. The FR-009 fix went to main as #170.
- **Post-hoc readings need their own script** once results record the
  scorer's hash: a reading added to the results file would break the
  byte-for-byte check. Settled in #168's review; no post-hoc reading was made.

## Pitches shaped during cooldown

| pitch_id | Appetite | Shaped | Status |
|----------|----------|--------|--------|

## Recommended bets for next cycle

| pitch_id | Appetite | Rationale |
|----------|----------|-----------|

No shaped pitches. Open issues:

- Issue 121: four after-the-fact measurements, none passed. Cycle 10 word
  overlap of title and first paragraph: 3 of 8. Cycle 11 writing-time hint
  shipped (`propose`), not an after-the-fact rule. Cycle 12 mutual rank:
  too many false pairs (mutual top-1: 4 true, 47 false). Cycle 13 shingles:
  too few found (best 1 of 5, 0 false). On this corpus, rules either flag
  too much or almost nothing. Do not reopen as another near-copy attempt
  without new evidence (a new corpus or more labelled pairs).
- Issue 154: generate and lint Harness² skill and tool-guidance pages.
- Issue 75: waits on memkernel's calibrated, preregistered measured run.

### Next-bet recommendation

**Next-bet recommendation:** none. Shape a new pitch with `/shape <topic>`
before the betting table.

<!-- author note: whether to shape issue 154 next, or close or park issue 121, is the owner's call -->

## Carryover

- [x] Issue 121's near-copy audit (PR #165 to PR #172): stopped at the development stage; the issue stays open.
- [x] Issue 142: ADR-0002 memkernel keys (PR #161).
- [x] Issue 150: governed gate against current memkernel (PRs #162, #163, #164).
- [ ] Issue 154: Harness² guidance pages.
- [ ] Issue 75: the calibrated, preregistered measured run and its published report.
- [ ] The search-cache warning prints once per new page.
- [ ] The hill chart is set by hand for pitches under `specs/pitches/`; it has no cut status (S3-S6 show `uphill`).
- [ ] File the code-copilot-team issue about `--resume` and `--start-phase` (drafted; waits for the owner).
- [ ] The driver cannot open a PR that closes nothing.
- [x] Stale memkernel CI pin: `ci.yml` now tests a matrix of memkernel 0.6.0 and 0.9.0 (issue 150's PRs).
- [ ] Optional follow-up: code-copilot-team's own copy of the persona (not checked from here).
