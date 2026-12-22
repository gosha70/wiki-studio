# Origin alignment check — wiki-studio-memkernel-gate-150

Gate: plan approval (gate 1), after resolution A. The review of PR #162 at
`4be2afb` found that the 2026-12-01-2002 record listed reduced or substituted
requirements (0.6.0 dropped from compat and loop, main-commit rows instead of
0.11.0 rows, no pin request, the recorder added) and still declared
`aligned`. The breaker fired and the owner chose "A) Rescope the working spec
to match the origin". The earlier records stay as written (append-only); this
record checks the rescoped bundle and supersedes them.

Sources read in full this session: wiki-studio issue 150 (open, last updated
2026-11-26T19:04:15Z, re-read for this record), wiki-studio issue 75,
gosha70/memkernel#168, and memkernel's
`specs/memkernel-0-16-lifecycle-corrections/spec.md` on its main.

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
> show, and the amended closing section with its two requirements; the owner
> posts them. A follow-up PR adds rows for wiki-studio 0.11.0 (the version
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
