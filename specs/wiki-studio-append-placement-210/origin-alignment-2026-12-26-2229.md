# Origin alignment check — wiki-studio-append-placement-210 (approval)

Gate: plan approval. The owner approved the spec, plan and tasks on
2026-12-26 as merged at `a46a9d4` (PR 221), and asked for one addition to
task 3's tests.

Origin: as in the record of 18:05 (issue 210, code-copilot-team PR 635, ADR
0006 as amended on 2026-12-26, the owner's P1 to P5).

What changed: the three status lines read `approved`, each with the owner's
sign-off and date; task 3 adds the case of a code span opened on one line
with a mistyped `<!-- wiki-studio:` marker in the middle of the next line,
refused by lint because code spans are read one line at a time (FR-003, as
already specified). Nothing else in the spec, plan or tasks changed.

Mismatches: none.

Verdict: aligned
Confidence: high
