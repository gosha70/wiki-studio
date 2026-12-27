# ADR 0006: Where an appended index or log line goes

- Status: accepted (2026-12-26). The owner decided D1 to D4 on 2026-12-26
  (see "Decisions D1 to D4").
- Amended: 2026-12-26, while the build was specified. The owner made a
  section end at the next heading of any level (decision 2), not only at
  one of the same or a higher level, and agreed after the spec's review
  that underlined headings count too: an ATX heading (`#` to `######`) and
  a setext heading (text underlined with `===` or `---`) both start and end
  a section, as CommonMark reads them; a `---` line that is a thematic
  break is not a heading.
- Date: 2026-12-26
- Issue: [#210](https://github.com/gosha70/wiki-studio/issues/210)
- Implementation: built for issue 210 in `src/wiki_studio/markers.py` (the
  markers and lint's refusals) and `src/wiki_studio/placement.py` (where
  promote puts the lines), used by `lint.py` and `promoter.py`; not in a
  release yet.

## Context

`promote` applies an `append-index` or `append-log` edit by adding its
lines at the end of `index.md` or `log.md` (`promoter._apply_edit`). A real
wiki is usually laid out otherwise, and nothing reports the difference:
lint passes either way.

**What a real wiki looks like.** code-copilot-team's wiki
(`knowledge/wiki/` on its main branch, read on 2026-12-26):

- `index.md` groups entries under one H2 per page type (`## Concepts`,
  `## Workflows`, `## Incidents`, `## Decisions`, `## Playbooks`,
  `## Glossary`, `## Open questions`, `## Schema`). Each entry is a link
  followed by ` — <description>`, often wrapped onto indented lines.
- `log.md` says "Append-only. One bullet per entry, newest at the top" and
  puts its entries under `## Entries`. Its lines read
  ``- YYYY-MM-DD — created `<slug>` (<type>): <why>``.

When the first accepted-edit record landed there (code-copilot-team
PR 635), the index line went after `## Schema` with no description and the
log line went to the bottom; the curator moved and reworded both by hand,
and the log entry says so.

**Who writes these lines today.** Each writer produces the line text; none
can say where it goes.

- `propose --from` (`api.edits_from_dir`): one edit per line of the agent's
  draft `index.md` or `log.md`, text as written.
- Multi-page `ingest`: lines a model writes (`prompt.py` asks for one index
  bullet and one log line).
- `propose --harness-edit` (`harness_guidance.plan_guidance`):
  `- [<title>](workflows/<slug>.md)` and
  `- <date> — create <slug> (workflow): accepted harness edit (<component>)`.
- `nightly` (FR-019): the fixed forms `- [<title>](<path>)` and a `link`
  log line, which it checks.
- memkernel's gated export (`memkernel/wiki/studio.py` at `v0.9.0`): one
  `append-index` edit holding every index line,
  `- [<title>](<path>) — draft compiled from memkernel (<type>).`, and one
  `append-log` edit, ``- <date> — created `<slug>` (<type>): …``. It reads
  `index.md` only to skip a page already linked (`"](<path>)" in text`).
- memkernel's direct writer (`sync.py`, used when wiki-studio is not
  installed) appends to the end of both files itself and never reaches
  `promote`.

**The contracts involved.** The patch-set format (`docs/patch-set-format.md`,
version 1) says an append's preview holds "the line(s) to append". The page
schema (`schema/page-types.md`) says the `index` page has "no required
structure beyond grouping links by section" and the `log` page is an
"append-only changelog", one bullet per entry in the form
`- YYYY-MM-DD — <verb> <slug> (<page-type>): <one-line why>`, with no order.
Both are shared with memkernel, so a change needs this record.

## Decision

**1. The wiki declares its layout, and `promote` places the lines.** The
patch-set stays version 1, and no writer changes: an append still carries
only the lines to add. Where they land is read at promote time from the
wiki's own `index.md` and `log.md`. A wiki that declares nothing keeps
today's behaviour exactly: lines go to the end.

**2. The declaration is a marker line in the file it governs (D1).** A
marker is an HTML comment on a line of its own, so a Markdown viewer shows
nothing:

- In `index.md`, under a section heading:
  `<!-- wiki-studio: index section for workflow -->`, naming one page type
  from `page-types.md`. An `append-index` line whose first link targets a
  page of that type (read from the link's directory, `workflows/` for
  `workflow`) is inserted after the last non-blank line of that section,
  before the next heading of any level, `#` or underlined, so a subsection
  ends it. A line for a
  type with no marker goes to the end of the file.
- **An entry stays whole.** The `append-index` lines of a patch-set are
  read in edit order, all appends to the file together, and split into
  entries by the list marker: an entry starts at a line that begins with a
  list marker (`-`, `*`, `+`, or a number and `.` or `)`), and any other
  line stays with the line before it. An entry's place comes from its first
  link; an entry with no link goes to the end of the file, as today. So an
  entry wrapped over several lines lands as one block in one place, even
  when a wrapped line holds a link of its own
  (`- [X](concepts/x.md) — replaces the old` then
  `[Y](decisions/y.md) approach.` stays under the concept section).
  Indentation cannot tell the lines apart, since `propose --from` strips it
  and makes one edit per line. memkernel's single edit of many lines is
  read the same way.
- In `log.md`: `<!-- wiki-studio: log newest first -->`. All the
  `append-log` lines of a patch-set go in as one block directly after the
  marker, in edit order, so several edits (`propose --from` makes one per
  line) are not reversed, and the promote's lines sit together above older
  entries. Without the marker they go to the end.

Several appends to one file in a patch-set are placed one after another, in
edit order, as today.

**Only the root files.** Markers are read in the root `index.md` and
`log.md` only. An `append-index` to `<dir>/index.md` or an `append-log` to
`<dir>/log.md` still goes to the end of that file, and lint refuses a
marker there (decision 4), so a marker never sits where it does nothing.

**3. The line text stays the writer's.** This record does not change what
an index or log line says. D3 and D4 below decide that wiki-studio's own
fixed writers keep their descriptions and verb forms as they are, so the
format shared with memkernel does not change.

**4. Lint checks the markers (D2).** Structural lint refuses, in any
`index.md` or `log.md`:

- any `<!-- wiki-studio:` comment that is not exactly one of the two forms
  above, so a mistyped marker (`index secton for concept`) is reported
  instead of quietly sending its lines to the end;
- a marker that names an unknown page type, two markers for one type, an
  index marker outside a section, and more than one log marker;
- any marker in a file other than the root `index.md` and `log.md`.

Code spans and fenced code are ignored, both by lint and when promote
looks for markers, so a log entry that mentions a marker in backticks (as
the entry adding the markers is likely to) neither fails lint nor counts as
a marker. So promote never guesses. A wiki without markers lints as before.

**5. The dry run shows where each line lands.** `promote --dry-run` prints,
for every appended line, the file and the heading it goes under (or "end of
file"). The preview holds only the lines and cannot show this, so the dry
run is the reviewer's one check before the write.

**What does not move.**

- The patch-set format (version 1), `schema.version` 2, `findings_version`
  1, exit codes, CLI flags and MCP tools; `info` gains one capability (see
  "Consequences"), an addition older readers ignore. The markers are optional body
  lines, as ADR-0001's `Avoid:` line, ADR-0004's callout and ADR-0005's
  `Revisit when:` line are.
- The preview and the curator delta: the preview still holds the lines, and
  a curator may still edit them. The receipt records the paths written, as
  now.
- `index.md` and `log.md` are never rewritten as a whole: placement inserts
  lines into the staged copy of the current file, which promote already
  writes.

## Decisions D1 to D4

Decided by the owner on 2026-12-26, each as proposed.

- **D1: where the layout is declared.** Decided: marker lines in the root
  `index.md` and `log.md` (decision 2). The other choices are under "Why
  not".
- **D2: lint for markers.** Decided: structural lint refuses a malformed or
  misplaced marker (decision 4). Not chosen: a `findings` kind, which
  reports and never blocks, with promote falling back to the end of the
  file.
- **D3: a description on the index lines wiki-studio writes.** Decided: no
  change; the description stays the writer's or the curator's, who can add
  it in the preview as today, and `nightly` keeps its fixed form (FR-019).
  Not chosen: `propose --harness-edit` adding ` — <change_summary>`, for two
  costs: the summary runs to 1000 characters (rule S keeps it on one line,
  nothing shorter), and it may hold a Markdown link, which in `index.md`
  would make the linked page count as reachable.
- **D4: the log verb.** Decided: no change. The schema's form allows any
  verb, the harness writes `create` and `update` (the patch-set actions),
  and a wiki that wants `created` can say so in its own `POLICY.md`. Not
  chosen: switching wiki-studio's writers to `created`/`updated`, matching
  memkernel and code-copilot-team.

## Why not

- **A `section` field on each append edit** (a patch-set addition).
  Every writer (agents, models, the harness record, memkernel) would have
  to learn each wiki's section names, and memkernel would need a change.
  The wiki already knows its own layout.
- **A layout key in the root manifest** (`.wiki-studio.json`).
  code-copilot-team has no `.wiki-studio.json` in its wiki (a legacy wiki), and
  the layout would sit in a second file to keep in step with the headings.
  A marker sits beside the heading it describes and travels with the file.
- **Matching headings by name** (`## Workflows` for `workflow`). Headings
  are free text (`## Open questions` for `open-question`, another language,
  a renamed section), so a miss would misplace a line silently.
- **Placing a line after the last entry that links to the same directory**
  (a new `workflows/` page after the last `workflows/` link). It needs no
  markers, but it has nowhere to go in an empty section, and it changes
  where lines land in every wiki, including those that declare nothing.
- **Always putting log lines at the top.** `init`'s log and memkernel's
  direct writer append at the bottom, and nothing in the schema says the
  log is newest first; changing the default would reorder those wikis.

## Consequences

- **Older versions ignore the markers.** wiki-studio 0.11.0 and older
  promote into a marked wiki without error: they append at the end, and
  their lint passes, since a marker is an HTML comment. A wiki that relies
  on the markers needs the release that ships this record, and `info`
  would list a new capability (`append-placement`) so a host can check
  before it promotes. memkernel's direct writer likewise appends at the end.
- **`find` may order equal results differently.** The ranker breaks ties by
  a page's position in `index.md` (`search_index.py`), so a line placed in
  its section instead of at the end can move a new page ahead of others
  with the same score. Only ties move; no score changes.
- **code-copilot-team's cost.** Its wiki overrides the packaged schema, and
  its `tests/test-wiki-schema.sh` checks that the diff between the packaged
  copy and its own equals a recorded patch byte for byte. This record would
  change the packaged `page-types.md`, `lint-rules.md` and
  `WIKI_MAINTAINER.md`, so when it upgrades it must sync those copies and
  redo the recorded patch, besides adding the markers to its `index.md` and
  `log.md`. As with ADR-0004, its own copies do not describe the markers
  until it syncs.

## memkernel round trip

From memkernel's code at tag `v0.9.0`:

- **The gated export needs no change.** It passes its lines in one
  `append-index` and one `append-log` edit; with markers, promote places
  them. Its check for an existing link (`"](<path>)" in text`) works
  wherever the link sits in `index.md`.
- **The direct writer is unchanged** and still appends at the end. Making
  it read the markers is memkernel's choice and can follow.
- **The markers are body text.** ADR-0004 records that a direct
  `parse_page` and `render_page` keeps body text byte for byte; an HTML
  comment line is body text.

## What the build touches

The build touches `promoter._apply_edit` (placement) and the
`promote --dry-run` output, `lint.py` (the marker rules), `contract.py`
(the capability), `schema/page-types.md`, `schema/lint-rules.md` and
`WIKI_MAINTAINER.md` (the markers), `docs/patch-set-format.md` (where
appended lines land) and the CHANGELOG. With D3 and D4 decided as no
change, no writer changes. code-copilot-team's part is under
"Consequences".
