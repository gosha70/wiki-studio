# Tasks: the governed gate tested against current memkernel, and issue 75's texts (issue 150)

<!-- status: draft -->
<!-- date: 2026-12-01 -->
<!-- One `## US<n>:` group = one commit. FR tags trace to spec.md. Built in the main session. No src/ change; no change to docs/quickstart-memkernel.md or its test (D4); no edit to frozen evidence (spec, Constraints). No closing keyword in any file or commit; only PR 3's body carries one, for issue 150. -->

## US1: compat and loop on memkernel 0.9.0, with a withdrawal case

| # | Task | File(s) | FR | Done |
|---|------|---------|----|------|
| 1 | `MK_VERSION: "0.9.0"` in `memkernel-compat` and `memkernel-loop`; comments name 0.9.0 | `.github/workflows/ci.yml` | FR-001 | [ ] |
| 2 | `quickstart-memkernel` keeps 0.6.0; its comment says why and that the page and job move in the 0.11.0 release PR | `.github/workflows/ci.yml` | FR-005 | [ ] |
| 3 | `TestWithdrawal` with the version skip; docstring names 0.9.0 | `tests/integration/test_release_b_loop.py` | FR-002, FR-003 | [ ] |
| 4 | README line 555; CHANGELOG `[Unreleased]` → Changed | `README.md`, `CHANGELOG.md` | FR-006 | [ ] |
| 5 | `_service` keeps memkernel's state directory inside the test root when the setting exists | `tests/integration/test_memkernel_clean_install.py` | FR-012 | [ ] |
| 6 | Run both integration files against the wheel and `memkernel==0.9.0` from a clean clone; the new case passes, nothing skipped, and no `.memkernel/` appears in the clone | — | FR-002, FR-012 | [ ] |

## US2: the correction-loop recorder on memkernel 0.9.0

| # | Task | File(s) | FR | Done |
|---|------|---------|----|------|
| 1 | `MK_VERSION = "0.9.0"`, docstring; README; job comment; one sentence in the demo page | `examples/correction-loop/record.py`, `examples/correction-loop/README.md`, `.github/workflows/ci.yml`, `docs/demo-correction-loop.md` | FR-007 | [ ] |
| 2 | One recorder run from a clean clone at this commit, exit 0; output not committed | — | FR-007 | [ ] |

## US3: issue 75's texts

| # | Task | File(s) | FR | Done |
|---|------|---------|----|------|
| 1 | The status comment, with the paragraph on what green CI does not show | `eval/composition/issue-75-status-comment.md` | FR-008, FR-009 | [ ] |
| 2 | The amended closing section | `eval/composition/issue-75-when-this-can-close.md` | FR-010 | [ ] |

## US4: compatibility rows (PR 3, after PR 2 merges)

| # | Task | File(s) | FR | Done |
|---|------|---------|----|------|
| 1 | Row: main at `2cef8a7` with memkernel 0.6.0, run 46740351277 | `docs/compatibility.md` | FR-011 | [ ] |
| 2 | Row: main at the PR 2 merge with memkernel 0.9.0, its green run and job ids; the mcp sentence | `docs/compatibility.md` | FR-011 | [ ] |
