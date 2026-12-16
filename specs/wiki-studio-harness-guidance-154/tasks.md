# Tasks: skill and tool-guidance pages from accepted Harness² edits (issue 154, cycle 15)

<!-- status: approved -->
<!-- date: 2026-12-14 -->
<!-- One `## US<n>:` group = one auto-build phase = one commit. [US#]/FR tags trace to spec.md. The (S<n>) tokens in each heading are the pitch scopes the phase moves (US2 and US3 name two). One run, US1-US5, starting at phase 1: it pauses after US1 for the owner's review of the record contract and ends at the pause after US5; every resume is a plain `--resume`. The build PR is opened by hand. -->
<!-- Read first: CLAUDE.md, spec.md, plan.md (facts, drift, departures, "Interfaces", "Runs, pauses and script runs", open items, ambiguities), specs/pitches/154-harness-guidance-pages/pitch.md, src/wiki_studio/api.py (609-722, 770-826, 918-962, 1005-1064, 1113-1183, 1253-1263), src/wiki_studio/proposal.py (80-126, 264-301, 304-542), src/wiki_studio/promoter.py (587-676, 700-747, 750-837, 1013-1023, 1629-1634, 1659-1798, 2146-2170), src/wiki_studio/lint.py (1-200, 330-381), src/wiki_studio/yaml_lite.py, src/wiki_studio/review.py (56-180), src/wiki_studio/revisions.py (50-60, 170-180), src/wiki_studio/ingestor_multi.py (225-340), src/wiki_studio/paths.py (262-314, 448-468, 516-522), src/wiki_studio/cli.py (12-95, 553-660, 1050-1096, 1124-1227), src/wiki_studio/contract.py (60-130), src/wiki_studio/schema/__init__.py, src/wiki_studio/schema/page-types.md, src/wiki_studio/schema/citation-rules.md (1-60, 183-216), docs/patch-set-format.md (37-103, 175-210), docs/knowledge-contract.md (108-127, 351-372), tests/test_findings.py (203-220), tests/test_approve.py (1-80), tests/test_manifest.py (60-80), tests/test_audit.py (490-510), tests/test_package_boundaries.py (1-40), tests/test_info_contract.py (55-95, 210-245), tests/test_cli_contract.py (150-165). -->
<!-- Run per phase: poetry run ruff check src/ tests/ eval/ examples/ conformance/ && poetry run ruff format --check src/ tests/ eval/ examples/ conformance/ && poetry run mypy src/ && poetry run pytest -q -p no:cacheprovider --cov=wiki_studio --cov-fail-under=92 -->
<!-- Sessions cannot run Python; the driver's gate runs the command above after each phase. No phase runs a script to produce committed data. Sessions may run read-only git, on this repository and, in US1 only, on ../memkernel commits (spec FR-007). -->
<!-- Each phase is reviewed on its own diff: every file a phase writes must be true at the end of that phase. No doc, docstring, CHANGELOG line or text states later-phase work as done. Each behaviour is stated once, in its owning FR; code comments and tests cite the FR. -->
<!-- Invariants: the new path never promotes (except promote's dry run into its own staging directory) or approves, and --harness-edit is refused with --promote; no model or backend on any path from api.propose_guidance; no new page type, frontmatter key, schema version or ADR; no new exit code (refusals use 4, 5, 6, 7, 9); no MCP tool; no delete action and no PageAction change; no change to ingest, query or find; promoter.py stays the only wiki writer and is unchanged; harness_guidance.py writes nothing and does not import api; WikiLock is never nested; api.py changes are additions with defaults only; no runtime dependency and no import of memkernel. Nothing written in ../memkernel; its working tree is never read by a phase. Package modules spell none of tests/test_package_boundaries.py's forbidden strings. Every new .py file starts with `# Copyright (c) 2026 EGOGE` / `# SPDX-License-Identifier: Apache-2.0`; from __future__ import annotations; type hints. Every shown command gets a real check. No closing keyword before an issue reference in any file or commit message; issues are written "issue 154" and "gosha70/code-copilot-team#552". No version bump, CHANGELOG version section, date, tag, compatibility row or release in any phase (FR-030). No commit, push or branch change inside the session; the driver owns git. Never weaken or skip a test. -->

## US1: The record contract, reviewed before code (S1)

<!-- milestone -->
<!-- This phase writes no code: src/wiki_studio/harness_guidance.py does not exist and api.py is unchanged. memkernel is read only with `git -C ../memkernel` rev-parse, log, show and ls-tree on commits (spec FR-007); never its working tree, never fetch, checkout, switch, stash, reset or any write. If git cannot reach 434a511, stop and report; never write a row from memory or from the spec. -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 1 | | Record `git -C ../memkernel status --porcelain \| shasum -a 256` and `git -C ../memkernel rev-parse HEAD`. Resolve `git -C ../memkernel rev-parse --verify 434a511^{commit}` and its `log -1 --format=%cs`; read `git -C ../memkernel show <commit>:docs/schemas/lesson-v1.md` (FR-007) | — | build | [ ] |
| 2 | | `docs/harness-guidance.md` (new): `## The accepted-edit record, version 1` with FR-001's opening (wiki-studio's input, provisional, not released until a real accepted edit has used it, not the epic's schema, one UTF-8 JSON object per file) and `### Fields`: FR-002's table with every field's JSON type, required or not, limits and refusal rule, then rules C, P and R and the reason for the 16-citation cap (FR-001, FR-002) | `docs/harness-guidance.md` | build | [ ] |
| 3 | | `### Refusals and exit codes`: FR-003's collected-problems rule and message form, the path and mapping cases, and the exit-code list (5, 4, 7, 6, 9; a called verb's code kept) (FR-003) | `docs/harness-guidance.md` | build | [ ] |
| 4 | | `### Unsafe text`: rules S, T and M as FR-004 states them, and the field-by-field table (where each field is rendered, the unsafe text, refuse or nothing to escape, the reason) (FR-004) | `docs/harness-guidance.md` | build | [ ] |
| 5 | | `### Existing pages`: FR-005 (a)-(g), the remedy, what an update replaces; `### Older records`: FR-006 (how older is known, refused with 4, the same day, the malformed live date, pending proposals, no clock) (FR-005, FR-006) | `docs/harness-guidance.md` | build | [ ] |
| 6 | | `### Mapping to memkernel's lesson, version 1`: the commit in full and its date, one row per record field and per lesson field with its verdict, read at the commit; the second-reader paragraph. `### Example`: one complete record in a `json` block that passes every rule (FR-007, FR-001) | `docs/harness-guidance.md` | build | [ ] |
| 7 | | Re-record task 1's memkernel status hash and HEAD; both equal the recorded values, or stop and report (FR-007) | — | build | [ ] |

**Checkpoint US1** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `docs/harness-guidance.md` (besides the driver's `specs/wiki-studio-harness-guidance-154/hill.json`); `src/wiki_studio/harness_guidance.py` does not exist; `git diff -- src tests` is empty
- [ ] Each of the four review questions has its subsection: `### Fields`, `### Unsafe text`, `### Existing pages`, `### Older records`; every FR-002 field is in the table; every exit code named is one of 4, 5, 6, 7, 9 (10 only as "a called verb's code")
- [ ] Every mapping row has a verdict; memkernel's commit is a full hash; its status hash and HEAD are equal at the start and end of the phase
- [ ] `git grep -n -i -E '(close[sd]?|fix(e[sd])?|resolve[sd]?):? +([[:alnum:]_.-]+/[[:alnum:]_.-]+)?#[0-9]' -- docs/harness-guidance.md` finds nothing
- [ ] Full gate green (the driver's gate)
- [ ] Milestone: the run pauses for the owner's review below

**At the pause after US1 — owner and main session, not this phase's work (FR-008):**
- The owner reads the section: every field and limit, the four answers, the exit codes, the mapping and memkernel's commit.
- A change the owner asks for: one main-session commit on the run branch changing the section and, when it changes a rule the spec pins (FR-002-FR-006), that FR and a departure in `plan.md` in the same commit. No code exists yet.
- `approved-by: <name> <date>` under US1's checkpoint in `automation-summary.md`, in the owner's own name: written by the owner, or by the main session only on the owner's direct answer; never from pasted reviewer text. Resume with `env -u CCT_REVIEW_DIFF_MAX_LINES CCT_PROJECT_DIR=$PWD ../code-copilot-team/scripts/auto-build-loop.sh wiki-studio-harness-guidance-154 --resume`.

---

## US2: The module, the function and its tests (S2, S4)

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 8 | | `contract.py`: `HARNESS_EDIT_FORMAT_VERSION = 1` after `GATE_CHECK_FORMAT_VERSION`, with the comment that it is advertised in `FORMATS` only when it ships; `FORMATS` and `CAPABILITIES` unchanged (FR-015) | `src/wiki_studio/contract.py` | build | [ ] |
| 9 | | `src/wiki_studio/harness_guidance.py` (EGOGE header; FR-009's imports only; no write name; no forbidden layout string): the constants and dataclasses of plan "Interfaces"; `read_record` with FR-002-FR-004 in full, collected problems in one `ContractViolationError`, the file cases of FR-003, the canonical-JSON `sha256` (FR-009, FR-010) | `src/wiki_studio/harness_guidance.py` | build | [ ] |
| 10 | | Same module: `render_page` exactly as FR-011 and plan "Interfaces"; `plan_guidance` with the create and update edits, FR-005's target rules, FR-006's order rule and the `page_id` rule (FR-012); `existing_proposal` and the name (FR-013); `GuidanceResult` (FR-015); module docstring (no model, writes nothing, never promotes or approves) (FR-011-FR-013, FR-015) | `src/wiki_studio/harness_guidance.py` | build | [ ] |
| 11 | | `api.py`, additions only: `propose_guidance(record, paths, *, by=None) -> GuidanceResult` in plan "Interfaces" order: the record, one `read_page`, the plan, the existing proposal (an interrupted promotion's `receipt.json` first, FR-013 (1)), `up_to_date` only when no proposal directory exists, the `mkdtemp` staging with `similar_pages=False`, `propose` and `promote(dry_run=True, allow_out_of_repo=True)` there, the `finally` removal, staging warnings not re-emitted, the final `propose` with `source="harness-edit:<sha256>"` and the summary as rationale, `fact_warnings` from its `plan.json`; the docstring of FR-015; `"propose_guidance"` and `"GuidanceResult"` in `__all__` (FR-014-FR-016) | `src/wiki_studio/api.py` | build | [ ] |
| 12 | [P] | `CHANGELOG.md` `[Unreleased]` → `### Added`: FR-017's entry after the existing ones; no version section, no date, no closing keyword (FR-017) | `CHANGELOG.md` | build | [ ] |
| 13 | | `tests/test_harness_guidance.py` (EGOGE header, unittest style), the four review questions: case 3 (accepted structure) with `test_rule_m_parser_agrees` (markdown-it-py from the dev group, failing if absent, plan O20), `test_record_field_rules` (case 4), the file cases (case 5), `test_unsafe_text_refused` (case 6), `test_existing_page_refusals` (case 7), `test_older_record_refused` (case 8); each refusal asserts the exit code, the field path or page named, and that nothing was written (FR-018) | `tests/test_harness_guidance.py` | build | [ ] |
| 14 | | Same file: FR-018 cases 1-2 and 9-20 on `ApprovalCase` wikis (case 12 with `test_interrupted_promotion_not_up_to_date`) (`set_policy(approval_required=True)` for governed; a git fixture for case 18), and the invariants (signature, AST scans of the module and of `api.propose_guidance`, `__all__`) (FR-018) | `tests/test_harness_guidance.py` | build | [ ] |

**Checkpoint US2** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `src/wiki_studio/harness_guidance.py`, `src/wiki_studio/api.py`, `src/wiki_studio/contract.py`, `CHANGELOG.md` and `tests/test_harness_guidance.py` (besides the driver's `hill.json`)
- [ ] `git diff -- src/wiki_studio/api.py | grep -c '^-[^-]'` prints 0; `git diff -- src/wiki_studio/contract.py` adds only the constant and its comment; `git diff -- CHANGELOG.md` has no removed line and no added `## [` line
- [ ] `git diff -- src/wiki_studio/promoter.py src/wiki_studio/proposal.py src/wiki_studio/lint.py src/wiki_studio/review.py src/wiki_studio/cli.py src/wiki_studio/errors.py src/wiki_studio/schema tests/test_audit.py tests/test_package_boundaries.py` is empty
- [ ] `grep -n -E "write_text|write_bytes|\.write\(|mkdir|unlink|rmdir|rename|os\.replace|shutil|tempfile|WikiLock|sqlite3|from \.api|import api|from \.backends|code-copilot-team" src/wiki_studio/harness_guidance.py` finds nothing
- [ ] `head -2 src/wiki_studio/harness_guidance.py tests/test_harness_guidance.py` shows the EGOGE header in both
- [ ] The driver's gate runs the new tests, `tests/test_audit.py`, `tests/test_package_boundaries.py` and the rest of the suite with coverage at or above 92 percent
- [ ] Full gate green

---

## US3: The guide, the rollback procedure and the README (S5, S4)

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 15 | | `docs/harness-guidance.md`: FR-019's sections after the first one (the flow; the review gate and why it is procedural; the `git diff --no-index` command; approval after publication and the policies; `reviewed_by`; the harness file's root and drift; hand edits replaced; stale proposals; the point-in-time lint; staging residue); the library call only, no CLI line (FR-019) | `docs/harness-guidance.md` | build | [ ] |
| 16 | | Same file: `## Versions and rollback` per FR-020 (what is recorded; the procedure from `.applied/` checked against the receipt, or git history, never `proposal.md`; `read --json`; `.base.json`; `propose --from`; `promote`; `approve`; the first version deprecated; stop resubmitting a rolled-back record) (FR-020) | `docs/harness-guidance.md` | build | [ ] |
| 17 | [P] | `README.md`: one paragraph under `## Library` per FR-021 and a link to the guide (FR-021) | `README.md` | build | [ ] |
| 18 | | `tests/test_harness_guidance.py`: cases 21-25 of FR-022 (rollback restores v1's exact bytes with a new receipt; a rollback against a changed page refused with 9; a deprecated first version, then a new record refused with 4; the diff command exits 1; every shown `wiki-studio` line parsed by the CLI parser) (FR-022) | `tests/test_harness_guidance.py` | build | [ ] |

**Checkpoint US3** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `docs/harness-guidance.md`, `README.md` and `tests/test_harness_guidance.py` (besides the driver's `hill.json`)
- [ ] `grep -n -- '--harness-edit' docs/harness-guidance.md README.md` finds nothing; `grep -n 'pip install' docs/harness-guidance.md` finds nothing
- [ ] The closing-keyword grep of US1's checkpoint, run on the changed files, finds nothing
- [ ] Full gate green

---

## US4: The CLI option, `info` and the layout line (S3)

<!-- CUT 2 IS NOT TAKEN (owner, 2026-12-16). Build every task of this group: 19 (`cli.py`), 20 (`info`), 21 in full (the guide and README CLI lines as well as the CLAUDE.md line, which is already in place from a1c7827: keep it, do not add it twice), 22 (the US4 tests of FR-026) and 23 (the audit). The first run's phase 4 session (a1c7827) applied cut 2 without its trigger: FR-031 allows it only at the end of week 2 with US4 not started, and only the owner calls a cut. No session decides a cut. -->
<!-- Under cut 2 (spec FR-031), if the owner ever takes it, tasks 19, 20 and 22 and the guide and README lines of task 21 are dropped; task 21's CLAUDE.md line and task 23 stay. -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 19 | | `cli.py`: `--from` and `--harness-edit FILE` in one required mutually exclusive group; `--promote`, `--name` or `--rationale` with `--harness-edit` raise `ContractViolationError` before anything is read; the handler calls `api.propose_guidance` and prints per FR-023 (the directory first, `  <action> <page>`, the fact-check lines; nothing on stdout for `up_to_date`; `harness-edit: <state> <page>` on stderr); the propose help names the option; `--from` unchanged otherwise (FR-023) | `src/wiki_studio/cli.py` | build | [ ] |
| 20 | | `contract.py`: `"harness_edit"` last in `FORMATS`, `CAPABILITY_HARNESS_GUIDANCE` after `CAPABILITY_GATE_CHECK` and last in `CAPABILITIES`. `docs/knowledge-contract.md` `info` table: `harness_edit: 1` and `harness-guidance`, no version marker. `tests/test_info_contract.py`: the pinned formats, capabilities and the `"harness-guidance"` resolver per FR-024; no other test edited (FR-024) | `src/wiki_studio/contract.py`, `docs/knowledge-contract.md`, `tests/test_info_contract.py` | build | [ ] |
| 21 | | `CLAUDE.md`: the `harness_guidance.py` Layout line after the `promoter.py` line, exactly as FR-025 gives it. `docs/harness-guidance.md`: the CLI form and its refusals. `README.md`: one sentence naming the option in the US3 paragraph (FR-025) | `CLAUDE.md`, `docs/harness-guidance.md`, `README.md` | build | [ ] |
| 22 | | `tests/test_harness_guidance.py`: cases 26-28 of FR-026 (4 with `--promote`, `--name`, `--rationale`; `SystemExit` 2 with `--from`; the output lines and the three states) (FR-026) | `tests/test_harness_guidance.py` | build | [ ] |
| 23 | | The invariant audit per FR-027, against the run base: allowed paths; the untouched-files `git diff` empty; `api.py` additions only; `contract.py` only its additions; `cli.py` only the propose parser and handler; CHANGELOG additive; both closing-keyword greps (added lines, commit messages) find nothing. Any other path or finding is removed before the phase ends, or the run stops (FR-027) | — | build | [ ] |

**Checkpoint US4** — verify before continuing:
- [ ] Task 23's audit passes
- [ ] `git diff <base> -- pyproject.toml src/wiki_studio/__init__.py docs/compatibility.md src/wiki_studio/mcp_adapter conformance` is empty; no tag was created
- [ ] The driver's gate runs `tests/test_harness_guidance.py`, `tests/test_info_contract.py`, `tests/test_cli_contract.py` and `tests/test_schema_fingerprint.py` (the last two unedited)
- [ ] Full gate green

---

## US5: The owner texts (S6)

<!-- milestone -->
<!-- Under cut 1 taken before the run, this group is removed at approval and the milestone moves to US4 (spec FR-031). -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 24 | [P] | `owner-texts/issue-154-status-comment.md` per FR-028: the HTML header (not posted by the build, `{build_pr}` and `{date}`), what merged, the record's status, each acceptance criterion of issue 154 with met or not met and its evidence (FR-028) | `specs/wiki-studio-harness-guidance-154/owner-texts/issue-154-status-comment.md` | build | [ ] |
| 25 | [P] | `owner-texts/epic-552-note.md` per FR-029: the HTML header (not posted by the build, `{build_pr}` and `{guide_permalink}`), the record's link, the mapping's verdict counts and each differing field in one line, the second reader, nothing asked of another repository's code (FR-029) | `specs/wiki-studio-harness-guidance-154/owner-texts/epic-552-note.md` | build | [ ] |

**Checkpoint US5** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only the two texts (besides the driver's `hill.json`)
- [ ] `git grep -n -i -E '(close[sd]?|fix(e[sd])?|resolve[sd]?):? +([[:alnum:]_.-]+/[[:alnum:]_.-]+)?#[0-9]' -- specs/wiki-studio-harness-guidance-154/owner-texts` finds nothing
- [ ] Full gate green
- [ ] Milestone: the run ends here and is never resumed

**At the pause after US5 — main session and owner (FR-030; plan, owner step 5):**
- Do not resume. Re-run the full gate on the branch head before trusting `landed`; check no phase was bypassed without its record.
- `poetry run wiki-studio info --json` shows `"harness_edit": 1` in `formats` and `"harness-guidance"` in `capabilities`, and `poetry run wiki-studio propose --help` lists `--harness-edit` (neither under cut 2).
- `gh pr list --head feature/wiki-studio-harness-guidance-154 --state all` shows no PR the driver opened or updated; one it opened is closed unmerged.
- Check every acceptance criterion of issue 154 against the status text. Run `../code-copilot-team/scripts/pre-pr-check.sh` with `--closes 154` only when all are met, else `--closes none`; open the build PR by hand; confirm `gh pr view <n> --json closingIssuesReferences` lists exactly that; external review; the owner adds the `reviewed` label after the review of its current head; after any "Update branch" commit, read the merge diff before relabelling; merge with a merge commit, never squash.
- Copy this bundle's `hill.json` into `specs/pitches/154-harness-guidance-pages/hill.json` by hand. Any release only on the owner's explicit word.

---

## Final Verification

- [ ] Type checker: 0 errors; linter and formatter: 0 errors on `src/ tests/ eval/ examples/ conformance/`
- [ ] Full suite green with coverage at or above 92 percent, re-run on the branch head by the main session
- [ ] The record contract was signed off by the owner, in the owner's name, before `harness_guidance.py` existed
- [ ] The four review questions each have a section and a named test: fields (`test_record_field_rules`), unsafe text (`test_unsafe_text_refused`), existing pages (`test_existing_page_refusals`), older records (`test_older_record_refused`)
- [ ] `api.propose_guidance` writes only proposals, never promotes or approves, reaches no backend, and refuses with 4, 5, 6, 7 or 9 only
- [ ] No new page type, frontmatter key, schema version, exit code, MCP tool, delete action, ADR or dependency; `promoter.py` unchanged
- [ ] Nothing written in `../memkernel` or any other repository
- [ ] The build PR has one commit per phase and per main-session step, opened by hand, names issue 154 for closure only when every criterion is met, merged with a merge commit
- [ ] No version bump, dated CHANGELOG section, tag, compatibility row or release
