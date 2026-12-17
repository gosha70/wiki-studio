
### Phase 1 complete — US1: The record contract, reviewed before code (S1) (2026-12-16T04:01:36Z)
Review: PASS (see specs/wiki-studio-harness-guidance-154/collaboration/build-review-phase-1.md).

## Milestone checkpoint — after phase 1 (US1: The record contract, reviewed before code (S1))

Paused 2026-12-16T04:01:37Z for batched manual testing + retro.

- [ ] Manual testing of phases up to 1 complete
- [ ] Retro notes recorded

To resume: append a line 'approved-by: <name> <date>' below, then run:
`scripts/auto-build-loop.sh wiki-studio-harness-guidance-154 --resume`

<!-- checkpoint-after-phase: 1 -->
approved-by: gosha70 2026-12-16

### Phase 2 complete — US2: The module, the function and its tests (S2, S4) (2026-12-16T21:05:45Z)
Review: PASS (see specs/wiki-studio-harness-guidance-154/collaboration/build-review-phase-2.md).

### Phase 3 complete — US3: The guide, the rollback procedure and the README (S5, S4) (2026-12-16T21:18:03Z)
Review: PASS (see specs/wiki-studio-harness-guidance-154/collaboration/build-review-phase-3.md).

### Phase 4 complete — US4: The CLI option, `info` and the layout line (S3) (2026-12-16T21:23:30Z)
Review: PASS (see specs/wiki-studio-harness-guidance-154/collaboration/build-review-phase-4.md).
Note (main session, 2026-12-17): run 1. This phase (`a1c7827`) applied cut 2 without its trigger and added only the `CLAUDE.md` line; the owner did not take the cut (`509d80c`). US4 was rebuilt in run 2, below.

### Phase 5 complete — US5: The owner texts (S6) (2026-12-16T21:30:03Z)
Review: PASS (see specs/wiki-studio-harness-guidance-154/collaboration/build-review-phase-5.md).

## Milestone checkpoint — after phase 5 (US5: The owner texts (S6))

Paused 2026-12-16T21:30:05Z for batched manual testing + retro.

- [ ] Manual testing of phases up to 5 complete
- [ ] Retro notes recorded

To resume: append a line 'approved-by: <name> <date>' below, then run:
`scripts/auto-build-loop.sh wiki-studio-harness-guidance-154 --resume`

<!-- checkpoint-after-phase: 5 -->

### Phase 4 complete — US4: The CLI option, `info` and the layout line (S3) (2026-12-16T21:54:24Z)
Review: PASS (see specs/wiki-studio-harness-guidance-154/collaboration/build-review-phase-4-rebuild.md).
Note (main session, 2026-12-17): run 2 (profile `advisory`, `--start-phase 4 --max-phases 4`), the rebuild of US4 as `f9eb249`; it parked on the phase cap before phase 5. The driver wrote this entry pointing at `build-review-phase-4.md`, which holds run 1's review of `a1c7827`; the pointer above is corrected to the copy of this run's review.
