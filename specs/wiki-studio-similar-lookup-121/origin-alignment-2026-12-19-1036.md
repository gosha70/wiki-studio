# Origin alignment check — wiki-studio-similar-lookup-121

Gate: the bet pitch `specs/pitches/121-similar-lookup/pitch.md` was shaped
on 2026-12-17, on the owner's direction of that day: a lookup, not an
alert. The owner decided D1-D6 in the main session on 2026-12-17. D1 and
D3-D6 took their defaults. D2, a ninth MCP tool `similar`, went against the
default. The pitch passed external review and merged in PR #188. On the
owner's direct "yes", it was bet for cycle 16, and the cycle started in
PR #189.

The spec bundle was reviewed on PR #190:
- **The external review** of the uncommitted draft on `5adb747` accepted
  the design and all twelve open items. Its prototype in a scratch clone
  backed this up: the lookup equalled `discovery.similar_pages` on 250
  random wikis, the copy rule held every time, and the "page comes first"
  claim held in only 117 of 220 hints, so the spec keeps it fixture-only.
  The review asked for three wording fixes, all applied before the commit:
  - a letter-case sentence in the contract and the README;
  - a compatibility paragraph separating the 2026-10-28 host run, which
    already fails case 2, from the 2026-10-29 run;
  - the contract's first paragraph, without the verb and the tool.
- The owner accepted O1-O12 directly on 2026-12-18. The draft was
  committed as `549ca6a`, passed review, and merged as `6eb5213`.
- **The review of `549ca6a`** found one wrong line reference in FR-019, to
  be fixed at approval. The 2026-10-28 run fails the manifest's missing-key
  check (`conformance/mcp/run.py` 867-868), because its `protocol_version`
  is null. FR-019 had cited 874-875. It is corrected in this approval
  change, before this record was written.
- The owner approved the bundle directly on 2026-12-19 with all five
  phases, so cut 1 is not taken before the run.

Origin: wiki-studio issue #121, "Specify a near-duplicate finding based on
titles and summaries", still open. On 2026-11-26 the owner wrote on it that
it stays open for the after-the-fact audit. Three after-the-fact alert
rules were measured on cycle 10's frozen corpus, and all three stopped at
their bars:
- cycle 10 (`eval/duplicates/report.md`);
- cycle 12 (`eval/duplicate_audit/report.md`);
- cycle 13 (`eval/near_copy/report.md`).

Cycle 11's propose-time hint passed (`eval/similar/report.md`: the partner
was in the top 5 in 11 of 13 tries) and shipped. On 2026-12-17 the owner
chose a lookup on request over a fourth alert rule, and wants issue 121
done before the next release.

Working claim:
> For one existing page, `api.similar(page, paths)` lists the same-type
> pages most like it. It makes exactly the call the propose hint makes,
> `discovery.similar_pages` with the page itself excluded, on the current
> wiki state. It is read-only and model-free, and takes no lock. A curator
> runs it as `wiki-studio similar <page> [--json]`, a host calls the
> library, and an agent calls the ninth MCP tool `similar`, whose only
> argument is `path`. Its errors go through the adapter's existing mapping
> (exit 5, 7, 4), and a list that could not be computed is a normal result.
> ADR-0003 is amended in place, and both tool lists move to nine in the
> same phase, with a compatibility note for the two recorded host runs.
> `info` advertises `similar-lookup`. An explicit lookup ignores
> `WIKI_STUDIO_SIMILAR_PAGES`.
>
> The change adds no new measurement: the hint's measurement is the
> evidence, with the one stated difference that the page is in the index.
> It adds no findings kind or alert, no change to the hint or the ranker,
> no page-schema key or body convention, no new exit code, no runtime
> dependency and no release, and writes nothing in another repository. The
> build PR names issue 121 for closure after the owner posts the summary
> comment (D6).

Origin items, mapped:
- The `api.similar` contract, reviewed before code (pitch S1): US1, FR-001
  to FR-007. The reviewer's first focus area, no drift from the hint, is
  FR-003, and its tests are in FR-010.
- The function and its library tests (S1, S3): US2, FR-008 to FR-011.
- The verb, the README, the `info` capability and CHANGELOG (S2, S3, S4; D1,
  D3, D4): US3, FR-012 to FR-015.
- The ninth MCP tool, ADR-0003 and the suite (S6; D2): US4, FR-016 to
  FR-020. These cover the reviewer's second and third focus areas.
- The issue 121 comment draft, the invariant audit, the run's end with the
  build PR opened by hand (D6), and the cut order (S5): US5, FR-021 to
  FR-024.

Mismatches: none beyond the eight departures recorded in plan.md and the
pitch-citation drift it lists.

Verdict: aligned
Confidence: high
