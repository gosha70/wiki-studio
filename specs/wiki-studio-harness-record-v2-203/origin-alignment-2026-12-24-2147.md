# Origin alignment check — wiki-studio-harness-record-v2-203 (approval)

Gate: plan approval. The owner approved the bundle directly on 2026-12-24
("approve", in the builder's session), after the external review passed it
at `0269ec5` (merged as PR 211, `54219be`).

This commit changes only the three status lines (`spec.md`, `plan.md`,
`tasks.md`: draft → approved) and adds `automation.json`, the run settings of
the plan's "Runs": branch `feature/wiki-studio-harness-record-v2-203`, three
phases with the milestone pause after US1 that `tasks.md` marks, the DeepSeek
correctness reviewer gating, and the repository's gate as `test.command`.

Origin: unchanged from `origin-alignment-2026-12-24-1610.md`. Since then the
first real use has landed: code-copilot-team PR 635 merged on 2026-12-24
(`b79cf29`), which meets issue 203's first condition. FR-013 already says to
name it as landed when US3 runs; no requirement changes.

Origin items, mapped: as in the 2026-12-24-1610 record. US1 to US3 remain;
the build PR will close issue 203, whose second condition (version 2, then
"provisional" removed) the build meets.

Mismatches: none.

Verdict: aligned
Confidence: high
