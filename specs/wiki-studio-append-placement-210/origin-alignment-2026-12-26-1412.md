# Origin alignment check — wiki-studio-append-placement-210 (after the spec review)

Gate: plan approval. The bundle is a draft on branch
`spec/wiki-studio-append-placement-210` from main `30fd59b`, not committed;
re-checked after `plan.md` changed for the review of 2026-12-26.

Origin: issue 210 (open) and its "To decide" list; code-copilot-team PR 635;
ADR 0006 (merged in PR 220, accepted 2026-12-26, D1 to D4 as proposed). The
owner chose P1 to P5 as proposed and amended ADR 0006 on 2026-12-26: a
section ends at the next heading of any level.

What changed since the last check, all within the origin:
- FR-003 now names where lint really runs (`lint`, promote, the harness
  check, `nightly`; not `propose`), refuses near-miss markers in any case and
  spacing, never hides a `<!--` line in a code span, and checks only files
  named `index.md` or `log.md`.
- FR-007: an append to a missing root file fails as today.
- FR-009 and the plan's interfaces carry P3's "after the log marker".
- The plan splits the marker reader (`markers.py`) from the placement
  (`placement.py`) so `lint` and `placement` form no import cycle.
- ADR 0006 says only ATX headings start or end a section.
- Tasks: SC-1's test records today's bytes through `api.promote`; the layout
  lines in `CLAUDE.md`; `docs/mcp-adapter.md` says the MCP result shows no
  placements.

Mismatches: none. Each item maps to issue 210's questions as in the earlier
record, and none adds a writer change, a patch-set change or a release.

Verdict: aligned
Confidence: high
