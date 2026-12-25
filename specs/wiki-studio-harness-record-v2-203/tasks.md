# Tasks: the accepted-edit record, version 2 (issue 203)

<!-- status: approved -->
<!-- date: 2026-12-24 -->
<!-- One `## US<n>:` group = one build phase = one commit. FR tags trace to spec.md. Read first: CLAUDE.md, spec.md, plan.md (facts, decisions, risks), docs/harness-guidance.md, src/wiki_studio/harness_guidance.py. -->
<!-- Run per phase: poetry run ruff check src/ tests/ eval/ examples/ conformance/ && poetry run ruff format --check src/ tests/ eval/ examples/ conformance/ && poetry run mypy src/ && poetry run pytest -q --cov=wiki_studio --cov-fail-under=92 -->
<!-- Each phase is true on its own diff: no file a phase writes states later-phase work as done. Only the owner cuts a task, with a cut line in the form the auto-build-loop skill gives (cut, task numbers, owner, date). -->

## US1: The version 2 contract, reviewed before code

<!-- milestone -->
<!-- This phase writes no code. memkernel is read only with read-only git on a recorded commit. -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 1 | | `## The accepted-edit record, version 2` after the version 1 section: what changed and why, the versions read and how a v1 record is read (FR-001, FR-006) | `docs/harness-guidance.md` | build | [ ] |
| 2 | | The fields table of `harness_copies`, `reviewed_on` and `revisit_when`; the v2 title rule, its quoting and why the readers now agree; the Evidence lines and their order; the page date and the two older-edit checks with their messages; the "second reader" sentence (FR-002, FR-003, FR-004, FR-004a, FR-006) | `docs/harness-guidance.md` | build | [ ] |
| 3 | | The `revisit_when` key, its render as the last line of `## Verification`, and the refusal when any of the three blocks has such a line; how a v1 record carries one (FR-005) | `docs/harness-guidance.md` | build | [ ] |
| 4 | | Record, with read-only git at a recorded memkernel commit, that its page parser strips a double-quoted `title`; add the three mapping rows (`harness_copies`, `reviewed_on`, `revisit_when`) with verdicts (FR-007; plan, Risks) | `docs/harness-guidance.md` | build | [ ] |

**Checkpoint US1**:
- [ ] Only `docs/harness-guidance.md` changed; the version 1 section is byte-identical except the "second reader" sentence (FR-006) and the three new mapping rows (FR-007).
- [ ] Every new key has a type, limits, refusal and render; the memkernel finding is written, with its commit in full.

## US2: The reader, the render and their tests

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 5 | | First, the v1 byte test: the sha256 of each v1 test record's page for a fixed `page_id`, from the render at the run base (FR-008) | `tests/test_harness_guidance.py` | build | [ ] |
| 6 | | `HARNESS_EDIT_FORMAT_VERSION = 2`; `READ_VERSIONS = (1, 2)` (FR-001, FR-011) | `src/wiki_studio/contract.py`, `src/wiki_studio/harness_guidance.py` | build | [ ] |
| 7 | | The v2 reader: the looser title rule, `harness_copies`, `reviewed_on`, `revisit_when`; v2 keys refused in a v1 record (FR-001 to FR-005) | `src/wiki_studio/harness_guidance.py` | build | [ ] |
| 8 | | The render: the quoted title, the copies and `Reviewed on:` lines, the page date, the revisit line; the two older-edit checks (FR-002 to FR-005, FR-004a) | `src/wiki_studio/harness_guidance.py` | build | [ ] |
| 9 | | Tests: each accept and refuse case (a title ending in `'` included), both older-edit checks for v2, version 1's one check and message for v1 unchanged, and the re-review that updates; the quoted title through each reader FR-010 names; a full v2 record through `api.propose_guidance`, `api.promote`, `lint`, `find`, `similar`, `read` and `findings`; `info` reports 2 (FR-004a, FR-009, FR-010, FR-011) | `tests/test_harness_guidance.py`, `tests/test_info_contract.py` | build | [ ] |
| 10 | | The `formats` row says `harness_edit: 2` (FR-011) | `docs/knowledge-contract.md` | build | [ ] |

**Checkpoint US2**:
- [ ] The gate passes; the v1 byte test passes unedited after tasks 6-8.
- [ ] `git diff` touches no file of `promoter.py`, `mcp_adapter/`, `schema/` or `docs/adr/` (FR-012).

## US3: The guide without "provisional", and the release notes

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 11 | | Replace the provisional sentence with the first real use and the versions read, and every other "provisional" sentence about the record (FR-013) | `docs/harness-guidance.md`, `docs/consumers.md`, `docs/roadmap.md`, `docs/cookbook.html` | build | [ ] |
| 12 | | `### Example, version 2` in the version 2 section, a v2 record with its rendered page, and a test that reads both from the guide and renders the record; the version 1 example and its test unchanged (FR-014) | `docs/harness-guidance.md`, `tests/test_harness_guidance.py` | build | [ ] |
| 13 | | `[Unreleased]`: an Added entry and an Upgrade note (FR-015) | `CHANGELOG.md` | build | [ ] |

**Checkpoint US3**:
- [ ] No sentence in `docs/` or `README.md` still calls the record provisional.
- [ ] The example record passes `read_record`, and its page is what the render gives (task 12's test).
