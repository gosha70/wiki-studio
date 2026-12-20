---
cooldown_after_cycle: "16"
started: 2026-12-19
ended: 2026-12-19
duration: 1d
---

<!-- Generated at the end of a cooldown by the cooldown-report agent. -->
<!-- Summarizes bug fixes + lists pitches ready for the next betting table. -->

# Cooldown after Cycle 16

## Summary

Cycle 16 bet on `121-similar-lookup` (issue 121): an on-demand
similar-pages lookup, appetite 2w. For one existing page it lists the pages
of its page type most like it, ranked as the propose-time hint ranks them.
It was shaped on 2026-12-17 on the owner's direction, "a lookup, not an
alert", after three after-the-fact alert rules had stopped in cycles 10, 12
and 13.

**Owner decisions D1-D6.** D1, D3, D4, D5 and D6 took their defaults. D2
went against the default: a ninth MCP tool, `similar` (scope S6).

**Shipped, in no release.** Build PR #192 merged as `128a32b` on
2026-12-19, and its merge closed issue 121. As D6 decided, the owner posted
the summary comment on issue 121 before the merge. No version bump, no tag.

**One driver run.** Ledger `.cct/auto-build/wiki-studio-similar-lookup-121`,
$9.44 in total.

- US1 `3c8bd0a`: the `api.similar` contract in `docs/consumers.md`.
- The owner's pause: a one-line wording fix from the review (`6e15cac`, the
  search cache location) and the sign-off (`8f36375`).
- US2 `3c17142`, US3 `afff7cf`, US4 `7b64ad9`, US5 `93d6a0e`.
- The pause after US5, left unsigned (`c49f5bf`): the run ends there.

Every phase passed the DeepSeek gating review in round 1. Every session's
envelope completed with no error. Each phase changed exactly the files its
task group names, so no session took a cut. The cycle-15 lesson worked: the
main session checked each phase's files against its tasks.

**Checks by hand on the build:**

- The full gate: 2105 passed, coverage 94.04%.
- The MCP conformance suite against the real nine-tool server: 36/36.
- A scratch wiki through the CLI and a real MCP stdio client: exits 5, 7
  and 4, the off switch ignored, the `info` capability.

The external reviewer probed the parity rule twice on 250 random wikis:
first on a prototype of the uncommitted spec, then on the shipped code at
`c49f5bf`. On the shipped code the lookup equalled `similar_pages` every
time, the copy rule had 0 violations, and the "page comes first" claim held
in only 117 of 220 hints, so it stays a fixture-only check, not a rule. The
tests caught all 14 deliberate breakages.

PRs in the cycle:

- #188 the pitch (merged 2026-12-18).
- #189 the bet and cycle start, two commits (merged 2026-12-18).
- #190 the spec (merged 2026-12-19). Its uncommitted draft review asked for
  three wording fixes: letter case, the compatibility paragraph splitting
  the 2026-10-28 and 2026-10-29 host runs, and the contract's opening. The
  owner accepted O1-O12.
- #191 the approval (merged 2026-12-19). It also corrected FR-019's
  `run.py` line reference from 874-875 to 867-868.
- #192 the build (merged 2026-12-19). After the external PASS at `c49f5bf`,
  the advisory DeepSeek review led to two test-only fixes: `a55d65b` (the
  MCP error test removes `index.md` only in its own last block) and
  `9718744` (the no-lock test also patches `WikiLock.__enter__` on the
  class). The second did not close a gap: the old test already caught a
  lock taken through another import, by the lock file it would leave
  beside the wiki, which the test's snapshot would show. `9718744` makes
  that failure direct and its message plain. The rest was answered on #192
  as false positives or settled decisions.

The pitch is `bet_status: shipped`; its hill chart has all six scopes done.

**Issue 75 is closed too.** The owner closed it on 2026-12-19 with a status
comment: memkernel's preregistered measured run (gosha70/memkernel#168) has
run and its report is published. The owner said on 2026-12-17 to release
once issues 121 and 75 are done, reusing the open release PR #131. Both are
now done, so the release waits only for the owner's explicit word. PR #131
was last updated on 2026-11-24 (head `2a69c28`) and must be brought up to
date on main first: its CHANGELOG date, its compatibility row and its
`reviewed` label are all stale.

<!-- author note: release timing is the owner's word only -->

## Bug fixes shipped

Window: from `2e980b9` (cycle 15's close-out merge, 2026-12-17). None. Every
merge on main since then is cycle 16's (#188 to #192). The two test fixes of
the cycle, `a55d65b` and `9718744`, are part of #192.

| Commit | Pitch / area | One-line description |
|--------|--------------|----------------------|

## Polish & follow-ups

None merged outside cycle 16's PRs (#188-#192).

## Process notes

- **The per-phase file check worked.** No phase went beyond its task
  group, and no session read a cut trigger on its own.
- **A pause can be left unsigned to end a run.** The pause after US5
  (`c49f5bf`) stopped the driver after the last phase; the run was never
  resumed.
- **Observation, pre-existing and not changed:** the MCP adapter's tool
  schemas set no `additionalProperties`, so every tool accepts an unknown
  extra argument silently.

## Pitches shaped during cooldown

| pitch_id | Appetite | Shaped | Status |
|----------|----------|--------|--------|

## Recommended bets for next cycle

| pitch_id | Appetite | Rationale |
|----------|----------|-----------|

No shaped pitches and no open issues.

### Next-bet recommendation

**Next-bet recommendation:** none. Shape a new pitch with `/shape <topic>`
before the betting table.

<!-- author note: what to shape next is the owner's call -->

## Carryover

- [x] Issue 121: the similar-pages lookup (PRs #188-#192); closed by #192's merge.
- [x] Issue 75: closed by the owner on 2026-12-19 after memkernel's measured run report was published.
- [ ] Post the two owner texts for issue 154 and the epic (the owner posts them). Checked 2026-12-19: neither is posted; issue 154 has no status comment and the epic has no comments.
- [ ] A build session can take a spec cut without its trigger. Did not recur this cycle, but nothing in the driver prevents it: the main session's check of each phase's files against its task group is what guards against it.
- [ ] Gating review passes a cut taken without its trigger. Not tested this cycle; the review itself is unchanged.
- [ ] Run 2 wrote its review only to the shared file and pointed its summary at run 1's review. Not tested: one run only.
- [ ] Editing `plan.md` at a pause makes the origin record stale. Not tested: the pause edited `docs/consumers.md` only.
- [ ] `--dry-run` ignores `--start-phase` and `--max-phases`. Not tested.
- [x] The driver treats a usage-limit cut as a finished phase (gosha70/code-copilot-team#586). Fixed upstream: that issue closed on 2026-12-14 when gosha70/code-copilot-team#587 merged (already stale in cooldown after cycle 15).
- [ ] The driver parks a correct no-change fix session as `git_anomaly`. Not tested: every phase passed in round 1.
- [ ] The driver left hill S4 at "phase 2 started" after the phase landed (cycle 14). Not seen this cycle.
- [ ] The driver cannot open a PR that closes nothing. Not tested: #192 closed issue 121.
- [ ] The search-cache warning prints once per new page. Unchanged.
- [ ] File the code-copilot-team issue about `--resume` and `--start-phase` (drafted; waits for the owner).
- [ ] The hill chart has no "cut" status; a cut scope can only stay uphill with a note (from cycle 13; still open).
- [ ] Optional follow-up: code-copilot-team's own copy of the persona, not checked from here (from cycle 13; still open).
- [ ] Optional: the MCP adapter's tool schemas set no `additionalProperties`, so every tool accepts an unknown extra argument silently (pre-existing).
