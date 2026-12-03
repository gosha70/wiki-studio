---
spec_mode: full
feature_id: wiki-studio-memkernel-gate-150
risk_category: integration
justification: "Adds a memkernel version matrix to two CI jobs, an integration case and a test-isolation fix, and drafts public texts for issue 75; more than two files and an integration boundary, so full. No src/ change."
status: approved
date: 2026-12-01
collaboration_mode: single
origin:
  issue: 150
  urls:
    - https://github.com/gosha70/wiki-studio/issues/150
    - https://github.com/gosha70/wiki-studio/issues/75
    - https://github.com/gosha70/memkernel/issues/168
    - https://github.com/gosha70/memkernel/blob/main/specs/memkernel-0-16-lifecycle-corrections/spec.md
  origin_claim: |
    Issue 150 (filed by the owner on 2026-11-26): "make wiki-studio's claim
    in issue #75 ('the governed loop is executable today and needs no new
    code') true for the memkernel versions the coming measurement will use,
    and update #75 itself." Part A: run memkernel-compat and memkernel-loop
    against the newest memkernel release as well as 0.6.0, pinned exactly,
    keeping 0.6.0 for as long as the compatibility policy supports it; add a
    withdrawal case to tests/integration/test_release_b_loop.py run only
    against memkernel >= 0.7 (an approved page deprecated or deleted through
    the gate, the next governed import withdraws the memory, recall no longer
    returns it as current while its provenance stays readable), and a
    legacy-adoption case only if it is cheap; decide and write down whether
    quickstart-memkernel and its page move to the new pin, together or not at
    all; add docs/compatibility.md rows for wiki-studio 0.11.0 with each
    tested memkernel version, citing green CI run and job ids. Change nothing
    under src/; do not edit the recorded run or frozen evidence. Part B:
    draft a status comment for issue 75 (five listed points) and an amended
    "When this can close" section under eval/composition/; the owner posts
    them. On 2026-12-01 the owner asked to "start with #75", chose issue 150
    as this repository's part of it, and, when the origin breaker fired on
    the first bundle, chose to rescope to the issue.
---

# Plan: the governed gate tested against current memkernel, and issue 75's texts

Read first: `CLAUDE.md`, `spec.md` (Why, Decisions, Deferred, Mapping),
`.github/workflows/ci.yml` (jobs `memkernel-compat` 86-120,
`memkernel-loop` 122-152, `quickstart-memkernel` 237-359),
`tests/integration/test_release_b_loop.py`,
`tests/integration/test_memkernel_clean_install.py` (56-68), `README.md`
(548-560), `docs/compatibility.md` (1-30),
`eval/composition/issue-10-comment.md` (its header form).

## Approach

`memkernel-compat` and `memkernel-loop` gain a `strategy.matrix` of exact
memkernel versions, 0.6.0 and 0.9.0; everything else in the jobs stays. The
quickstart page and job stay on 0.6.0 and move in the 0.11.0 release PR
(D1), whose requirements the spec records (R-1 to R-5). The recorder and the
demo job are untouched. The 2026-12-01 scratch runs (spec, Why) showed every
existing memkernel-backed test passing on 0.9.0, so the build is the matrix,
one integration case with a tested version gate, the state-directory fix,
wording, and two drafted texts.

## Files

| File | Change | FR |
|---|---|---|
| `.github/workflows/ci.yml` | version matrix in compat and loop; comments; the quickstart job's comment says why it stays | FR-001, FR-005 |
| `tests/integration/test_release_b_loop.py` | `TestWithdrawal`, the numeric version helper and its unit test; docstring | FR-002, FR-003 |
| `tests/integration/test_memkernel_clean_install.py` | `_service` keeps the state directory in the test root on 0.7+ | FR-004 |
| `README.md`, `CHANGELOG.md` | which memkernel CI tests; `[Unreleased]` → Changed | FR-006 |
| `eval/composition/issue-75-status-comment.md` | new | FR-007, FR-008 |
| `eval/composition/issue-75-when-this-can-close.md` | new | FR-009 |
| `docs/compatibility.md` | two 0.11.0 rows (follow-up PR) | FR-010 |

## Verification

- Per phase: `poetry run ruff check src/ tests/ eval/ examples/ conformance/ && poetry run ruff format --check src/ tests/ eval/ examples/ conformance/ && poetry run mypy src/ && poetry run pytest -q -p no:cacheprovider --cov=wiki_studio --cov-fail-under=92`.
- US1, in the main session from a clean clone at the build commit: both integration files in a fresh virtual environment with the built wheel and `memkernel==0.9.0` (nothing skipped, no `.memkernel/` left in the clone), and again with `memkernel==0.6.0` (only the withdrawal case skipped, with the 0.7.0 reason). The helper's unit test runs in the default suite.
- The `ci.yml` change is checked by the build PR's CI: four memkernel legs green, the skip pattern as above in the loop legs' `-rs` output.

## Runs and PRs

The build runs in the main session (no auto-build: its checks need network
installs of two memkernel releases). One commit per `## US<n>:` group in
`tasks.md`. PR 1 (this spec, draft) → owner approval → PR 2 (US1-US2; its
body closes nothing, because US3 lands after it) → merge → PR 3 (US3, the
rows; its body is the only text with a closing keyword, for issue 150).
Issue 75 stays open throughout.

## Handoff: what this change does not show

Green wiki-studio CI after this change tests main's wheel with memkernel
0.6.0 and 0.9.0. It does not test the measurement's pinned pair (wiki-studio
0.10.0 by wheel sha256 with the memkernel the measurement runs). That pair
runs in memkernel's measurement image since gosha70/memkernel#177 completed
step 0 of gosha70/memkernel#168 (amended 2026-12-02); the measurement gates
still open are steps 2 and 4-8 of gosha70/memkernel#168. The build PR's body and the issue 75
status comment (FR-008) both say so; neither claims measurement readiness.

## Risks

- memkernel 0.9.0 resolution on Python 3.11 in CI (the scratch run used
  3.13): the PR's CI is the check.
- A matrix renames the two jobs' checks; they are not required checks
  (spec, Why), so nothing blocks, but the compatibility rows must cite the
  per-leg job ids.
