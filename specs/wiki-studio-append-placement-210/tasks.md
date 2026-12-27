# Tasks: appended index and log lines go where the wiki says (issue 210)

<!-- status: approved -->
<!-- approved-by: gosha70 2026-12-26 (as merged at a46a9d4) -->
<!-- date: 2026-12-26 -->
<!-- One `## US<n>:` group = one build phase = one commit. FR tags trace to spec.md. Read first: CLAUDE.md, spec.md, plan.md (facts, approach, decisions, risks), docs/adr/0006-index-and-log-placement.md, src/wiki_studio/promoter.py, src/wiki_studio/lint.py. -->
<!-- Run per phase: poetry run ruff check src/ tests/ eval/ examples/ conformance/ && poetry run ruff format --check src/ tests/ eval/ examples/ conformance/ && poetry run mypy src/ && poetry run pytest -q --cov=wiki_studio --cov-fail-under=92 -->
<!-- Each phase is true on its own diff: no file a phase writes states later-phase work as done. Only the owner cuts a task, with a cut line in the form the auto-build-loop skill gives (cut, task numbers, owner, date). -->

## US1: Markers are read and checked

<!-- milestone -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 1 | | `markers.py`: the marker reader (FR-001, FR-002) and `marker_problems` (FR-003), pure functions over text that import only `fact_diff` and `schema` (plan, Approach 1); its line in `CLAUDE.md`'s layout list | `src/wiki_studio/markers.py`, `CLAUDE.md` | build | [ ] |
| 2 | | `lint_wiki` calls `marker_problems` for every file named `index.md` or `log.md` (FR-003) | `src/wiki_studio/lint.py` | build | [ ] |
| 3 | | Tests: each FR-001 form; FR-002's section rule (a subsection ends a section; a setext heading starts and ends one; `---` after a list item or after a marker line is a thematic break), with the headings compared with `markdown-it-py` on random blocks that include marker lines next to text, `---` and `===`, and the scope written in the test (other HTML blocks left out by name); each FR-003 refusal with its message, the near misses (`<!--wiki-studio:`, `Wiki-Studio`), and the reviewer's stray-backtick example; a code span opened on one line, with a mistyped `<!-- wiki-studio:` marker in the middle of the next line, refused by lint, because code spans are read one line at a time (FR-003); the backtick and fenced-code passes; a wiki without markers unchanged; `nightly` and a promote dry run refuse a bad marker | `tests/test_markers.py`, `tests/test_lint.py` | build | [ ] |

**Checkpoint US1**:
- [ ] The gate passes; a wiki with no `<!-- wiki-studio:` text lints as at `30fd59b`.
- [ ] `promoter.py`, `cli.py`, `contract.py`, the schema pages and `docs/` are untouched (only `CLAUDE.md`'s layout line besides the code and tests); `markers.py` imports no `lint`.

## US2: Promote places the lines, and the dry run shows where

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 4 | | First, SC-1's test: generated wikis whose root `index.md` and `log.md` have no markers, and proposals of append edits, promoted through `api.promote`; each result compared with the bytes today's append gives, computed by a copy of today's logic in the test (FR-007). It passes before task 5 | `tests/test_placement.py` | build | [ ] |
| 5 | | `placement.py`: `split_entries`, `entry_type`, `place_index`, `place_log` (FR-004 to FR-007), importing `markers` and `lint`; its line in `CLAUDE.md`'s layout list | `src/wiki_studio/placement.py`, `CLAUDE.md` | build | [ ] |
| 6 | | Promote collects the root appends and places them after the edit loop; `Placement` and `PromoteResult.placements` (FR-008, FR-009) | `src/wiki_studio/promoter.py`, `src/wiki_studio/api.py` | build | [ ] |
| 7 | | The dry-run lines (FR-009, plan P2 and P3) | `src/wiki_studio/cli.py` | build | [ ] |
| 8 | | `append-placement` in `CAPABILITIES` (FR-010) | `src/wiki_studio/contract.py`, `tests/test_info_contract.py` | build | [ ] |
| 9 | | Tests: US2's scenario through `api.promote` (dry and real) and the CLI, with all three placement kinds; the reviewer's wrapped-link entry; a first line with no list marker; an empty section; a subsection ending a section; memkernel's one edit of many lines; a `<dir>/index.md` append unchanged; an append to a missing root file failing as today; `propose --harness-edit` into a marked wiki | `tests/test_placement.py`, `tests/test_e2e.py`, `tests/test_harness_guidance.py` | build | [ ] |

**Checkpoint US2**:
- [ ] The gate passes; SC-1's test, which goes through `api.promote`, passed at the start of the phase (task 4) and passes unedited after tasks 5 and 6.
- [ ] `tests/test_package_boundaries.py` passes unchanged; the MCP adapter is untouched (plan P1).

## US3: The contract pages and the release notes

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 10 | | The markers, the section rule and the placement in the `index` and `log` types; the refusals; steps 7 and 8 (FR-011) | `src/wiki_studio/schema/page-types.md`, `src/wiki_studio/schema/lint-rules.md`, `src/wiki_studio/schema/WIKI_MAINTAINER.md` | build | [ ] |
| 11 | | Where appended lines land and the dry-run lines; the capability row; the MCP `promote` result shows no placements (FR-012) | `docs/patch-set-format.md`, `docs/knowledge-contract.md`, `docs/mcp-adapter.md` | build | [ ] |
| 12 | | `[Unreleased]`: an Added entry and the upgrade note (FR-013) | `CHANGELOG.md` | build | [ ] |

**Checkpoint US3**:
- [ ] Every shown marker line in the docs passes `marker_problems` (a test reads them from the pages).
- [ ] No version bump, date or tag (spec, Constraints).
