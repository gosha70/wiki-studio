<!-- Replacement for the "When this can close" section of
gosha70/wiki-studio#75 (wiki-studio-memkernel-gate-150 FR-009, and
wiki-studio-gate-check-75 FR-009 for requirement 2's draft sentence). Not
edited into the issue by the build: the owner replaces the issue's section
with this text. The first paragraph is the issue's existing condition,
unchanged; the two numbered requirements are added. -->

## When this can close

When a preregistered measured run on a calibrated task set has been run and
its results are published, with the arms separated in the report or the
report saying they are not. Until then the published 0.5.0 run stays a
ceiling result and no claim follows from it.

The published report must also contain:

1. **The calibration result, task by task.** For every task in the
   calibrated set, the negative control (`bare`) fails and the informed
   reference passes. A task where `bare` reaches the informed answer is at
   ceiling, and a task the informed reference cannot answer is a broken
   prompt; neither belongs in the calibrated set
   ([`eval/composition/design.md`](https://github.com/gosha70/wiki-studio/blob/main/eval/composition/design.md)
   §2.1, requirement 1).
2. **The gate-record check for the composition arm.** Every content page the
   arm landed has a committed receipt, an approval record for its live
   sha256 and a `review_state` of `approved` whose `approved_sha256` equals
   the page's end-state sha256. A page missing any of these is a gate breach,
   and the breach count is reported as part of the arm's result. An unapproved
   draft that landed through the gate is not a breach; it is counted apart as
   an unreviewed draft. A report may count by a stricter rule if it says so.
   ([`eval/composition/design.md`](https://github.com/gosha70/wiki-studio/blob/main/eval/composition/design.md)
   §3.4).
