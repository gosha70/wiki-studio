---
spec_mode: full
feature_id: wiki-studio-append-placement-210
risk_category: feature
status: approved
approved_by: gosha70 2026-12-26 (as merged at a46a9d4)
date: 2026-12-26
---

# Spec: appended index and log lines go where the wiki says (issue 210)

<!-- Project constitution: shared/skills/ — copilot-conventions, coding-standards, safety -->

Design references (read before building): `CLAUDE.md`;
`docs/adr/0006-index-and-log-placement.md` (accepted 2026-12-26, merged in
PR 220; this spec builds it and does not reopen it);
`docs/patch-set-format.md`; `src/wiki_studio/schema/page-types.md`. The
origin block is in `plan.md`'s frontmatter. There is no pitch: the decision
record settled what to build. The choices it left to the build are in
`plan.md`, "Decisions".

Code read at `30fd59b` (main, 2026-12-26). File:line references are in
`plan.md`, "Facts".

## Why

`promote` adds every `append-index` and `append-log` line at the end of
`index.md` or `log.md`. A real wiki groups its index by page type and may
keep its log newest first, so a curator moves the lines by hand after every
promote; code-copilot-team did so for its first harness page (its PR 635).
ADR 0006 decides that the wiki declares its layout with two marker lines and
that `promote` places the lines by them, with nothing changed for a wiki
that declares nothing.

## User Scenarios

### US1: Markers are read and checked (Priority: HIGH, core)

A curator adds `<!-- wiki-studio: index section for workflow -->` under
`## Workflows` in the root `index.md`, and
`<!-- wiki-studio: log newest first -->` in the root `log.md`. `lint`
passes. A mistyped marker (`index secton`, `<!--wiki-studio:` without the
space, `Wiki-Studio`), a second marker for one type, a marker before any
heading, a second log marker, or a marker in `glossary/index.md` fails
`lint` with a message naming the file, the line and the problem. A log entry
that quotes the marker in backticks, and a marker inside fenced code, are
neither markers nor lint failures.

### US2: Promote places the lines, and the dry run shows where (Priority: HIGH, core)

A proposal that creates `workflows/x.md`, appends its index entry (wrapped
over three lines, as `propose --from` makes it: three edits) and appends one
log line, promoted into that wiki, puts the whole entry at the end of the
`## Workflows` section and the log line directly after the log marker.
`promote --dry-run` first prints, for each entry and log block, the file and
where it goes: under a heading, after the log marker, or at the end of the
file. The same proposal promoted into
a wiki with no markers gives exactly the bytes it gives today.

### US3: The contract pages and the release notes (Priority: MEDIUM)

`page-types.md`, `lint-rules.md`, `WIKI_MAINTAINER.md`,
`docs/patch-set-format.md` and `docs/knowledge-contract.md` describe the
markers, the placement, the dry-run lines and the capability; the CHANGELOG
says what changes, that 0.11.0 and older ignore the markers, and that `find`
may order equal results differently.

## Requirements

### US1 — markers

- **FR-001: the two marker forms.** A marker is a body line of the root
  `index.md` or root `log.md` (after the frontmatter, outside fenced code as
  `fact_diff._without_fences` reads it) whose text, with leading and
  trailing whitespace removed, is exactly one of:
  - `<!-- wiki-studio: index section for <type> -->`, in `index.md`, where
    `<type>` is a page type that has a directory in `page-types.md`
    (`concept`, `workflow`, `incident`, `decision`, `playbook`, `glossary`,
    `open-question`);
  - `<!-- wiki-studio: log newest first -->`, in `log.md`.

  Single spaces as shown; the match is case-sensitive.
- **FR-002: the section a marker names.** Headings are found as CommonMark
  reads them, outside fenced code: ATX headings (`#` to `######`) and setext
  headings (text underlined with `===` or `---`). A `---` line that is not
  under paragraph text, such as one after a list item, is a thematic break,
  not a heading. A one-line HTML comment, a marker included, is not
  paragraph text: it ends a paragraph, so a `---` after it is a thematic
  break and a `===` after it is text. An index marker belongs to the nearest heading above it.
  The section runs from that heading to the next heading of either kind and
  any level, so a subsection ends it, or to the end of the file (ADR 0006 as
  amended on 2026-12-26). The headings found are tested against
  `markdown-it-py` on random blocks, with the generator's scope written in
  the test, as issue 215's fence test is.
- **FR-003: lint refusals.** Structural lint (`lint_wiki`) refuses, with
  the file and line number. It runs, as today, in `lint` (the CLI,
  `api.lint` and the MCP `lint` tool; exit 1), in `promote` on the staged
  copy (dry run and real run; exit 9), in `propose --harness-edit`'s own
  check (a promote dry run; exit 9), and in `nightly` (exit 1, nothing
  drafted). `propose` and `propose --from` do not run it, and this feature
  does not add it there. The refusals:
  - (a) in any file named `index.md` or `log.md`, a line that holds a
    wiki-studio comment and is not exactly a marker form valid for that
    file. A wiki-studio comment is `<!--`, optional whitespace,
    `wiki-studio` in any letter case, optional whitespace and `:`, so
    near misses (`<!--wiki-studio:`, `<!-- Wiki-Studio:`) are refused
    along with a mistyped marker, an index form in `log.md`, a log form in
    `index.md`, and an unknown or directoryless type such as `index` or
    `overview`;
  - (b) a valid marker in a file named `index.md` or `log.md` other than
    the root ones (`glossary/index.md`, `<dir>/log.md`); other pages are
    not checked for markers;
  - (c) an index marker with no heading above it;
  - (d) two index markers for one type, and more than one log marker.

  A line inside fenced code is never read. Code spans are found within
  each line on its own (a backtick pair on that line), and a line that
  starts with `<!--` after leading whitespace is never inside a code span,
  so a stray backtick on another line cannot hide a mistyped marker. A
  wiki with no wiki-studio comment lints exactly as before.

### US2 — placement and the dry run

- **FR-004: entries.** At promote, the lines of all `append-index` edits to
  the root `index.md` are taken in edit order, each edit's `new_content`
  split into lines as today. They are split into entries: an entry starts
  at a line that begins, after optional leading whitespace, with a list
  marker (`-`, `*`, `+`, or one to nine digits and `.` or `)`, then a space,
  a tab or the line end); any other line belongs to the entry before it. A
  first line with no list marker is an entry of its own; no line is ever
  dropped.
- **FR-005: where an entry goes.** An entry's type is that of the first
  local link in its text (as `lint.md_links` reads it), resolved against
  the wiki root, whose first path segment is a type's directory
  (`workflows/x.md` is `workflow`). An entry whose type has a marker goes
  after the last non-blank line of that marker's section; the marker is a
  line of its section, so in an empty section the entry goes directly
  after the marker. Every other entry (no local link, no type, or a type
  with no marker) goes to the end of the file. Entries for one place keep
  their edit order.
- **FR-006: log lines.** With a log marker, the lines of all `append-log`
  edits to the root `log.md` go in, in edit order, as one block directly
  after the marker line. Without one they go to the end of the file.
- **FR-007: nothing declared, nothing changes.** For a root file with no
  marker, and for every `<dir>/index.md` and `<dir>/log.md`, the result is
  byte-identical to today's: each edit's lines added at the end, with
  today's newline handling (`promoter._apply_edit`). An append to a root
  file that does not exist fails as today, with today's error and exit
  code.
- **FR-008: create and update edits are unaffected.** They apply as today.
  Placement reads the staged copy of each root file, which no `create` or
  `update` can change (`index` and `log` are not promotable page types), so
  the markers it reads are the live ones.
- **FR-009: the dry run.** `api.promote(..., dry_run=True)` returns, and
  `promote --dry-run` prints after its `would apply` lines, one line per
  index entry and one per log block: the file, then where the lines go
  (`under "<heading>"`, `after the log marker`, or
  `at the end of the file`), then the entry's or block's first line. The
  heading is shown as its text: an ATX heading's line as written (`## Workflows`),
  a setext heading's text lines joined by a space, without the underline
  (`Workflows`). The real run
  returns the same placements and prints nothing new.
  `PromoteResult` gains a `placements` field with an empty default (an
  additive library change). The MCP `promote` result is unchanged (plan,
  decision P1).
- **FR-010: the capability.** `info` lists `append-placement` in
  `capabilities` (after `similar-lookup`), so a host can tell a build that
  places lines from 0.11.0, which ignores the markers.

### US3 — the contract pages and the release notes

- **FR-011: schema pages.** `page-types.md` (the `index` and `log` types)
  names the markers, FR-002's section rule and FR-004 to FR-007's
  placement. `lint-rules.md` lists FR-003's refusals. `WIKI_MAINTAINER.md`
  steps 7 and 8 say the line is placed by the markers when the wiki has
  them, and that the dry run shows where.
- **FR-012: the patch-set and contract docs.** `docs/patch-set-format.md`
  says where appended lines land and what the dry run prints;
  `docs/knowledge-contract.md` adds `append-placement` to the capabilities
  row; `docs/mcp-adapter.md` says the MCP `promote` result does not show
  placements (plan P1), so an agent that needs them runs the CLI's
  `promote --dry-run`.
- **FR-013: the CHANGELOG.** Under `[Unreleased]`: an Added entry for the
  markers, the placement, the dry-run lines and the capability; and an
  upgrade note that 0.11.0 and older ignore the markers (append at the
  end, and lint passes), that the packaged schema pages changed (a wiki
  with project overrides, such as code-copilot-team's, syncs them), and
  that `find` may order results with equal scores differently once lines
  sit in their sections.

## Constraints

- **The patch-set format stays version 1**, and no writer changes: not
  `propose --from`, `ingest`'s prompt, `propose --harness-edit`, `nightly`
  or memkernel. No new exit code, CLI flag, page type, frontmatter key or
  MCP tool, and `schema.version` stays 2 (ADR 0006).
- **`promoter.py` stays the only writer into the wiki.** The marker reader
  and the placement are pure functions over text; the package scan test
  must pass unchanged.
- **Stdlib only**; Python 3.11 to 3.13; coverage stays at 92 percent or
  more.
- **No release.** Nothing in this feature dates the CHANGELOG, bumps a
  version, tags or publishes; that is the owner's word alone.
- **code-copilot-team is not edited** by this feature. Adding its markers
  and syncing its schema copies is its own change after a release.

## Success criteria

- SC-1: a wiki with no markers promotes every existing test proposal to the
  same bytes as at `30fd59b` (FR-007), checked by a test that compares the
  new placement with today's append on generated files and edits.
- SC-2: US2's scenario, run through `api.promote` and the CLI, places the
  wrapped entry and the log line as FR-005 and FR-006 say, and the dry run
  prints both places before the write.
- SC-3: each FR-003 refusal fails `lint` with its message, and the
  backtick and fenced-code cases pass.
- SC-4: the full gate passes; `info` lists `append-placement`.
