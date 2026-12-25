---
spec_mode: full
feature_id: wiki-studio-harness-record-v2-203
risk_category: feature
status: approved
date: 2026-12-24
---

# Spec: the accepted-edit record, version 2 (issue 203)

<!-- Project constitution: shared/skills/ — copilot-conventions, coding-standards, safety -->

Design references (read before building): `CLAUDE.md`; `docs/harness-guidance.md`
(the version 1 contract); `specs/wiki-studio-harness-guidance-154/` (the
cycle 15 bundle that built version 1); the trial recorded in the comment of
2026-12-24 on issue 203; code-copilot-team PR 635 (the first page made from a
real record, opened for review on 2026-12-24). The origin block is in `plan.md`'s frontmatter. There is no
pitch: the owner chose on 2026-12-24 to write this spec directly, because the
trial settled what to build. The choices the trial left open are recorded
in `plan.md`, "Decisions", with the owner's answers of 2026-12-24.

Code read at `e6490a6` (main, 2026-12-24). File:line references are in
`plan.md`, "Facts".

## Why

Version 1 of the accepted-edit record is provisional "until a real accepted
edit has used it" (`docs/harness-guidance.md`). On 2026-12-24 a real one did:
code-copilot-team PR 614's change to its `auto-build-loop` skill. Propose,
promote and lint worked, and the page was opened for review as code-copilot-team
PR 635. The
trial also found four things version 1 cannot say:

1. **A title with `: ` is refused** (rule T), so "Auto-build: a build session
   builds every task" had to be reworded. The rule exists because the title is
   written as a plain YAML scalar.
2. **One edit, several copies.** PR 614 changed the same skill in five files
   (`shared/skills/` and four adapter copies). The record takes one
   `harness_file`; the others could only be listed as evidence, which they are
   not.
3. **The page's date is the acceptance date.** `last_reviewed` is always
   `accepted_on`, so a page reviewed two days after the edit was accepted, and
   citing a source retrieved that day, still says the earlier date.

4. **No "Revisit when" field.** `findings` quotes a page's `Revisit when:`
   line in every `source-revision-changed` finding. Version 1 can only carry
   one as a line inside the `verification` block, which a record writer has to
   know to do.

This spec adds version 2 with exactly these four changes, keeps every
version 1 record readable with the same page bytes, and then removes
"provisional" from the guide.

## User Scenarios

### US1: The version 2 contract, reviewed before code (Priority: HIGH, core)

**Given** the version 1 contract and the trial
**When** the build writes the version 2 section of `docs/harness-guidance.md`
**Then** the four new rules (quoted titles, the copies, the page date, the
revisit line) each have their field, limits, refusal and render, the version
1 rules are unchanged, and the owner reviews the section before any code
changes.

### US2: The reader, the render and their tests (Priority: HIGH, core)

**Given** the reviewed contract
**When** a host calls `api.propose_guidance` with a version 1 or a version 2
record
**Then** a version 1 record gives the same page bytes as before, a version 2
record renders its quoted title, its copies, its page date and its revisit
line as the contract says, every refusal is exit 4 with nothing written, and `info` advertises the
versions the package reads.

### US3: The guide without "provisional", and the release notes (Priority: MEDIUM)

**Given** the built version 2
**When** a reader opens the guide and the CHANGELOG
**Then** the guide no longer calls the record provisional and names the real
edit that used it, the example is a version 2 record, and the CHANGELOG has
one Added entry and one Upgrade note.

## Requirements

Throughout: **refused (4)** means `ContractViolationError` is raised, the CLI
exits 4, and nothing is written. **v1** and **v2** are records whose
`harness_edit_version` is 1 or 2.

### US1 — the contract

- **FR-001 (versions read)**: The package reads v1 and v2. A v1 record is read
  by exactly the version 1 rules, so a version 2 key in a v1 record is refused
  (4) as "not a key of version 1", as today. A v2 record is read by the
  version 1 rules plus FR-002 to FR-005. Any other version is refused (4),
  naming the versions read.
- **FR-002 (titles)**: In v2, rule T no longer refuses `: `, ` #` or a final
  `:`. Every other part of rules S and T stays. A v2 title that contains one
  of those three is written in the frontmatter as a double-quoted scalar,
  `title: "<title>"`; such a title is refused (4) when it also contains `"`
  or ends with `'` (`api._page_title` would drop a final `'`).
  Any other title is written plain, as in v1. The H1 and the index link text
  are the title unquoted, as in v1. Version 1 refused quoting because the
  package's frontmatter readers disagree on quoted values (the guide's Unsafe
  text table names them). With double quotes, no inner `"` and no `\` (rule T
  already refuses it), every one of those readers gives the same unquoted
  text; FR-010 tests each of them, and a title ending in `'` has its own
  refusal test.
- **FR-003 (copies)**: v2 adds the optional key `harness_copies`: an array of
  1 to 16 repository paths (rule P), each different from `harness_file.path`,
  from each other and from the path of every `{path, sha}` entry of
  `evidence` (refused (4) otherwise: a copy listed there too would be a
  checked source after all, against O1). They are the same edit at the same commit, so they take
  no sha of their own. They are rendered in the `## Evidence` section as one
  line each, `- Same edit, also in: \`<path>\``, after the component line, and
  not in `sources:`, so `findings` checks `harness_file` alone (decision O1,
  the owner's answer). An empty array is refused (4): an optional
  key is omitted when it has no value.
- **FR-004 (page date)**: v2 adds the optional key `reviewed_on`: the date a
  person checked this accepted edit against the current page, a `YYYY-MM-DD`
  calendar date not earlier than `accepted_on` (refused (4) otherwise). The
  page's `last_reviewed` is `reviewed_on` when given, else `accepted_on`. In
  `## Evidence`, a `- Reviewed on: <date>` line follows the `Accepted on:`
  line when the key is given.
- **FR-004a (older edits)**: An update is refused (4) when either holds
  (decisions O2 and O5, the owner's answers):
  - the record's page date is earlier than the live `last_reviewed`, with the
    message "the page was last reviewed on <live date>, after this record's
    page date <date>";
  - the record's `accepted_on` is earlier than the live page's acceptance
    date, with the message "the live guidance was accepted on <live date>,
    after this edit was accepted on <accepted_on>". The live acceptance date
    is the first `- Accepted on: YYYY-MM-DD` line of the live page's
    `## Evidence` section, outside fenced code (a `steps` block may show an
    example page); when there is none, it is the live `last_reviewed`
    (a page version 1 wrote carries both as one date).

  The remedy for both stays version 1's: check the edit against the current
  page and, if it still applies, accept it again with a new date. So a
  re-review of the same edit (same `accepted_on`, a later `reviewed_on`)
  updates the page, and a record whose page date is today but whose edit is
  older than the live guidance does not. The live `last_reviewed` rules of
  version 1 (missing, or not a calendar date: refused) are unchanged.

  The two checks apply to v2 records. A v1 record keeps version 1's one
  check and its message ("the page was last reviewed on <live date>, after
  this edit was accepted on <accepted_on>"). A v2 record without
  `reviewed_on` also gets version 1's message for the first check. When the
  first check refuses a v2 record, the remedy also names `reviewed_on`.
- **FR-005 (Revisit when)**: v2 adds the optional key `revisit_when`: 1 to
  500 characters, rule S. It is rendered as the last line of
  `## Verification`, after a blank line, as `Revisit when: <text>`, which
  `findings` reads (`revisions.revisit_when`). A v2 record that gives the key
  is refused (4) when any of `when_to_use`, `steps` or `verification` has a
  line starting `Revisit when:` (after optional leading whitespace and a list
  marker, outside fenced code): `findings` reads only the first such line on
  the page, and those blocks come before the rendered one (decision O4, the
  owner's answer).
- **FR-006 (the section)**: `docs/harness-guidance.md` gains
  `## The accepted-edit record, version 2` after the version 1 section: what
  changed and why (the trial, PR 614, PR 635), the fields table of the new
  keys, the title rule, the copies, the page date and the revisit line, and
  how a v1 record is still read, including a `Revisit when:` line written
  inside one of its blocks. It answers version 1's reason for refusing quoted
  titles (FR-002), and the "second reader" paragraph no longer says the render
  does not change: version 2 changes it only where a version 2 key or a quoted
  title is present. The version 1 section is otherwise unchanged until US3,
  apart from FR-007's mapping rows.
- **FR-007 (the memkernel mapping)**: The mapping table gains one row per new
  key, with a verdict, read from the same memkernel commit as version 1.

### US2 — the code and its tests

- **FR-008 (v1 bytes)**: Every v1 record in `tests/` renders the page, index
  line and log line it rendered at `e6490a6`, byte for byte. A test holds the
  sha256 of each rendered page for a fixed `page_id`, and a v1 page promoted
  before this change still reads `up_to_date` when its record is proposed
  again.
- **FR-009 (v2 reader)**: Each new rule of FR-002 to FR-005 has a test that
  accepts a valid value and one per refusal; refusals are collected with the
  version 1 ones, in record order.
- **FR-010 (v2 render)**: A v2 record with every new key renders a page that
  `lint` and `lint --health` accept; its quoted title reads back unquoted
  through `find` and `similar`, and through `lint._field`,
  `review.frontmatter_value`, `api._page_title` and `yaml_lite.unquote`
  (`read` returns the raw page, so its title stays quoted); `findings` checks
  only the sources
  `sources:` lists, and quotes the rendered `Revisit when:` line.
- **FR-011 (info)**: `info --json` reports `formats.harness_edit: 2`, the
  highest version read (decision O3), and `docs/knowledge-contract.md` says
  so.
- **FR-012 (no other change)**: The version 2 keys change nothing else: no
  new page type, frontmatter key, exit code, CLI flag or MCP tool, and the
  index and log lines are unchanged (issue 210 is separate).

### US3 — the guide and the release notes

- **FR-013 (not provisional)**: The guide's sentence "The format is
  provisional ... until a real accepted edit has used it" is replaced by one
  that names the first real use (code-copilot-team PR 614, and PR 635 as
  landed or as opened for review, whichever is true when US3 runs) and says
  that versions 1 and 2 are both read. Every other sentence in `docs/` that
  calls the record provisional is updated the same way: `docs/consumers.md`,
  `docs/roadmap.md` (its "What is open" item) and `docs/cookbook.html`.
- **FR-014 (the example)**: The version 1 `### Example` stays as it is, in the
  version 1 section, and its existing test passes unedited. The version 2
  section gains `### Example, version 2`: a v2 record that uses
  `harness_copies`, `reviewed_on` and `revisit_when`, and its rendered page,
  read and rendered by a new test.
- **FR-015 (CHANGELOG)**: Under `[Unreleased]`, an Added entry for version 2
  and an Upgrade note: v1 records keep working unchanged; a host that reads
  `formats.harness_edit` sees 2.

## Constraints

- **v1 is frozen**: FR-008's byte test; no v1 rule changes.
- **No new exit code, page type, frontmatter key, CLI flag or MCP tool**:
  FR-012. The page schema shared with memkernel does not change, so no ADR:
  a double-quoted `title` is already valid frontmatter (`yaml_lite.py`).
- **No model, no write outside the proposal**: `harness_guidance.py` stays a
  pure reader and render; `promoter.py` stays the only wiki writer.
- **No release**: the owner decides a release separately.
- **Python 3.11–3.13**, `from __future__ import annotations`, type hints,
  the copyright header on any new `.py` file, ruff line length 120.
- **Gate**: `poetry run ruff check src/ tests/ eval/ examples/ conformance/ && poetry run ruff format --check src/ tests/ eval/ examples/ conformance/ && poetry run mypy src/ && poetry run pytest -q --cov=wiki_studio --cov-fail-under=92`.
- **Circuit breaker**: if US2 is not done by the end of its first week, the
  owner may cut FR-004 (the page date) first, then FR-005 (the revisit line),
  then FR-003 (the copies). Only
  the owner cuts, with a cut line in `tasks.md`.
- **Decisions**: O1-O5 in `plan.md` were answered by the owner on
  2026-12-24 and are recorded there.
