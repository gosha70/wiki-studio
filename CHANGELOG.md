# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project
uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.12.0] — 2026-12-27

A feature release: the accepted-edit record gets version 2 (titles with a
colon, the same edit's other copies, a review date, a revisit line), and a
wiki can say with marker lines in its root `index.md` and `log.md` where
`promote` puts appended lines; the dry run shows where each lands. It also
keeps a page title's quote characters, reads fenced code as CommonMark does
inside lists, and makes `promote`'s dry run and real run count the same
files. Read "Upgrade notes" before upgrading.

### Added

- The accepted-edit record, version 2 (issue 203). Version 1 was tried on
  a real accepted edit, code-copilot-team PR 614's skill change, and its
  page landed with code-copilot-team PR 635; that use found four things
  version 1 cannot say. Version 2 adds them, and the guide
  (`docs/harness-guidance.md`) no longer calls the record provisional:
  - a title with `: `, ` #` or a final `:` is allowed and written as a
    double-quoted `title:` (refused when it also holds `"` or ends with
    `'`);
  - `harness_copies`, the same edit's other files (an adapter's copy of a
    shared skill), listed in `## Evidence` but not in `sources:`, so
    `findings` checks `harness_file` alone;
  - `reviewed_on`, the page's `last_reviewed` when given; an update is
    refused when this page date is earlier than the live `last_reviewed`,
    or when `accepted_on` is earlier than the live page's `Accepted on:`
    date;
  - `revisit_when`, rendered as the last line of `## Verification`, which
    `findings` quotes; a record that gives it is refused when one of its
    blocks already has a `Revisit when:` line.

  `api.propose_guidance` and `propose --harness-edit` read both versions.
  No new exit code, page type, frontmatter key, CLI flag or MCP tool, and
  the `index.md` and `log.md` lines are version 1's.
- Appended `index.md` and `log.md` lines go where the wiki says (issue 210,
  `docs/adr/0006-index-and-log-placement.md`). `promote` used to add every
  `append-index` and `append-log` line at the end of the file, so a curator
  moved them by hand. A wiki now declares its layout with optional marker
  lines in its root `index.md` and `log.md`:
  - `<!-- wiki-studio: index section for workflow -->` under a heading of
    `index.md` (one per page type that has a directory). An index entry,
    wrapped lines included, goes after the last non-blank line of the
    section its first link's type names; the section ends at the next
    heading of any level. An entry for a type with no marker goes to the end, as before.
  - `<!-- wiki-studio: log newest first -->` in `log.md`. A promote's log
    lines go in as one block directly after it, in edit order.
  - Structural lint (`lint`, `promote` on the staged copy, `nightly`)
    refuses a mistyped or near-miss marker, a second marker for one type or
    a second log marker, an index marker with no heading above it, and a
    marker in any other `index.md` or `log.md`. A marker quoted in a code
    span or in fenced code is ignored.
  - `promote --dry-run` prints one `placed <file> <where>: <first line>`
    line per index entry and log block, and `PromoteResult.placements`
    (`api.Placement`) holds the same for the dry run and the real run. The
    MCP `promote` result is unchanged.
  - `info` lists the `append-placement` capability.

  A wiki with no markers promotes to the same bytes as before. The
  patch-set format stays version 1, no writer changes, and `init` writes no
  markers. The packaged `page-types.md`, `lint-rules.md` and
  `WIKI_MAINTAINER.md` (steps 7 and 8) describe the markers, and
  `docs/patch-set-format.md` says where appended lines land.

### Changed

- `wiki-studio promote` prints the same count in its dry run and its real
  run (issue 201): both `would apply N edit(s)` and `applied N edit(s)`
  now count the files of the patch-set that are written. Before, the real
  run also counted the audit-archive files the promote writes, and the dry
  run counted each edit, so two edits of one file (two index lines) counted
  twice and were listed twice. A one-edit proposal read "would apply 1" and
  then "applied 3". The audit-archive files are now listed after the pages
  under their own line, `audit archive: N file(s)`. One difference is left:
  a dry run counts a file whose edits would change nothing, and the real
  run does not write or count it.
- `propose --promote` counts the same way in its `applied N edit(s)` line.
  It prints that summary line only, as before: no page lines and no audit
  lines.
- Only the command-line text changes: `PromoteResult.applied_paths`, the
  receipt and the MCP `promote` result are as before. A script that reads
  the number in the applied line gets the file count, not files plus two.
- The packaged maintainer page (`WIKI_MAINTAINER.md`, step 11) describes
  the `audit archive` lines.

### Fixed

- `find` (CLI, library and the MCP tool) keeps a quote character at the
  start or end of a plain page title (issue 213). It used to strip every
  `"` and `'` from both ends, so `title: Rule of the owners'` was shown as
  "Rule of the owners" and `title: Say "hi"` as `Say "hi`. Now only one pair
  of matching quotes is removed, with `''` inside single quotes read as
  `'`, as `yaml_lite.unquote` reads a YAML scalar. A title written in
  double quotes reads as before. One written in single quotes reads better:
  `title: 'It''s quoted'` was shown as "It''s quoted" and is now "It's
  quoted".
- Fenced code is found as CommonMark reads it, also inside lists (issue
  215). A line of backticks indented four or more columns past its list
  item (indented code) no longer pairs with a later fence and hides the
  rest of the page, and a fence left open inside a list item now ends with
  that item instead of running to the end of the page. This reading is
  shared by `findings` (the `Revisit when:` line it quotes and the anchors
  of the revision check), the fact check of `propose` updates, and the
  accepted-edit record's `- Accepted on:` and `Revisit when:` checks. Pages
  with such lines may now get different findings or fact warnings; none
  of this repository's Markdown files reads differently. A version 2
  re-review of a page whose `steps` hold such a line is no longer refused.
- A fence opened on a list item's marker line (a `-` and three backticks
  on one line) is now read as the item's first block, as CommonMark reads
  it (issue 218). Before, the code sample was read as prose, and its
  closing line opened a fence that hid the rest of the item from
  `findings` and the fact check. The same holds for a heading, a thematic
  break or a nested list item on the marker line. Pages with such lines
  may now get different findings or fact warnings; none of this
  repository's Markdown files reads differently. Pages written from an
  accepted-edit record cannot hold one (rule M refuses it).

### Docs

- `docs/cookbook.html`, a visual overview and cookbook in one self-contained
  page: who does what, the first page, one change through the gate step by
  step, the review states, the nine MCP tools, the health checks, recipes and
  a reference. A test compares its tables with the package's tools, findings
  kinds, page types, exit codes, verbs and backends, and requires each
  install line it shows to stand in a page whose install lines CI resolves.
- `docs/roadmap.md` records what shipped after Release C (0.9 to 0.11), the
  result of memkernel's measured lc-correct run, and the ends still open
  (issue 198). It states no new direction.
- `docs/consumers.md`: code-copilot-team's lock is at 0.11.0 since
  2026-12-23 (it said 0.9.0).
- A recorded MCP host run for 0.11.0 (issue 199):
  `conformance/runs/2026-12-23-claude-code-2.1.355/`, Claude Code 2.1.355
  against the published wheel, `check-host-run` passed with cases 2-9
  proved. `docs/compatibility.md` gains its row. Kiro has no recorded run.
- `docs/mcp-adapter.md` states that an unknown key inside a `propose` edit
  is a `ValueError` error result with exit code 1, while an unknown
  argument of a tool is exit 4 (issue 200). No behaviour changes.
- `docs/consumers.md` gains a TOHA section (issue 196): the MCP server
  configuration its sessions get, the three tools they use, what the driver
  reads from `plan.json`, the promote command a person runs, and what
  0.11.0 adds for that use. The code-copilot-team section names
  `propose --harness-edit`, says how that repository installs wiki-studio
  today (a hash-locked wheel) and labels the older recipe as the original
  0.5.0 extraction; the memkernel section names `api.gate_check` and the
  `receipt_dirs` a bridge needs.
- `docs/compatibility.md`: the MCP adapter table gains the 0.11.0 rows (the
  `mcp-min` and `mcp-latest` jobs of the run on the tagged commit).

### Upgrade notes

- **Writers of accepted-edit records:** version 1 records keep working
  unchanged. They are read by the version 1 rules and render the same page,
  `index.md` line and `log.md` line byte for byte, so a page they published
  still reads `up_to_date` when the record is sent again. A version 2 key
  in a version 1 record is still refused (exit 4).
- **Hosts that read `info`:** `formats.harness_edit` is now 2, the highest
  record version the package reads (it was 1). A host that checks it for
  equality with 1 before sending a version 1 record should accept any
  value of at least 1.
- **Wikis that add the layout markers:** wiki-studio 0.11.0 and older
  ignore them. They append at the end of the file, and their lint passes,
  since a marker is an HTML comment. A host can check `info`'s
  `append-placement` capability before it promotes into a marked wiki.
- **Wikis with schema overrides** (such as code-copilot-team's): the
  packaged `page-types.md`, `lint-rules.md` and `WIKI_MAINTAINER.md`
  changed. Sync your copies to describe the markers; until then they do
  not mention them.
- **`find` may order results with equal scores differently.** Ties are
  broken by a page's position in `index.md`, so an entry placed in its
  section rather than at the end can move a new page ahead of others with
  the same score. No score changes.

## [0.11.0] — 2026-12-23

A feature release: `findings` checks a page's cited sources against git,
read-only and offline, and reports a source that is not at its cited revision
or that changed where the page points, with a `revision_check` object saying
when the check could not run.

It also carries everything merged since: the similar-pages hint at `propose` and
the lookup on request (`api.similar`, `wiki-studio similar`, a ninth MCP tool),
the gate-record check (`api.gate_check`), guidance pages from accepted harness
edits (`api.propose_guidance`, `propose --harness-edit`), and an MCP adapter
that refuses unknown tool arguments. Read "Upgrade notes" before upgrading.

### Added

- `findings` reports a new kind, `source-not-at-revision` (issue 120): a
  page cites a `path:` at a `sha:` that does not contain it while the path
  exists at the matched repository's HEAD, cites a commit none of the
  repositories has while every one of them was usable, or cites a malformed
  `sha:`. Superseded pages are skipped and a `path:` without `sha:` is not
  checked. Git is read read-only and offline through a fixed set of
  plumbing calls, with inherited `GIT_` variables dropped and a timeout.
- `findings` results carry a `revision_check` object (and the text output
  and the `nightly` report one line) saying whether the check ran (`on` or
  `off` with its reason), each repository used or skipped with why (shallow
  or partial clones, directories that are not the top of a work tree,
  ownership refusals and others), and the sources checked and not checked by
  reason. It is additive: `findings_version` stays 1 and no capability is
  added. The MCP `findings` tool carries it too.
- Source roots (`--source-root`, `WIKI_STUDIO_SOURCE_ROOTS`) are also
  searched for cited commits, after the root's own repository and in the
  configured order; the first usable repository that has the commit is
  named in the finding. A source root is used only when it is the top of its
  own git work tree.
- `WIKI_STUDIO_GIT_CALL_LIMIT` caps the git processes one revision check may
  start (default 500, ten times the count measured on the issue 120 study);
  once it is reached, the remaining sources are reported as not checked,
  never as findings.
- `findings` reports a second new kind, `source-revision-changed` (issue
  120): a cited file changed in place since its `sha:`, and a changed line
  names one of the page's backticked identifiers or `file:line` references,
  or a changed Markdown section's heading occurs in the page; for a page
  that names none, any change beyond whitespace counts. Anchors shorter than
  4 characters, with no letter, or the last dotted part of a backticked path
  are ignored. This is candidate C2 of the frozen study in `eval/revisions/`
  ([report](https://github.com/gosha70/wiki-studio/blob/main/eval/revisions/report.md)), with the anchor rule its post-hoc
  block measured. The description quotes the page's `Revisit when:` line, or
  says the page records none (ADR-0005). The kind flags and still returns: a
  flagged page's review state, its approvals and what `find` selects do not
  change, and `lint --health --strict` does not report it. Superseded pages,
  sources with `source-not-at-revision` and paths missing at HEAD get none.
- Similar pages at propose (issue 121): each `create` in a proposal's
  `plan.json` lists up to 5 existing pages of its page type, ranked by the
  `fts5` ranker `find` uses with the new page's title and body as the query,
  as `edits[].similar_pages` (or `edits[].similar_pages_error` saying why the
  list was not computed). `propose` prints them to stderr as `similar:`
  lines after the `fact-check:` lines, and the MCP `propose` tool returns
  them as `similar_pages`. It is advisory: it never blocks, never changes an
  exit code and calls no model, and `promote` ignores both keys.
  `WIKI_STUDIO_SIMILAR_PAGES=off` turns it off. Measured on development data
  in `eval/similar/` ([report](https://github.com/gosha70/wiki-studio/blob/main/eval/similar/report.md)), the partner page was in the top 5 in 11
  of 13 tries and in 1 of the 3 `supersedes` tries; a ruling that only moves
  where something lives shares few words with the page it replaces and is
  likely missed.
- The gate-record check, `api.gate_check(paths, *, baseline_dir=None,
  receipt_dirs=None)` (issue 75): every landed content page of a wiki is
  checked against its committed receipt, its audit archive and an approved
  review state at its live sha256 (design §3.4 of
  `eval/composition/design.md`). An unapproved draft that landed through the
  gate is counted apart as an unreviewed draft, not as a breach; breaches are
  reported by kind (`no_receipt`, `no_archive`, `no_approval`, `deleted`),
  and `as_dict()` is a JSON object with `gate_check_version: 1`. It is
  read-only, model-free and takes no lock. It is a library function, not a
  CLI verb, findings kind or MCP tool. See
  [Gate check](https://github.com/gosha70/wiki-studio/blob/main/docs/knowledge-contract.md#gate-check)
  in the contract page.
- Guidance pages from accepted harness edits, `api.propose_guidance(record,
  paths, *, by=None)` (issue 154): an accepted edit to a skill or a tool's
  guidance, given as wiki-studio's accepted-edit record version 1, becomes a
  proposal for a `workflows/<slug>.md` page (a create with its index and log
  lines, or an update guarded by the live page's sha256) that cites the
  harness file, the task and the evidence. Lint runs in a private staging
  directory before the proposal exists. It never promotes or approves and
  calls no model; a human reviews the proposal and runs `promote`. The
  record format is wiki-studio's until the harness epic's patch schema
  exists. On the command line, `wiki-studio propose --harness-edit FILE`
  makes the same call (`--promote`, `--name` and `--rationale` are refused
  with it, exit 4); `info` advertises `formats.harness_edit: 1` and the
  `harness-guidance` capability. See
  [Harness guidance pages](https://github.com/gosha70/wiki-studio/blob/main/docs/harness-guidance.md).
- Similar pages on request (issue 121), `api.similar(page, paths)`: for one
  existing page, up to 5 index-linked, non-superseded pages of its page type
  most like it, ranked exactly as the propose hint ranks them, the page
  itself left out. It is read-only and model-free, takes no lock and writes
  only the search cache, as `find` does. `WIKI_STUDIO_SIMILAR_PAGES` does not
  apply to it. It is a hint on request, not an alert.
  `wiki-studio similar <page> [--json]` makes the same call, and
  `python3 -m wiki_studio similar ...` is now the verb, not a legacy ingest
  of a file named `similar`. The MCP adapter serves a ninth tool, `similar`
  (ADR-0003 amended); `--disable-tool similar` restores the eight-tool
  surface; the 2026-10-29 host run, recorded with eight tools, fails case 2
  of `check-host-run` at later commits (the 2026-10-28 run already failed
  case 2 for another reason). See
  [Similar pages on request](https://github.com/gosha70/wiki-studio/blob/main/docs/consumers.md#any-host-similar-pages-on-request).

### Changed

- The packaged `citation-rules.md` no longer says drift is not detected: it
  says what `findings` now checks for a `path:` with a `sha:` (the two
  revision kinds) and what it does not (whether the cited bytes still say
  what the page says; ticket and URL sources). A project's schema override is
  not touched, and the fingerprint covers overrides only, so no manifest
  drifts.
- The nightly GitHub Actions recipe in `docs/nightly.md` checks out with
  `fetch-depth: 0` in both workflows, because the revision check skips a
  shallow clone. The pages that said the nightly pass never runs git now say
  it never commits, pushes or checks out, and that its findings step reads
  repositories read-only.
- `WikiPaths.for_root` reads `WIKI_STUDIO_SIMILAR_PAGES` when no
  `similar_pages` value is passed, as `WikiPaths.resolve` does, and takes an
  optional `env` mapping (default `os.environ`). An explicit value wins, and
  the variable is then not read. A value other than `on` or `off` raises
  `ValueError` in library calls and exits 1 on the CLI.
- ADR-0002 registers `memkernel_ref`, `memkernel_sha256` and
  `memkernel_hash_scheme` as memkernel-owned keys (issue 142), as `corrects`
  is: wiki-studio keeps each byte for byte through `propose` and `promote`
  and does not interpret it. Behaviour is unchanged (the keys were already
  kept), and tests now hold it; `schema.version` stays 2.
- CI tests the memkernel bridge and the Release B loop against memkernel
  0.9.0 as well as 0.6.0 (`memkernel-compat` and `memkernel-loop` run once
  per version), with a new loop case: an approved page deprecated through
  the gate withdraws its memory on the next governed import, while its
  record stays readable. The case needs memkernel 0.7.0 or newer and is
  skipped on 0.6.0. The composition quickstart stays on 0.6.0 until 0.11.0
  is on PyPI, because its install line pins wiki-studio 0.11.0 (issue 150).
- The MCP adapter refuses unknown arguments (ADR-0003 amended). Every
  tool's input schema now sets `additionalProperties: false`, and a call
  that names an argument the tool does not take, such as `k` on `similar`,
  is refused before the tool runs with the error result
  `{"error": "ContractViolationError", "exit_code": 4, "message": ...}`; the
  message names each unknown argument and the arguments the tool takes.
  Until now the SDK dropped such an argument and the call ran without it.
  A tool removed by `--disable-tool` still gets the SDK's unknown-tool
  error. Case 2 of the conformance suite now checks the closed schemas and
  the refusal for each tool, so a server that accepts unknown arguments
  fails it; the two recorded host runs are unaffected, since
  `check-host-run` leaves the argument schemas to the protocol suite and
  their traces show no unknown argument.

### Fixed

- Similar pages at propose: a search cache that cannot be used is reported
  once per `propose` run, not once per new page: one `warning:` line on the
  CLI, and one `DiscoveryWarning` from `api.propose` and the MCP `propose`
  tool. The lists, `plan.json` and the exit codes are unchanged.

### Docs

- `docs/patterns.md`: the `decision`-page pattern convention the issue 54
  study wrote and tested — the template, the evidence checklist, the find,
  findings and read sequence, revisit guidance and what memkernel keeps.
- The packaged `page-types.md` describes the optional pattern convention in
  its `decision` section and points to `docs/patterns.md`, so users and
  ingest prompts see it offline (issue 119). No frontmatter key, page type,
  section, lint rule or schema version changes.

### Upgrade notes

- **MCP hosts that send extra arguments:** a `tools/call` with an argument
  the tool does not take used to succeed, the argument ignored; it is now
  an exit-4 error result and the tool does not run. Remedy: send only the
  arguments in each tool's listed input schema (`docs/mcp-adapter.md`,
  Tools). The trace's `unknown_arg_keys` counts such arguments, so a
  `--trace` from an earlier build shows whether a host sent any.

- **Library callers of `WikiPaths.for_root`, memkernel included:**
  `for_root` read no environment variable in any release so far. It now
  reads `WIKI_STUDIO_SIMILAR_PAGES`, so a mistyped value (such as `of`) or a
  value of only spaces raises `ValueError` in every `for_root` call that
  passes no `similar_pages`: memkernel's lint, info, findings, review-state
  and export calls included. Remedy: check the variable in the environments
  that run your library calls, or pass `similar_pages=True`/`False` (or
  `env=`) to keep the environment out of it.

### Notes

- No new exit code, MCP tool, frontmatter key, page type, capability or
  dependency; `findings_version` stays 1 and `lint --health --strict` is
  unchanged. No scope was cut: the frozen study in `eval/revisions/` named
  C2 as its winner, so both kinds ship. Issue 120.

## [0.10.0] — 2026-11-18

A feature release: `wiki-studio nightly`, a propose-only curation pass that
runs the wiki's routine checks unattended, writes one report and, only with
an explicit backend, drafts link-only proposals for a curator.

### Added

- The `nightly` verb and its report (0.10.0, US1-US4). One run covers
  structural lint with the audit-format errors, the model-free `findings`
  with their counts by kind, and the proposal directories still pending,
  each with its edit count; the markdown report goes to stdout or
  `--report PATH`, and `--json` prints the `nightly_version: 1` result
  object.
- Drafting with an explicit `--backend` only: at most `--max-proposals N`
  proposals (default 5) and at most twice as many backend calls, for a
  `missing-cross-link` and for a weak orphan `index.md` does not link. Each
  draft may only turn existing words into links; a syntactic check refuses
  a draft that changes another byte, adds a line or puts a link inside
  code, and nothing is proposed when it does. Each proposal is written
  through `api.propose` under a deterministic `nightly-<kind>-<key>` name,
  so a rerun on an unchanged wiki creates no duplicate.
- The cron wrapper and the GitHub Actions workflow in `docs/nightly.md`,
  checked by `tests/test_nightly_recipe.py`.
- The `nightly` capability and the `nightly: 1` format version in `info`.

### Changed

- `schema/ingest-rules.md`: a scheduled `wiki-studio nightly` run may draft
  proposals, and never promotes or approves.
- The curator persona: an agent may review and promote a `nightly-*`
  proposal, and approving it is a person's step ("Who approves").

### Notes

- No new exit code, MCP tool, page-schema, patch-set, `findings` or `lint`
  change, and no dependency. The pass never calls `promote`, `approve` or
  `promoter.py`, and writes nothing in the wiki directory. Issue #70.

## [0.9.2] — 2026-11-17

A guidance release: the curator persona holds the propose, promote, lint and
approve loop with `wiki-studio` commands, and memkernel's agent template
keeps memory.

### Changed

- The curator persona's loop follows propose, promote, lint and approve with
  `wiki-studio` commands, and every writing verb carries `--by <agent-name>`.
  The agent approves each changed page with `--revision` at the bytes it read
  and inspected, unless the project's instructions or propose-only mode
  reserve approval for a person; under such instructions, on a wiki whose
  policy approves on promote, it stops after propose. Its lint step and
  "Bypass the linter" use `wiki-studio lint`.
- A "Memory tools" section leaves memory to memkernel's agent template
  (linked at `v0.8.0`) and states the export, approve, import order (#69,
  the counterpart of memkernel #86, resolved by memkernel #104 and #109).
- README "Schema" says which documents a project copy replaces, and that
  the curator persona owns curation while memkernel's template owns memory.
- README and `docs/mcp-adapter.md` say how a host reserves approval for a
  person: propose-only mode or the project's instructions.

### Notes

- No API, verb, flag, exit code, MCP tool, capability, page-schema, prompt,
  fingerprint or dependency change; the frozen eval copy of the persona is
  unchanged.

## [0.9.1] — 2026-11-15

A patch release: one `findings` fix. No API, page schema, CLI or MCP change.

### Fixed

- `findings` reports every `> [!conflict]` marker line that names no wiki
  page. A page with two such lines got one `conflict-dangling` instead of two,
  because the repeat check treated "no link" as one repeated target (#90).

## [0.9.0] — 2026-11-08

### Added

- Conflict callouts (0.9.0, US1). Two wiki pages whose cited sources disagree
  on one claim carry the same optional body convention: a blockquote marker
  line `> [!conflict] Disagrees with [<title>](<page>.md)` linking the other
  page, then the sources lines each side cites. `citation-rules.md` ("When
  sources disagree") gives the form, an example pair, the resolution rule
  (both callouts removed in one patch-set, the deciding source added to
  `sources:`, one `log.md` line) and the scan's known limits;
  `WIKI_MAINTAINER.md` marks a two-page disagreement with the pair. ADR-0004
  records the decision: a body convention, not a frontmatter key;
  `schema.version` stays 2 and `findings_version` stays 1.
- Three model-free kinds in `findings` (0.9.0, US2): `open-conflict` (two
  pages each carry a callout naming the other), `conflict-one-sided` (a
  callout names a page that carries none back) and `conflict-dangling` (a
  callout names no wiki page, or one that cannot be its other page), each
  severity `warning`.

### Fixed

- The composition quickstart's install line could not be installed.
  `docs/quickstart-memkernel.md` in 0.8.1 put `memkernel[wiki]==0.6.0` and
  `wiki-studio[mcp]==0.8.1` in one `pip install`. pip refuses that pair
  (`ResolutionImpossible`): memkernel 0.6.0 requires `mcp>=1.25,<2` and the
  `mcp` extra requires `mcp>=2.3,<3`. CI never ran the line; its job installs
  the wheel without the extra. The page now installs memkernel with base
  wiki-studio, installs `wiki-studio[mcp]` in a second environment for
  `wiki-studio-mcp`, and registers that server by its absolute path.
  `docs/compatibility.md` states the constraint. The `quickstart-memkernel`
  job now resolves every `pip install` line on the page as written with
  `pip install --dry-run` (`tests/helpers/quickstart_blocks.py`,
  `pip_install_commands`), and a page test pins the two lines. Reported from
  the memkernel.dev page update.

### Notes

- No frontmatter key; `schema.version` 2 and `findings_version` 1 unchanged;
  no new verb, flag, exit code, MCP tool, capability or dependency; no
  structural-lint or `approve` rule about callouts; no prompt code change.

## [0.8.1] — 2026-11-04

Release B's launch: the two quickstarts, the obsolete-decision demonstration
and the design for a discriminating integration measurement. Docs, tests, CI
jobs and one example; no runtime behaviour, API or page schema change.

### Added

- The standalone quickstart (0.8.1, US1). `docs/quickstart.md` goes from
  install to an approved page with no model backend: `init`; a draft
  directory outside the wiki; `propose --from … --promote --by you`; the
  review state through `api.review_state` before and after `approve`; `find`;
  `read --json`; a guarded update carrying `.base.json`; the stale-update
  refusal (exit 9); `lint`; `findings`; and the MCP server's launch line. Its
  commands are fenced blocks marked `run`, extracted by
  `tests/helpers/quickstart_blocks.py` and run in order by
  `tests/test_quickstart.py`, which also runs the MCP conformance suite
  against the page's launch line and refuses any block that reaches `ingest`,
  `query` or a backend. A blocking `quickstart` CI job runs it on a clean
  install of the wheel with the `mcp` extra; README Install links the page.
- The memkernel composition quickstart (0.8.1, US2).
  `docs/quickstart-memkernel.md` installs `memkernel[wiki]==0.6.0` beside
  wiki-studio in one environment and executes the loop: settings, `init`,
  `retain` and `recall`, the gated export, the curator's `read --json` and
  correction carrying `corrects`, the guarded `propose --from … --promote`
  and `approve`, the governed `wiki_import`, the next `recall`, and a handoff
  that commits, clones and imports exactly the approved revisions. The commit
  policy is stated path by path and its setup block writes it. A blocking
  `quickstart-memkernel` CI job runs it against memkernel 0.6.0 from PyPI
  with the embedding model pinned at revision
  `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`; README Install and
  `docs/consumers.md` link the page.
- The obsolete-decision demonstration (0.8.1, US3).
  `examples/correction-loop/demo.py` runs session 1, the curator and session 2
  as three processes on one memkernel store and one wiki: the wrong decision
  is retained and exported as a draft, corrected through a reviewed proposal
  carrying `corrects` and approved, then imported; the next session's answer
  carries the page, its revision and the receipt, and the old record is kept
  with `superseded_by` set. `record.py` binds a recorded run to the commit,
  the wheel's sha256, the memkernel distribution's sha256 checked against
  PyPI, the embedding revision and an end-state hash, and
  `docs/demo-correction-loop.md` tells the story. A blocking
  `demo-correction-loop` CI job runs the recorder on every push; the recorded
  run itself is an owner step in the evidence PR.
- The measurement design (0.8.1, US4).
  [`eval/composition/design.md`](../eval/composition/design.md) explains
  why memkernel's published 0.5.0 run is at ceiling on `lc-wiki` from the
  report's numbers (every arm 25 of 25, `bare` included; every pairwise effect
  +0.0), reports the two diagnostics without a gate claim, states what a task
  set that can discriminate needs, sketches eight tasks in prose, compares the
  four arms and the curator options and recommends one, requires the gate's
  own records for every landed page, maps the roadmap's six questions to a
  measurement or existing evidence, and lists memkernel's dependencies. It
  preregisters, runs and budgets nothing; `docs/agent-arm/README.md` gains a
  pointer, and the frozen 0.4.1 arm files are untouched.
- The issue texts that close #10 (0.8.1, US5).
  `eval/composition/successor-issue.md` and
  `eval/composition/issue-10-comment.md` carry the successor issue's body and
  the restating comment on #10, each linking the design by the permalink
  placeholder filled at filing. They are filed in one interactive step after
  the build and before the pull request merges; the build files nothing, and
  the PR body carries `Closes #10`.

### Changed

- The clean-install CI jobs (`memkernel-compat`, `memkernel-loop`) pin
  memkernel to the **0.6.0 release** from PyPI (tag `v0.6.0`, 2026-10-30),
  which carries memkernel #48's counterpart: the snapshot removal (memkernel
  PR #55) and the governed import that reads `review_state` and honours
  `corrects` (memkernel PR #60); its `src/memkernel/wiki/` is unchanged since
  the `main` commit `6fc687e` the jobs were pinned to first (2026-10-29). The
  `memkernel-loop` job is blocking from that first re-pin on (0.7.0
  FR-039); it no longer carries `continue-on-error`, and the loop passes
  against the release. The clean-install suite also asserts that the
  bridge's whole-wiki snapshot is gone from the pinned memkernel.
  `docs/compatibility.md` lists the pair wiki-studio 0.8.0 + memkernel 0.6.0
  as tested, naming the green run on `main` (41065605919, 2026-10-30), and
  Release B is closed (`docs/roadmap.md`; tracker #38). The 0.7.0
  limitation on memkernel's whole-wiki snapshot is resolved by that row: a
  tested memkernel release without the snapshot is listed.
- The two integration suites follow memkernel's governed import: a bridge
  draft is reported under `not_approved` and imported only once a curator
  has made it stable and approved it; a re-import of the same approved
  revisions reports them `unchanged`; a memory superseded by a correcting
  page is kept with `superseded_by` set and is hidden from a plain
  `list_memories()` (`include_superseded=True` shows it). The loop case
  compared a non-existent `Memory.id` (issue #53); it compares `ref_id` now.
- README Evidence replaces the stale `agent-memory-bench` sentence with what
  memkernel's 0.5.0 run shows — a `wiki_studio` arm on `lc-wiki`, 25 of 25 as
  every arm including `bare`, a ceiling, no claim, token totals not
  comparable — linked to memkernel's report, the correction-loop
  demonstration, the design and the successor issue.
- `docs/roadmap.md`: Launch sequence step 2 names the two quickstarts, the
  compatibility matrix and the demonstration with their evidence; the
  Evidence section says the published 0.5.0 run is at ceiling and that no
  governed-composition measurement able to discriminate the arms has been
  run; Release B's docs line records the quickstarts.
- `docs/compatibility.md` gains the 0.8.1 with memkernel 0.6.0 row, naming
  `memkernel-compat`, `memkernel-loop`, `quickstart-memkernel` and
  `demo-correction-loop` (and `quickstart` for the standalone path), tested
  green on `main` at `a0bd609` in CI run 41756738221 (named by the evidence PR).
- The `memkernel-loop` test module docstring says the job is blocking since
  the 0.6.0 pin (no test body change); the CI `lint` job checks and
  format-checks `eval/` and `examples/`; `CLAUDE.md` lists
  `eval/composition/` in the layout and the two quickstart tests under
  Commands.

### Notes

- No runtime behaviour, API, exit code, page schema or dependency change.
  `git diff main -- src/` is the version line only; `promoter.py` is
  untouched; exit codes 0, 1 and 2..11 keep their meaning; `pyproject.toml`
  gains no dependency (memkernel, `huggingface_hub` and the embedding model
  appear only in the clean-install CI jobs and the recorder's virtual
  environment); ADR-0002 stands and `SECURITY.md` still supports 0.8.x.
- The design is filed as memkernel #90 and this repository's successor issue
  is #75, both in one interactive step after the build and before the 0.8.1
  pull request merges, with the restating comment on #10; the texts are
  committed under `eval/composition/`. Nothing was filed by the build.

## [0.8.0] — 2026-10-29

Discovery and portability, Release C of `docs/roadmap.md` (issue #38). A
second ranker, FTS5 with bm25 over the same index-linked candidates, runs
behind the index-first workflow with a byte budget and a rebuildable cache
outside the wiki. A preregistered held-out measurement decided the
default ranker, `fts5` (hit at 1 0.6792 against `index-first`'s 0.434,
hit at 5 0.9811 against 0.7547, on 53 held-out gold questions over 10
eligible pages). An optional MCP adapter gives MCP hosts the curation loop
with the CLI's boundary, and a conformance suite checks it. Exit codes 0
and 2..11 are unchanged; the `api` changes are additive with defaults; the
page schema does not change (ADR-0002 is untouched); the receipt stays
version 1. Release C closes with the 0.8.0 tag; see Limitations.

### Added

- Ranked discovery with a context budget (0.8.0, US1). `find` and `query`
  gain `--ranker {fts5,index-first}` (or `WIKI_STUDIO_RANKER`) and
  `--max-bytes N`. `fts5` ranks the eligible index-linked pages by bm25 over
  SQLite FTS5 (path words, title, headings, body), ties by index order;
  `index-first` is the 0.7.0 selector, still available by flag. Without FTS5 in
  the runtime's SQLite, `fts5` falls back to `index-first` with one stderr
  notice and exit 0. A byte budget (default 65,536) over `index.md` plus the
  pages skips a page that does not fit and tries the next. Superseded,
  missing, non-regular and non-UTF-8 pages are never selected and are
  reported as `ineligible`. `api.find` and `api.query` gain `max_bytes`,
  `ranker` (and `api.find` `ranker_config`); `FindResult` gains `ranker`,
  `fallback_reason`, `bytes_loaded`, `max_bytes`, `omitted`, `ineligible`,
  `ranker_config_hash` and `warnings`; `FoundPage` gains `sha256` and
  `bytes`; `find --json` prints them. The query log records `ranker` and
  `bytes_loaded`. `info` gains a `discovery` key and the capabilities
  `ranked-discovery` and `context-budget`. See `docs/knowledge-contract.md`.
- The rebuildable search cache (0.8.0, US2). The `fts5` ranker keeps its
  FTS5 table in `<wiki-parent>/.<wiki-dir-name>.wiki-studio.search.sqlite`,
  beside the lock file and never inside the wiki, overridable with
  `--search-cache` (a new common flag) or `WIKI_STUDIO_SEARCH_CACHE`; a path
  inside the wiki is refused (exit 1). Every call rereads and hashes the
  eligible pages and diffs them against the cache's content manifest in one
  transaction, so the cached ranking equals a fresh one after any edit,
  checkout, rename or delete. A cache built for another wiki, format or
  ranker configuration is rebuilt; a corrupt one that is empty or carries
  the cache's marker is removed and rebuilt, and one without the marker is
  left in place with a warning (see Fixed); one
  that cannot be used safely (a symlink, an unwritable or read-only
  directory, a lock held past five seconds) makes that call rank in memory
  with one warning, and `find` and `query` still exit 0. The file is created
  owner-only (`0o600`). `WikiPaths` gains `search_cache` and
  `search_cache_file()`; `info.discovery.cache` reports
  `{path, state: present | missing | unusable, reason}`.
- Discovery evidence (0.8.0, US3). `python -m eval.navigation.discovery run`
  measures both rankers over a frozen fixture, with the eligible page count
  and the random baseline beside every hit rate, absent-question behaviour,
  context size and latency (cached beside in-memory); `tune` and `decide`
  implement the closed tuning grid and the default-ranker rule. Run 3's
  untuned development-set result (`eval/navigation/run3/results-untuned.json`)
  is committed before any tuning. The held-out set (`eval/navigation/heldout/`,
  the eight mapatlas READMEs at a pinned commit) and its preregistered
  protocol (`heldout/protocol.md`, enforced by `heldout_protocol.py`) are in
  place; the one held-out run (`heldout/results.json`, `run-attempt.json`)
  is recorded under the configuration frozen before it, and it is the basis
  of the default ranker (see `fts5` below). Runs 1 and 2 are pinned by
  sha256 and unchanged.
- The MCP adapter as an extra (0.8.0, US4). `pip install 'wiki-studio[mcp]'`
  adds the first optional dependency, the official MCP SDK
  (`mcp>=2.3,<3`), and the `wiki-studio-mcp` stdio server.
  - It serves exactly eight tools: `find`, `read_page`, `propose`,
    `promote`, `lint`, `info`, `findings` and `review_state`.
  - The wiki, the actor (`--by`) and the default ranker are fixed at launch.
  - No tool takes a root, directory, backend, actor or escape-hatch
    argument.
  - `--disable-tool` removes tools; `--disable-tool promote` is
    propose-only mode.
  - `propose` assigns a `page_id` to every create.
  - `promote` takes a one-component proposal name and records
    `promoter.entry_point: "mcp"`. It honours `auto_approve_on_promote` and
    says so in a warning.
  - `lint` never reaches a model.
  - Errors are `{error, exit_code, message}` with the CLI's exit codes.
  - `--trace PATH` appends one metadata line per request.

  Without the extra, `wiki-studio-mcp` prints the install instruction and
  exits 2. The base install still imports only the standard library, and CI
  proves it on the built wheel. Two library additions:
  `api.PROMOTE_ENTRY_POINT_MCP` and `api.check_proposal_name`.
  `FindResult.as_dict(paths)` returns the `find --json` object. Docs:
  `docs/mcp-adapter.md`; decision record: ADR-0003.
- The MCP conformance suite (0.8.0, US5). `python -m conformance.mcp.run
  --server-cmd "COMMAND"` drives any MCP server over stdio through the
  SDK's client against a fixture wiki (`conformance/mcp/fixture/`, a
  default-policy and an `auto_approve_on_promote` variant). It runs twelve
  named cases once per tested protocol version: `2025-06-18` and
  `2025-11-25` by handshake, `2026-07-28` by the per-request envelope. It
  imports nothing from `wiki_studio`. `check-host-run --run DIR` applies
  cases 2-9 to a recorded host run's trace and end state; the fixed scenario
  is `conformance/mcp/scenario.md` and the run layout
  `conformance/runs/README.md`. CI gains the blocking `mcp-min`
  (`mcp==2.3.0`) and `mcp-latest` (newest `mcp<3`) jobs.
  `docs/compatibility.md` gains an MCP table.

### Changed

- A wiki page that is not valid UTF-8 is a structural lint violation (0.8.0,
  FR-003), reported once as `<path>: not valid UTF-8 (<reason> at byte <n>)`.
  Before, such a page read as empty in `find`, `query` and the health and
  prose checks and could crash `lint --health`.
- The 0.7.0 page selector is now named the `index-first` ranker. It is
  unchanged, and it remains available as `--ranker index-first`.
- The default ranker is `fts5`, on the basis of the held-out measurement
  (FR-029, decided 2026-10-29 by `python -m eval.navigation.discovery decide`
  over `eval/navigation/heldout/results.json`): on the held-out set, 53
  questions with a gold page and 10 eligible pages, so both floors hold,
  `fts5` scored hit at 1 0.679 against `index-first`'s 0.434 and hit at 5
  0.981 against 0.755. The development set agrees (run 3: 0.667 / 0.952
  against 0.143 / 0.476). The frozen configuration is the untuned starting
  one, `porter unicode61`, weights 4, 4, 2, 1, `min_match_tokens` 1, which
  `tune` chose over 108 candidates on the development set before the
  held-out run. `index-first` stays available (`--ranker index-first`,
  `WIKI_STUDIO_RANKER=index-first`, the MCP server's `--ranker`). The
  numbers and their caveats are in the README's Evidence section.
- The receipt's `promoter.entry_point` may now be `mcp` (0.8.0, FR-039), an
  additive value; `receipt_version` stays 1.

### Fixed

- The MCP trace knows the 2026-07-28 per-request envelope: `server/discover` and
  `subscriptions/listen` are known methods, and the negotiated protocol version
  and the client's identity are read from each request's `params._meta` once
  the server answers it, so a host that negotiates without an `initialize`
  handshake (Claude Code 2.1.312) no longer reads as `unknown` with no
  version, which failed `check-host-run`'s case 2 on the first recorded run.
  A client name or version is copied into the trace only when short and
  plain (up to 64 letters, digits, dots, dashes, plus signs, underscores);
  anything else is recorded as `unknown`, as a method or tool name is.
- The held-out ingest's pin check compares the source tree (`src/` and
  `eval/` without the held-out directory) between the pinned commit and HEAD,
  not the commit itself: the protocol commits the pin and the probe before
  the ingest, which moved HEAD and made the check refuse every run. A pin
  taken before this change is compared through its commit's tree.
- PR #56 review (0.8.0, before the tag): discovery reads `index.md` and every
  candidate page from a descriptor opened with `O_NOFOLLOW`, so a page swapped
  for a symlink after the link check is never read, and two spellings of one
  index link load the page once; `find`, `query`, `api.find` and `api.query`
  refuse `max_pages` outside 1..5, and `api.query` and `DefaultQuerier` accept
  `ranker_config`; the search cache marks itself with an
  SQLite `application_id`, and only a file that is empty or carries it is ever
  rebuilt, removed or tightened: a text file or another program's database
  named by `--search-cache` is left untouched and the call ranks in memory
  with a warning; an existing cache (and its journal) wider than owner-only is
  tightened to `0600` before any page text is written, and one that cannot be
  tightened is not used; the MCP server passes its launch
  `--by` to `propose` and `promote`, refuses a `--proposals-dir` outside the
  root at launch (exit 2), and opens `--trace` with `O_NOFOLLOW` so a symlink
  can never route the trace into the wiki; each `tools/call` trace line now
  carries `arg_keys`, `result_keys` and a content-free `summary`, and
  `check-host-run` labels each case `proved`, `proved-by-end-state` or
  `not-provable-from-host-run (protocol suite)`; the held-out run verifies every
  input first, its own corpus included (never the shared development
  corpus), then writes an immutable `run-attempt.json` and moves to
  `run-started` before computing; a marker with no `results.json` is an
  interrupted attempt whatever the manifest says, so
  an interrupted attempt can only be recovered as a labelled post-hoc run, and
  `pin` and `ingest` refuse a dirty tree or a source that differs from the
  pins; `poetry.lock` locks the `mcp` extra and ADR-0003's licence table is
  read from it. Discovery and the 0.7.0 selector's page reader open pages
  with `O_NONBLOCK` and judge the kind on the descriptor, so a FIFO linked
  from `index.md` is skipped instead of hanging `find`. The held-out set is
  recognised by content as well as by its manifest field or path (a fixture
  whose questions, gold or corpus files hash to the committed manifest's
  values runs under the held-out guards whatever its own manifest says); the
  one held-out run refuses a `run3/ranker-config.json` that `run3/tuning.json`
  does not record as chosen, so the configuration is `tune`'s; the held-out
  pin test pins every tracked file under `wiki/`, `proposals/` and `corpus/`
  plus `questions.json` and `gold.json`, and never the manifest or the results
  the run writes; and a missing stop list, questions or gold file is a
  refusal (exit 1) naming the file, not a traceback.
- PR #56 review, second pass (0.8.0, before the tag): the trace records only
  known values: a `tools/call` to a name outside the eight tools and a request
  method outside the protocol's are traced as `unknown`, argument and result
  keys outside the tool's schema and `tools/list` names outside the eight are
  counted in `unknown_arg_keys`, `unknown_result_keys` and
  `unknown_tool_names` and never copied, and an error summary names the error
  class from wiki-studio's own set; the conformance suite requires the SDK's
  unknown-tool error for `promote` in propose-only mode, fails case 1 for
  every version when the server negotiated none of the tested versions (the
  suite exited 0 before), and the host scenario gains a stale update and a
  `promote` of `../x`, from whose refusals `check-host-run` proves cases 7
  and 8 instead of skipping them; `check-host-run` reports a run as passed,
  and exits 0, only when every case 2-9 is proved, so a skipped scenario
  step never yields exit evidence.

### Upgrade notes

- 0.8.0 adds a structural rule: every wiki page must be valid UTF-8. A wiki
  that holds a page that is not will fail `lint` and refuse every `promote`
  until the page is fixed. The error names the page. Remedy: re-encode the
  page as UTF-8, or remove it and its index entry. Run `wiki-studio lint`
  before upgrading a wiki's tooling to see whether any page is affected.
- Where the wiki lives in a git checkout, ignore the lock and the search
  cache with one `.gitignore` pattern, `.<wiki-dir-name>.wiki-studio.*`
  (`.wiki.wiki-studio.*` for the default `knowledge/wiki`). To reset the
  search cache, delete the file; the next `fts5` call rebuilds it.
- Existing `api` calls keep working: every new parameter is keyword-only
  with a default. Calls that pass no `ranker` follow the new default ranker
  (below); pass `ranker="index-first"` to keep 0.7.0's selection.
- The default ranker changes from `index-first` (the 0.7.0 selector) to
  `fts5`. To keep 0.7.0's selection, set `WIKI_STUDIO_RANKER=index-first`,
  pass `--ranker index-first` or, in the `api`, `ranker="index-first"`;
  under it `find` and `query` select as
  0.7.0 did, except that superseded and non-UTF-8 pages are never selected
  and a page that does not fit the 65,536-byte budget is skipped.

### Limitations

- The discovery evidence is small: 21 development and 53 held-out gold
  questions; questions written by the author's tooling (a separate agent
  session, owner-reviewed); a held-out ingest by one model in one attempt (8
  of 8 documents promoted, 10 eligible pages, exactly D8c's floor). No claim
  of superiority over other products is made.
- The MCP host run is one host at one version: Claude Code 2.1.312 with
  claude-opus-5-5 on protocol 2026-07-28, recorded in
  `conformance/runs/2026-10-29-claude-code-2.1.312/` (`check-host-run`
  passed, cases 2-9 proved) after a first attempt that failed case 2 and is
  kept as recorded. The protocol-level suite in CI is the evidence for what
  a host run cannot show. Kiro is documented and not release-blocking.
- No scope was cut by the build. The circuit breaker's week checkpoints are
  applied by the owner at the build-PR review; a cut would be named here.
- Release C closes with the 0.8.0 tag. All three exit-evidence items are
  in this release: versioned retrieval results on declared fixtures
  including the held-out run (`eval/navigation/run3/`,
  `eval/navigation/heldout/results.json`, decided by
  `python -m eval.navigation.discovery decide`), the cache recovery tests
  (`tests/test_search_index.py`: manual edits, checkouts, renames and
  deletions rebuild the index), and one non-memkernel runtime passing the
  adapter conformance suite in a recorded host run
  (`conformance/runs/2026-10-29-claude-code-2.1.312/`). The discovery
  evidence is small (above) and the host run is one host at one version.

## [0.7.0] — 2026-10-27

Governed curation, wiki-studio's half of Release B in `docs/roadmap.md`
(issue #38). It proves the bridge path that memkernel's exporter uses. It
also publishes a versioned contract a host can check before it writes, names
pages and actors, and records approval as a fact about one revision under one
policy. Replacement becomes explicit, and `findings` reports curation debt
without a model. Exit codes 0 and 2..11 are unchanged. The patch-set format
gains optional keys only, the receipt stays version 1, and the `api` changes
are additive with defaults. Release B is not closed by this release; see
Limitations.

### Added

- Contract tests for memkernel's wiki bridge (0.7.0, US1): the bridge's
  create, append-index and append-log calls through `api.propose` and
  `api.promote`, a concurrency test with a CLI `promote`, a reproduction of
  the outer-snapshot hazard, and clean-install CI jobs against a pinned
  memkernel. `docs/consumers.md` describes the gate path without an outer
  rollback. The memkernel limitation in 0.6.0's notes still stands.
- The versioned knowledge contract (0.7.0, US2). `init` writes a root
  manifest, `<wiki>/.wiki-studio.json`, by exclusive no-follow creation: a
  `wiki_id`, the schema identity and version (`wiki-studio/page-schema`,
  version 2), the fingerprint of the project schema overrides, a policy of
  three booleans and `created_by`. It never overwrites; on a wiki made before
  0.7.0 it adds the manifest and nothing else. `InitResult.manifest` reports
  `created`, `existing` or `updated`.
- `api.info(paths) -> InfoResult` and new `info` keys: `package_version`,
  `schema_contract` (id, version, source, current and declared fingerprint,
  drift), `formats`, `capabilities` and `manifest`. Every 0.6.0 `info --json`
  key keeps its name and meaning.
- Schema drift: a changed project override (`<wiki>/schema/ingest-rules.md`,
  `page-types.md`, `citation-rules.md`) is refused by `propose` and `promote`
  (exit 4) on a governed wiki and is a warning on a managed one: stderr,
  `PromoteResult.warnings`, and a `DriftWarning` from `api.propose`.
  `init --update-schema` (`api.init(..., update_schema=True)`) acknowledges
  it. A package upgrade alone never causes drift. The recipe is in
  `docs/knowledge-contract.md`.
- `docs/compatibility.md`: the tested wiki-studio and memkernel pairs, their
  evidence, the capabilities each side needs, and how to re-create a proposal
  written before 0.6.0.
- Page identity (0.7.0, US3). An optional frontmatter key
  `page_id: pg-<32 hex>`. `propose --from` and multi-page `ingest` add a
  fresh one to every page they create, before the preview is written, so the
  preview and the committed page carry the same bytes. `api.propose` adds one
  only with `assign_page_ids=True` and otherwise writes the caller's bytes
  unchanged. A caller's `page_id` is never rewritten. The structural linter
  reports a malformed or duplicated `page_id`.
- Attribution (0.7.0, US3). `--by NAME` on `propose` and `promote`, `by=` on
  `api.propose` and `api.promote`, and the `WIKI_STUDIO_ACTOR` variable.
  `plan.json` gains an optional `proposer` and the receipt an optional
  `actor`, each `{name, source}` with `source` `flag`, `env` or `none`. The
  receipt version stays 1. The OS user name is never recorded. This is
  attribution, not authentication. `WikiPatchSet` gains `proposer` with a
  default.
- ADR-0002 (`docs/adr/0002-page-identity-and-review-keys.md`) registers
  `page_id`, `superseded_by` and memkernel's `corrects` (its syntax not yet
  final) and reserves `approved`, `approved_by`, `approval` and
  `review_state`. `info` advertises the capabilities `page-id` and
  `attribution`.
- Approval bound to the revision and the policy (0.7.0, US4).
  `wiki-studio approve <page>... [--revision SHA] [--by NAME]` and
  `api.approve(pages, paths, *, by=None, expected=None) -> ApproveResult`
  record that a page's live bytes are approved under the manifest's policy:
  one immutable file per decision under
  `<wiki>/.audit/approvals/{id/<page_id>|path/<path-digest>}/<sha256>/<policy_sha256>/approved.json`,
  written only by `promoter.py` under the wiki lock, published by an
  exclusive link and never rewritten. The batch is checked first and refused
  (exit 9, nothing written) for a draft, a page carrying `superseded_by`, a
  structural-lint violation, a `--revision` that is not the live one, or a
  missing approver when `approver_required` is set; a legacy wiki is refused
  (exit 4) until `init` adds a manifest. An I/O failure part way is exit 6
  naming what was published; a rerun is idempotent.
- `api.review_state(paths, *, pages=None) -> list[ReviewState]`: `approved`,
  `policy-changed`, `stale`, `unapproved` (with reason `manifest_missing`,
  `draft` or `no_record`) or `superseded`, with the live and approved sha256
  and the record path. It reads verified records only; frontmatter never
  makes a page approved, and `status: stable` alone is `unapproved`.
- `auto_approve_on_promote`: after a promotion has committed and archived, a
  second lock acquisition approves each created or updated content page whose
  live bytes still equal the receipt's post-commit hash, under the promoter's
  actor; drafts and changed pages are skipped with a warning, and a failure
  never fails the promotion. `PromoteResult.approved_paths` (default empty).
- The `policy_sha256` (SHA-256 of `{"approver_required": <bool>}` as
  canonical JSON), the record keys, verification and review states are
  documented in `docs/knowledge-contract.md`. `info` advertises the
  capability `approval-record` and the format `approval: 1`. The audit lint
  validates `.audit/approvals/`.
- Explicit replacement (0.7.0, US5). The structural linter checks
  `superseded_by: <wiki-relative path>`: once normalised, the target must be
  an existing page other than the page itself and not superseded in turn (no
  chains, so no cycles); an empty, absolute or escaping target is a
  violation, so a broken target after a hand rename fails lint and a
  `promote` that would create one is refused (exit 9). `review_state` reports
  a page carrying `superseded_by` `superseded` whatever its records say.
  memkernel's `corrects` line is kept byte for byte and not interpreted. `info`
  advertises the capability `superseded-by`.
- Findings without a model call (0.7.0, US6). `wiki-studio findings [--json]
  [--paths ...]` and `api.findings(paths, *, pages=None) -> FindingsResult`
  report counts by kind, then each finding. The kinds are the health checks
  that need no backend (`stale-claim`, `weak-orphan`, `missing-cross-link`,
  `avoid-format`); `unapproved`, `approval-stale` and
  `approval-policy-changed` from `review_state`; `superseded-still-indexed`
  (`index.md` links a superseded page); and `no-page-id`. There is no backend
  parameter, and a completed run exits 0 whatever it finds. The JSON
  (`findings_version`, `counts`, `pages_checked`, `findings`) is documented
  in `docs/knowledge-contract.md`. `info` advertises the capability
  `findings` and the format `findings: 1`.

### Changed

- Reserved edits, on every wiki: `propose` and `promote` refuse (exit 4) an
  edit whose normalised path has a dot-prefixed component or lies under
  `schema/` (the manifest, the audit trail, approval records, schema
  overrides), and a `create` or `update` whose frontmatter carries
  `approved`, `approved_by`, `approval` or `review_state`. A raw
  `./index.md` append still passes.

- The schema documents are read by one contained loader: a symlinked project
  schema override or schema directory is refused (exit 4) with its target
  unread, on every wiki. `prompt.load_schema_files` keeps its name, signature
  and return value.
- `init`, `propose`, `promote` and `info` refuse a malformed manifest, one
  whose `manifest_version` or `schema.version` is newer than this package, and
  an unknown `schema.id` (exit 4). A wiki without a manifest works as in 0.6.0.
- The packaged page schema is version 2 (ADR-0002): a new manifest declares
  `schema.version` 2, and a manifest declaring version 1 is still accepted.
  `propose --from` and `ingest` creates now carry a `page_id` line.
- The README banner is pinned to the immutable commit that added it, so it
  renders before the release tag exists and never changes under a release.

### Fixed

- The fact check (`fact_warnings`, issue #33): a `path:line` reference or a
  `path:` line inside a fenced code block is a code sample, not a citation,
  and is no longer reported as a removed fact; the number-and-unit rule is
  stated as the contract (a unit may follow its number across one wrapped
  line, never across sentence punctuation or a blank line); a page whose
  frontmatter `sources` is not a list of mappings is reported as
  `fact_check_error: sources not compared (…)` while its body facts are
  still compared, instead of silently dropping its citations.
- Found by the code review of the 0.7.0 build (PR #47) and fixed before
  release: auto-approval reread the archived `plan.json` and `receipt.json`
  after the promotion lock was released, so an edited archive could approve
  and attribute an unrelated page; it now uses the plan and receipt the
  promotion validated under its lock. The approval-record scan and the
  manifest and schema-override reads now walk descriptor-relative with
  `O_NOFOLLOW` from the real wiki directory, so a directory swapped for a
  symlink after the containment check is refused, not followed. The health
  checks and `findings` no longer read a symlinked page. An explicit
  `approve` takes provenance only from a receipt written for the same wiki
  (device and inode) whose archive still matches it. A batch approval that
  fails after its first record is always the partial-publication error
  (exit 6) naming both sets. `findings` reports only in-scope pages, and
  `pages_checked` counts the scope (the default review set without the root
  `index.md` and `log.md`).

### Upgrade notes

- A wiki made before 0.7.0 has no manifest and is a legacy wiki. It works as
  in 0.6.0 until `wiki-studio init` (or `api.init`) adds a manifest, which
  touches nothing else. Three refusals apply to every wiki, legacy included:
  a symlinked project schema override or schema directory, an edit whose
  normalised path is reserved (a dot-prefixed component or `schema/`), and a
  create or update whose frontmatter carries `approved`, `approved_by`,
  `approval` or `review_state` (all exit 4).
- A manifest is required to approve. `approve` on a legacy wiki exits 4
  naming `init`, auto-approval is skipped, and `review_state` reports every
  page `unapproved` with reason `manifest_missing`.
- To turn a wiki governed, set `policy.approval_required` to `true` in
  `<wiki>/.wiki-studio.json`. Schema drift is then refused (exit 4) instead
  of warned about. Turning a managed wiki governed keeps every existing
  approval `approved`, because the policy hash covers `approver_required`
  only. Turning `approver_required` on makes approvals without a named
  approver `policy-changed`.
- `approved` means this revision was accepted under the approver rule. It
  does not mean the page is valid against the latest schema:
  `init --update-schema` leaves existing approvals as they were.
- `api.propose` never assigns a `page_id` unless called with
  `assign_page_ids=True`, so a library caller's bytes land unchanged.
  `propose --from` and multi-page `ingest` assign one to each create.
- A path-keyed approval is a fact about a path and its exact bytes. A page
  recreated at a deleted page's path reads `stale` when its bytes differ and
  `approved` when they are identical. A create that receives a fresh
  `page_id` reads `unapproved`.
- Add the lock file `.<wiki-dir-name>.wiki-studio.lock` (beside the wiki) to
  `.gitignore` if 0.6.0 did not already prompt it.

### Limitations

- memkernel's wiki bridge takes a whole-wiki snapshot around its export and
  restores it outside the wiki lock on failure. That restore can still
  rewrite another writer's committed pages and delete its archived
  `plan.json`; `tests/test_snapshot_hazard.py` reproduces it. Mixed-writer
  safety across the memkernel stack is therefore not claimed. This item
  stays until `docs/compatibility.md` lists a tested memkernel release
  without the snapshot.
- Release B is not declared closed. It closes only when the joint
  correction loop (`tests/integration/test_release_b_loop.py`) passes on
  clean installs with memkernel's counterpart, memkernel #48. That
  counterpart was not merged into the memkernel revision this release is
  tested against. `memkernel-compat` (the bridge's creates and appends
  against that pinned memkernel) is green on main and blocking, recorded in
  `docs/compatibility.md`; `memkernel-loop` stays non-blocking
  (`continue-on-error`) and is expected to fail; `release.yml` runs neither.
  No combined safety claim is made.
- No scope was cut by the circuit breaker. `page_id`, `superseded_by` with
  its chain and cycle checks, and `findings` all ship.
- Approval records follow 0.6.0's guarantee: validated, serialised and
  rolled back on failure, but not crash-safe across files. `--by` and the
  records are attribution and traceability, not authentication or
  tamper-proof evidence.

## [0.6.0] — 2026-10-24

The safe-changes release (Release A of `docs/roadmap.md`, closes #39). Five
defects reproduced on `main` at 41cfe54 broke promises the README made: two
promotes that started together reverted each other's pages; a replacement
carried no record of the page it was drafted from; a symlinked page, an
outside link and `find` escaped the wiki; the query check accepted a forged
quotation; and "atomic promotion" meant rollback on exception. This release
fixes the first four, states the fifth as it is, and makes each reproduction a
regression test through both `promote` and `api.promote`. Exit codes 0 and
2..11 are unchanged; the patch-set format gains optional keys only; the `api`
changes are additive with defaults.

The guarantee this release earns is bounded: wiki-studio writers that
cooperate through its API or CLI on one machine do not lose each other's
changes and do not apply stale replacements. A promotion is validated,
serialised against other wiki-studio writers on the same machine, and rolled
back on failure; it is not crash-safe across files, and uncoordinated readers
may observe intermediate state.

### Added

- The wiki lock (`wiki_studio.wikilock.WikiLock`): an OS advisory lock
  (`fcntl.flock` on POSIX) on `<wiki-parent>/.<wiki-dir-name>.wiki-studio.lock`,
  keyed to the resolved wiki directory and held by `promote`,
  `propose --promote`, proposal-directory creation (`ingest`, `query
  --file-back`, `api.propose`), the ingest-log append and `audit-flush`. Two
  promotes that start together on the same machine no longer revert each
  other's pages (the lock is not distributed and does not cover direct edits).
  `--lock-timeout` and `WIKI_STUDIO_LOCK_TIMEOUT` (default 30 s; `inf` waits
  indefinitely); on expiry every holder, `ingest` included, exits 10 with
  reason `lock_timeout`. `info` prints the lock file and timeout.
- Receipts: `promote` writes `receipt.json` into the proposal directory before
  the commit (`committing`), rewrites it after (`committed`) and archives it
  with the proposal: the submission digest and manifest, the wiki's device and
  inode, every tracked write with its pre- and post-commit sha256, timing and
  the promoter's identity. Promoting the same directory again resolves the
  receipt instead of re-applying anything; refusals exit 10 with reasons
  `uncertain_outcome`, `wiki_mismatch`, `wiki_identity_unavailable` or
  `payload_changed`. Documented in `docs/patch-set-format.md`.
- `PromoteApplyError.reason` (`wiki_studio.errors.REASON_*`); the CLI prints
  it as `[reason=...]`.
- Base revisions for replacements: `PageEdit.base_sha256` (last field,
  default `None`) and the optional `plan.json` key `edits[].base_sha256`, the
  sha256 of the page bytes the author read. `ingest` records the hash of the
  exact bytes it placed in the prompt for each candidate page it shows (the
  model cannot set or change it); `propose --from` reads `<draft>/.base.json`
  (wiki path to sha256) and never the live page; `api.propose` passes the
  caller's value through.
- `wiki-studio read <path>` and `api.read_page(path, paths)`: one page, read
  once, returning bytes, UTF-8 text and the sha256 of those bytes (`--json`
  prints `{"path", "sha256", "content"}`); a path outside the wiki or through
  a symlink exits 7, a missing page 5, a page that is not UTF-8 exits 4. The
  documented procedure for a replacement is read, draft, record.
- Revision preconditions, checked under the lock immediately before the
  commit: a `create` requires its target absent, an `update` with
  `base_sha256` requires the live page to still have that hash, appends land
  on the current content. A mismatch is `PromoteValidationError` (exit 9)
  naming the page, with nothing written.
- `--allow-unguarded-updates` / `api.promote(allow_unguarded_updates=True)`:
  compatibility mode with incomplete conflict protection that applies
  `update` edits without a base hash and records them as `unguarded_paths` in
  the receipt. `PromoteResult.unguarded_paths` and `PromoteResult.warnings`
  (both last, with defaults); the CLI prints the warnings to stderr.
- Containment boundaries (`wiki_studio.paths.contain`, one check that
  resolves both sides, refuses absolute candidates and any symlink on the
  way, and is applied before every read and write): the wiki boundary for
  page writes, staging, `read` / `api.read_page` and the navigation reads of
  `find`, `query` and the eval selector; the proposal boundary for
  `plan.json`, every `preview` pointer, every file the digest enumeration
  and the curator delta read (referenced or not) and `receipt.json`; the
  source boundary for local links in page text. Staging refuses any symlink
  inside the wiki (exit 9 naming it) and the commit re-checks every target
  with `os.lstat` under the lock. `--source-root PATH` (repeatable) and
  `WIKI_STUDIO_SOURCE_ROOTS` (`os.pathsep`-separated) admit directories
  outside the root for source references; `WikiPaths.source_roots`; `info`
  prints them.
- Citation evidence for `query`: each citation's fragment must occur, after
  whitespace normalisation, in the `index.md` or page text that was in the
  prompt (never a file reread after the backend returned), and a non-empty
  answer must carry at least one citation; a reply that fails exits 4
  naming the page. The abstention form (empty answer, one citation quoting
  `index.md`) still passes. The check verifies quotation, not logical
  support. The test backend quotes the first non-blank line of each page it
  cites.

### Changed

- `ingest`, `propose` and `query --file-back` publish a proposal under one
  wiki lock: the directory, its files, `.ingest-snapshot/` and the
  ingest-log record are written before the lock is released, and a failed
  publication is cleaned up while the lock is still held, so a concurrent
  `promote` never finds a half-published proposal.
- `ingest --legacy-single-source` keeps its deterministic
  `<date>-<slug>.md` name but never overwrites: the path is checked against
  the proposal boundary (a symlink there is refused), a previous file is
  moved aside into `<name>.bak-<pid>-<n>` beside it and restored if the
  publication fails, and the file is created exclusively. Only a regular
  file is accepted at that name. A `.bak-*` file left beside a proposal is
  an earlier proposal that a failed restoration could not put back; review
  and remove it by hand. The error names it.
- The ingest-log append opens `.audit/ingest-log.md` relative to the
  verified wiki and `.audit/` directory descriptors with `O_NOFOLLOW`
  (path-based with `O_NOFOLLOW` on the final component where `dir_fd` is
  unsupported), writes the whole record, and refuses any symlink on the
  way.
- `promote` binds `proposals/.applied` to the proposal boundary before the
  receipt is written: a symlinked `.applied`, or a file by that name, is
  refused with nothing written. A receipt's `planned_writes` and
  `submission_manifest` paths must be normalised relative paths, and each
  is contained in the wiki before a recovery read; an escaping path makes
  the outcome uncertain (exit 10) and is never read. A directory `fsync`
  that fails with a real I/O error stops the promotion; only `EINVAL`,
  `ENOTSUP`, `EOPNOTSUPP` and `EBADF` (a filesystem that does not sync
  directories) are ignored.
- Ingest's wiki state excludes a symlinked page or a page under a
  symlinked directory from the candidates, and refuses a symlinked
  `index.md` or `log.md` (exit 4), so no file outside the wiki reaches the
  prompt.
- The link rule (`lint`, and so `promote`): the collector returns every
  local link target, not only `.md` ones. Web (`http`, `https`) and
  `mailto` targets are not filesystem links; a `.md` target inside the wiki
  is a wiki-page link and must exist; a `.md` target outside the wiki and
  any non-`.md` target (image, data, source file) is a source reference
  that must resolve inside the root or an allowed source root; absolute
  targets, targets that leave the root, targets that pass through a
  symlink, an `index.md` entry outside the wiki and a symlink inside the
  wiki are violations. `../` targets inside the root stay legal.
  Reachability counts wiki-page links only. `_extract_index_links` applies
  the index-entry rule as a defence, so `find` and `query` never list a
  file outside the wiki. `lint_wiki` takes `root` and `source_roots`
  (default: the git toplevel containing the wiki, else the wiki itself).

- An `update` without `base_sha256` is refused (exit 9) with the two
  remedies named: regenerate the proposal from a fresh `read`, or pass the
  compatibility option. Creates and appends from older proposals promote
  unchanged.
- `promote --dry-run` takes the lock, stages, checks the revision
  preconditions against the live wiki, releases the lock and then validates
  the staged snapshot; it still writes nothing. The result is point-in-time
  evidence; a real promote checks again.

- The commit writes only the paths the patch-set names plus the proposal's own
  `.audit/proposals/` archive; a staged file outside that set is never written
  back.
- The archive under `<proposals-dir>/.applied/<name>/` is written from the
  captured bytes into a hidden temporary sibling and published by one
  `rename`, so a reader sees no archive at the applied name or the whole
  one; names are unchanged (`<name>`, `-2`, `-3`). The original directory
  is removed only while it still matches the archive. Archived proposals
  now carry `receipt.json` beside `plan.json`, `preview/` and
  `.ingest-snapshot/`; those three are byte-identical copies of the
  submission and are never rewritten.
- Digest recipe 2 (`audit.payload_digest`: no dot-component exclusion) for
  receipts and for new ingest-log records, which carry the optional key
  `hash_recipe: 2`; recipe 1 (`audit.proposal_hash`) stays implemented to
  verify records written before 0.6.0. The audit lint accepts the optional key
  in `v: 1`. A consumer that recomputes `proposal_hash` against the documented
  recipe must pick the recipe by the key (`schema/audit-rules.md`).
- A `preview` pointer that does not name a regular file under `preview/` is a
  contract violation (exit 4).
- Proposal directories are created exclusively under the lock: `ingest` and
  `query --file-back` take `<name>-2`, `-3` on a clash instead of writing into
  an existing directory; `api.propose` still raises `OutputWriteError`.
- The `Operating System` classifier is narrowed to POSIX: the `msvcrt` lock
  backend and the path-based staging fallback exist but are untested and
  unsupported in this release.
- Package metadata and the README point to the project page at
  https://memkernel.dev/wiki-studio/ (PyPI shows the link from the next release).
- The guarantees are stated as they are. The README, `SECURITY.md`,
  `docs/patch-set-format.md`, `schema/audit-rules.md` and the promoter
  docstrings no longer call promotion "atomic": it is validated, serialised
  against other wiki-studio writers on the same machine, rolled back on
  failure, not crash-safe across files, and uncoordinated readers may
  observe intermediate state. The lock's scope (one machine, one
  filesystem; not distributed; no protection against direct edits; network
  filesystems out of scope) is documented. The fact-preservation check is
  described as a heuristic over citations, identifiers and quantities that
  does not detect a change of meaning; the stale-source check as verifying
  that a cited path exists, not that the recorded revision is current.
- The enforced coverage gate is 92 percent (`--cov-fail-under=92` in CI and
  `CLAUDE.md`), matching the level the suite holds, instead of 80.
- README banner pinned to the `v0.6.0` tag. The memkernel arm
  (`docs/agent-arm/`) stays pinned at `wiki-studio==0.4.1` with its note:
  the arm was checked against the 0.4.1 wheel and its frozen run is kept as
  measured.

### Security

- Containment escapes in `promote`, `lint` and `find`. Credit: the
  independent code review of 23 October 2026 (revision 3), which reported
  and reproduced each escape on `main` at 41cfe54 and was adopted with the
  owner's product proposal of the same date
  (`docs/proposals/2026-10-23-product-proposal.md`). A symlinked page
  inside the wiki was staged and written
  through to its target; a page could link to an absolute path or a path
  outside the project and lint accepted it; an `index.md` entry pointing
  outside the wiki was followed by `find` and `query`; a `preview` pointer
  or an unreferenced symlink under `preview/` or `.ingest-snapshot/` could
  make the digest or the curator delta read a file outside the proposal
  directory. Every read and write surface now passes the containment check
  described under Added. Present since 0.1.0 (`find` since 0.4.0).
- A fabricated citation was accepted by `query`: a fragment that did not
  occur in the cited page passed the check, and so did a non-empty answer
  with no citation at all. Same reporter. See citation evidence under
  Added. Present since 0.1.0.
- Found on the 0.6.0 build itself, before release, by the code review of
  PR #41 (five rounds), and fixed in the same release: a proposal was
  published in pieces (files, then snapshot, then audit record) with the
  lock released in between, so a concurrent `promote` could archive a
  half-published proposal; the ingest-log append followed a symlinked
  `.audit/` or `ingest-log.md` and could report a short write as success;
  a symlinked `proposals/.applied` received the archive and the source
  proposal was removed; a receipt's tracked paths were joined to the wiki
  directory and read during recovery without containment; ingest's
  candidate pages, `index.md` and `log.md` were read through symlinks into
  the model prompt; a directory `fsync` failure (`EIO`, `ENOSPC`) was
  swallowed and the promotion continued; the legacy single-source proposal
  was written through a pre-existing symlink and a failed publication could
  delete or overwrite an earlier proposal at the same deterministic name.
  See Changed for the behaviour each fix introduces.

### Upgrade notes

Stated per operation. The patch-set format and the library API are
supersets of 0.5.0; what changes is what `promote` accepts.

- `create` edits from proposals written before 0.6.0 promote unchanged,
  unless the target page now exists (exit 9, as `create` of an existing
  page always was at validation time; now also checked under the lock).
- `append-index` and `append-log` edits from older proposals promote
  unchanged; the lines land on the current content.
- `update` edits from older proposals carry no `base_sha256` and are refused
  (exit 9) with the two remedies named. Either regenerate the proposal from
  a fresh `wiki-studio read <path> --json` (or `api.read_page`) so the edit
  records the page it was drafted from, or pass `--allow-unguarded-updates`
  (`api.promote(allow_unguarded_updates=True)`). That option is
  compatibility mode with incomplete conflict protection: a stale draft can
  overwrite a newer page, and the paths are recorded as `unguarded_paths` in
  the receipt and in `PromoteResult`.
- `ingest` records `base_sha256` for an `update` to a page the prompt showed
  the model (the hash of the exact bytes it placed there); an `update` to a
  page the prompt did not show is unguarded. A
  `propose --from` draft needs `<draft>/.base.json` for each replaced page;
  `propose` never fills it from the live page. An `api.propose` caller
  passes `PageEdit.base_sha256` itself.
- Pages that link to a file outside the project root (or through a symlink)
  now fail `lint`, and so `promote`. Add `--source-root PATH` or
  `WIKI_STUDIO_SOURCE_ROOTS` for directories outside the root that pages
  may legitimately reference; `../` targets inside the root need nothing.
- `lint_wiki` callers that pass only a wiki directory are unchanged; the
  new `root` and `source_roots` parameters default to the git toplevel
  containing the wiki, else the wiki itself.
- A proposal directory with a leftover `receipt.json` from an interrupted
  promotion is resolved, not re-applied; the refusal reasons and the manual
  remedy are in `docs/patch-set-format.md`. Add
  `.<wiki-dir-name>.wiki-studio.lock` (beside the wiki) to `.gitignore`.
- Consumers that recompute the ingest-log `proposal_hash` must pick the
  recipe by the record's `hash_recipe` key (`schema/audit-rules.md`).
- Windows is no longer in the `Operating System` classifier; see Changed.

### Limitations

- The lock serialises wiki-studio writers on one machine and one
  filesystem. It is not distributed, does not cover direct edits of wiki
  files by other tools, and network filesystems are out of scope.
- A promotion is not crash-safe across files. A process killed inside the
  commit can leave some files written and others not; the receipt protocol
  recovers from a failure between its steps (before the commit, between the
  commit and the archive, during the archive) and not from a crash inside
  the commit itself. Recovery needs a filesystem with stable inode identity.
- memkernel's wiki bridge takes a whole-wiki snapshot around its lifecycle
  and rolls the wiki back to it on failure. That outer rollback can still
  undo another writer's committed changes until memkernel holds the same
  lock across its lifecycle or removes that workaround. Mixed-writer safety
  across the memkernel stack is therefore not claimed by this release; it is
  claimed only when both halves ship, after the combined integration gate
  (bridge compatibility of creates and appends through `api.propose`,
  receipt and `.applied/` layout, lock coordination) that is the first item
  of Release B in `docs/roadmap.md`.

## [0.5.0] — 2026-10-20

Plain technical English for wiki pages (closes #28): writing rules in the
prompts, a glossary term lock, advisory prose checks and fact-preservation
warnings on updates. Exit codes are unchanged; the patch-set format and the
page schema gain one optional key each; `promote` is never blocked by the new
findings.

### Added

- Writing rules for wiki prose (issue #28). `schema/ingest-rules.md` gains a
  `## Writing rules` section: one fact per sentence, at most 25 words per
  sentence (20 in numbered steps), one instruction per step, active voice, no
  semicolons, the glossary term for each concept, and a first `## Summary`
  sentence that states the main claim. A preserve list keeps identifiers,
  paths, numbers, `path:` citations and the words "if", "unless" and
  "not verified", and tells the model to split long sentences, not cut them.
  The ingest, multi-page ingest and query prompts already load
  `ingest-rules.md`, so all three now carry the rules. `page-types.md`,
  `WIKI_MAINTAINER.md` and `lint-rules.md` point to the section.
- Optional `avoid:` key on glossary pages (page schema addition, issue #28).
  A per-file glossary page may carry `avoid: alignment check, origin check`,
  and a `glossary/index.md` entry may carry an `Avoid: …` line as the first
  line after its `### <term>` heading. The value is one line of
  comma-separated terms, unquoted or double-quoted; a term cannot contain a
  comma, `"` or `\`. Any other form is reported by `lint --health` as the new
  `avoid-format` finding and contributes no terms. A per-file glossary page's
  avoid terms count as mentions of that page in the missing-cross-links
  check. Existing pages stay valid. Decision record:
  `docs/adr/0001-glossary-avoid-key.md`.
- `wiki-studio lint --prose` (issue #28): advisory prose checks for sentence
  length, semicolons, filler phrases, `## Summary` and `## Key ideas` length,
  and the glossary term lock, which reports each avoid term used on a
  non-glossary page with its canonical term. Code, tables, quotes and HTML
  comments are skipped. Findings go to stderr as `path:line [check] message`;
  the exit code is 0, or 1 under `--strict`. `--paths` limits the pages
  scanned; the term lock still reads the whole glossary. `api.lint` gains
  `prose: bool = False` and `LintResult.prose`.
- Fact-preservation warnings on updates (issue #28). When `ingest`,
  `query --file-back` or `propose` writes an `update` edit whose page exists,
  the citations (`sources[].path`, `path:line`), backticked identifiers and
  numbers with a unit that the new content drops are recorded as
  `edits[].fact_warnings` in `plan.json` (an optional key, documented in
  `docs/patch-set-format.md`) and printed to stderr as
  `fact-check: <path>: N item(s) removed`. `propose --promote` prints them
  before it applies the patch-set. The warnings are advisory: no exit code
  changes and `promote` ignores the key. A number keeps its minus sign and a
  fraction without a leading zero (`.5 s`) is read as `0.5 s`. When the live
  page cannot be read or decoded, `edits[].fact_check_error` records why,
  the CLI prints `fact-check: <path>: not compared (<reason>)` and the
  proposal is still written.

### Changed

- Whole-word slug matching in the missing-cross-links check. A slug used to
  count as mentioned when it appeared anywhere as a substring, so `lint`
  matched `linter` and `lint-rules`. Letters, digits, `_` and `-` now count
  as word characters on both sides, and a slug written with spaces matches
  only within one paragraph. This removes false `missing-cross-link`
  findings, which can change the result of `lint --health --strict`.

### Upgrade notes

- A wiki with its own `schema/ingest-rules.md` overrides the packaged copy, so
  its prompts do not get the writing rules. Merge the `## Writing rules`
  section from the packaged `src/wiki_studio/schema/ingest-rules.md` into the
  local copy.

## [0.4.1] — 2026-10-17

Fixes only. The one addition is `propose --allow-out-of-repo` (#24); exit codes,
the patch-set format and the page schema are unchanged.

### Fixed

- `promote` keeps its all-or-nothing guarantee when a write into the wiki fails
  (issue #21). The file being written when the error hit was never restored,
  because a target counted as written only after its write returned, so a new
  page stayed half-written and an existing `index.md` or `log.md` stayed
  truncated. Rollback ran only for `OSError`, so any other exception (an
  encoding error, `KeyboardInterrupt`) left every earlier write in place. And
  rollback rewrote a page from its decoded text, which turned CRLF line endings
  into LF. Each target is now recorded before it is written, rollback restores
  each file's exact original bytes and removes directories the commit created,
  and it runs on any exception: an
  `Exception` still exits 10, while `KeyboardInterrupt` and `SystemExit` are
  re-raised after the rollback. Present since 0.1.0.
- Two edits that spell the same file differently (`index.md` and
  `./index.md`) no longer share a preview file (issue #23). The #18 fix counted
  edits per raw path string, so the second append overwrote the first and
  promote rejected the first page as an orphan. Previews are now allocated by
  normalised path; `./index.md` is still accepted. Affected 0.4.0.
- `propose --from DIR --promote` works with a proposals directory outside the
  root (issue #24). It wrote the proposal and then exited 7, telling the user to
  pass `--allow-out-of-repo`, which `propose` did not accept. `propose` now
  takes `--allow-out-of-repo` and forwards it to the promote step; without it
  the refusal is unchanged. Affected 0.4.0.

### Changed

- README banner pinned to the `v0.4.1` tag; the memkernel arm (`docs/agent-arm/`)
  and the consumer install step pin `wiki-studio==0.4.1`.

## [0.4.0] — 2026-10-16

What an agent needs to use the wiki from a shell with no model backend, and a
ready arm for memkernel's lifecycle suite (issue #10, layer 2).

### Added

- `wiki-studio init` / `api.init`: create the wiki directory with a minimal
  `index.md` and `log.md` when absent (promote needs both); never overwrites.
  Lives in the promoter, which stays the only module that writes into the wiki.
- `wiki-studio propose --from DIR [--promote]` / `api.edits_from_dir`: pages an
  agent wrote, laid out like the wiki, become a validated patch-set (`create`,
  or `update` when the page exists); `DIR/index.md` and `DIR/log.md` hold the
  lines to append and are refused if they carry frontmatter. `--promote`
  applies it at once. No backend.
- `wiki-studio find "<question>"` / `api.find`, `FindResult`, `FoundPage`: the
  pages `query` would load, without a model and without writing the query log.
- `docs/agent-arm/`: a `wiki_studio` arm for memkernel's
  `eval/lifecycle-suite/` (config in its format, an instruction within 5
  percent of memkernel's block length, the list of memkernel changes needed).
  Adopting and running it happens in memkernel.

### Fixed

- Several `append-index` or `append-log` edits to the same file in one
  patch-set are all applied, in order (issue #18). The patch-set writer gave
  every edit the preview file `preview/<path>`, so a second edit to the same
  path overwrote the first and only the last line survived; promote then
  rejected the earlier pages as orphans. Each edit now has its own preview
  file (`preview/<path>`, then `preview/<path>.2`, `.3`, ...), which `plan.json`
  already points at. This affected `ingest`, `api.propose` and the new
  `propose --from` with a multi-line `index.md` or `log.md` since 0.1.0. The
  workaround of joining lines into one edit keeps working.
- `promote` no longer leaves a proposal behind when the archive already holds
  one with the same name: it is archived next to it as `<name>-2`, `-3`, ...
  (as `.audit/proposals/` already did), and the CLI no longer prints
  "archived to" for a move that did not happen. Old behaviour, reachable once
  `propose --from` made repeated same-day recordings routine.

### Changed

- README banner pinned to the `v0.4.0` tag.
- `propose --from` names a proposal `<date>-<HHMMSS>-<dir-name>`, with a
  numeric suffix if that name is taken, so repeated recordings never collide.
- `find` on a wiki without `index.md` exits 5 and points at `init`.

## [0.3.1] — 2026-10-16

### Fixed

- Multi-page ingest no longer leaves the model to guess how `index.md` and
  `log.md` change (issue #15). In run 2 of the navigation evaluation, three of
  ten documents were rejected because the model returned `index.md` as a full
  page edit (`page_type: index`, no sources) instead of an `append-index`
  line. The prompt now says that the root `index.md` changes only through a
  one-line `append-index` edit and `log.md` only through a one-line
  `append-log` edit, never as a full page and never with frontmatter; that a
  `<dir>/index.md` which is itself a content page (`glossary/index.md`) is
  edited with `create` or `update`; and that `create` and `update` are only
  for content pages; the response schema's `action` and
  `new_content` carry the same rule. The validator is unchanged: a full-page
  index edit is still a contract violation (exit 4). Run 2 is kept as
  measured on 0.3.0.

### Added

- `py.typed`: the package declares its type hints (PEP 561), so type
  checkers in consuming projects (memkernel) read them without a per-package
  override.

### Changed

- The README banner points at the image at this release's tag, so the PyPI
  page shows it (0.3.0's page cannot; PyPI descriptions are frozen per
  version) and stays intact if the file later moves.

## [0.3.0] — 2026-10-16

The evidence release: the first measured numbers about the tool, with the
caveats they need (issue #10, mirror of memkernel #17).

### Added

- `eval/navigation/`: a frozen corpus (memkernel's documentation at tag
  `v0.4.0`, attributed in NOTICE), a question set committed before any
  ingest ran, a wiki the tool produced from the corpus once through its own
  gate, gold pages assigned afterwards with a written reason each, and
  `run.py`, a stdlib script reporting ingest coverage, navigation hit rate at
  1 and at 5, and words loaded by `query` against a written-down grep rule.
  `tests/test_navigation_eval.py` asserts the script reproduces the committed
  `results.json` and that the fixture is the preregistered one.
- README "Evidence" section with run 1's numbers and caveats, and run 2's
  next to them: `eval/navigation/run2/` is a second measurement on the 0.3.0
  code under a revised protocol (`eval/navigation/run2_protocol.py`: Claude
  hooks isolated and verified by a recorded probe before any attempt, commit,
  versions, model and settings pinned, one attempt per document), with the
  same questions, corpus and stop list used in place. Run 1 is unchanged.
- `wiki-studio info`: prints the resolved layout (default or custom; root,
  wiki and proposals directories with their source, flag, variable or
  default, and whether they exist; logs; which schema copy applies), or the
  same as JSON with `--json`. Read-only, exit 0. `--version` is unchanged.

### Fixed

- Ingest at a custom wiki location (issue #11). The prompt shows wiki files
  under `<wiki-dir>/…` headings but never said that edit paths are relative
  to the wiki directory; with a one-word directory name the model copied the
  prefix and eight of ten ingests in the navigation evaluation's run 1 failed
  validation. The multi-page response instructions and the response schema
  now state the rule, and the exact configured prefix is removed once before
  the unchanged validators run, unless the path already has a valid
  wiki-relative shape (a wiki directory named `concepts` keeps
  `concepts/x.md`). Run 1's numbers were measured on 0.2.0 and are kept as
  measured.

### Changed

- `ingest --help` no longer says multi-page ingest "lands in Phase 1" or that
  `--legacy-single-source` is required; multi-page has been the default since
  0.1.0. Help text only.

### Not built

- The mutation suite for the promote gate (spec US4) is dropped for this
  release under its own condition: run 1 archived a single patch-set, too few
  to generate a corpus from, and a hand-written one would duplicate the unit
  tests.

### Known issues

- Run 1 of the navigation evaluation was measured on 0.2.0, before the
  issue #11 fix above, and promoted one document in ten; it is kept as
  measured. Run 2, on the fixed code, promoted seven.
- In run 2 the three documents that did not promote were rejected by the
  per-edit validator, correctly: the model answered with `index.md` as a full
  page edit (`frontmatter page_type 'index' is not promotable for
  create/update`; `'sources:' must be a non-empty list`) instead of an
  `append-index` line. The validator did its job; the gap is in the prompt,
  which tells the model to "add a link from the appropriate section of
  index.md" without naming the action. To be filed and fixed in a later
  release; run 2 is kept as measured.
- The `claude` text-mode backend exposes no token counts, so ingest cost is
  reported as wall time only. In run 1 a Claude Code Stop hook ran this
  repository's test suite inside each backend call with the fixture's paths
  inherited, which inflated wall time and added test records to the fixture's
  audit and query logs; everything is preserved and the manifest marks the
  run `requires_review` (`eval/navigation/ingest-notes.md`).

## [0.2.0] — 2026-10-15

The memkernel release: the two contracts memkernel 0.5's `memkernel[wiki]`
extra builds against, and a recipe fix (issue #7).

### Added

- `wiki_studio.api.propose(edits, paths, *, name, source="", rationale="", backend="api")`:
  a library caller hands a list of `PageEdit`s to the package and gets back a
  patch-set directory under the proposals dir that `api.promote` applies
  through the usual gate. The edits are validated first with the checks
  `ingest` and `promote` already run; an invalid list, an invalid `name` or an
  existing directory writes nothing. `propose` never touches the wiki or the
  ingest log.
- `PageEdit`, `PageAction` and `WikiPatchSet` are re-exported from
  `wiki_studio.api` and, together with the `api` functions, the result
  dataclasses and the patch-set directory format, declared public under
  semantic versioning (`api.__all__` lists the surface).
- `docs/patch-set-format.md`: the on-disk patch-set format (`plan.json`,
  `preview/`, `.ingest-snapshot/`) and what `promote` does with it.
- `wiki_studio.schema`: the page schema as code. `PAGE_TYPES: dict[str, PageTypeSpec]`
  (`directory`, `required_sections`, `promotable`, `sources_required`) for the
  ten page types of `page-types.md`, plus the derived `VALID_PAGE_TYPES`,
  `PAGE_TYPE_DIRS`, `PROMOTABLE_PAGE_TYPES`, `SOURCELESS_PAGE_TYPES` and
  `REQUIRED_KEYS`. A test parses `page-types.md` and fails when the two
  disagree.

### Changed

- `wiki_studio/schema/` is now a package (it gained `__init__.py`); the six
  markdown documents stay there and are loaded as before. `lint.VALID_PAGE_TYPES`,
  `lint.PAGE_TYPE_DIRS` and `lint.REQUIRED_KEYS` are re-exports of the schema
  module; the linter, the prompt composer, the edit validator and the audit
  record builder read the schema module instead of their own copies of the
  page-type tables. Lint and validation messages are unchanged.
- For consumers probing for the module: on 0.1.0 `import wiki_studio.schema`
  succeeds as an empty namespace package; test for `wiki_studio.schema.PAGE_TYPES`.

### Fixed

- `docs/consumers.md`: the memkernel recipe ran `memkernel wiki_export`, which
  is not a shell command (`wiki_export` is memkernel's MCP tool). The recipe
  now shows the library call and the propose → promote flow a memkernel ≥ 0.5
  bridge uses.

## [0.1.0] — 2026-10-12

The extraction release. The maintainer that lived in
`code-copilot-team/scripts/wiki_ingest` becomes the `wiki_studio` package with
the `wiki-studio` console script. Behaviour, verbs, flags and exit codes are
unchanged; the paths are decoupled.

### Moved

- Every module of `code-copilot-team/scripts/wiki_ingest/` at commit
  `df2c29212e3bed8b547f47bf7976105a6a4678c0` is now `src/wiki_studio/`:
  `__main__.py` became `cli.py` (a two-line `__main__.py` remains for
  `python -m wiki_studio`); the other modules keep their names, including the
  `backends/` package with `copilot_cli.py`, `json_extract.py` and `test.py`.
- The six schema documents from `code-copilot-team/knowledge/wiki/schema/`
  ship as package data under `wiki_studio/schema/`.
- The 240 tests moved to `tests/` and pass in-process (see "Tests" below).

### Added

- `wiki_studio.paths.WikiPaths`: every location (`root`, `wiki_dir`,
  `proposals_dir`, `query_log`, `audit_log`, `schema_dir`) resolved once
  from the global options `--root`, `--wiki-dir`, `--proposals-dir`, then
  `WIKI_STUDIO_ROOT`, `WIKI_STUDIO_WIKI_DIR`, `WIKI_STUDIO_PROPOSALS_DIR`, then the
  defaults (git toplevel of the current directory; `knowledge/wiki`;
  `doc_internal/proposals`). The defaults reproduce the original layout
  byte for byte. The options are accepted before or after the verb.
- `wiki_studio.lint`: the six structural checks of `lint-wiki.sh` in Python,
  with the same messages; `lint` and `promote` run it in-process.
- `wiki_studio.api`: `ingest`, `promote`, `query`, `lint`, `audit_flush` taking
  a `WikiPaths` and returning typed results; `cli.py` is a thin parser over
  them and maps exceptions to exit codes in one place.
- `wiki_studio.errors.PathOutsideRootError` (exit 7) so the library can report
  the confinement refusal the CLI always had.
- `WIKI_STUDIO_BACKEND` names the default backend; `WIKI_STUDIO_ENABLE_PI=1` adds
  `pi` to the auto-detect order.
- `wiki-studio --version`.
- A fixture wiki (`tests/fixtures/wiki/`) with one page of every page type
  and three draft pages in the shape memkernel 0.3's `WikiExporter`
  writes; the suite asserts it lints clean, which pins the schema
  contract between the two packages.
- `docs/consumers.md` with the recipes for code-copilot-team, memkernel and
  document-assistant; CI on Python 3.11, 3.12 and 3.13; a PyPI release
  workflow using trusted publishing.

### Changed

- The distribution, console script and repository are named `wiki-studio`
  (import `wiki_studio`, variables `WIKI_STUDIO_*`). The bundle's earlier
  working names were `aiwiki` (`ai-wiki` is taken on PyPI) and `wikiforge`
  (PyPI rejects it as too similar to the existing `wiki-forge`). The GitHub
  repository was renamed to `gosha70/wiki-studio` on 2026-10-13.
- `load_schema_files` prefers `<wiki-dir>/schema/` when that directory
  exists and otherwise reads the packaged documents.
- The root is no longer derived from the package's own location (which is
  meaningless once installed) but from the working directory's git
  toplevel.
- The `pi` backend no longer reads `shared/capabilities/pi.yaml`;
  `--backend pi` works as before, auto-detection needs `WIKI_STUDIO_ENABLE_PI=1`.
- Rendered prompts label wiki pages with the root-relative wiki directory
  (`knowledge/wiki/...` by default) or the directory name when the wiki is
  outside the root.
- `health_lint.lint_health(paths, only=...)`: the first parameter is a
  `WikiPaths`; the page filter formerly called `paths` is now `only`.
- `audit_flush.flush` is a printing wrapper around the new `flush_state`.
- The CLI help text mentions the new wrapper name and the configurable
  directories instead of the old script paths; wording of error prefixes
  on stderr is unchanged.

### Deprecated

- `WIKI_INGEST_BACKEND`: still honoured, prints a one-line warning on
  stderr; use `WIKI_STUDIO_BACKEND`.

### Removed

- The bash structural linter is not shipped; `lint` no longer exits 2 when
  it is missing (it cannot be).
- The `code-copilot-team` capability-file lookup and the `PYTHONPATH`
  wrapper scripts (replaced by the console script; see
  `docs/consumers.md` for the two `exec` lines).

### Tests

357 tests (240 moved, 117 added). Moved tests that were renamed or
re-homed:

- `tests/test_e2e.py::TestE2EBashEntrypoint::test_bash_entrypoint_runs_test_backend`
  is now `TestE2EModuleEntryPoint::test_python_m_wiki_studio_help_lists_verbs`,
  the one subprocess test (`python -m wiki-studio --help`); every other CLI test
  calls `wiki_studio.cli.main(argv)` in-process inside a temporary layout.
- `tests/test_e2e.py::TestE2ESingleWriterInvariant::test_only_promoter_writes_to_knowledge_wiki`
  is now `test_only_promoter_writes_to_wiki_dir` and keys on `wiki_dir`.
- `tests/test_audit.py::TestLintWikiShellAuditExclusion` (two tests of the
  bash linter) is now `tests/test_lint.py::TestAuditExclusion`.
- `tests/test_pi_wiki_backend.py::test_capability_reader_reflects_the_real_pi_yaml`
  is now `test_pi_auto_detect_is_gated_by_environment_flag`; the patched
  symbol `_pi_capability_enabled` is `_pi_enabled`.
- `tests/test_copilot_cli.py` reads `WIKI_STUDIO_BACKEND`; the deprecated alias
  has its own tests in `TestBackendEnvironmentVariables`.
- `tests/test_prompt.py` and `tests/test_ingestor_with_test_backend.py`
  build a temporary layout instead of locating the repository.

New modules: `test_cli_contract.py`, `test_paths.py`, `test_lint.py`,
`test_package_boundaries.py`, `test_api.py`, `test_fixture_wiki.py`.

### Known issues

Pre-existing behaviour of the moved code, flagged in review and recorded
for 0.2 rather than changed in the extraction release:

- `audit_flush` counts data lines after a fixed two-line preamble; a
  working log without the marker is rejected as malformed before the
  count is used, so the count cannot be acted on, but the helper does not
  verify the marker itself.
- `audit_flush` treats any `git show HEAD:<log>` failure other than
  "not a git repository" as "file absent at HEAD".
- Multi-page `ingest --dry-run` is not dry: the backend drafts every page
  and the patch-set directory is written; only the audit record is marked
  (`proposal_hash` null). A dry-run signal in the prompt contract that the
  backends honour is planned for 0.2.
- The legacy single-source ingest records the proposals directory, not the
  proposal file, as `proposal_dir`, hashes an empty payload, and leaves an
  empty `.ingest-snapshot/` next to the file. This is the v1 shim's
  original behaviour; consumers parsing the log would see the change, so
  it is kept for 0.1.0.
- The legacy single-source ingest passes the dry-run intent to the prompt
  through the `WIKI_INGEST_TASK` environment variable; the multi-page path
  does not use it.
- `build_log_record` records a source inside the root as repo-relative
  even with `--allow-out-of-repo` (the flag only matters for sources
  outside the root).
- `append_ingest_log` rewrites the file rather than renaming a temp file;
  a torn write is detected and refused by `audit-flush`.
- The contradiction check assumes a backend returns a dict; a backend that
  returns a non-string, non-dict value would raise inside the health pass.
- The cross-link heuristic strips frontmatter by searching for the first
  `\n---` after the opening marker.
- The legacy argv shim (`python -m wiki_studio <source>` without a verb) treats
  the value of a flag other than the three global options as a positional
  when deciding whether a verb is present; the documented shapes work.

[Unreleased]: https://github.com/gosha70/wiki-studio/compare/v0.7.0...HEAD
[0.7.0]: https://github.com/gosha70/wiki-studio/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/gosha70/wiki-studio/compare/v0.5.0...v0.6.0
[0.1.0]: https://github.com/gosha70/wiki-studio/releases/tag/v0.1.0
