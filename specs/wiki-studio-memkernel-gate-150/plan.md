---
spec_mode: full
feature_id: wiki-studio-memkernel-gate-150
risk_category: integration
justification: "Changes two blocking CI jobs and the recorder to a new memkernel release, adds an integration case, and drafts public texts for issue 75; more than two files and an integration boundary, so full. No src/ change."
status: draft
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
    against the newest memkernel release, pinned exactly; add a withdrawal
    case to tests/integration/test_release_b_loop.py run only against
    memkernel >= 0.7 (an approved page deprecated or deleted through the
    gate, the next governed import withdraws the memory, recall no longer
    returns it as current while its provenance stays readable); decide and
    write down whether quickstart-memkernel and its page move to the new pin,
    together or not at all; add docs/compatibility.md rows citing green CI
    runs. Change nothing under src/; do not edit the recorded run or frozen
    evidence. Part B: draft a status comment for issue 75 and an amended
    "When this can close" section under eval/composition/; the owner posts
    them. On 2026-12-01 the owner asked to "start with #75", chose issue 150
    as this repository's part of it, and answered D1-D5 (spec.md), revising
    D4 after a plan review.
---

# Plan: the governed gate tested against current memkernel, and issue 75's texts

Read first: `CLAUDE.md`, `spec.md` (Why, Decisions, Deferred, Departures),
`.github/workflows/ci.yml` (jobs `memkernel-compat` 86-120,
`memkernel-loop` 122-152, `quickstart-memkernel` 237-359,
`demo-correction-loop` 361-), `tests/integration/test_release_b_loop.py`,
`examples/correction-loop/record.py` (1-60), `examples/correction-loop/README.md`,
`docs/demo-correction-loop.md` (45-56), `README.md` (548-560),
`eval/composition/issue-10-comment.md` (its header form).

## Approach

The pins change in place: `memkernel-compat`, `memkernel-loop` and the
recorder go from 0.6.0 to 0.9.0; no matrix and no new job (D1, D5). The
quickstart page and job stay on 0.6.0 and move in the 0.11.0 release PR
(D4), whose requirements the spec records (R-1 to R-5). The 2026-12-01
scratch runs (spec, Why) showed every existing memkernel-backed test passing
on 0.9.0, so the build is pin changes, one integration case, wording, and two
drafted texts.

## Files

| File | Change | FR |
|---|---|---|
| `.github/workflows/ci.yml` | `MK_VERSION` 0.9.0 in compat and loop; comments; the quickstart job's comment says why it stays; the demo job comment | FR-001, FR-005, FR-007 |
| `tests/integration/test_release_b_loop.py` | `TestWithdrawal`; docstring | FR-002, FR-003 |
| `tests/integration/test_memkernel_clean_install.py` | `_service` keeps the state directory in the test root | FR-012 |
| `README.md`, `CHANGELOG.md` | which memkernel CI tests; `[Unreleased]` → Changed | FR-006 |
| `examples/correction-loop/record.py`, `README.md`; `docs/demo-correction-loop.md` | 0.9.0 for new runs | FR-007 |
| `eval/composition/issue-75-status-comment.md` | new | FR-008, FR-009 |
| `eval/composition/issue-75-when-this-can-close.md` | new | FR-010 |
| `docs/compatibility.md` | two rows and the mcp sentence (follow-up PR) | FR-011 |

## Verification

- Per phase: `poetry run ruff check src/ tests/ eval/ examples/ conformance/ && poetry run ruff format --check src/ tests/ eval/ examples/ conformance/ && poetry run mypy src/ && poetry run pytest -q -p no:cacheprovider --cov=wiki_studio --cov-fail-under=92`.
- US1: both integration files run in a fresh virtual environment with the built wheel and `memkernel==0.9.0` (the CI jobs' steps), the withdrawal case not skipped.
- US2: FR-007's recorder run, exit 0.
- The build PR's CI green on its head before review.

## Runs and PRs

The build runs in the main session (no auto-build: a phase needs network
installs and a recorder run). One commit per `## US<n>:` group in
`tasks.md`. PR 1 (this spec, draft) → owner approval → PR 2 (US1-US3; its
body closes nothing, because US4 lands after it) → merge → PR 3 (US4, the
rows; its body is the only text with a closing keyword, for issue 150).
Issue 75 stays open throughout.

## Handoff: what this change does not show

Green wiki-studio CI after this change tests main's wheel with memkernel
0.9.0. It does not test the measurement's pinned pair (wiki-studio 0.10.0 by
wheel sha256 with the memkernel the measurement runs), and it does not run
the governed arms inside memkernel's measurement image; that check is open as
step 0 of gosha70/memkernel#168. The build PR's body and the issue 75 status
comment (FR-009) both say so; neither claims measurement readiness.

## Risks

- memkernel 0.9.0 resolution on Python 3.11 in CI (the scratch run used
  3.13): the PR's CI is the check.
- The recorder installs torch and chromadb (about 4 minutes, 3 GB); run it in
  the scratchpad.
