# Tasks: similar pages on request (issue 121, cycle 16)

<!-- status: approved -->
<!-- date: 2026-12-18 -->
<!-- One `## US<n>:` group = one auto-build phase = one commit. [US#]/FR tags trace to spec.md. The (S<n>) tokens in each heading are the pitch scopes the phase moves. One run, US1-US5, starting at phase 1: it pauses after US1 for the owner's review of the api.similar contract and ends at the pause after US5; every resume is a plain `--resume`. The build PR is opened by hand (spec FR-023). -->
<!-- No session decides a cut; only the owner calls one. A session that reads a cut trigger as met stops and reports; it never drops, shortens or defers a task of its group. A cut is applied only by a spec amendment before a resume (spec FR-024). -->
<!-- Read first: CLAUDE.md, spec.md, plan.md (facts, drift, departures, "Interfaces", "Runs, pauses and script runs", open items), specs/pitches/121-similar-lookup/pitch.md, src/wiki_studio/discovery.py (268-296, 377-462, 471-543), src/wiki_studio/search_index.py (1-47, 151-239, 611-636), src/wiki_studio/api.py (54-192, 625-768, 1096-1159, 1283-1410), src/wiki_studio/paths.py (39-42, 157-168, 295-348), src/wiki_studio/cli.py (181-210, 595-690, 783-790, 1145-1272), src/wiki_studio/contract.py (76-135), src/wiki_studio/mcp_adapter/ (config.py, tools.py, server.py, trace.py 1-160 and 251-330), conformance/mcp/run.py (73-170, 515-540, 675-710, 838-900), docs/adr/0002-page-identity-and-review-keys.md (1-30), docs/adr/0003-optional-mcp-dependency-and-tool-contract.md, docs/mcp-adapter.md (95-160, 203-260, 269-360), conformance/runs/README.md, docs/consumers.md, docs/knowledge-contract.md (108-127), README.md (405-481, 523-535, 667-707), SECURITY.md (90-110), tests/test_similar_pages.py (55-135, 319-445, 511-595), tests/test_mcp_adapter.py (30-135, 470-550, 655-820, 925-959), tests/test_mcp_conformance.py (75-82, 367-420, 550-570), tests/test_info_contract.py (55-95, 205-252), tests/test_cli_contract.py (25-45, 130-165), tests/test_findings.py (203-220), tests/test_audit.py (490-510), eval/similar/README.md (60-80), eval/similar/report.md. -->
<!-- Run per phase: poetry run ruff check src/ tests/ eval/ examples/ conformance/ && poetry run ruff format --check src/ tests/ eval/ examples/ conformance/ && poetry run mypy src/ && poetry run pytest -q -p no:cacheprovider --cov=wiki_studio --cov-fail-under=92 -->
<!-- Sessions cannot run Python; the driver's gate runs the command above after each phase. No phase runs a script to produce committed data, and no phase measures anything (D5). Sessions may run read-only git on this repository. -->
<!-- Each phase is reviewed on its own diff and checked by its changed files against its group: every file a phase writes must be true at the end of that phase, and its checkpoint names the only files it may change. No doc, docstring, CHANGELOG line or text states later-phase work as done; the US1 contract section is the one exception (spec Constraints). Each behaviour is stated once, in its owning FR; code comments and tests cite the FR. -->
<!-- Invariants: discovery.py, search_index.py, promoter.py, paths.py, errors.py, wikilock.py, review.py, ingestor_multi.py, mcp_adapter/server.py, schema/ and backends/ are unchanged; api.similar is one call to discovery.similar_pages with exclude={rel}; no model or backend on any path; nothing written into the wiki; the search cache written only by search_index.py; no WikiLock; no findings kind, alert, nightly or lint change, no loop over every page; no new exit code (4, 5, 7 from existing code; 0 when the list is not computed); no page-schema key, page type or body convention; no runtime dependency; one MCP tool, similar, with one argument, path, no annotation, never without the ADR-0003 amendment and the suite change in the same phase; conformance/mcp/scenario.md, conformance/mcp/fixture/ and the two run directories under conformance/runs/ are never edited; api.py changes are additions (names added to existing import lines excepted). Every new .py file starts with `# Copyright (c) 2026 EGOGE` / `# SPDX-License-Identifier: Apache-2.0`; from __future__ import annotations; type hints. Every shown command gets a real check. No closing keyword before an issue reference in any file or commit message; the issue is written "issue 121" (D6's keyword belongs only in the hand-opened build PR body). No version bump, CHANGELOG version section, date, tag, compatibility row, release or edit to release PR #131 in any phase. No commit, push or branch change inside the session; the driver owns git. Never weaken or skip a test. -->

## US1: The api.similar contract, reviewed before code (S1)

<!-- milestone -->
<!-- This phase writes no code: api.py, cli.py and mcp_adapter/ are unchanged. It writes one section of docs/consumers.md, the contract US2 implements. -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 1 | | `docs/consumers.md`: a new last section `## Any host: similar pages on request` with FR-001's first paragraph (unreleased; one existing page in, the hint's list out; a hint on request, never a check or alert) and `### The call and its result`: the signature, `SimilarResult`'s five fields and `as_dict()`'s keys in order, no score (FR-001, FR-002) | `docs/consumers.md` | build | [ ] |
| 2 | | `### The rule`: the one call to `discovery.similar_pages` with `exclude={rel}`; the claim on one wiki state; what is not claimed (the hint at propose time) and why; the copy's rule (the hint without P is a prefix of the lookup) and that P first is not a rule; the measurement's one difference (FR-003) | `docs/consumers.md` | build | [ ] |
| 3 | | `### Refusals and exit codes`: FR-004's table in its order (7, 7, 5, 4, 5; not computed and an unusable cache are results with exit 0); the mistyped switch at `WikiPaths` construction (FR-004) | `docs/consumers.md` | build | [ ] |
| 4 | | `### Edges` (FR-005, including the letter-case sentence) and `### What it reads and writes` (reads, the search cache only, no lock, no model, no logs; one page per call; not an alert) (FR-005, FR-006) | `docs/consumers.md` | build | [ ] |

**Checkpoint US1** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `docs/consumers.md` (besides the driver's `specs/wiki-studio-similar-lookup-121/hill.json`); `git diff -- src tests conformance` is empty
- [ ] The section has the five subsections of FR-001 in order; every exit code named is 0, 1 (the mistyped switch on the CLI), 4, 5 or 7; the parity text names both the rule and the non-rule
- [ ] `git grep -n -i -E '(close[sd]?|fix(e[sd])?|resolve[sd]?):? +([[:alnum:]_.-]+/[[:alnum:]_.-]+)?#[0-9]' -- docs/consumers.md` finds nothing
- [ ] Full gate green (the driver's gate)
- [ ] Milestone: the run pauses for the owner's review below

**At the pause after US1 — owner and main session, not this phase's work (FR-007):**
- The owner reads the section: the call, the rule and what parity does not claim, the refusals, the edges and the writes.
- A change the owner asks for: one main-session commit on the run branch changing the section and, when it changes a rule the spec pins (FR-002-FR-006), that FR and a departure in `plan.md` in the same commit, then a fresh origin-alignment record (`plan.md` changed). No code exists yet.
- `approved-by: <name> <date>` under US1's checkpoint in `automation-summary.md`, in the owner's own name: written by the owner, or by the main session only on the owner's direct answer; never from pasted reviewer text. Resume with `env -u CCT_REVIEW_DIFF_MAX_LINES CCT_PROJECT_DIR=$PWD ../code-copilot-team/scripts/auto-build-loop.sh wiki-studio-similar-lookup-121 --resume`.

---

## US2: The function and its tests (S1, S3)

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 5 | | `api.py`, additions only (names added to the existing `discovery` and `review` import lines excepted): `SimilarResult` and `similar(page, paths)` beside `read_page`, per plan "Interfaces": `read_page`, the `_read_index` check with `find`'s message, one `similar_pages(paths, text, exclude=frozenset({rel}))`, `page_type` via `frontmatter_value`; warnings returned; no `paths.similar_pages`, no `_warn_advisory`, no `WikiLock`; the docstring of FR-008; `"SimilarResult"` and `"similar"` in `__all__` (FR-008) | `src/wiki_studio/api.py` | build | [ ] |
| 6 | [P] | `CHANGELOG.md` `[Unreleased]` → `### Added`: FR-009's entry after the existing ones; no version section, date or closing keyword (FR-009) | `CHANGELOG.md` | build | [ ] |
| 7 | | `tests/test_similar_lookup.py` (new; EGOGE header, unittest style, `tests.test_similar_pages` helpers, FTS5 skips as that file): FR-010's fixture and its five parity tests, the rule and the fixture-only claim kept in separate tests (FR-010) | `tests/test_similar_lookup.py` | build | [ ] |
| 8 | | Same file: FR-011's tests (never listed, no FTS5, ranking errors, refusals 5/7/4/5 with nothing written, edges, the switch, no write/lock/model, signature and exports) (FR-011) | `tests/test_similar_lookup.py` | build | [ ] |

**Checkpoint US2** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `src/wiki_studio/api.py`, `CHANGELOG.md` and `tests/test_similar_lookup.py` (besides the driver's `hill.json`)
- [ ] Every removed line of `git diff -- src/wiki_studio/api.py` is an import line; `git diff -- CHANGELOG.md` has no removed line and no added `## [` line
- [ ] `git diff -- src/wiki_studio/discovery.py src/wiki_studio/search_index.py src/wiki_studio/cli.py src/wiki_studio/mcp_adapter tests/test_similar_pages.py tests/test_audit.py` is empty
- [ ] `head -2 tests/test_similar_lookup.py` shows the EGOGE header
- [ ] Full gate green, coverage at or above 92 percent

---

## US3: The verb, the README and the capability (S2, S3, S4)

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 9 | | `cli.py`: the `similar` subparser after `find` (`page`, `--json`, no other flag; FR-012's help), `SIMILAR_NONE_LINE`, `_do_similar` printing per FR-012, `"similar"` last in `_VERBS` and in the dispatch table, `similar` in the top-level description's verb list after `find` (FR-012) | `src/wiki_studio/cli.py` | build | [ ] |
| 10 | | `contract.py`: `CAPABILITY_SIMILAR_LOOKUP` after `CAPABILITY_HARNESS_GUIDANCE`, last in `CAPABILITIES`. `docs/knowledge-contract.md` 119: `similar-lookup`. `tests/test_info_contract.py`: the pinned capability and the `"similar-lookup"` resolver of FR-013 (FR-013) | `src/wiki_studio/contract.py`, `docs/knowledge-contract.md`, `tests/test_info_contract.py` | build | [ ] |
| 11 | | `README.md`: `### wiki-studio similar <page>` after the `find` section's closing paragraph per FR-014 (rule, noise, the letter-case sentence, the missed move-only ruling, 11 of 13 and 1 of 3 on development data with the report link, the one difference, not an alert, both forms, exit codes, a shell example); the `WIKI_STUDIO_SIMILAR_PAGES` row's clause. `CLAUDE.md`: `similar` in the `cli.py` layout line after `find`. `docs/consumers.md`: one sentence naming the verb. `CHANGELOG.md`: FR-014's sentence in the entry (FR-014) | `README.md`, `CLAUDE.md`, `docs/consumers.md`, `CHANGELOG.md` | build | [ ] |
| 12 | | `tests/test_similar_lookup.py`: FR-015's eleven CLI tests, `test_readme_similar_lines_parse` among them; `tests/test_cli_contract.py` `_VERBS` gains `"similar"` (FR-015) | `tests/test_similar_lookup.py`, `tests/test_cli_contract.py` | build | [ ] |

**Checkpoint US3** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `src/wiki_studio/cli.py`, `src/wiki_studio/contract.py`, `docs/knowledge-contract.md`, `README.md`, `CLAUDE.md`, `docs/consumers.md`, `CHANGELOG.md`, `tests/test_similar_lookup.py`, `tests/test_info_contract.py` and `tests/test_cli_contract.py` (besides the driver's `hill.json`)
- [ ] The `cli.py` diff touches only the top-level description, the new subparser, `SIMILAR_NONE_LINE`, `_do_similar`, `_VERBS` and the dispatch table; the `contract.py` diff adds only the constant and its `CAPABILITIES` entry
- [ ] The `similar` subparser defines no `--ranker`, `--max-pages` or `--max-bytes`; the README `similar` section and the CHANGELOG entry do not name the MCP tool yet (it lands in US4)
- [ ] The closing-keyword grep of US1's checkpoint, run on the changed files, finds nothing
- [ ] Full gate green

---

## US4: The MCP tool, ADR-0003 and the suite (S6)

<!-- Cut 3 (spec FR-024) removes this group whole: the tool, the ADR-0003 amendment and the suite change go together, or none of them lands. A session never builds part of this group. -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 13 | | `mcp_adapter/config.py`: `TOOL_SIMILAR`, appended last to `TOOL_NAMES`; "nine tools" in the parser description. `mcp_adapter/tools.py`: "The nine MCP tools" in the module docstring, the import, the registry entry, `similar(self, path)` returning `api.similar(path, self.config.paths).as_dict()` with FR-016's docstring and no error handling. `mcp_adapter/trace.py`: the import, the `TOOL_RESULT_KEYS` entry, "nine" in the docstrings at 18 and 258 (FR-016, FR-017) | `src/wiki_studio/mcp_adapter/config.py`, `tools.py`, `trace.py` | build | [ ] |
| 14 | | `conformance/mcp/run.py`: `TOOL_SIMILAR` and `TOOL_NAMES` in the adapter's order; "the nine" at 530, 535, 894, 896, 897; `TOOL_SIMILAR: {"path": KNOWN_PAGE}` in the propose-only calls and "the eight work" at 707. No new case; `FORBIDDEN_PROPERTIES` unchanged (FR-017) | `conformance/mcp/run.py` | build | [ ] |
| 15 | | ADR-0003 amended in place per FR-018: the `- Amended:` header line, nine in the Surface paragraph, the `similar` bullet after `find` in the in-brief list; nothing else (FR-018) | `docs/adr/0003-optional-mcp-dependency-and-tool-contract.md` | build | [ ] |
| 16 | | `docs/mcp-adapter.md` per FR-019 (99, the table row after `read_page`, the Details bullet, 217, 220, 247-248, 290-292, 337 and the compatibility paragraph); `conformance/runs/README.md` (line 15's wording and the compatibility paragraph after line 28; nothing else in that directory); `README.md` MCP section (677-678, 700-707); `SECURITY.md` 95-97; `docs/consumers.md` one sentence naming the tool; `CHANGELOG.md` FR-019's sentence (FR-019) | `docs/mcp-adapter.md`, `conformance/runs/README.md`, `README.md`, `SECURITY.md`, `docs/consumers.md`, `CHANGELOG.md` | build | [ ] |
| 17 | | `tests/test_mcp_adapter.py`: the edits and the new tests of FR-020 (`TestSimilarTool`; the two `TestToolWrapper` tests). `tests/test_mcp_conformance.py`: the rename and `test_an_eight_tool_trace_fails_case_2` (FR-020) | `tests/test_mcp_adapter.py`, `tests/test_mcp_conformance.py` | build | [ ] |

**Checkpoint US4** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only the files of tasks 13-17 (besides the driver's `hill.json`)
- [ ] `git diff -- src/wiki_studio/mcp_adapter/server.py conformance/mcp/scenario.md conformance/mcp/fixture conformance/runs/2026-10-28-claude-code-2.1.312 conformance/runs/2026-10-29-claude-code-2.1.312 docs/compatibility.md` is empty
- [ ] `config.TOOL_NAMES` and `run.TOOL_NAMES` name the same nine in the same order; `similar`'s only parameter is `path`
- [ ] `grep -rn -w -E 'eight|seven' src/wiki_studio/mcp_adapter conformance/mcp/run.py docs/mcp-adapter.md docs/adr/0003-optional-mcp-dependency-and-tool-contract.md SECURITY.md conformance/runs/README.md` finds only the lines FR-022 allows
- [ ] The closing-keyword grep of US1's checkpoint, run on the changed files, finds nothing
- [ ] Full gate green (the stdio and wrapper tests run where the `mcp` extra is installed, as in CI)

---

## US5: The comment draft and the invariant audit (S5)

<!-- milestone -->
<!-- Under cut 1 (spec FR-024; its trigger comes after the run), task 18 may be rewritten by the main session after the merge. Task 19 always runs. -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 18 | [P] | `owner-texts/issue-121-final-comment.md` per FR-021: the HTML header (not posted by the build; the owner posts it before the merge; `{build_pr}` and `{date}`), the four cycles' figures, the limits, the lookup on each built surface, the four report links; no closing keyword (FR-021) | `specs/wiki-studio-similar-lookup-121/owner-texts/issue-121-final-comment.md` | build | [ ] |
| 19 | | The invariant audit per FR-022, against the run base: allowed paths; the untouched-files `git diff` empty; `api.py` removals only import lines; `contract.py` and `cli.py` only their additions; CHANGELOG additive; the eight/seven count; both closing-keyword greps (added lines, commit messages) find nothing. Any other path or finding is removed before the phase ends, or the run stops (FR-022) | — | build | [ ] |

**Checkpoint US5** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only the comment draft (besides the driver's `hill.json`)
- [ ] Task 19's audit passes
- [ ] `git diff <base> -- pyproject.toml src/wiki_studio/__init__.py docs/compatibility.md` is empty; no tag was created
- [ ] Full gate green
- [ ] Milestone: the run ends here and is never resumed

**At the pause after US5 — main session and owner (FR-023; plan, owner step 5):**
- Do not resume. Re-run the full gate on the branch head before trusting `landed`; check each phase commit's files and test count against its group and each session's result envelope.
- `poetry run wiki-studio similar --help` exits 0; `poetry run wiki-studio info --json` lists `similar-lookup` (not under cut 2); `poetry run wiki-studio-mcp --help` names nine tools (not under cut 3).
- `gh pr list --head feature/wiki-studio-similar-lookup-121 --state all` shows no PR the driver opened or updated; one it opened is closed unmerged.
- The owner posts the comment draft on issue 121 with its placeholders filled. Then `../code-copilot-team/scripts/pre-pr-check.sh --closes 121` (`--closes none` under cut 4); open the build PR by hand, its body naming issue 121 with D6's keyword (under cut 4, "issue 121" only); confirm `gh pr view <n> --json closingIssuesReferences` lists exactly that; external review; the owner adds the `reviewed` label after the review of its current head; after any "Update branch" commit, read the merge diff before relabelling; merge with a merge commit, never squash.
- Copy this bundle's `hill.json` into `specs/pitches/121-similar-lookup/hill.json` by hand. Any release only on the owner's explicit word.

---

## Final Verification

- [ ] Type checker: 0 errors; linter and formatter: 0 errors on `src/ tests/ eval/ examples/ conformance/`
- [ ] Full suite green with coverage at or above 92 percent, re-run on the branch head by the main session
- [ ] The contract was signed off by the owner, in the owner's name, before `api.similar` existed
- [ ] Focus 1: `test_lookup_is_similar_pages_on_one_wiki_state`, `test_copy_hint_without_the_page_is_a_prefix_of_the_lookup` and `test_copy_hint_lists_the_page_first_on_this_fixture` pass, on a fixture `test_parity_fixture_meets_its_conditions` checks
- [ ] Focus 2: `similar` takes only `path`; its errors are the adapter's `{error, exit_code, message}` with 4, 5 or 7; not computed is a normal result; its trace line holds key names only
- [ ] Focus 3: both tool lists, ADR-0003 and every text site say nine in US4's one commit; `--disable-tool similar` gives the eight; `scenario.md` and the recorded runs are unchanged
- [ ] `discovery.py`, `search_index.py`, `promoter.py` unchanged; no new exit code, schema key, dependency or annotation
- [ ] The build PR has one commit per phase and per main-session step, opened by hand, names issue 121 for closure only as D6 decided, merged with a merge commit
- [ ] No version bump, dated CHANGELOG section, tag, compatibility row or release
