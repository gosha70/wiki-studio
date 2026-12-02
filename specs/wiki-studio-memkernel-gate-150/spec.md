---
spec_mode: full
feature_id: wiki-studio-memkernel-gate-150
risk_category: integration
status: draft
date: 2026-12-01
---

# Spec: the governed gate tested against current memkernel, and issue 75's texts (issue 150)

Origin: wiki-studio issue 150 (filed by the owner, 2026-11-26), the
wiki-studio side of issue 75. The origin block is in `plan.md`'s frontmatter.
The owner's decisions D1-D5 were asked and answered in the planning session
of 2026-12-01 (D4 revised the same day after a plan review) and are recorded
below; the departures from the issue text are listed under "Departures from
the issue".

## Why

Issue 75 says the governed loop "is executable today and needs no new code".
That is tested only against memkernel 0.6.0: `ci.yml` pins `MK_VERSION`
`0.6.0` in `memkernel-compat`, `memkernel-loop` and `quickstart-memkernel`,
and `examples/correction-loop/record.py` downloads 0.6.0. memkernel's
measurement for issue 75 (memkernel spec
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
- memkernel 0.9.0 requires `mcp>=2.3,<3`, the same range as
  `wiki-studio[mcp]`; the `memkernel` and `wiki-studio-mcp` console scripts
  install into one environment, and `memkernel --version` prints and exits.
- wiki-studio 0.11.0 is not released: PyPI's newest is 0.10.0, there is no
  tag, and `CHANGELOG.md`'s `[0.11.0]` heading has no date.
  `docs/quickstart-memkernel.md` has shown `wiki-studio==0.11.0` since the
  release-preparation commit `4b1d4fa` (2026-11-23); CI's dry run resolves
  it only through `--find-links dist/`, so a reader copying it fails today.
- The quickstart's `.mcp.json` launches memkernel from
  `/Users/you/.local/bin/memkernel` and wiki-studio from
  `/Users/you/.venvs/wiki-studio-mcp/bin/wiki-studio-mcp`, the second
  environment the page creates for the MCP extra. No test reads those paths.
- The gate has no delete action (`PageAction` is `create`, `update`,
  `append-log`, `append-index`), so a page cannot be deleted through it.
- memkernel's spec amendment for its issue 167 (merged in memkernel
  `abfeaaf`) already pins wiki-studio 0.10.0 by wheel sha256 for the governed
  arms. CI tests main's wheel (0.11.0), not 0.10.0, so the measurement's
  pinned pair, wiki-studio 0.10.0 with the memkernel it runs, is not a pair
  wiki-studio CI tests. The real governed check inside memkernel's
  measurement image is open as step 0 of gosha70/memkernel#168.
- The last green main run with memkernel 0.6.0 is at `2cef8a7` (the merge of
  PR #161): CI run 46740351277, jobs 142975483283 (compat), 142975483816
  (loop), 142975484210 (`quickstart-memkernel`), 142975483840
  (`demo-correction-loop`), 2026-12-01.

## Decisions (owner, 2026-12-01)

- **D1 — memkernel versions.** The `memkernel-compat` and `memkernel-loop`
  jobs test memkernel **0.9.0 only**, pinned exactly; 0.6.0 is dropped from
  them.
- **D2 — compatibility rows.** Rows name a **main commit** (wiki-studio
  "main at `<sha>`, unreleased 0.11.0"), not a release: one with memkernel
  0.6.0 citing the run above, one with memkernel 0.9.0 citing the first
  green main run after the build merges (a follow-up PR).
- **D3 — the pin request in issue 75's status comment.** It is replaced by an
  acknowledgement: memkernel pins wiki-studio 0.10.0 by wheel sha256, with
  the caveat that this pair is not one wiki-studio CI tests.
- **D4 — the quickstart (revised).** `docs/quickstart-memkernel.md` and the
  `quickstart-memkernel` job **stay on memkernel 0.6.0 in this change and
  move together in the 0.11.0 release PR**, when `wiki-studio==0.11.0`
  installs from PyPI. Why: the page's install line pins wiki-studio 0.11.0,
  which no reader can install yet, and a one-environment line pinning it
  would publish a second command that fails outside CI. The move's
  requirements are recorded below ("Deferred to the 0.11.0 release PR") so
  the release PR carries them. (First answer, the same day: move now;
  revised after the plan review found the unreleased pin and the
  registration paths.)
- **D5 — the correction-loop recorder.** `examples/correction-loop/record.py`
  **moves to 0.9.0**, verified by one recorder run (FR-007). The committed
  recorded run is not touched.

## User Scenarios

### US1: The bridge and loop jobs test memkernel 0.9.0, with a withdrawal case (Priority: HIGH, core)

A maintainer reading CI sees the compat and loop cases run against memkernel
0.9.0, including a case where an approved page deprecated through the gate
withdraws its memory on the next governed import.

### US2: The correction-loop recorder uses memkernel 0.9.0 (Priority: MEDIUM)

The `demo-correction-loop` job and the owner's recorder install memkernel
0.9.0, checked against PyPI's digest; the committed 0.6.0 run stays as
recorded.

### US3: Issue 75's texts, drafted for the owner (Priority: HIGH, core)

The owner posts a status comment on issue 75 and replaces its "When this can
close" section from two committed files; the build posts nothing. A reader of
the comment cannot mistake green wiki-studio CI for measurement readiness.

### US4: Compatibility rows for main (Priority: HIGH, core; after merge)

`docs/compatibility.md` lists main with memkernel 0.6.0 and with memkernel
0.9.0, each citing a green main run and its job ids.

## Requirements

### US1 — compat and loop on 0.9.0 (D1)

- **FR-001** `ci.yml` `memkernel-compat` and `memkernel-loop` set
  `MK_VERSION: "0.9.0"`; their comments name 0.9.0 (PyPI, tag `v0.9.0`,
  2026-11-16) and no longer describe 0.6.0 as the pin.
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
  0.7.0 (read with `importlib.metadata.version`), with a reason naming 0.7.0;
  in CI (0.9.0) it runs and is never skipped. The module docstring names
  memkernel 0.9.0 as the job's pin.
- **FR-004** No legacy-adoption case (Departures, 4).
- **FR-012** `_service` in `tests/integration/test_memkernel_clean_install.py`
  passes `state_dir=str(root / ".memkernel" / "state")` when
  `MemKernelSettings` has that field (memkernel 0.7 and newer), so the wiki
  sync ledger stays inside the test's temporary root. Without it, memkernel
  0.9.0 writes `.memkernel/state/wiki-sync/wiki-studio-compat-*` under the
  current working directory: observed on 2026-12-01 in both scratch copies
  the integration tests ran in, as untracked folders.
- **FR-005** The `quickstart-memkernel` job keeps `MK_VERSION: "0.6.0"`; its
  comment says why (D4) and that the page and the job move together in the
  0.11.0 release PR.
- **FR-006** README line 555 ("CI tests this release with memkernel 0.6.0")
  says CI tests the bridge, the loop and the recorder with memkernel 0.9.0
  and the composition quickstart with 0.6.0 until 0.11.0 is released.
  `CHANGELOG.md` `[Unreleased]` → Changed records the CI and recorder move.

### US2 — the recorder on 0.9.0 (D5)

- **FR-007** `examples/correction-loop/record.py` `MK_VERSION = "0.9.0"` and
  its docstring; `examples/correction-loop/README.md` and the
  `demo-correction-loop` job comment name 0.9.0 for new runs.
  `docs/demo-correction-loop.md` keeps describing the committed 0.6.0 run and
  gains one sentence that new runs use 0.9.0. One recorder run,
  `record.py --out <scratch dir>` from a clean clone at the build commit (as
  the job runs it), completes with exit 0 in the main session before the
  build PR; its output is not committed. If `demo.py` fails on 0.9.0, the
  build stops and reports it (Constraints).

### US3 — issue 75's texts (D3)

- **FR-008** `eval/composition/issue-75-status-comment.md`, headed by an HTML
  comment saying it is not posted by the build, as
  `eval/composition/issue-10-comment.md` is. Body:
  memkernel's spec `memkernel-0-16-lifecycle-corrections` approved on
  2026-11-19, adopting gosha70/memkernel#90's design with 12 chains (D7), a
  `claude_md` arm unless the budget rules it out (D2), withdrawal in scope
  (D4) and the scripted curator as the primary arm (D3), linked; issue 75's
  dependency 6 met (memkernel 0.7.0 shipped 2026-11-04); the recorded
  correction-loop run's path, noting that issue 75's design permalink
  predates it; the acknowledgement of D3; the gate's tested memkernel
  versions after this change (compat, loop and recorder on 0.9.0, the
  quickstart on 0.6.0 until 0.11.0, the last all-0.6.0 run named); and where
  the work stands, as gosha70/memkernel#168 records it. Every memkernel
  reference is written `gosha70/memkernel#N` or as a full URL.
- **FR-009** The status comment states, in its own paragraph, what green
  wiki-studio CI does **not** show: it tests main's wheel with memkernel
  0.9.0, not the measurement's pinned pair (wiki-studio 0.10.0 by wheel
  sha256 with the memkernel the measurement runs), and not the governed arms
  inside memkernel's measurement image, which is open as step 0 of
  gosha70/memkernel#168. It says measurement readiness is decided there.
- **FR-010** `eval/composition/issue-75-when-this-can-close.md`: the amended
  "When this can close" section. It keeps the existing condition and adds two
  requirements to the published report: the calibration result task by task
  (the negative control fails, the informed reference passes), and the
  gate-record check for the composition arm (every landed page has a receipt,
  an approval record and an approved `review_state`, with the breach count
  reported). It cites `eval/composition/design.md` §2.1 and §3.4.

### US4 — compatibility rows (D2; follow-up PR after merge)

- **FR-011** `docs/compatibility.md` gains two rows in the existing format:
  wiki-studio "main at `2cef8a7` (unreleased 0.11.0)" with memkernel 0.6.0,
  citing run 46740351277 and its four memkernel job ids; and wiki-studio
  "main at `<merge sha>` (unreleased 0.11.0)" with memkernel 0.9.0, citing
  the first green main run after the build merges and its compat, loop and
  `demo-correction-loop` job ids, and saying the composition quickstart in
  that run is still on 0.6.0. Each row says the version is unreleased and
  that it is replaced or restated when 0.11.0 is released. The paragraph on
  `wiki-studio[mcp]` adds that memkernel 0.9.0, unlike 0.6.0, shares the
  extra's `mcp` range.

## Deferred to the 0.11.0 release PR (D4; not built here)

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
- `docs/quickstart-memkernel.md` and
  `tests/integration/test_quickstart_memkernel.py` do not change (D4).
- No edit under `examples/correction-loop/runs/`, `docs/agent-arm/`,
  `eval/navigation/`, `conformance/runs/`, or to `eval/composition/design.md`,
  `successor-issue.md` or `issue-10-comment.md`.
- Nothing is posted to GitHub by the build: the owner posts both issue 75
  texts.
- No version bump, no release, no tag, no dated CHANGELOG section.
- No closing keyword before any issue reference except in the body of the
  rows PR (US4), which closes issue 150; issue 75 stays open.
- No new runtime dependency; no new CI job (the existing jobs change their
  pin).

## Key Entities

- `MK_VERSION`: the exact memkernel release a CI job or the recorder installs.
- A compatibility row: wiki-studio version or commit, memkernel version,
  evidence, status with a named green CI run.
- The withdrawal case: the page memory's `ref_id`, the import report's
  `withdrawn` entries, the memory's `withdrawn_reason`.

## Success Criteria

- The build PR's CI is green with `memkernel-compat`, `memkernel-loop` and
  `demo-correction-loop` on 0.9.0, the withdrawal case run and not skipped in
  `memkernel-loop`, and `quickstart-memkernel` unchanged on 0.6.0.
- The full gate passes: ruff, ruff format, mypy, pytest with coverage at
  least 92 percent.
- The two issue 75 files exist and the owner can post them unchanged; the
  status comment's FR-009 paragraph is present.
- After merge, the follow-up PR names both rows with green runs.

## Departures from the issue

1. **0.6.0 dropped from compat and loop (D1).** The issue says to run the
   jobs against the newest release "as well as 0.6.0" and to keep 0.6.0
   while the policy supports it. No written policy exists; the owner chose
   0.9.0 only. The last 0.6.0 run is recorded as a row (FR-011).
2. **Rows for main, not 0.11.0 (D2).** 0.11.0 is not released; the rows name
   main commits and say so.
3. **No pin request (D3).** memkernel already pins wiki-studio by wheel
   sha256; the comment acknowledges it.
4. **Deprecated, not deleted; no legacy adoption.** The gate cannot delete a
   page. A legacy-adoption case needs a store written by a 0.6-era import, so
   two memkernel versions in one job; with D1 that is not cheap, so it is not
   built.
5. **The recorder moves too (D5).** The issue does not ask for it.

Issue 150's step 3 ("decide, and write down why, whether
quickstart-memkernel and docs/quickstart-memkernel.md move to the new pin")
is answered by D4, written in this spec and in the job's comment (FR-005);
it is a decision the issue asks for, not a departure.

### Open decisions

None: D1-D5 were answered on 2026-12-01.
