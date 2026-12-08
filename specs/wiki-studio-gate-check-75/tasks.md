# Tasks: the gate-record check as a library function (issue 75, cycle 14)

<!-- status: approved -->
<!-- date: 2026-12-07 -->
<!-- One `## US<n>:` group = one auto-build phase = one commit. [US#]/FR tags trace to spec.md. The (S<n>) tokens in each heading are the pitch scopes the phase moves (US3 and US4 name two). One run, US1-US6, starting at phase 1: it pauses after US1 for the owner's review of the mapping and ends at the pause after US6; every resume is a plain `--resume`. The build PR is opened by hand. -->
<!-- Read first: CLAUDE.md, spec.md, plan.md (facts, drift, departures, "Runs, pauses and script runs", open items, ambiguities), specs/pitches/75-gate-check-alignment/pitch.md, eval/composition/design.md (1-10, 285-316), eval/composition/issue-75-when-this-can-close.md, eval/composition/issue-75-status-comment.md, src/wiki_studio/review.py (170-205, 368-379, 660-751), src/wiki_studio/lint.py (57-103), src/wiki_studio/promoter.py (1-170, 750-837, 1080-1117, 1370-1390, 2145-2170), src/wiki_studio/paths.py (80-90, 176-228, 448-468, 516-522), src/wiki_studio/contract.py (80-153), src/wiki_studio/api.py (1-31, 110-170, 413-416, 823-909, 1319-1347), src/wiki_studio/audit_lint.py (70-80, 165-175), docs/patch-set-format.md (150-259), src/wiki_studio/schema/audit-rules.md (78-93), docs/knowledge-contract.md (108-127, 221-350, 554-657), tests/test_findings.py (203-220), tests/test_audit.py (465-510), tests/test_package_boundaries.py, tests/test_approve.py (1-80), tests/test_manifest.py (48-80), tests/test_bridge_contract.py (1-170), tests/test_promoter.py (190-215), tests/test_info_contract.py (40-95, 195-232). -->
<!-- Run per phase: poetry run ruff check src/ tests/ eval/ examples/ conformance/ && poetry run ruff format --check src/ tests/ eval/ examples/ conformance/ && poetry run mypy src/ && poetry run pytest -q -p no:cacheprovider --cov=wiki_studio --cov-fail-under=92 -->
<!-- Sessions cannot run Python; the driver's gate runs the command above after each phase. No phase runs a script to produce committed data. Hashes a phase records come from a shell `shasum -a 256`. Sessions may run read-only git, on this repository and, in US1 only, on ../memkernel commits (spec FR-007). -->
<!-- Each phase is reviewed on its own diff: every file a phase writes must be true at the end of that phase. No doc, docstring, CHANGELOG line or text states later-phase work as done. Each behaviour is stated once, in its owning FR (spec, Constraints, "One owning FR per behaviour"); code comments and tests cite the FR. -->
<!-- Invariants: no CLI verb, findings kind or MCP tool; no change to cli.py, findings.py, errors.py, promoter.py, review.py, lint.py, paths.py, the schema, mcp_adapter/, backends/ or conformance/; no exit-code, page-schema, manifest-key or policy change, no ADR; no model or backend on any path from api.gate_check, findings, approve or review_state; gate_check writes nothing anywhere (wiki, proposals, audit tree, search cache, lock) and takes no lock; promoter.py stays the only wiki writer; api.py changes are additions with defaults only; no runtime dependency. Nothing written in ../memkernel; its working tree is never read. No edit to docs/agent-arm/, examples/ or design.md's sections. No claim about any arm. Package modules spell none of tests/test_package_boundaries.py's forbidden layout strings. Every new .py file starts with `# Copyright (c) 2026 EGOGE` / `# SPDX-License-Identifier: Apache-2.0`; from __future__ import annotations; type hints. Every shown command or block gets a real check. No closing keyword before an issue reference in any file, commit message or PR text; issues are written "issue 75" and "gosha70/memkernel#168"; issue 75 is closed by no PR. No version bump, CHANGELOG version section, date, tag, compatibility row or release in any phase (FR-028). No commit, push or branch change inside the session; the driver owns git. Never weaken or skip a test. -->

## US1: The mapping, reviewed before code (S1)

<!-- milestone -->
<!-- This phase writes no code: src/wiki_studio/gate_check.py does not exist and api.py is unchanged. memkernel is read only with `git -C ../memkernel` rev-parse, log, show, ls-tree, diff and grep on commits (spec FR-007); never its working tree, never fetch, checkout, switch, stash, reset or any write. If git cannot reach ../memkernel, stop and report; never write a row from memory or from the pitch alone. -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 1 | | Record `git -C ../memkernel status --porcelain \| shasum -a 256` and `git -C ../memkernel rev-parse HEAD`. Resolve the commits read: `git rev-parse --verify HEAD^{commit}`, `git rev-parse --verify v0.10.0^{commit}`, `git -C ../memkernel rev-parse --verify 5b354b8^{commit}` and its `log -1 --format=%cs`, `git -C ../memkernel rev-parse --verify origin/main^{commit}`. Record `git -C ../memkernel diff --stat <pin> origin/main -- eval/lifecycle-suite/memkernel_ops.py` and `git diff --stat v0.10.0 HEAD -- src/wiki_studio/promoter.py src/wiki_studio/review.py src/wiki_studio/lint.py src/wiki_studio/schema/audit-rules.md` (FR-001, FR-007) | `eval/composition/gate-check-mapping.md` | build | [ ] |
| 2 | | The mapping's opening per FR-001 (issue 75, the pitch, the four commits in full, that it is the spec for FR-010-FR-015, wiki-studio's definition wins with a reason, the function never imports or copies memkernel, no claim about any arm, finding 8's re-check, the change-after-pin note per FR-007) | `eval/composition/gate-check-mapping.md` | build | [ ] |
| 3 | | The clause table per FR-002, every row in its order with memkernel's file:line read by `git -C ../memkernel show <pin>:<path>` (`eval/lifecycle-suite/memkernel_ops.py`, `runner.py`, `report.py`, `src/memkernel/wiki/sync.py`, `tests/integration/test_lifecycle_corrections_governed.py`), wiki-studio's record at HEAD, the function rule (the spec FR) and the verdict `same` or `differs: <reason>`; the integration test's six cases named, with the four reproduced and why two do not apply (FR-002) | `eval/composition/gate-check-mapping.md` | build | [ ] |
| 4 | | The page-set check per FR-003: the governed fixture wiki found with `ls-tree -r --name-only <pin> -- eval/lifecycle-suite`, its listing with modes, both rules applied by reading, both counts, one row per page in one set only (FR-003). Condition 1 against `qualify.py` per FR-004. The limits per FR-005 | `eval/composition/gate-check-mapping.md` | build | [ ] |
| 5 | | The S1-settled values per FR-006: memkernel's JSON types for `landed`, `approved`, `unreviewed_drafts`, `breaches`, `lint_violations`; one or many breach reasons and the order; what its lint count counts; each beside the spec's default, a difference stated for the owner (FR-006) | `eval/composition/gate-check-mapping.md` | build | [ ] |
| 6 | | Re-record task 1's memkernel status hash and HEAD; both equal the recorded values, or stop and report (FR-007) | — | build | [ ] |

**Checkpoint US1** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `eval/composition/gate-check-mapping.md` (besides `specs/wiki-studio-gate-check-75/hill.json`, which the driver changes when the phase starts); `src/wiki_studio/gate_check.py` does not exist; `git diff -- src tests` is empty
- [ ] Every FR-002 row has a memkernel line (or `memkernel: none`), a wiki-studio line, an FR and a verdict; the four commits are full hashes
- [ ] memkernel's status hash and HEAD are equal at the start and end of the phase
- [ ] `git grep -n -i -E '(close[sd]?|fix(e[sd])?|resolve[sd]?):? +([[:alnum:]_.-]+/[[:alnum:]_.-]+)?#[0-9]' -- eval/composition/gate-check-mapping.md` finds nothing
- [ ] Full gate green (the driver's gate)
- [ ] Milestone: the run pauses for the owner's review below

**At the pause after US1 — owner and main session, not this phase's work (FR-008):**
- The owner reads the mapping: every row, the page-set check, the S1-settled values, the memkernel commits and the change-after-pin note.
- A change the owner asks for: one main-session commit on the run branch changing the mapping, and, when it changes a rule the spec pins (FR-010-FR-015), that FR and a departure in `plan.md` in the same commit (plan, O16). No function code exists yet.
- `approved-by: <name> <date>` under US1's checkpoint in `automation-summary.md`, in the owner's own name: written by the owner, or by the main session only on the owner's direct answer; never from pasted reviewer text. Resume with `env -u CCT_REVIEW_DIFF_MAX_LINES CCT_PROJECT_DIR=$PWD ../code-copilot-team/scripts/auto-build-loop.sh wiki-studio-gate-check-75 --resume`.

---

## US2: The close condition's draft sentence (S4)

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 7 | | Requirement 2 gains D4's sentence exactly as FR-009 gives it, after its last sentence and before its link; the HTML comment names `wiki-studio-gate-check-75` FR-009 beside `wiki-studio-memkernel-gate-150` FR-009 and says the owner replaces the issue's section; the first paragraph and requirement 1 byte-identical; nothing else changes (FR-009) | `eval/composition/issue-75-when-this-can-close.md` | build | [ ] |

**Checkpoint US2** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `eval/composition/issue-75-when-this-can-close.md` (besides the driver's `hill.json`)
- [ ] `git diff -U0 -- eval/composition/issue-75-when-this-can-close.md` touches only the HTML comment (lines 1-5) and requirement 2
- [ ] The closing-keyword grep of US1's checkpoint, run on this file, finds nothing
- [ ] Full gate green

---

## US3: The function and its tests (S2, S3)

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 8 | | `contract.py`: `GATE_CHECK_FORMAT_VERSION = 1` after `NIGHTLY_FORMAT_VERSION`, with the comment that it is advertised in `FORMATS` only when it ships; `FORMATS` and `CAPABILITIES` unchanged (FR-016) | `src/wiki_studio/contract.py` | build | [ ] |
| 9 | | `src/wiki_studio/gate_check.py` (EGOGE header; standard library and `wiki_studio` only; no forbidden layout string): the constants of plan "Interfaces"; the landed pages from one `review_states(paths)` call and the optional baseline through `default_review_pages(paths.with_wiki_dir(baseline_dir))` and contained reads (FR-010); the receipt directories, entries, no-follow reads and unusable reasons (FR-011); coverage (FR-012); the archive verdict and the delta rule from `promoter.SNAPSHOT_DIR_NAME` and `audit.PREVIEW_DIR_NAME`, several covering receipts (FR-013); FR-014's classes in order; `CoveringReceipt`, `GatePage`, `UnusableReceipt`, `GateCheckResult` and `as_dict()` with FR-015's keys; `run(...)`; module docstring per FR-017. No import of `api`, `backends`, `ingestor*`, `querier`, `nightly`, `prompt`, `discovery` or `search_index`; no write call, `WikiLock` or `sqlite3` (FR-010-FR-015, FR-017) | `src/wiki_studio/gate_check.py` | build | [ ] |
| 10 | | `api.py`, additions only: `gate_check(paths, *, baseline_dir=None, receipt_dirs=None) -> GateCheckResult` per FR-016 (7 and 5 checks on each given directory before any read; `lint(paths)` and `len(result.violations)`; `gate_check.run`), its docstring per FR-017, `"gate_check"` and `"GateCheckResult"` in `__all__` (FR-016, FR-017) | `src/wiki_studio/api.py` | build | [ ] |
| 11 | | `tests/test_gate_check.py` (EGOGE header, unittest style): FR-018 in full: cases 1-15 on `ApprovalCase` wikis (`set_policy(approval_required=True)` for governed) and the bridge helpers; hand-written records only for the corrupt, `committing`, incomplete and malformed receipts, the receipts without or with two archive paths (`no_plan_path`), the unreadable `receipt.json` and `.applied`, and the symlink; the delta agreement test; memkernel's four reproduced cases named as the mapping names them; the invariants (root snapshot, no lock file, no cache file, backend resolution patched to fail, the signature, the AST scan of imports and write names, the key sets, the JSON round trip, the version constant, `__all__`) (FR-018) | `tests/test_gate_check.py` | build | [ ] |

**Checkpoint US3** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `src/wiki_studio/gate_check.py`, `src/wiki_studio/api.py`, `src/wiki_studio/contract.py` and `tests/test_gate_check.py` (besides the driver's `hill.json`)
- [ ] `git diff -- src/wiki_studio/api.py | grep -c '^-[^-]'` prints 0; `git diff -- src/wiki_studio/contract.py` adds only the constant and its comment
- [ ] `git diff -- src/wiki_studio/promoter.py src/wiki_studio/review.py src/wiki_studio/lint.py src/wiki_studio/findings.py src/wiki_studio/cli.py src/wiki_studio/errors.py src/wiki_studio/paths.py src/wiki_studio/mcp_adapter tests/test_audit.py tests/test_package_boundaries.py tests/test_findings.py` is empty
- [ ] `grep -n -E "write_text|write_bytes|\.write\(|mkdir|unlink|rmdir|rename|os\.replace|shutil|WikiLock|sqlite3|from \.api|from \.backends|import api" src/wiki_studio/gate_check.py` finds nothing
- [ ] `head -2 src/wiki_studio/gate_check.py tests/test_gate_check.py` shows the EGOGE header in both
- [ ] The driver's gate runs `tests/test_gate_check.py`, `tests/test_findings.py`, `tests/test_audit.py`, `tests/test_package_boundaries.py` and the rest of the suite with coverage at or above 92 percent
- [ ] Full gate green

---

## US4: The CHANGELOG entry, the contract section and the design's status line (S2, S4)

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 12 | [P] | `CHANGELOG.md` `[Unreleased]` → `### Added`: one entry after the existing one per FR-019 (the signature, issue 75, §3.4, drafts apart, breaches by kind, `gate_check_version: 1`, read-only, model-free, no lock, a library function and not a CLI verb, findings kind or MCP tool, a link to the contract section); no version section, no date, no other heading, no closing keyword (FR-019) | `CHANGELOG.md` | build | [ ] |
| 13 | | `docs/knowledge-contract.md`: `## Gate check` after `## Nightly` and before `## Reserved edits`, per FR-020 (signature, inputs and errors, receipt rules, archive and delta rule by reference, classes in order, breach kinds, result keys with a JSON example, additive within version 1, the limits, the superseded-page difference with the close condition, a pinned earlier release cannot call it); no other section changes (FR-020) | `docs/knowledge-contract.md` | build | [ ] |
| 14 | | `tests/test_gate_check.py`: the JSON example's test per FR-021 (the block parses; its top-level keys and its first page entry's keys equal a real result's) (FR-021) | `tests/test_gate_check.py` | build | [ ] |
| 15 | | `eval/composition/design.md`: FR-022's one sentence at the end of the status paragraph, with the phase's date; no section changes (FR-022) | `eval/composition/design.md` | build | [ ] |

**Checkpoint US4** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `CHANGELOG.md`, `docs/knowledge-contract.md`, `tests/test_gate_check.py` and `eval/composition/design.md` (besides the driver's `hill.json`)
- [ ] `git diff -- CHANGELOG.md` has no removed line and no added `## [` line; `git diff -U0 -- eval/composition/design.md`: the diff adds lines only inside the status paragraph (the paragraph that begins `**Status: design only.**`, lines 3-8 of the old file) and changes no other line
- [ ] The section's signature equals `api.gate_check`'s (read, not run); the closing-keyword grep finds nothing in the changed lines
- [ ] Full gate green

---

## US5: The `info` advertisement and the layout line (S5)

<!-- Under cut 2 (spec FR-029), task 16 is dropped and tasks 17-18 stay. -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 16 | | `contract.py`: `FORMATS` gains `"gate_check": GATE_CHECK_FORMAT_VERSION` last; `CAPABILITY_GATE_CHECK = "gate-check"` after `CAPABILITY_NIGHTLY`, appended last to `CAPABILITIES`. `docs/knowledge-contract.md` `info` table: `gate_check: 1` in the `formats` row and `gate-check` in the `capabilities` row, no version marker. `tests/test_info_contract.py`: the pinned formats and capabilities and the resolver `"gate-check"` per FR-023; no other test edited (FR-023) | `src/wiki_studio/contract.py`, `docs/knowledge-contract.md`, `tests/test_info_contract.py` | build | [ ] |
| 17 | | `CLAUDE.md`: the `gate_check.py` Layout line after the `review.py` line, and the no-model convention naming `gate_check`, exactly as FR-024 gives them (FR-024) | `CLAUDE.md` | build | [ ] |
| 18 | | The invariant audit per FR-025, against the run base: allowed paths; the untouched-files `git diff` empty; `api.py` additions only; `contract.py` only the five additions (two under cut 2); CHANGELOG, close-condition and design diffs as FR-025 says; both closing-keyword greps (added lines, commit messages) find nothing. Any other path or finding is removed before the phase ends, or the run stops (FR-025) | — | build | [ ] |

**Checkpoint US5** — verify before continuing:
- [ ] Task 18's audit passes
- [ ] `git diff <base> -- pyproject.toml src/wiki_studio/__init__.py docs/compatibility.md` is empty; no tag was created
- [ ] The driver's gate runs `tests/test_info_contract.py`, `tests/test_cli_contract.py` and `tests/test_schema_fingerprint.py` (the last two unedited)
- [ ] Full gate green

---

## US6: The owner texts (S6)

<!-- milestone -->
<!-- Under cut 1 taken before the run, this group is removed at approval and the milestone moves to US5 (spec FR-029). -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 19 | [P] | `eval/composition/issue-75-status-comment-2.md` per FR-026: the HTML header (this feature id, not posted by the build, posted by the owner after the merge, `{build_pr}` and `{date}`, issue 75 stays open) and the four numbered points; no claim about any arm (FR-026) | `eval/composition/issue-75-status-comment-2.md` | build | [ ] |
| 20 | [P] | `eval/composition/memkernel-168-note.md` per FR-027: the HTML header (not posted by the build, `{build_pr}` and `{mapping_permalink}`, the owner's 2026-12-07 comment not repeated, as `plan.md` "Main-session fill-ins" records it), the mapping's verdict counts and each differing clause in one line, the draft rule as the amended condition words it, the function on main and in no release, nothing asked of memkernel's code; no claim about any arm (FR-027) | `eval/composition/memkernel-168-note.md` | build | [ ] |

**Checkpoint US6** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only the two texts (besides the driver's `hill.json`)
- [ ] `git grep -n -i -E '(close[sd]?|fix(e[sd])?|resolve[sd]?):? +([[:alnum:]_.-]+/[[:alnum:]_.-]+)?#[0-9]' -- eval/composition` finds nothing in the two new files
- [ ] Full gate green
- [ ] Milestone: the run ends here and is never resumed

**At the pause after US6 — main session and owner (FR-028; plan, owner step 5):**
- Do not resume (the driver's own PR would name issue 75 for closure). Re-run the full gate on the branch head before trusting `landed`; check no phase was bypassed without its record.
- `poetry run wiki-studio info --json` shows `"gate_check": 1` in `formats` and `"gate-check"` in `capabilities` (not under cut 2); `poetry run wiki-studio --help` lists no gate verb.
- `gh pr list --head feature/wiki-studio-gate-check-75 --state all` shows no PR the driver opened or updated; one it opened is closed unmerged.
- Run `../code-copilot-team/scripts/pre-pr-check.sh --closes none --title <title> --body-file <file> --base main`; open the build PR by hand, its body naming "issue 75" with no closing keyword; confirm `gh pr view <n> --json closingIssuesReferences` lists nothing; external review; the owner adds the `reviewed` label after the review of its current head; after any "Update branch" commit, read the merge diff before relabelling; merge with a merge commit, never squash.
- Copy this bundle's `hill.json` into `specs/pitches/75-gate-check-alignment/hill.json` by hand. Issue 75 stays open. Any release only on the owner's explicit word.

---

## Final Verification

- [ ] Type checker: 0 errors; linter and formatter: 0 errors on `src/ tests/ eval/ examples/ conformance/`
- [ ] Full suite green with coverage at or above 92 percent, re-run on the branch head by the main session
- [ ] The mapping was signed off by the owner, in the owner's name, before `gate_check.py` existed
- [ ] `api.gate_check` classes every case of FR-018 as FR-014 says; writes nothing; takes no lock; reaches no backend; `as_dict()` carries `gate_check_version: 1`
- [ ] No CLI verb, findings kind, MCP tool, exit code, schema or manifest change, ADR or dependency; `promoter.py` unchanged
- [ ] Nothing written in `../memkernel`; no claim about any arm
- [ ] The build PR has one commit per phase and per main-session step, opened by hand, no closing keyword, merged with a merge commit
- [ ] No version bump, dated CHANGELOG section, tag, compatibility row or release; issue 75 open, closed by no PR
