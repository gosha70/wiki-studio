# Origin alignment check — wiki-studio-append-placement-210 (the draft spec)

Gate: plan approval. The bundle is a draft on branch
`spec/wiki-studio-append-placement-210` from main `30fd59b`, not committed.

Origin: issue 210 (open) and its "To decide" list; code-copilot-team PR 635,
where the curator moved the promote's index and log lines by hand; ADR 0006,
merged in PR 220 and accepted by the owner on 2026-12-26 with D1 to D4 as
proposed. The owner chose on 2026-12-26 to address the open issues before a
release and to start issue 210.

Origin items, mapped:
- "Whether an append can name a target section": answered by ADR 0006 as no
  change to the edit, a marker in the wiki instead; FR-001, FR-002, FR-004,
  FR-005.
- "Whether index.md entries get a description": ADR 0006 D3, no change to
  any writer; the spec's Constraints.
- "Whether a log line can go at the top, or follow a wiki's declared order":
  FR-006 (the log marker).
- "Use the wiki's verb form": ADR 0006 D4, no change; Constraints.
- "Needs a decision record in docs/adr/ first": ADR 0006, merged.
- The ADR's other decisions: lint refusals with code spans and fenced code
  ignored (FR-003), the dry run (FR-009), the capability (FR-010), the
  unchanged patch-set format and writers (Constraints), the root files only
  (FR-007, FR-003 (b)), the entry rule by list marker (FR-004), the log
  block in edit order (FR-006), older versions and `find` ties in the
  release notes (FR-013).
- The review notes on PR 220 for the build: a first line with no list
  marker is an entry of its own (FR-004); an empty section places the entry
  directly after the marker (FR-005).

Mismatches: none. The owner chose plan decisions P1 to P5 as proposed on
2026-12-26 (MCP result unchanged, the dry-run wording, `init` writes no
markers, the auto-build driver) and amended ADR 0006: a section ends at the
next heading of any level (FR-002). The amendment narrows where an entry
lands inside a section and changes nothing the issue asked.

Verdict: aligned
Confidence: high
