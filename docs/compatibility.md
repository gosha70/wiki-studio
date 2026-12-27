# Compatibility

This page lists the wiki-studio and memkernel pairs that are tested together.
It names the evidence for each pair and the capabilities each side needs. A
pair that is not listed here is not claimed as compatible.

## Tested pairs

| wiki-studio | memkernel | Evidence | Status |
|---|---|---|---|
| 0.7.0 | git ref `641a508a2289b2d20775e6d149a0bb47678d1621` (main at the merge of `release/0.5.0rc1`, 2026-10-26) | The `memkernel-compat` job in `.github/workflows/ci.yml`: it builds the wheel, installs it with memkernel at that ref into a fresh virtual environment and runs `tests/integration/test_memkernel_clean_install.py`. The `memkernel-loop` job runs the four Release B loop cases (`tests/integration/test_release_b_loop.py`) the same way; it is expected to fail until memkernel #48 is merged | **Tested** for the bridge path (export, re-export, import of creates and appends): `memkernel-compat` green on `main` at `6d7f886` (the merge of PR #47), CI run [40430238344](https://github.com/gosha70/wiki-studio/actions/runs/40430238344), job 121945851144, 2026-10-27; the job is blocking from then on. The Release B loop is **not** claimed: `memkernel-loop` fails on that run, as expected, until memkernel #48 is merged. |
| 0.8.0 | 0.6.0 (PyPI release; tag `v0.6.0` at `461f680`, 2026-10-30; carries memkernel #48's counterpart: the snapshot removal, memkernel PR #55, and the governed import that reads `review_state`, PR #60) | The `memkernel-compat` and `memkernel-loop` jobs in `.github/workflows/ci.yml`: the wheel installed with `memkernel==0.6.0` from PyPI into a fresh virtual environment; `tests/integration/test_memkernel_clean_install.py` (export, re-export, governed import, no whole-wiki snapshot) and `tests/integration/test_release_b_loop.py` (the four Release B loop cases and the retry property). Both jobs are blocking | **Tested** for the bridge path and the Release B loop: both jobs green on `main` at `d919153` (the merge of PR #64), CI run [41065605919](https://github.com/gosha70/wiki-studio/actions/runs/41065605919), jobs 124096033981 (compat) and 124096034374 (loop), 2026-10-30. This is the tested memkernel release without the bridge's snapshot that the 0.7.0 Limitations waited for; Release B is closed (`docs/roadmap.md`). |
| 0.8.1 | 0.6.0 (PyPI release; tag `v0.6.0` at `461f680`, 2026-10-30) | The `memkernel-compat`, `memkernel-loop`, `quickstart-memkernel` and `demo-correction-loop` jobs in `.github/workflows/ci.yml`, all blocking, with memkernel 0.6.0 from PyPI into a fresh virtual environment: `tests/integration/test_memkernel_clean_install.py`, `tests/integration/test_release_b_loop.py`, the executed blocks of `docs/quickstart-memkernel.md` (`tests/integration/test_quickstart_memkernel.py`) and `examples/correction-loop/record.py`; the `quickstart` job covers the standalone path (`docs/quickstart.md`) | **Tested** for the bridge path, the Release B loop, the composition quickstart and the correction loop: all five jobs green on `main` at `a0bd609` (the merge of PR #74, version 0.8.1), CI run [41756738221](https://github.com/gosha70/wiki-studio/actions/runs/41756738221), jobs 126334503465 (compat), 126334503467 (loop), 126334503322 (`quickstart-memkernel`), 126334503607 (`demo-correction-loop`) and 126334503772 (`quickstart`), 2026-11-04. The correction loop's recorded run is committed at `examples/correction-loop/runs/2026-11-04-wiki-studio-0.8.1-memkernel-0.6.0/`. |
| 0.9.0 | 0.6.0 (PyPI release; tag `v0.6.0` at `461f680`, 2026-10-30) | The `memkernel-compat`, `memkernel-loop`, `quickstart-memkernel` and `demo-correction-loop` jobs in `.github/workflows/ci.yml`, all blocking, with memkernel 0.6.0 from PyPI into a fresh virtual environment: `tests/integration/test_memkernel_clean_install.py` (including the governed-import case for an approved page carrying a conflict callout, FR-021), `tests/integration/test_release_b_loop.py`, the executed blocks of `docs/quickstart-memkernel.md` (`tests/integration/test_quickstart_memkernel.py`) and `examples/correction-loop/record.py`; the `quickstart` job covers the standalone path (`docs/quickstart.md`) | **Tested** for the bridge path with the conflict-callout import case, the Release B loop, the composition quickstart and the correction loop: all five jobs green on `main` at `c648e9f` (the merge of PR #89, version 0.9.0), CI run [42440785170](https://github.com/gosha70/wiki-studio/actions/runs/42440785170), jobs 128609375735 (compat), 128609375638 (loop), 128609375542 (`quickstart-memkernel`), 128609375535 (`demo-correction-loop`) and 128609375636 (`quickstart`), 2026-11-08. |
| 0.9.1 | 0.6.0 (PyPI release; tag `v0.6.0` at `461f680`, 2026-10-30) | The `memkernel-compat`, `memkernel-loop`, `quickstart-memkernel` and `demo-correction-loop` jobs in `.github/workflows/ci.yml`, all blocking, with memkernel 0.6.0 from PyPI into a fresh virtual environment: `tests/integration/test_memkernel_clean_install.py` (including the governed-import case for an approved page carrying a conflict callout, FR-021), `tests/integration/test_release_b_loop.py`, the executed blocks of `docs/quickstart-memkernel.md` (`tests/integration/test_quickstart_memkernel.py`) and `examples/correction-loop/record.py`; the `quickstart` job covers the standalone path (`docs/quickstart.md`) | **Tested** for the bridge path with the conflict-callout import case, the Release B loop, the composition quickstart and the correction loop: all five jobs green on `main` at `a7f71fc` (the merge of PR #97, version 0.9.1), CI run [43654750669](https://github.com/gosha70/wiki-studio/actions/runs/43654750669), jobs 132630718389 (compat), 132630718337 (loop), 132630718355 (`quickstart-memkernel`), 132630718384 (`demo-correction-loop`) and 132630718446 (`quickstart`), 2026-11-14. |
| 0.9.2 | 0.6.0 (PyPI release; tag `v0.6.0` at `461f680`, 2026-10-30) | The `memkernel-compat`, `memkernel-loop`, `quickstart-memkernel` and `demo-correction-loop` jobs in `.github/workflows/ci.yml`, all blocking, with memkernel 0.6.0 from PyPI into a fresh virtual environment: `tests/integration/test_memkernel_clean_install.py` (including the governed-import case for an approved page carrying a conflict callout, FR-021), `tests/integration/test_release_b_loop.py`, the executed blocks of `docs/quickstart-memkernel.md` (`tests/integration/test_quickstart_memkernel.py`) and `examples/correction-loop/record.py`; the `quickstart` job covers the standalone path (`docs/quickstart.md`) | **Tested** for the bridge path with the conflict-callout import case, the Release B loop, the composition quickstart and the correction loop: all five jobs green on `main` at `e2a80c7` (the merge of PR #103, version 0.9.2), CI run [43804626412](https://github.com/gosha70/wiki-studio/actions/runs/43804626412), jobs 133092432445 (compat), 133092432298 (loop), 133092432472 (`quickstart-memkernel`), 133092432440 (`demo-correction-loop`) and 133092432372 (`quickstart`), 2026-11-16. |
| 0.10.0 | 0.6.0 (PyPI release; tag `v0.6.0` at `461f680`, 2026-10-30) | The `memkernel-compat`, `memkernel-loop`, `quickstart-memkernel` and `demo-correction-loop` jobs in `.github/workflows/ci.yml`, all blocking, with memkernel 0.6.0 from PyPI into a fresh virtual environment: `tests/integration/test_memkernel_clean_install.py` (including the governed-import case for an approved page carrying a conflict callout, FR-021), `tests/integration/test_release_b_loop.py`, the executed blocks of `docs/quickstart-memkernel.md` (`tests/integration/test_quickstart_memkernel.py`) and `examples/correction-loop/record.py`; the `quickstart` job covers the standalone path (`docs/quickstart.md`) | **Tested** for the bridge path with the conflict-callout import case, the Release B loop, the composition quickstart and the correction loop: all five jobs green on `main` at `93fe442` (the merge of PR #111, version 0.10.0), CI run [44230629916](https://github.com/gosha70/wiki-studio/actions/runs/44230629916), jobs 134554485263 (compat), 134554485311 (loop), 134554485176 (`quickstart-memkernel`), 134554485194 (`demo-correction-loop`) and 134554485191 (`quickstart`), 2026-11-18. |
| 0.11.0 | 0.6.0 (PyPI release; tag `v0.6.0` at `461f680`, 2026-10-30) | The 0.6.0 runs of the `memkernel-compat` and `memkernel-loop` jobs, and the `quickstart-memkernel` and `demo-correction-loop` jobs, in `.github/workflows/ci.yml`, all blocking, with memkernel 0.6.0 from PyPI into a fresh virtual environment: `tests/integration/test_memkernel_clean_install.py`, `tests/integration/test_release_b_loop.py` (its withdrawal case is skipped: memkernel 0.6.0 has no withdrawal), the executed blocks of `docs/quickstart-memkernel.md` (`tests/integration/test_quickstart_memkernel.py`) and `examples/correction-loop/record.py`; the `quickstart` job covers the standalone path (`docs/quickstart.md`) | **Tested** for the bridge path, the Release B loop without withdrawal, the composition quickstart and the correction loop: all green on `main` at `3df1478` (the merge of PR #195), CI run [50693871597](https://github.com/gosha70/wiki-studio/actions/runs/50693871597), jobs 156427096055 (compat), 156427096264 (loop: 9 passed, the withdrawal case skipped), 156427096157 (`quickstart-memkernel`), 156427096099 (`demo-correction-loop`) and 156427096112 (`quickstart`), 2026-12-20. |
| 0.11.0 | 0.9.0 (PyPI release; tag `v0.9.0` at `7f26012`, 2026-11-16) | The 0.9.0 runs of the `memkernel-compat` and `memkernel-loop` jobs in `.github/workflows/ci.yml`, both blocking, with memkernel 0.9.0 from PyPI into a fresh virtual environment: `tests/integration/test_memkernel_clean_install.py` and `tests/integration/test_release_b_loop.py`, including the withdrawal case (an approved page deprecated through the gate withdraws its memory on the next governed import, and its record stays readable) | **Tested** for the bridge path and the Release B loop with withdrawal: both green on `main` at `3df1478` (the merge of PR #195), CI run [50693871597](https://github.com/gosha70/wiki-studio/actions/runs/50693871597), jobs 156427096083 (compat) and 156427096128 (loop: 10 passed, none skipped), 2026-12-20. Not tested with 0.9.0: the composition quickstart and the correction loop, which run on memkernel 0.6.0 until 0.11.0 is on PyPI. |
| 0.12.0 | 0.6.0 (PyPI release; tag `v0.6.0` at `461f680`, 2026-10-30) | The 0.6.0 runs of the `memkernel-compat` and `memkernel-loop` jobs, and the `quickstart-memkernel` and `demo-correction-loop` jobs, in `.github/workflows/ci.yml`, all blocking, with memkernel 0.6.0 from PyPI into a fresh virtual environment: `tests/integration/test_memkernel_clean_install.py`, `tests/integration/test_release_b_loop.py` (its withdrawal case is skipped: memkernel 0.6.0 has no withdrawal), the executed blocks of `docs/quickstart-memkernel.md` (`tests/integration/test_quickstart_memkernel.py`) and `examples/correction-loop/record.py`; the `quickstart` job covers the standalone path (`docs/quickstart.md`) | **Tested** for the bridge path, the Release B loop without withdrawal, the composition quickstart and the correction loop: all green on `main` at `cde5460` (the merge of PR #223), CI run [52150107957](https://github.com/gosha70/wiki-studio/actions/runs/52150107957), jobs 161258812201 (compat), 161258812384 (loop: 9 passed, the withdrawal case skipped), 161258812165 (`quickstart-memkernel`), 161258812289 (`demo-correction-loop`) and 161258812300 (`quickstart`), 2026-12-27. |
| 0.12.0 | 0.9.0 (PyPI release; tag `v0.9.0` at `7f26012`, 2026-11-16) | The 0.9.0 runs of the `memkernel-compat` and `memkernel-loop` jobs in `.github/workflows/ci.yml`, both blocking, with memkernel 0.9.0 from PyPI into a fresh virtual environment: `tests/integration/test_memkernel_clean_install.py` and `tests/integration/test_release_b_loop.py`, including the withdrawal case (an approved page deprecated through the gate withdraws its memory on the next governed import, and its record stays readable) | **Tested** for the bridge path and the Release B loop with withdrawal: both green on `main` at `cde5460` (the merge of PR #223), CI run [52150107957](https://github.com/gosha70/wiki-studio/actions/runs/52150107957), jobs 161258812287 (compat) and 161258812418 (loop: 10 passed, none skipped), 2026-12-27. Not tested with 0.9.0: the composition quickstart and the correction loop, which run on memkernel 0.6.0. |

The pairs above are tested with base wiki-studio. The `wiki-studio[mcp]` extra
cannot share an environment with memkernel 0.6.0: memkernel requires
`mcp>=1.25,<2` and the extra requires `mcp>=2.3,<3`. Run `wiki-studio-mcp`
from its own environment on the same wiki, as
[`docs/quickstart-memkernel.md`](quickstart-memkernel.md#install) shows.

The bridge-shaped tests (`tests/test_bridge_contract.py`) replay memkernel's
call sequence without importing memkernel. They run in every build. They are
evidence for wiki-studio's side only, not for a pair.

A row moves to "tested" only when a green run of the clean-install job is
named here with its CI run.

## MCP adapter

The `wiki-studio[mcp]` extra (`wiki-studio-mcp`, `docs/mcp-adapter.md`)
is tested against an MCP SDK version, a protocol version and, for the
release evidence, a host at a pinned version. The evidence is one of two
things:

- a green `mcp-min` or `mcp-latest` CI run of the conformance suite
  (`conformance/mcp/`), named by its run;
- a recorded host run under `conformance/runs/` whose `check-host-run`
  verdict passed.

| Adapter (wiki-studio) | `mcp` | Protocol version | Host and version | Evidence | Status |
|---|---|---|---|---|---|
| 0.8.0 | 2.3.0 (SDK floor, `mcp-min`) | 2025-06-18, 2025-11-25, 2026-07-28 | none: the protocol-level conformance suite in CI | [run 40875064224](https://github.com/gosha70/wiki-studio/actions/runs/40875064224/job/123451664387) on `main` at 1288176 (2026-10-29), 75 passed | tested |
| 0.8.0 | 2.3.0 (newest `mcp<3` resolved on 2026-10-29, `mcp-latest`) | 2025-06-18, 2025-11-25, 2026-07-28 | none: the protocol-level conformance suite in CI | [run 40875064224](https://github.com/gosha70/wiki-studio/actions/runs/40875064224/job/123451664300) on `main` at 1288176 (2026-10-29), 75 passed | tested |
| 0.8.0 | 2.3.0 | 2026-07-28 | Claude Code 2.1.312, model claude-opus-5-5 | `conformance/runs/2026-10-29-claude-code-2.1.312/` (`check-host-run` passed, cases 2-9 proved; attempt 1 of 2026-10-28 failed case 2 before the trace knew the per-request envelope and is kept as recorded) | tested |
| 0.11.0 | 2.3.0 (SDK floor, `mcp-min`) | 2025-06-18, 2025-11-25, 2026-07-28 | none: the protocol-level conformance suite in CI | [run 51243097922](https://github.com/gosha70/wiki-studio/actions/runs/51243097922/job/158284048350) on `main` at b69e1e3 (2026-12-23), 96 passed, 1 skipped | tested |
| 0.11.0 | 2.4.1 (newest `mcp<3` resolved on 2026-12-23, `mcp-latest`) | 2025-06-18, 2025-11-25, 2026-07-28 | none: the protocol-level conformance suite in CI | [run 51243097922](https://github.com/gosha70/wiki-studio/actions/runs/51243097922/job/158284048090) on `main` at b69e1e3 (2026-12-23), 96 passed, 1 skipped | tested |
| 0.11.0 | 2.4.1 | 2026-07-28 | Claude Code 2.1.355, model claude-opus-5-5 | `conformance/runs/2026-12-23-claude-code-2.1.355/` (`check-host-run` passed, cases 2-9 proved; the first host run of the nine-tool build) | tested |
| 0.12.0 | 2.3.0 (SDK floor, `mcp-min`) | 2025-06-18, 2025-11-25, 2026-07-28 | none: the protocol-level conformance suite in CI | [run 52150107957](https://github.com/gosha70/wiki-studio/actions/runs/52150107957/job/161258812231) on `main` at cde5460 (2026-12-27), 96 passed, 1 skipped | tested |
| 0.12.0 | 2.4.1 (newest `mcp<3` resolved on 2026-12-27, `mcp-latest`) | 2025-06-18, 2025-11-25, 2026-07-28 | none: the protocol-level conformance suite in CI | [run 52150107957](https://github.com/gosha70/wiki-studio/actions/runs/52150107957/job/161258812274) on `main` at cde5460 (2026-12-27), 96 passed, 1 skipped | tested |

The CI rows name a green `mcp-min` and `mcp-latest` run on `main`; the
`mcp-latest` row records the SDK version the job resolved on that day
(for 0.8.0, the floor itself). The two 0.11.0 CI rows are the run on the commit the
release was tagged from; the two 0.12.0 rows are the run on `main` at the
commit the 0.12.0 release pull request was cut from. In both, the one
skipped test is the check that runs only when the SDK is not installed. The
0.11.0 host run used the published wheel from PyPI, not a checkout; 0.12.0
has no host run. Kiro is documented but is not
release-blocking. A combination with no green run or recorded run is not
listed as tested.

## Capabilities each side needs

`wiki-studio info --json` lists the capabilities of the installed build. A
host checks them before it writes.

| Capability | What it gives | Needed by memkernel's bridge for |
|---|---|---|
| `wiki-lock` | One OS lock beside the wiki serialises cooperating writers. | Concurrent exports and CLI promotes. |
| `receipts` | A receipt beside each proposal; a retry resolves from it and never re-applies. | Recovery without an outer rollback. |
| `base-revision` | An `update` carries the `sha256` it was drafted from; a stale one is refused. | Guarded updates of exported pages. |
| `root-manifest` | `.wiki-studio.json`: `wiki_id`, schema contract, fingerprint, policy. `api.init` scaffolds it. | The scaffold, and the compatibility check before a write. |
| `page-id` | An optional `page_id: pg-<32 hex>` key; `api.propose(..., assign_page_ids=True)` adds one to each create, and lint refuses a malformed or duplicated one. | One memory identity across a page rename, once the bridge opts in. |
| `attribution` | `by=` on `api.propose` and `api.promote` (and `WIKI_STUDIO_ACTOR`), recorded as `plan.json` `proposer` and receipt `actor`. Not authentication. | Naming the exporter in the audit trail. |

memkernel's own requirements of wiki-studio are recorded on memkernel's side.

## Re-creating a proposal written before 0.6.0

A proposal written before 0.6.0 may carry `update` edits without a revision
precondition (`base_sha256`). `promote` refuses such an update (exit 9). The
safe remedy is to re-create the proposal from the live page:

1. Run `wiki-studio read --json <path>` for each page the proposal updates.
   Note the `sha256` it prints.
2. Re-draft the page from the printed `content`.
3. Propose again. With `propose --from DIR`, write `DIR/.base.json` mapping
   each page path to its `sha256`. With `api.propose`, set each
   `PageEdit.base_sha256`.

`promote --allow-unguarded-updates` applies the old proposal as it is. It is a
compatibility mode with incomplete conflict protection: a stale draft can
overwrite a newer page.
