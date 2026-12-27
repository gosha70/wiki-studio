---
spec_mode: full
feature_id: wiki-studio-append-placement-210
risk_category: feature
justification: "Changes where promote writes lines into index.md and log.md, files every wiki has and memkernel's export appends to, and adds structural lint rules that can refuse a promote; every wiki without markers must keep today's bytes exactly."
status: approved
approved_by: gosha70 2026-12-26 (as merged at a46a9d4)
date: 2026-12-26
collaboration_mode: single
origin:
  issue: 210
  urls:
    - https://github.com/gosha70/wiki-studio/issues/210
    - https://github.com/gosha70/wiki-studio/pull/220
    - https://github.com/gosha70/code-copilot-team/pull/635
  origin_claim: |
    Issue 210 (opened 2026-12-25) reports that append-index and append-log add
    their line at the end of the file whatever the wiki's layout: in
    code-copilot-team's wiki the first harness page's index line went after the
    last section with no description and its log line to the bottom of a
    newest-first log, and the curator moved both by hand (its PR 635). The issue
    asks whether an append can name a target section, whether a log line can go
    at the top or follow a wiki's declared order, and says any change needs a
    decision record first. ADR 0006 (docs/adr/0006-index-and-log-placement.md,
    merged in PR 220, accepted by the owner on 2026-12-26) decided it: marker
    lines in the root index.md and log.md declare the layout and promote places
    the lines; a wiki without markers is unchanged; lint refuses a malformed or
    misplaced marker, ignoring code spans and fenced code; the dry run shows
    where each line lands; info gains the append-placement capability; the
    patch-set format, every writer and memkernel stay as they are. The owner
    chose D1 to D4 as proposed (2026-12-26) and, on 2026-12-26, to address the
    open issues before a release and to start work on issue 210. Reviewing this
    plan, the owner chose P1 to P5 as proposed and amended ADR 0006 so that a
    section ends at the next heading of any level (2026-12-26).
---

# Plan: appended index and log lines go where the wiki says (issue 210)

## Facts (at `30fd59b`)

- `promoter._apply_edit` (`src/wiki_studio/promoter.py:587`) applies one edit
  to the staged tree; its append branch (`:614`) adds the edit's lines after
  the existing text, with a newline added to each side if missing. The
  promote loop calls it once per edit, in edit order (`:1623-1624`), then
  stages the audit archive and runs `_validate_staged_tree` (`:625`), which
  is `lint_wiki` over the staged copy.
- A dry run (`promote(dry_run=True)`) stages and applies the same way and
  validates after releasing the lock; `PromoteResult` (`:182`) has
  `applied_paths`, `archived_dir`, `dry_run`, `unguarded_paths`, `warnings`
  and `approved_paths`, the last three with defaults (`:226`).
- The CLI prints the dry run at `src/wiki_studio/cli.py:772-779`: one
  `would apply N edit(s)` line and one `  + <path>` per file.
- `api.propose_guidance` checks its proposal with `promote(..., dry_run=True)`
  (`src/wiki_studio/api.py:926`), so it gets the same placement and lint.
- Structural lint (`lint_wiki`) runs in `api.lint` (`api.py:1567`, behind
  the CLI and the MCP `lint` tool), in promote's staged check, and in
  `nightly` (exit 1, nothing drafted; `nightly.py:72`). `api.propose`
  (`api.py:630`) does not run it.
- Imports: `fact_diff` imports `prose_lint`, `yaml_lite`, `errors` and
  `schema`; `prose_lint` imports `wiki_state`; none imports `lint`.
- `validate_patch_set` (`src/wiki_studio/proposal.py:486`) allows
  `append-index` to `index.md` or `<dir>/index.md` and `append-log` to
  `log.md` or `<dir>/log.md`. `index` and `log` are not promotable types, so
  no `create` or `update` touches the root files.
- Writers of append lines: `api.edits_from_dir` makes one edit per non-blank
  line, stripped (`api.py:1333`); `harness_guidance.plan_guidance` writes
  `- [<title>](workflows/<slug>.md)` (`harness_guidance.py:1203`); `nightly`
  checks its fixed forms (`nightly.py:593`); memkernel's gated export sends
  one `append-index` edit of many lines joined by `\n`
  (`memkernel/wiki/studio.py` at `v0.9.0`).
- `lint.md_links` (`src/wiki_studio/lint.py:189`) returns the local link
  targets of a text in order, fragments and titles stripped, web and
  fragment-only links dropped. `lint_wiki` starts at `:291`.
- `fact_diff._without_fences` (`src/wiki_studio/fact_diff.py:145`) blanks
  fenced code as CommonMark reads it (issues 215 and 218);
  `fact_diff._BACKTICK_RE` (`:29`) finds code spans.
- `schema.PAGE_TYPE_DIRS` maps each type to its directory; `index`, `log`
  and `overview` map to `.`.
- `contract.CAPABILITIES` (`src/wiki_studio/contract.py:122`) ends with
  `similar-lookup` (`:137`); `tests/test_info_contract.py:148` compares
  `info`'s list with it; `docs/knowledge-contract.md:119` lists them.
- The MCP `promote` result's keys are fixed in
  `src/wiki_studio/mcp_adapter/trace.py:139` and documented in
  `docs/mcp-adapter.md:112`.
- `search_index.py:11`: ties are broken by a page's position in `index.md`.
- `tests/test_package_boundaries.py` scans the package for wiki writes
  outside `promoter.py`.
- The packaged `schema/` pages describe the `index` and `log` types at
  `page-types.md:205` and `:216`, and the link and log steps at
  `WIKI_MAINTAINER.md:99` and `:102`.

## Approach

1. **Two pure modules that write nothing, split so no import cycle forms.**
   - `src/wiki_studio/markers.py` reads markers. It imports only `fact_diff`
     and `schema`, never `lint`:
     - `index_markers(text) -> dict[str, MarkerAt]` and `log_marker(text)`:
       the valid markers of a root file (FR-001, FR-002), body only, fenced
       code blanked with `fact_diff._without_fences`;
     - `headings(text)`: the ATX and setext headings of a body, outside
       fenced code, following the paragraph rules `fact_diff` already keeps
       for fences (a setext underline needs paragraph text above it; after a
       list item, a blank line or a one-line HTML comment such as a marker,
       `---` is a thematic break, since the comment ends the paragraph);
     - `marker_problems(rel, text, *, root_file) -> list[str]`: FR-003's
       refusals for one file, with line numbers. Wiki-studio comments are
       found with a case-insensitive pattern that allows any whitespace
       (`<!--\s*wiki-studio\s*:`). Code spans are matched within one line
       only, and a line starting with `<!--` is never inside one.
   - `src/wiki_studio/placement.py` places lines. It imports `markers` and
     `lint` (for `md_links`):
     - `split_entries(lines) -> list[Entry]` (FR-004) and
       `entry_type(entry) -> str | None` (FR-005, through `lint.md_links`
       and `PAGE_TYPE_DIRS`);
     - `place_index(text, lines)` and `place_log(text, lines)`, each
       returning `(new_text, placements)`: the new file text and one
       placement per entry or block. With no marker each returns exactly
       today's result (FR-007).
   - The graph is `lint -> markers -> fact_diff`, `placement -> markers,
     lint`, `promoter -> placement`; `lint` never imports `placement`.
2. **Lint.** `lint_wiki` calls `markers.marker_problems` for every file
   named `index.md` or `log.md`, so `lint`, promote's staged check (and with
   it `propose --harness-edit`'s check) and `nightly` refuse a bad marker.
   `propose` is unchanged and runs no lint.
3. **Promote.** The edit loop applies `create` and `update` edits and the
   appends to `<dir>/` files as today. The appends to the root `index.md`
   and to the root `log.md` are collected in edit order and applied once
   per file, after the loop, through `place_index` and `place_log`. The
   placements go into `PromoteResult.placements` for the dry run and the
   real run.
4. **The CLI** prints the placements after the dry run's `would apply`
   lines.
5. **`info`** lists `append-placement`.
6. **Docs and the CHANGELOG** last.

## Interfaces

- `PromoteResult.placements: list[Placement]`, default empty. `Placement`
  is a frozen dataclass: `path` (wiki-relative, `index.md` or `log.md`),
  `where` (`"under"`, `"after-log-marker"` or `"end-of-file"`), `heading`
  (the heading's text for `"under"`: an ATX line as written, a setext
  heading's text lines joined by a space without the underline; else
  `None`), `first_line` (the entry's
  or log block's first line) and `line_count`.
- Dry-run output, one line each (decisions P2 and P3):
  - `  placed index.md under "## Workflows": - [X](workflows/x.md) — …`
  - `  placed index.md at the end of the file: - [Y](overview.md)`
  - `  placed log.md after the log marker: - 2026-12-26 — …`
  - `  placed log.md at the end of the file: - 2026-12-26 — …`
- `contract.CAPABILITY_APPEND_PLACEMENT = "append-placement"`, appended to
  `CAPABILITIES`.
- Lint messages, one per problem:
  `index.md:<line>: unknown wiki-studio marker '<text>'`,
  `index.md:<line>: index marker for '<type>' has no heading above it`,
  `index.md:<line>: second index marker for '<type>' (first at line <n>)`,
  `log.md:<line>: second log marker (first at line <n>)`,
  `<rel>:<line>: wiki-studio marker outside the root index.md and log.md`
  (only files named `index.md` or `log.md` are checked).

## Decisions (the owner's answers, 2026-12-26)

The owner chose P1 to P5 as proposed, and amended ADR 0006 so that a section ends at
the next heading of any level (spec FR-002).

- **P1: the MCP `promote` result.** Decided: unchanged in this feature. Its
  key set is a published tool contract (`trace.py`, `docs/mcp-adapter.md`,
  ADR 0003); placements reach MCP callers in a later change if wanted.
  Alternative: add `placements` to it now, with the docs and conformance
  updated (not chosen).
- **P2: dry-run wording.** Decided: the two line forms above, after the
  existing `+` lines, one per entry and one per log block. Not chosen: a
  marker on each `+` line.
- **P3: what a log placement names.** Decided: `after the log marker` or
  `at the end of the file`, since the log marker belongs to no section.
- **P4: `init`.** Decided: `init` writes no markers; a wiki opts in by
  adding them. Not chosen: new wikis get markers for every type.
- **P5: build mode.** Decided: the auto-build driver, three phases as in
  `tasks.md`, with a milestone pause after phase 1 (the lint rules) for
  review (`automation.json`). Not chosen: built in the session, phase by
  phase.

## Risks

- **Breaking today's bytes.** Mitigated by FR-007 and SC-1: a test that
  generates index and log files without markers and append edits, and
  compares the new placement with a copy of today's append logic.
- **A lint rule that blocks every promote.** A wiki that mentions the marker
  text in prose (not in a code span) would fail lint. FR-003 limits the
  search to an HTML comment opening with `wiki-studio:`, which is unlikely
  in prose; the message names the line.
- **A stray backtick hiding a marker.** Code spans are matched within one
  line, and a line starting with `<!--` is never inside one (FR-003); the
  reviewer's three-line example is a test.
- **An import cycle.** Avoided by the `markers` / `placement` split
  (Approach, step 1).
- **Misreading a setext heading or a thematic break.** A missed heading
  would put entries in the wrong section with lint passing. `headings` is
  compared with `markdown-it-py`'s `heading_open` tokens on random blocks
  (task 3), in a scope written in the test.
- **Splitting a wrapped entry.** FR-004 splits by list marker, not by
  indent, because `propose --from` strips indentation; tests cover the
  reviewer's wrapped-link example and a three-edit entry.
- **Reordered `find` ties.** Documented (FR-013); no score changes.
- **Older builds ignore markers.** Documented (FR-013) and visible through
  the capability (FR-010).

## Test strategy

- `tests/test_markers.py` (new): FR-001 and FR-002 on texts, the headings
  compared with `markdown-it-py` on random blocks (ATX and setext headings,
  thematic breaks, list items, paragraphs, fences, and marker lines next to
  text, `---` and `===`; blockquotes and other HTML blocks left out by
  name), and FR-003's
  refusals, near misses, the stray-backtick example and the backtick and
  fenced-code passes; `tests/test_lint.py`: the same refusals through
  `lint_wiki`.
- `tests/test_placement.py` (new): FR-004 to FR-007 on texts, the
  wrapped-link example, a first line without a list marker, an empty
  section, a subsection ending a section, and SC-1's generated comparison
  through `api.promote` with today's bytes.
- `tests/test_promote*.py` / `tests/test_e2e.py`: US2's scenario through
  `api.promote` (dry run and real run) and the CLI output; a `<dir>/index.md`
  append unchanged; memkernel's one-edit-many-lines shape.
- `tests/test_info_contract.py`: the capability list.
- `tests/test_package_boundaries.py` passes unchanged.
- The full gate after each phase.

## Runs

None yet.
