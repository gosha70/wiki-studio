# Tasks: the governed gate tested against current memkernel, and issue 75's texts (issue 150)

<!-- status: approved -->
<!-- date: 2026-12-01 -->
<!-- One `## US<n>:` group = one commit. FR tags trace to spec.md. Built in the main session. No src/ change; no change to docs/quickstart-memkernel.md, its test, examples/correction-loop/ or docs/demo-correction-loop.md (spec, Constraints); no edit to frozen evidence. No closing keyword in any file or commit; only PR 3's body carries one, for issue 150. -->

## US1: compat and loop on memkernel 0.6.0 and 0.9.0, with a withdrawal case

| # | Task | File(s) | FR | Done |
|---|------|---------|----|------|
| 1 | `strategy.matrix` `mk_version: ["0.6.0", "0.9.0"]`, `fail-fast: false`, in `memkernel-compat` and `memkernel-loop`; job names carry the version; comments | `.github/workflows/ci.yml` | FR-001 | [ ] |
| 2 | `quickstart-memkernel` keeps 0.6.0; its comment says why and that the page and job move in the 0.11.0 release PR | `.github/workflows/ci.yml` | FR-005 | [ ] |
| 3 | `TestWithdrawal` with the skip through the numeric helper; the helper's unit test outside the memkernel skip; docstring | `tests/integration/test_release_b_loop.py` | FR-002, FR-003 | [ ] |
| 4 | `_service` passes `state_dir` inside the test root when the setting exists | `tests/integration/test_memkernel_clean_install.py` | FR-004 | [ ] |
| 5 | README line 555; CHANGELOG `[Unreleased]` → Changed | `README.md`, `CHANGELOG.md` | FR-006 | [ ] |
| 6 | From a clean clone: both integration files with the wheel and `memkernel==0.9.0` (nothing skipped, no `.memkernel/` left), then with `memkernel==0.6.0` (only the withdrawal case skipped, 0.7.0 reason) | — | FR-002, FR-003, FR-004 | [ ] |

## US2: issue 75's texts

| # | Task | File(s) | FR | Done |
|---|------|---------|----|------|
| 1 | The status comment: the five points, and the paragraph on what green CI does not show | `eval/composition/issue-75-status-comment.md` | FR-007, FR-008 | [ ] |
| 2 | The amended closing section | `eval/composition/issue-75-when-this-can-close.md` | FR-009 | [ ] |

## US3: compatibility rows for 0.11.0 (PR 3, after PR 2 merges)

| # | Task | File(s) | FR | Done |
|---|------|---------|----|------|
| 1 | Two rows, 0.11.0 with memkernel 0.6.0 and with 0.9.0, citing the first green main run after the merge and each row's job ids | `docs/compatibility.md` | FR-010 | [ ] |
