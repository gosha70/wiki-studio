# Origin alignment check — wiki-studio-near-copy-121

Gate: the bet pitch `specs/pitches/121-near-copy-audit/pitch.md` was shaped
and revised twice after external review in PR #165 (supersessions not
targeted and not scored as true; labelling blind to every candidate's output
until the freeze; no promise that the kind never flags a supersession), bet
for cycle 13 in PR #166 on the owner's direct "Yes, bet for cycle 13"
(2026-12-03), and the cycle started in PR #167. The owner decided D1-D3 on
2026-12-03, each on its default, and added the protocol clarifications the
pitch's bet log records.

The spec bundle was reviewed on PR #168 in four rounds:
- **The first review** (`fb7a276`) asked for five fixes: the sweep test kept
  under trigger 2, the closing-keyword check limited to new lines, the
  driver's `hill.json` allowed in the grouping and sweep commits, the scorer
  frozen between the two runs, and the measured pages qualified by section
  heading. Applied in `027f1cd`.
- **The second review** (`027f1cd`) asked that the scorer's bytes be recorded
  in both results files at run time with commit `D` inside the audit range,
  and that "decision pages only" be qualified everywhere. Applied in
  `e16cd5e`, with post-hoc readings moved to their own script.
- **The third review** (`e16cd5e`) asked for one post-hoc destination.
  Applied in `87abe08`.
- **The fourth review** (`87abe08`) found nothing. The PR merged as
  `3c76932`.
- The spec's open items O1-O15 were decided by the owner on 2026-12-04
  (plan, "Open items for the spec review"): all on their defaults except
  O11, where the owner chose every content type
  (`schema.PROMOTABLE_PAGE_TYPES`, 7 types).
- The owner approved the bundle directly on 2026-12-04.

Origin: wiki-studio issue #121, "Specify a near-duplicate finding based on
titles and summaries", still open. Cycle 10 measured title and first
paragraph overlap (3 of 8, no finding); cycle 11 shipped the writing-time
`propose` hint; cycle 12's mutual rank stopped at its development stage
(mutual top-1: 4 true, 47 false on 299 pages). The owner's call on
2026-12-03: try a near-copy audit by word shingles, scoped to the
`redundant` disposition.

Working claim:
> Measure first whether word-triple overlap over a page's title and body
> (jaccard-0.50, jaccard-0.30 or containment-0.80, each with at least 3
> shared triples) can flag near-copies already in a wiki without drowning
> them in false pairs: a protocol frozen and reviewed by the owner before
> any score; a development stage on cycle 10's frozen corpus that stops the
> bet unless one candidate finds at least 3 of its 5 `redundant` pairs with
> false pairs not above found, and alone selects the one candidate the
> held-out set may see; a held-out set from wiki-studio's own spec and pitch
> decisions at `7aed012` and memkernel's three directories, labelled in two
> passes blind to every candidate's output, reviewed by the owner and
> frozen; a bar of at least 8 `redundant` pairs, three quarters found, false
> not above found, and at least 2 found pairs that are not restatements,
> with two testability rules. Only with a pass, ship a model-free
> `near-copy` findings kind that never blocks, compares same-type pages of
> every content type, is silenced per pair by a related line (ADR-0006),
> reports a `near_copy_check` object, has an off switch read by both
> constructors, and stays within 10 s on a 500-page wiki. Nothing changes in
> `lint`, `find`'s ranking, the schema, exit codes, MCP tools,
> `findings_version` or dependencies; no model; findings writes nothing; no
> release step; issue 121 is closed by no PR.

Origin items, mapped:
- Measure first (pitch S1-S4, D1-D3, the protocol clarifications): US1-US8,
  FR-001 to FR-039.
- The kind and its switch (S5, only with a pass): US9-US10, FR-040 to
  FR-046.
- ADR-0006 and the documents (S6, only with a pass): US11, FR-047 to FR-050.
- Fail paths: trigger 0 (FR-021), the run-1 circuit breaker (FR-038,
  triggers 1-4) and trigger 5 (FR-050); the amendment fills FR-039's
  verdict slot.

Mismatches: none beyond the departures recorded in plan.md (1-15) and the
owner's O11 choice above.

Verdict: aligned
Confidence: high
