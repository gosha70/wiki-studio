---
spec_mode: full
feature_id: wiki-studio-memkernel-gate-150
risk_category: integration
status: approved
date: 2026-12-01
---

# Spec: the governed gate tested against current memkernel, and issue 75's texts (issue 150)

Origin: wiki-studio issue 150 (filed by the owner, 2026-11-26), the
wiki-studio side of issue 75. The origin block is in `plan.md`'s frontmatter.
Rescoped to the issue on 2026-12-01: a review found the first bundle departed
from the issue in five places, the origin breaker fired, and the owner chose
"A) rescope the working spec to match the origin". This bundle follows the
issue's text; the choices the issue leaves open are recorded under
"Decisions".

## Why

Issue 75 says the governed loop "is executable today and needs no new code".
That is tested only against memkernel 0.6.0: `ci.yml` pins `MK_VERSION`
`0.6.0` in `memkernel-compat`, `memkernel-loop` and `quickstart-memkernel`.
memkernel's measurement for issue 75 (memkernel spec
`memkernel-0-16-lifecycle-corrections`, D4) uses withdrawal, which needs
memkernel 0.7 or newer. PyPI's newest memkernel is 0.9.0 (2026-11-16).

Facts checked on 2026-12-01 from main `2cef8a7`, in a scratch clone with the
built wheel and `memkernel==0.9.0` from PyPI in a fresh virtual environment
(`pip check` clean):

- `tests/integration/test_memkernel_clean_install.py` and
  `tests/integration/test_release_b_loop.py`: 12 passed, none skipped.
- `tests/integration/test_quickstart_memkernel.py` with the embedding model
  at the pinned revision: 7 passed, 11 subtests passed.
- A throwaway withdrawal case passed: an approved, imported page set to
  `status: deprecated` by a guarded update and approved again is reported
  by the next governed import as `withdrawn` (reason `deprecated`); `recall`
  no longer returns the page's memory; `get(ref_id)` still returns it with
  `withdrawn_reason: deprecated`. The memory first retained (the export's
  source) stays live: withdrawal takes out the page's memory only.
- With memkernel 0.9.0 the integration tests write memkernel's wiki sync
  ledger to `.memkernel/state/wiki-sync/wiki-studio-compat-*` under the
  current working directory, outside the test's temporary root (observed as
  untracked folders in both scratch copies the tests ran in).
- memkernel 0.9.0 requires `mcp>=2.3,<3`, the same range as
  `wiki-studio[mcp]`; the `memkernel` and `wiki-studio-mcp` console scripts
  install into one environment, and `memkernel --version` prints and exits.
- `pyproject.toml` on main carries version 0.11.0, which is not on PyPI yet
  (PyPI's newest is 0.10.0; no tag; `CHANGELOG.md`'s `[0.11.0]` heading has
  no date). `docs/quickstart-memkernel.md` has shown `wiki-studio==0.11.0`
  since the release-preparation commit `4b1d4fa` (2026-11-23); CI's dry run
  resolves it only through `--find-links dist/`.
- The quickstart's `.mcp.json` launches memkernel from
  `/Users/you/.local/bin/memkernel` and wiki-studio from
  `/Users/you/.venvs/wiki-studio-mcp/bin/wiki-studio-mcp`. No test reads
  those paths.
- The gate has no delete action (`PageAction` is `create`, `update`,
  `append-log`, `append-index`), so the issue's "deprecated or deleted" is
  met by deprecation.
- memkernel's spec amendment for its issue 167 (merged in memkernel
  `abfeaaf`) pins wiki-studio 0.10.0 by wheel sha256 for the governed arms.
  CI tests main's wheel, not 0.10.0, so the measurement's pinned pair is not
  a pair wiki-studio CI tests. (Amended 2026-12-02:) memkernel's measurement
  image runs that pair: step 0 of gosha70/memkernel#168 was completed by
  gosha70/memkernel#177 (merged `db17c5e`, 2026-12-02), which installs the
  0.10.0 wheel by sha256 as the library and as the curator CLI; the image's
  demo passed with the governed arms. Steps 2 and 4-8 of gosha70/memkernel#168 remain open.
- memkernel's jobs are not required status checks on main (the required
  checks are Lint & Format, Type Check, Tests 3.11-3.13, Security Scan,
  Build Check, External review on record), so renaming them per version
  blocks nothing.

## Decisions

The issue leaves three choices open. D1 is the owner's answer (2026-12-01);
D2 and D3 apply the issue's own conditions ("only if it is cheap", "for as
long as the compatibility policy still supports it") under the rescope the
owner chose.

- **D1 — the quickstart (issue step 3).** `docs/quickstart-memkernel.md`
  and the `quickstart-memkernel` job **stay on memkernel 0.6.0 in this change
  and move together in the 0.11.0 release PR**, when `wiki-studio==0.11.0`
  installs from PyPI. Why: the page's install line pins wiki-studio 0.11.0,
  which no reader can install yet, and a one-environment line pinning it
  would publish a second command that fails outside CI. The move's
  requirements are recorded under "Deferred to the 0.11.0 release PR".
- **D2 — the legacy-adoption case ("only if it is cheap").** Not built: it
  needs a store written by a 0.6-era import and then imported by 0.9.0, two
  memkernel versions in one test run, which is not cheap.
- **D3 — how long 0.6.0 stays.** No written compatibility policy exists, so
  nothing retires 0.6.0; it stays in both jobs.

## User Scenarios

### US1: compat and loop test memkernel 0.9.0 as well as 0.6.0, with a withdrawal case (Priority: HIGH, core)

A maintainer reading CI sees the compat and loop cases run against memkernel
0.6.0 and 0.9.0, each pinned exactly, including a case where an approved
page deprecated through the gate withdraws its memory on the next governed
import.

### US2: Issue 75's texts, drafted for the owner (Priority: HIGH, core)

The owner posts a status comment on issue 75 and replaces its "When this can
close" section from two committed files; the build posts nothing. A reader of
the comment cannot mistake green wiki-studio CI for measurement readiness.

### US3: Compatibility rows for 0.11.0 (Priority: HIGH, core; after merge)

`docs/compatibility.md` lists wiki-studio 0.11.0 with memkernel 0.6.0 and
with memkernel 0.9.0, each citing a green CI run and its job ids.

## Requirements

### US1 — compat and loop on 0.6.0 and 0.9.0

- **FR-001** `ci.yml` `memkernel-compat` and `memkernel-loop` each run once
  per memkernel version through a `strategy.matrix` of exact versions
  `["0.6.0", "0.9.0"]` (`fail-fast: false`), installing
  `memkernel==${{ matrix.mk_version }}`; each job's `name` includes the
  version, so every leg has its own check name and job id. The comments name
  both versions (0.9.0: PyPI, tag `v0.9.0`, 2026-11-16) and say 0.6.0 stays
  while no compatibility policy retires it (D3).
- **FR-002** `tests/integration/test_release_b_loop.py` gains one case,
  `TestWithdrawal`: retain, export, make stable, approve, governed import
  (the page's memory is imported); a guarded update to `status: deprecated`
  through `api.propose` and `api.promote`; `api.approve`; governed import.
  It asserts: the second report's `withdrawn` holds exactly the page's
  memory with reason `deprecated`; that memory is absent from
  `service.list_memories()` and from `service.recall(...)` results;
  `service.get(ref_id, touch=False)` returns it with `withdrawn_reason`
  `deprecated` and its content unchanged. Assertions are by the page
  memory's `ref_id`, never by content, because the retained source memory
  stays live (Why, fourth fact).
- **FR-003** The case is skipped when the installed memkernel is older than
  0.7.0, with a reason naming 0.7.0. The version is read with
  `importlib.metadata.version` and compared numerically by one module-level
  helper (release components as integers, never strings), and the skip
  applies to `TestWithdrawal` alone. The boundary is verified two ways:
  - a unit test of the helper, outside the memkernel skip so it runs in the
    default suite: `0.6.0` and `0.6.9` below, `0.7.0`, `0.9.0` and `0.10.0`
    at or above (the last catches a string comparison);
  - the CI legs: on the 0.6.0 leg of `memkernel-loop` the withdrawal case is
    the only skipped case, with the 0.7.0 reason; on the 0.9.0 leg nothing
    is skipped. The main session checks both locally before the build PR.
  The module docstring says the cases are never skipped in the job except
  the withdrawal case below memkernel 0.7.
- **FR-004** `_service` in `tests/integration/test_memkernel_clean_install.py`
  passes `state_dir=str(root / ".memkernel" / "state")` when
  `MemKernelSettings` has that field (memkernel 0.7 and newer), so the wiki
  sync ledger stays inside the test's temporary root (Why, fifth fact). On
  0.6.0 nothing is passed.
- **FR-005** The `quickstart-memkernel` job keeps `MK_VERSION: "0.6.0"`; its
  comment says why (D1) and that the page and the job move together in the
  0.11.0 release PR.
- **FR-006** README line 555 ("CI tests this release with memkernel 0.6.0")
  names both versions: the bridge and loop jobs test 0.6.0 and 0.9.0, the
  composition quickstart 0.6.0. `CHANGELOG.md` `[Unreleased]` → Changed
  records that CI tests the bridge and loop against memkernel 0.9.0 as well.

### US2 — issue 75's texts

- **FR-007** `eval/composition/issue-75-status-comment.md`, headed by an HTML
  comment saying it is not posted by the build, as
  `eval/composition/issue-10-comment.md` is. Body, the five points issue 150
  lists:
  1. memkernel's spec `memkernel-0-16-lifecycle-corrections` approved on
     2026-11-19, adopting gosha70/memkernel#90's design with 12 chains (D7),
     a `claude_md` arm unless the budget rules it out (D2), withdrawal in
     scope (D4) and the scripted curator as the primary arm (D3), linked;
  2. issue 75's dependency 6 ("memkernel 0.7 for withdrawal") satisfied:
     memkernel 0.7.0 shipped on 2026-11-04;
  3. the recorded correction-loop run committed at
     `examples/correction-loop/runs/2026-11-04-wiki-studio-0.8.1-memkernel-0.6.0/`,
     and that issue 75's design permalink predates that commit;
  4. the request that memkernel's preregistration pin an exact wiki-studio
     version, with the wheel's sha256, for the governed arm, as the 0.4.1 arm
     pinned its files, noting that `memkernel[wiki]` accepts
     `>=0.7.0,<1` and that memkernel's spec amendment (gosha70/memkernel#167)
     already pins 0.10.0 by wheel sha256, so the request is to keep that pin
     in the preregistration;
  5. Part A's result: the memkernel versions the gate is tested against
     (compat and loop on 0.6.0 and 0.9.0; the quickstart on 0.6.0 until the
     0.11.0 release, with D1's reason).
  Every memkernel reference is written `gosha70/memkernel#N` or as a full URL.
- **FR-008** The status comment states, in its own paragraph, what green
  wiki-studio CI does **not** show: it tests main's wheel, not the
  measurement's pinned pair (wiki-studio 0.10.0 by wheel sha256 with the
  memkernel the measurement runs). It says that pair is exercised in
  memkernel's measurement image, since step 0 of gosha70/memkernel#168 was
  completed by gosha70/memkernel#177 (merged `db17c5e`, 2026-12-02), names
  the measurement gates still open in gosha70/memkernel#168 (step 2, the `CLAUDE.md` check;
  steps 4-5, the calibration's preregistration, budget and run; step 6, the
  report's primary endpoint; steps 7-8, the measured run's preregistration,
  budget, run and report), and says measurement readiness is decided there.
  (Amended 2026-12-02: the approved wording said step 0 was open; it was
  completed the same day, before the build PR.)
- **FR-009** `eval/composition/issue-75-when-this-can-close.md`: the amended
  "When this can close" section. It keeps the existing condition and adds two
  requirements to the published report: the calibration result task by task
  (the negative control fails, the informed reference passes), and the
  gate-record check for the composition arm (every landed page has a receipt,
  an approval record and an approved `review_state`, with the breach count
  reported). It cites `eval/composition/design.md` §2.1 and §3.4.

### US3 — compatibility rows (follow-up PR after merge)

- **FR-010** `docs/compatibility.md` gains two rows in the existing row
  format: wiki-studio 0.11.0 with memkernel 0.6.0, and wiki-studio 0.11.0
  with memkernel 0.9.0. Both cite the first green main run after the build
  merges, naming the merge commit, the run id and each row's own job ids
  (its compat and loop legs; for 0.6.0 also `quickstart-memkernel` and
  `demo-correction-loop`). Each row says 0.11.0 is the version main carries
  and is not yet on PyPI.

## Deferred to the 0.11.0 release PR (D1; not built here)

The release PR moves the quickstart page and its job to memkernel 0.9.0
together, after `wiki-studio==0.11.0` is on PyPI, and meets these:

- **R-1** One named environment holds both packages: the page creates it
  (for example `~/.venvs/memkernel-wiki`) and installs
  `'memkernel[wiki]==0.9.0' 'wiki-studio[mcp]==0.11.0'` into it; the
  separate `wiki-studio-mcp` environment is removed.
- **R-2** Both `.mcp.json` commands point into that environment's `bin/`
  (`memkernel` and `wiki-studio-mcp`), and the Kiro note and its memkernel
  templates link (tag `v0.9.0`) match.
- **R-3** CI installs the wheel with its `mcp` extra and `memkernel==0.9.0`
  into the job's environment and runs both console scripts from that
  environment's `bin/` (`memkernel --version`, `wiki-studio-mcp --help`),
  each exiting 0.
- **R-4** `tests/integration/test_quickstart_memkernel.py` checks that the
  page's install line is the one-environment line and that both `.mcp.json`
  commands share the directory of the environment the page creates.
- **R-5** The install line resolves from PyPI without `--find-links dist/`
  before the page is published.

## Constraints / What NOT to Build

- Nothing under `src/` changes. If memkernel 0.9.0 exposes a wiki-studio
  defect, the build stops and reports it; the fix is its own change with a
  regression test.
- `docs/quickstart-memkernel.md`, `tests/integration/test_quickstart_memkernel.py`,
  `examples/correction-loop/` and `docs/demo-correction-loop.md` do not
  change; the recorder and the `demo-correction-loop` job stay on 0.6.0.
- No edit under `examples/correction-loop/runs/`, `docs/agent-arm/`,
  `eval/navigation/`, `conformance/runs/`, or to `eval/composition/design.md`,
  `successor-issue.md` or `issue-10-comment.md`.
- Nothing is posted to GitHub by the build: the owner posts both issue 75
  texts.
- No version bump, no release, no tag, no dated CHANGELOG section.
- No closing keyword before any issue reference except in the body of the
  rows PR (US3), which closes issue 150; issue 75 stays open.
- No new runtime dependency; no new CI job (two existing jobs gain a
  version matrix).

## Key Entities

- `matrix.mk_version` / `MK_VERSION`: the exact memkernel release a CI job
  installs.
- A compatibility row: wiki-studio version, memkernel version, evidence,
  status with a named green CI run and job ids.
- The withdrawal case: the page memory's `ref_id`, the import report's
  `withdrawn` entries, the memory's `withdrawn_reason`.

## Success Criteria

- The build PR's CI is green with four memkernel legs (compat and loop, each
  on 0.6.0 and 0.9.0): the withdrawal case runs on the 0.9.0 loop leg and is
  the only skipped case on the 0.6.0 loop leg; `quickstart-memkernel` and
  `demo-correction-loop` unchanged on 0.6.0.
- The full gate passes: ruff, ruff format, mypy, pytest with coverage at
  least 92 percent.
- The two issue 75 files exist with the five points of FR-007 and the
  paragraph of FR-008, and the owner can post them unchanged.
- After merge, the follow-up PR names both 0.11.0 rows with a green run.

## Mapping to the issue

| Issue 150 | Here |
|---|---|
| A1: compat and loop against the newest release as well as 0.6.0, pinned exactly; keep 0.6.0 while the policy supports it | FR-001, D3 |
| A2: the withdrawal case, only against memkernel >= 0.7; legacy adoption only if cheap | FR-002, FR-003; D2 |
| A3: decide and write down whether the quickstart moves; page and job together | D1, FR-005, R-1 to R-5 |
| A4: rows for 0.11.0 with each tested memkernel version, citing green runs | FR-010 |
| Constraints: nothing under `src/`; no frozen evidence; spec_mode chosen | Constraints; `plan.md` |
| B1: the status comment's five points | FR-007, FR-008 |
| B2: the amended closing section with its two requirements | FR-009 |

Not in the issue, each needed by A1's move to memkernel 0.9.0: FR-004 (the
tests' sync ledger stays in their temporary root) and FR-006 (README and
CHANGELOG stop saying CI tests 0.6.0 only).

### Open decisions

None: D1-D3 were answered on 2026-12-01.
