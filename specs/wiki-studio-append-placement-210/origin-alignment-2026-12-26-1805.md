# Origin alignment check — wiki-studio-append-placement-210 (a marker ends a paragraph)

Gate: plan approval. Re-checked after `plan.md` changed on 2026-12-26 for the
review of PR 221 at `f810c1a`.

Origin: as in the record of 17:42 (issue 210, code-copilot-team PR 635, ADR
0006 as amended on 2026-12-26, the owner's P1 to P5).

What changed: FR-002, the plan's heading reader and task 3 say that a
one-line HTML comment, a marker included, ends a paragraph, so a `---` after
it is a thematic break and a `===` after it is text (checked with
markdown-it-py 4.2.0), and the random heading test puts marker lines next to
text, `---` and `===`.

Mismatches: none. The change keeps headings read as CommonMark reads them,
which ADR 0006 as amended asks for; no writer, patch-set or release change.

Verdict: aligned
Confidence: high
