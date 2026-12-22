# Origin alignment check — wiki-studio-memkernel-gate-150

Gate: phase complete (gate 3), after an amendment found by the build PR's
review at `b227fd6`. The approved FR-008 (and the spec's Why fact and the
plan's Handoff) said the governed arms inside memkernel's measurement image
were open as step 0 of gosha70/memkernel#168. memkernel completed step 0 on
2026-12-02 through gosha70/memkernel#177 (merged `db17c5e`; gosha70/memkernel#168 updated
2026-12-02T21:25:41Z): the 0.10.0 wheel is installed by sha256 as the library
and as the curator CLI, and the image's demo passed with the governed arms.
The status draft, FR-008, the Why fact and the Handoff now state that
completion and name the open gates (steps 2 and 4-8). The amendment changes
facts about memkernel's progress, not the scope: issue 150's point B1 asks
for a status comment, and the comment stays a status comment.

Sources: issue 150 re-read (unchanged, last updated 2026-11-26T19:04:15Z),
gosha70/memkernel#168 re-read (2026-12-02), gosha70/memkernel#177 (merged
2026-12-02T21:24:47Z, merge commit `db17c5e`). The other sources are those of
the 2026-12-01-2341 record.

Origin: https://github.com/gosha70/wiki-studio/issues/150

Origin claim:
> Issue 150 (filed by the owner on 2026-11-26): "make wiki-studio's claim
> in issue #75 ('the governed loop is executable today and needs no new
> code') true for the memkernel versions the coming measurement will use,
> and update #75 itself." Part A: run memkernel-compat and memkernel-loop
> against the newest memkernel release as well as 0.6.0, pinned exactly,
> keeping 0.6.0 for as long as the compatibility policy supports it; add a
> withdrawal case to tests/integration/test_release_b_loop.py run only
> against memkernel >= 0.7 (an approved page deprecated or deleted through
> the gate, the next governed import withdraws the memory, recall no longer
> returns it as current while its provenance stays readable), and a
> legacy-adoption case only if it is cheap; decide and write down whether
> quickstart-memkernel and its page move to the new pin, together or not at
> all; add docs/compatibility.md rows for wiki-studio 0.11.0 with each
> tested memkernel version, citing green CI run and job ids. Change nothing
> under src/; do not edit the recorded run or frozen evidence. Part B:
> draft a status comment for issue 75 (five listed points) and an amended
> "When this can close" section under eval/composition/; the owner posts
> them.

Working claim:
> `memkernel-compat` and `memkernel-loop` run once per memkernel version
> through a matrix of exact versions, 0.6.0 and 0.9.0 (PyPI's newest); 0.6.0
> stays because no compatibility policy retires it. The loop file gains a
> withdrawal case, skipped below memkernel 0.7 by a numerically compared,
> unit-tested version gate: an approved, imported page is deprecated through
> a guarded update and approved, and the next governed import withdraws the
> page's memory, which recall no longer returns while `get` still reads it
> with its reason. No legacy-adoption case: it needs two memkernel versions
> in one run, which is not cheap. The quickstart page and its job stay on
> 0.6.0 and move together in the 0.11.0 release PR, with the reason written
> in the spec and the job's comment and the move's requirements recorded.
> Two drafted texts under `eval/composition/` carry the issue 75 status
> comment with the issue's five points (the pin request included, noting
> memkernel's amendment already pins 0.10.0) plus what green CI does not
> show (the measurement's pinned pair is not tested by wiki-studio CI; it
> runs in memkernel's image since gosha70/memkernel#177; the gates still open
> in gosha70/memkernel#168 are named), and the amended closing section with
> its two requirements; the owner posts them. A follow-up PR adds rows for wiki-studio 0.11.0 (the version
> main carries, not yet on PyPI) with memkernel 0.6.0 and 0.9.0, citing the
> first green main run after the merge and each row's job ids. Nothing under
> `src/` or the frozen evidence changes; the recorder and demo job are not
> touched.

Mismatches:
  - none. Every Part A and Part B requirement maps to a requirement in
    `spec.md` ("Mapping to the issue"). The issue's open choices are decided
    within its own conditions: "deprecated or deleted" is met by deprecation
    (the gate has no delete action); the legacy-adoption case is not built
    under "only if it is cheap"; the quickstart stays, with its reason, as
    step 3 asks.
  - Beyond the issue, each needed by Part A's move to memkernel 0.9.0 and
    tied to a concrete failure: FR-004 (memkernel 0.9.0 makes the tests
    write their sync ledger under the working directory) and FR-006 (README
    and CHANGELOG would otherwise say CI tests 0.6.0 only). The deferred
    quickstart requirements R-1 to R-5 are recorded, not built.

Verdict: aligned
Confidence: high
