# Origin alignment check — wiki-studio-harness-guidance-154 (the pause after US1)

Gate: re-check at the milestone pause after US1. The run's branch
`feature/wiki-studio-harness-guidance-154` holds US1 as `d1f8b23` (the record
section, `docs/harness-guidance.md`), with its review artifact `fec6240` and
hill chart `c0de074`. The session ended normally (29 turns, $1.56). The
driver's gate passed at 93.61 percent coverage, and the DeepSeek review
passed in round 1 with no bypass. No code exists and no PR was opened.

The external reviewer passed the section on 2026-12-16 against FR-001 to
FR-008, with the pause changes below applied on top of `c0de074`. memkernel's
lesson schema version 1 was checked at `434a511`: all 13 fields are mapped.
The owner signed off directly on 2026-12-16, with the reviewer's one optional
wording change.

The pause changes, one main-session commit (O18):
- FR-006 and the section's "Older records": a live page without a
  `last_reviewed` key is refused by name (exit 4, as before under "not a
  calendar date"), with a case 8 test (plan, departure 10).
- The plan's risk that memkernel's `434a511` is not in the local checkout is
  removed; the commit is present and was read.
- FR-004 and the section's "Unsafe text": a passing record "is built to
  render" exactly five H2 headings, and the tests check it. Before, the text
  said it "always renders" them.

Origin and working claim: unchanged from
`origin-alignment-2026-12-15-2143.md`. Issue 154 (open) and the Harness² epic
gosha70/code-copilot-team#552 are as recorded there. None of the changes adds
a field, an exit code, a page type or a write; each makes a stated rule more
exact.

Origin items, mapped: as in the 2026-12-15 record. US1 (FR-001 to FR-008)
is done and signed off; US2 to US5 remain, and the run resumes with US2.

Mismatches: none beyond the ten departures recorded in plan.md.

Verdict: aligned
Confidence: high
