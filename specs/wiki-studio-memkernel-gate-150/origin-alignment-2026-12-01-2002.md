# Origin alignment check — wiki-studio-memkernel-gate-150

Gate: plan approval (gate 1), fired again after one spec edit made the
2026-12-01-2000 record stale: FR-012 (the integration tests' memkernel state
directory kept inside the test root) was added after both scratch copies the
memkernel 0.9.0 tests ran in were found holding untracked
`.memkernel/state/wiki-sync/` folders. The origin sources are unchanged since
the previous record (issue 150 last updated 2026-11-26T19:04Z), which read
them in full this session.

Origin: https://github.com/gosha70/wiki-studio/issues/150

Origin claim:
> Issue 150 (filed by the owner on 2026-11-26): "make wiki-studio's claim
> in issue #75 ('the governed loop is executable today and needs no new
> code') true for the memkernel versions the coming measurement will use,
> and update #75 itself." Part A: run memkernel-compat and memkernel-loop
> against the newest memkernel release, pinned exactly; add a withdrawal
> case to tests/integration/test_release_b_loop.py run only against
> memkernel >= 0.7 (an approved page deprecated or deleted through the
> gate, the next governed import withdraws the memory, recall no longer
> returns it as current while its provenance stays readable); decide and
> write down whether quickstart-memkernel and its page move to the new pin,
> together or not at all; add docs/compatibility.md rows citing green CI
> runs. Change nothing under src/; do not edit the recorded run or frozen
> evidence. Part B: draft a status comment for issue 75 and an amended
> "When this can close" section under eval/composition/; the owner posts
> them.

Working claim:
> `memkernel-compat` and `memkernel-loop` install memkernel 0.9.0 (PyPI's
> newest, pinned exactly) instead of 0.6.0, and the loop file gains a
> withdrawal case, skipped below memkernel 0.7: an approved, imported page is
> deprecated through a guarded update and approved, and the next governed
> import withdraws the page's memory, which recall no longer returns while
> `get` still reads it with its reason. The quickstart page and its job stay
> on 0.6.0, with the reason written in the spec and the job's comment, and
> move together in the 0.11.0 release PR under recorded requirements. The
> correction-loop recorder moves to 0.9.0, checked by one recorder run; the
> committed run is untouched. Two drafted texts under `eval/composition/`
> carry the issue 75 status comment (with what green CI does not show) and
> the amended closing section; the owner posts them. A follow-up PR adds two
> compatibility rows naming main commits, with memkernel 0.6.0 and 0.9.0,
> each citing a green main run. Nothing under `src/` or the frozen evidence
> changes.

Mismatches:
  - The issue asks for the newest release "as well as 0.6.0", kept while the
    compatibility policy supports it; the jobs test 0.9.0 only. No written
    policy exists; owner decision D1 (2026-12-01). The last 0.6.0 run is kept
    as a compatibility row.
  - The issue asks for rows "for wiki-studio 0.11.0"; 0.11.0 is not released,
    so the rows name main commits and say so (owner decision D2).
  - Part B's request that memkernel pin an exact wiki-studio version with the
    wheel's sha256 is already met (memkernel's amendment for its issue 167);
    the comment acknowledges it and states the untested pair (owner decision
    D3; FR-009).
  - "Deprecated or deleted": deprecated only, because the gate has no delete
    action. The optional legacy-adoption case ("only if it is cheap") is not
    built: with D1 it needs two memkernel versions in one job.
  - Beyond the issue: the correction-loop recorder moves to 0.9.0 (owner
    decision D5).
  - Beyond the issue: FR-012, a one-line test change so the memkernel 0.9.0
    integration tests write their sync ledger inside their temporary root;
    needed by Part A's move to memkernel >= 0.7, which added that ledger.
  - Step 3 is answered "not now" (owner decision D4, revised after the plan
    review): the page's install line pins the unreleased 0.11.0. This is the
    decision the issue asks for, written down with its reason.

Verdict: aligned
Confidence: high
