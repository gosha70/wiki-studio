# Origin alignment check — wiki-studio-append-placement-210 (underlined headings)

Gate: plan approval. The bundle is a draft on branch
`spec/wiki-studio-append-placement-210` from main `30fd59b`; re-checked after
`plan.md` changed on 2026-12-26 for the owner's choice that underlined
headings count.

Origin: issue 210 (open) and its "To decide" list; code-copilot-team PR 635;
ADR 0006 (merged in PR 220, accepted 2026-12-26, D1 to D4 as proposed). The
owner chose P1 to P5 as proposed and amended ADR 0006 on 2026-12-26: a
section ends at the next heading of any level; after the spec's review the
owner agreed that setext (underlined) headings count as well as `#`
headings. This replaces the earlier record's line that only ATX headings
count.

What changed since the last check, all within the origin:
- FR-002: ATX and setext headings both start and end a section, as
  CommonMark reads them; a `---` thematic break is not a heading; the
  headings found are compared with `markdown-it-py` on random blocks.
- FR-003 (c): an index marker with no heading of either kind above it.
- FR-009: the dry run shows a setext heading by its text, without the
  underline.
- The ADR's amendment line and decision 2 say the same.

Mismatches: none. The change makes the owner's "any heading" true and
prevents the silent misplacement the markers exist to stop; no writer,
patch-set or release change.

Verdict: aligned
Confidence: high
