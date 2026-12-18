---
pitch_id: 154-harness-guidance-pages
title: "Issue 154: turn an accepted Harness² edit into a reviewable skill or tool-guidance page: a versioned input record defined here until the epic's patch schema exists, a model-free render into an existing page type, a proposal that is never promoted, and rollback through the existing promote and approve gate"
appetite: 4w
bet_status: shipped
cycle: "15"
circuit_breaker: "Core is S1 (the input record and its contract, reviewed by the owner before any code), S2 (the render and the proposal, as a library function), S4 (the tests: generation, lint failure, approval, rollback) and S5 (the guide with the rollback procedure, CHANGELOG [Unreleased]). Cut order for the extras, first to last, each with its trigger: (1) any time after the merge is in sight: S6, the owner texts, which the main session can write after the merge; (2) end of week 2, if S3 has not started: the CLI option and the info advertisement are dropped, the function ships as a library function documented in the guide and CHANGELOG, and a follow-up issue carries the CLI option; (3) end of week 2, if S2 is not over the hill (the record reader, the render and the create path passing): the up-to-date check and the already-proposed check are cut, a rerun on the same record fails with propose's existing exit 6, and the guide says so; (4) end of week 3, if S2 and S4 are not downhill: the render is shelved, S1's record contract and S5's rollback procedure merge with tests on the existing propose --from path, issue 154 stays open and is named without a closing keyword, and a follow-up issue carries the render. Never, to save time or otherwise: promote or approve from the new path, or accept --promote with it; a model or backend on the path; a new page type, frontmatter key or schema version; a new exit code; an MCP tool; a delete action; a runtime dependency; a write into the wiki outside promoter.py; a release; a write in another repository; designing the epic's patch schema."
shaped_by: "pitch-shaper (Claude Code) for gosha70"
shaped_date: 2026-12-12
---

<!-- Shape-Up pitch. Origin: https://github.com/gosha70/wiki-studio/issues/154 (open, owner-written 2026-11-27) and the owner's comment of 2026-11-27 that it supports the epic gosha70/code-copilot-team#552 (open). This pitch shapes the wiki-studio side only; it does not replace the issue. -->

# Pitch: Issue 154: skill and tool-guidance pages from accepted Harness² edits

## Problem

The Harness² epic (gosha70/code-copilot-team#552) lets an agent loop edit
its own harness: prompts, guardrails, skills, tool guidance, scripts. An
edit is accepted only after it is probed against a baseline and a contrast
report shows it helps. wiki-studio is the epic's "Skills / tool guidance"
component: it holds the human-readable page for each skill and tool.

Today nothing connects the two. When an edit is accepted, the matching
guidance page is either edited by hand or left as it was. A page left as it
was now describes a harness that no longer exists. Neither path leaves a
link from the page to the edit, the task or the evidence, and neither gives
a reviewer a diff to check or a clean way back if the edit is reverted.

Issue 154 asks for a workflow: receive an accepted edit and its evidence,
generate or update the page, lint it, open a reviewable change with links to
the evidence, publish and version it on approval, and keep what a rollback
needs. Human review before publish is the default; auto-publish and a new
ingest or query path are out of scope.

The central risk: the input does not exist yet. The epic's Phase 0 (not
started) is meant to define a shared "harness patch schema" in rlm-studio,
code-copilot-team and haa. Its workstream issues are still `#TBD`.

## Findings from the code and the evidence

wiki-studio was read at main `ed98394` (2026-12-11). Sibling repositories
were read with read-only git at their local refs, which were not fetched:
memkernel `origin/main` `434a511` (2026-12-11), code-copilot-team `master`
`e960b49`, rlm-studio `master` `b83986f`, haa `origin/main` `eb783cb`.
Issues 154 and gosha70/code-copilot-team#552 were read with `gh`.

1. **No harness patch schema exists anywhere.** A search of
   code-copilot-team, rlm-studio and haa for "harness patch", "Harness²"
   and "contrast report" found nothing. The epic's Phase 0 boxes are all
   unchecked.
2. **One Phase 0 schema does exist: memkernel's lesson.**
   `docs/schemas/lesson-v1.md` (merged in gosha70/memkernel#183 on
   2026-12-11, under memkernel's `[Unreleased]`; the latest tag is
   `v0.9.0`). A lesson records one harness edit that was proposed, tested
   and accepted, rejected or deferred. Its content is the proposed edit.
   Its fields include `component` (the convention lists `skill` and
   `tool_guidance`), `decision` (`accepted` | `rejected` | `deferred`),
   `applicability`, `task_type`, `task_ref`, `evidence` (opaque strings
   such as `contrast:report-12`, never resolved by memkernel),
   `evidence_schemas`, `reviewed_by` and `schema_version: "1"`. It does not
   carry the harness file that was edited, the commit that applied the
   edit, or the full guidance text after the edit. Its evidence references
   cannot be resolved to anything.
3. **A proposed change already exists: the proposal, but it holds full
   pages, not a diff.** `api.propose` (`api.py` 609-722) writes
   `plan.json`, one `preview/<path>` per edit (the full new page) and an
   `.ingest-snapshot/`; nothing shows an update's difference from the live
   page, so the reviewer makes the diff (S5). It validates frontmatter, slug and placement,
   refuses approval keys, and never writes the wiki. An `update` carries
   `base_sha256` from one `read_page` (`api.py` 1042), and `promote`
   applies it only while the live page still has that hash
   (`docs/patch-set-format.md`, `edits[].base_sha256`). An update also
   lists as `fact_warnings` the dropped facts it can recognise (backticked
   names, numbers and paths); a removed plain-prose step gives no
   warning. `propose --from DIR` (`api.edits_from_dir`,
   `api.py` 1113-1166) is the model-free path for pages a host wrote.
   `propose` has `--promote` (`cli.py` 566), which the new path must not
   offer.
4. **Lint runs at promote, and a dry run gives it early.** `propose`
   checks frontmatter and placement only. The structural linter (six checks,
   `lint.py` 5-22, including link resolution and reachability from
   `index.md`) runs on the staged tree inside `promote`, and
   `api.promote(..., dry_run=True)` (`api.py` 770-829) runs it without
   writing. The linter does not check H2 sections, so an extra H2 is legal.
5. **Review and publish already exist, but approval comes after
   publication.** Publication is `promote`; nothing reaches the wiki
   without it. `approve` runs after promote: on a governed wiki (manifest
   `approval_required: true`) a page counts as approved only with an
   approval record for its live sha256, and `approve` refuses a `status:
   draft` page (`promoter.py` 2161). The default policy has every key false
   (`contract.py` 67): a managed wiki needs no approval at all, and
   auto-approval is a separate opt-in (`auto_approve_on_promote`,
   `docs/knowledge-contract.md` "Auto-approval"). So approval is a record
   after publication, not a gate before it; the only pre-publish gate is
   the proposal-to-promote boundary, and `promote`'s `by` is attribution,
   not authentication. `gate_check` (`api.py` 918) checks every landed page
   against its receipt, archive and approval.
6. **Versions are already recorded.** Each promote writes a receipt with
   `pre_sha256` and `post_sha256` for every path it writes
   (`docs/patch-set-format.md`, "Receipts"). It also moves the exact
   captured proposal, previews included, to
   `<proposals>/.applied/<name>/` and writes `.audit/proposals/<name>/`
   into the wiki: `plan.json` verbatim and `proposal.md` with the full new
   content of every edit in a fenced block (`promoter.py` 794-807).
   `.audit/` is tracked in git; `doc_internal/proposals/` is gitignored in
   the default layout (`schema/audit-rules.md` 3-8). So every published
   version is recoverable: exactly from `.applied/` on the machine that
   promoted it, and from git history of the page anywhere.
7. **There is no rollback verb and no delete action.** `PageAction` is
   `create`, `update`, `append-log`, `append-index` (`proposal.py` 80).
   "Rollback" in the code means only the promoter undoing a failed commit
   (`promoter.py` 901-949). A rollback of a published page is therefore an
   `update` back to earlier bytes, through the same gate. The first version
   of a page cannot be deleted; it can only be deprecated (`status:
   deprecated`) or superseded (`superseded_by`).
8. **Evidence links have three legal forms.** `sources:` accepts `path` +
   `sha`, `issue` or `pr` (also cross-repo `owner/repo#n`), and `url` +
   `retrieved`. "Do not invent a ... source kind" (`schema/citation-rules.md`).
   Opaque references such as `contrast:report-12` cannot be a source; they
   can be listed in the body.
9. **Drift is already detected.** When a page cites the edited harness file
   as `path` + `sha`, `findings` reports `source-revision-changed` once that
   file changes after the cited commit, and `source-not-at-revision` when
   the path or commit is gone (`findings.py` 19-24, 90-91;
   `schema/citation-rules.md`). A guidance page that cites its skill file
   is flagged when the skill moves on without it, with no new code.
10. **No page type is named "skill" or "tool guidance".** The types are
    fixed in `schema/__init__.py` (46-85). `workflow` ("How to do X in this
    project", `workflows/<slug>.md`, H2s `When to use this`, `Steps`,
    `Verification`, `Related`) fits both a skill and a tool's guidance. A
    new type changes the published page schema, shared with memkernel's
    exporter and importer and code-copilot-team's wiki: an ADR, a schema
    version bump and a check on memkernel's side (`CLAUDE.md`, conventions;
    ADR-0004 notes memkernel keeps only top-level scalars and `sources:`).
11. **House patterns this follows.** `nightly` is propose-only and never
    promotes or approves (`docs/knowledge-contract.md`, "Nightly"). New
    formats and capabilities are advertised in `info` when they ship, and a
    test checks that each one resolves (`docs/knowledge-contract.md`, "`info`
    keys"). `api.py` changes are additive with defaults. Exit codes are a
    fixed contract.

## Appetite

**4w** (D6). Work content for an LLM executor is about 16-22 hours; the core
(S1, S2, S4, S5) is about 14-19 hours plus the owner's review of the record.
The wall clock goes to that review (before any code), the external review of
the PR (the `reviewed` label gate) and main-session pauses to run the tests
and coverage (auto-build sessions cannot run Python here). 2w would hold the
work content but not a review of the record plus two PR review rounds.

| Scope | Estimate |
|-------|----------|
| S1 The input record and its contract, reviewed before code | 2.5-3.5h (plus the owner's review) |
| S2 The render and the proposal | 5-7h |
| S3 The CLI option and the `info` advertisement | 1.5-2h |
| S4 The tests | 4-5h |
| S5 The guide, the rollback procedure, CHANGELOG | 2.5-3.5h |
| S6 The owner texts | 0.5-1h |

Planned order: week 1, S1 and the owner's review; week 2, S2 and S4
together, tests run at a pause; week 3, S3 and S5, coverage and lint at a
pause, the PR and its review; week 4, review rounds and S6.

## Solution shape

```
accepted edit record (JSON, harness_edit_version: 1)     written by the Harness² host
        │
        ▼
harness_guidance.py (new)                             reuses, never re-derives
  1. read + validate ── version, decision accepted, component skill|tool_guidance,
                        a citable task, citable evidence, the harness file as path + sha
  2. render ─────────── workflows/<slug>.md: frontmatter (sources = harness file,
                        task, citable evidence; last_reviewed = accepted date)
                        + When to use this / Steps / Verification / Related / Evidence
  3. edits ──────────── create (fresh page_id, + append-index, append-log) or guarded
                        update (live page_id kept) ── read_page (base_sha256)
  4. lint ───────────── api.propose into a private staging dir, api.promote(dry_run=True)
                        there; on failure remove staging, exit 9, nothing published
  5. propose ────────── the same edits: api.propose(name = harness-<slug>-<record hash>)
        │
        ▼
proposal directory  ── human: review the diff ── promote (publish; the review gate)
                                                  ── approve (governed; recorded after publish)
                                                     │
                                     receipt, .applied/, .audit/proposals/, approval record
rollback: an `update` back to earlier bytes through the same propose → promote → approve
```

**The input** (D1). A small JSON record that wiki-studio defines and
versions, `harness_edit_version: 1`, written by whatever accepts the edit
(the code-copilot-team loop in the epic's Phase 1). Field names follow
memkernel's lesson where they mean the same thing (`component`, `decision`,
`task_ref`, `evidence`, `evidence_schemas`, `reviewed_by`). It adds what a
page needs and the lesson lacks: the page's `slug` and `title`, the date the
edit was accepted, the full guidance after the edit (`when_to_use`,
`steps`, `verification` as Markdown), an optional `related` list of the
wiki pages to link (each a wiki-relative page path such as
`concepts/x.md`, checked with the promoter's safe-relative-path rule; an
unsafe or non-`.md` entry is refused), a one-paragraph change summary, the
edited harness file as `path` + `sha` (in the wiki's repository or a
configured source root, `--source-root` / `WIKI_STUDIO_SOURCE_ROOTS`, or
`findings` reports `source-not-at-revision` as soon as the page is
published; the guide says so), the task as one citation (`issue`,
`pr` or `url` + `retrieved`), and evidence as citations or opaque
references, with at least one evidence entry citable (`path` + `sha`,
`issue`, `pr` or `url` + `retrieved`), so every page links to its evidence
and not only to its task. One reader function parses it, so when the epic's patch schema
exists, a second reader maps that schema onto the same internal shape; the
render does not change. The record carries the whole guidance, not a diff,
so the page is a function of the record and no prose merge is needed.

**The page** (D2, D3). A model-free, deterministic render into the existing
`workflow` type: no new page type, frontmatter key or schema version, so no
ADR. `status: stable`, because `approve` refuses drafts; the review gate is
the proposal-to-promote boundary (below), not the status. The body has the four required H2s and an
extra `## Evidence` section that lists the change summary, every evidence
reference (opaque ones verbatim, with their schema versions) and the
reviewer the record names. Nothing reads that section, so it is not a
contract. `last_reviewed` is the acceptance date, not today, so the same
record renders the same bytes on any day, except a create's fresh
`page_id`; an update renders identical bytes, except the fresh `page_id`
it adds to a page that had none.

**The proposal.** A `create` with its index and log lines when the page is
new, or an `update` guarded by the live page's `base_sha256` when it exists.
The render sets `page_id` itself instead of `assign_page_ids=True`, in
every case: a create gets a fresh id; an update of a page with a valid
`page_id` keeps it; an update of a page without one (legal: `page_id` is
optional) gets a fresh id, the repair `findings` asks for under
`no-page-id`; an update of a page whose `page_id` is malformed is refused
(exit 4, nothing written), because the linter already fails that page and
choosing its identity is the owner's call. So an update never drops a valid
identity, and a rerun after promotion renders the live bytes exactly ("up
to date"). The proposal name is derived from the slug and a hash of the
record, so a rerun finds its own proposal. Before reporting "already
proposed", the existing proposal is checked against the live wiki: an
update's `base_sha256` must equal the live page's sha256, and a create's
target must still be absent. If not, the proposal is stale (`promote` would
refuse it) and the call is refused with propose's existing exit 6, naming
the folder to remove. It is never deleted automatically, because a curator
may have edited it.

Lint runs before the reviewable change exists. The edits are first proposed
into a staging directory the function creates itself with
`tempfile.mkdtemp` (a `WikiPaths` whose `proposals_dir` is that directory)
and dry-run promoted there with `allow_out_of_repo=True`: the override is
safe here because the directory is the function's own, never a caller's
input. The staging directory is removed after success and after every
handled failure (a `finally`); a process killed in between can leave it in
the system temp directory, and the guide says so. Only when lint passes are
the same edits, byte for byte, proposed into the real proposals directory;
on failure promote's validation error (exit 9) names the violations and
nothing appears there. That lint is point-in-time evidence, as `promote
--dry-run` already is: another writer can change the wiki between the check
and the final propose (for example, remove a `related` target). The pitch
does not lock across the two steps; `promote` re-runs the full lint under
its lock, so such a proposal is refused at publication, never landed. The
spec may choose a different staging mechanism if it keeps these
properties. The new path never promotes or approves.

**Review, publish, version, roll back.** All existing (findings 5-7). A human
reviews the proposal's diff, runs `promote` (lint-gated, receipt, archive)
and, on a governed wiki, `approve`, which records approval after
publication. Rollback (D4) is a documented procedure
on existing verbs: take the earlier version's exact bytes, propose them as a
guarded `update`, then promote and approve as for any change. The first
version is rolled back by an update to `status: deprecated`.

## Scopes

Build order: S1 first and reviewed; S2 and S4 together; S3 after S2's
signature is settled; S5 beside S3; S6 last.

### S1: The input record and its contract, reviewed before code, ~2.5-3.5h plus the owner's review

- `docs/harness-guidance.md` (new), first section "The accepted-edit
  record, version 1": every field with type, required or not, and the
  refusal rule. Records are refused when `decision` is not `accepted`, the
  component is not `skill` or `tool_guidance`, the task has no citable
  form, no evidence entry is citable, a `related` entry is unsafe or not a
  `.md` path, the harness file lacks `path` + `sha`, the slug is malformed, a key is
  unknown, or `harness_edit_version` is not one this package reads.
- A mapping table, field by field, against memkernel's
  `docs/schemas/lesson-v1.md` at the commit read (same, renamed, or not in
  the lesson), and a short note on how a later reader for the epic's patch
  schema would plug in (D1). No other repository is changed.
- Which exit code each refusal uses, from the existing contract only: a
  missing record file is 5, a malformed record 4, a path outside the root
  7, a stale existing proposal 6, a lint failure 9.
- The owner reviews this section before S2's code starts. It doubles as the
  spec for S2 and S4.

### S2: The render and the proposal, ~5-7h

- `src/wiki_studio/harness_guidance.py` (copyright header, type hints, mypy
  clean): the record reader, the render, and the edits. It writes only
  through `api.propose`. No backend import, no lock of its own.
- `api.propose_guidance(record, paths, *, by=None) -> GuidanceResult`
  (name settled in the spec), additive. `record` is a path or a mapping. The
  result carries the state (`proposed`, `already_proposed`, `up_to_date`),
  the proposal path, the page path, the action and any `fact_warnings`.
- Frontmatter: `page_type: workflow`, `slug`, `title`, `status: stable`,
  `last_reviewed` (acceptance date), `sources` (the harness file `path` +
  `sha`, the task, every citable evidence entry). Body: `## When to use
  this`, `## Steps`, `## Verification`, `## Related` (one relative link per
  `related` entry, in record order; with none, the fixed line `- None.`; a
  missing target is left to the linter), `## Evidence`.
- Create: the page with a fresh `page_id`, plus one `append-index` and one
  `append-log` line. Update: one `read_page`, the replacement with that
  `base_sha256` and the `page_id` rule above (keep valid, add when absent,
  refuse malformed), and a log line. `propose` is called without
  `assign_page_ids`. Proposal name
  `harness-<slug>-<12 hex of the record hash>`.
- Lint before publication: the edits are proposed into a `mkdtemp`
  staging directory and dry-run promoted there with `allow_out_of_repo=True`
  (the function's own directory); only on success are the same edits
  proposed into the real proposals directory. The staging directory is
  removed in a `finally`. On lint failure the proposals directory is
  untouched and `PromoteValidationError` (9) names each violation. The
  check is point in time; `promote` re-lints under its lock.
- CHANGELOG `[Unreleased]`, Added: one entry naming the function, that it
  never promotes or approves and calls no model, and that the record format
  is wiki-studio's until the epic's schema exists.

### S3: The CLI option and the `info` advertisement, ~1.5-2h

- `wiki-studio propose --harness-edit FILE` (D5): mutually exclusive with
  `--from`, refused with `--promote` (exit 4, nothing written), prints the
  proposal directory as the first line as `propose` does, and the state on
  stderr. `--name` is not accepted with it, because the name comes from the
  record.
- `info`: `formats.harness_edit: 1` and a `harness-guidance` capability in
  `contract.py` and the contract page's `info` table, with the `info` tests
  updated.
- `CLAUDE.md` Layout: one line for `harness_guidance.py`; in the PR's diff
  for the owner's review.

### S4: The tests, ~4-5h

- `tests/test_harness_guidance.py`, fixtures built with `api.init` (a
  governed manifest) and the real propose, promote and approve path.
- Generation: a new skill page (create, index and log lines, `page_id`,
  sources, the Evidence section); a second accepted record for the same
  slug (guarded update, `fact_warnings` when a removed step carries a
  backticked name, a number or a path); a `tool_guidance` record; a rerun
  (`already_proposed`); a stale proposal (the live page changed, or a
  create's target now exists) refused with exit 6, naming the folder, and
  left in place; a record equal to
  the live page (`up_to_date`).
- Refusals: `rejected` and `deferred` records, an unknown component, no
  citable task, no citable evidence entry, no harness `sha`, an unknown
  key, a newer version, an unsafe or non-`.md` `related` entry, an update
  of a page with a malformed `page_id`; nothing written in each case.
- Lint failure: a record whose `Related` link names a missing page and one
  whose slug collides with another type's page. Exit 9 names the
  violation, and no directory ever appears under the proposals directory.
- Staging: the staging directory is gone after a success and after a lint
  failure; a record with no `related` renders `- None.` and lints clean.
- Identity: create, promote, then the same record again is `up_to_date`
  with `page_id` unchanged; a second accepted record's update keeps the
  live `page_id`; an update of a live page without a `page_id` adds a valid
  fresh one.
- Approval: promote and approve; `review_state` is `approved`, and
  `gate_check` classes the page approved with its receipt and archive.
- Default policy: on a managed wiki (every policy key false), the new path
  leaves the wiki unchanged (no page, no receipt) until a human runs
  `promote`; after promote without `approve`, the page is live and no
  approval is reported.
- Rollback: the S5 procedure from `.applied/` restores the exact earlier
  bytes as a new receipt; a rollback drafted against a page that changed
  since is refused by `base_sha256`; a first version is deprecated.
- Drift: with a git fixture, a later commit to the cited harness file makes
  `findings` report `source-revision-changed` for the page.
- No model: backend resolution patched to fail, as `tests/test_findings.py`
  does. CLI: `--harness-edit` with `--promote` exits 4; with `--from` is
  refused. Coverage stays at or above the gate; run at a main-session
  pause.

### S5: The guide, the rollback procedure and CHANGELOG, ~2.5-3.5h

- `docs/harness-guidance.md` completed: the flow from record to approved
  page; what human review means here: the review gate is the
  proposal-to-promote boundary (the path writes only a proposal, and a
  human reads the diff and runs `promote`). The proposal holds full pages,
  so the guide shows how to see an update's diff: `git diff --no-index
  <live page> <proposal>/preview/<path>` (a create is read whole); S4 runs
  that command on a fixture proposal (it exits 1 when the files differ).
  The review gate is procedural, since
  `promote`'s `by` is attribution, not authentication, and a host that runs
  `promote` itself bypasses it. Approval is a record after publication: a
  governed manifest (`approval_required`) makes `review_state` and
  `gate_check` report a promoted page as unreviewed until it is approved,
  the default policy requires no approval, and `auto_approve_on_promote`
  approves at promote. How drift shows in `findings`. What to do with a
  stale proposal (the refusal names the folder; check it for a curator's
  edits, then remove it and rerun). That the lint
  before the proposal is point in time (`promote` re-lints), and that a
  killed process can leave a staging directory in the system temp
  directory, safe to delete.
- "Versions and rollback": what is recorded per version (finding 6); the
  procedure: find the earlier bytes in `.applied/<name>/preview/<path>` and
  check their sha256 against that receipt's `post_sha256`, or take them from
  git history of the page; `read --json` for the live sha256; a draft
  directory with `.base.json`; `propose --from`; `promote`; `approve`. The
  first version is deprecated, not deleted. Every shown command gets its
  `--help` check; the guide has no `pip install` line, so the
  `quickstart-memkernel` list is unchanged.
- README: one paragraph and a link under the existing feature list.

### S6: The owner texts, ~0.5-1h

- A status comment for issue 154: what merged, that the record is
  wiki-studio's version 1 until the epic's patch schema exists, and whether
  every acceptance criterion is met. The build PR uses a closing keyword for
  issue 154 only if every criterion is met, and otherwise writes "issue 154".
- A short note for gosha70/code-copilot-team#552: the record's link, its
  mapping to memkernel's lesson, and that the patch schema, when it exists,
  gets a reader in wiki-studio. It asks nothing of any other repository's
  code.

## Rabbit holes

- **Designing the epic's patch schema.** The record tempts covering every
  component and every edit shape. *Workaround:* version 1 covers only what a
  skill or tool-guidance page needs. Other components are refused, and the
  epic's schema gets a reader later. The record is wiki-studio's input, not
  a proposal for the shared schema.
- **Merging a diff into prose.** A record that carried only the edit would
  force a model or a text merge to update the page. *Workaround:* the
  record carries the full guidance after the edit; the update replaces the
  page under `base_sha256`, and the reviewer's diff of the live page
  against the proposal's preview (S5) shows what changed; `fact_warnings`
  flags only dropped backticked names, numbers and paths. A curator's later hand edits are replaced by
  the next accepted edit; the guide says so, and the diff shows it.
- **Opaque evidence references.** `contrast:report-12` is not a source kind,
  and a relative Markdown link to an outside file is a lint violation.
  *Workaround:* citable evidence goes in `sources:`, opaque references are
  plain text in `## Evidence`, and a record without a citable task and at
  least one citable evidence entry is refused.
- **Rollback from the fenced `proposal.md`.** Parsing page bytes back out of
  the audit render breaks on a page that contains its own code fences.
  *Workaround:* the procedure uses `.applied/` bytes checked against the
  receipt, or git history, never the render.
- **A rollback verb.** Finding versions, choosing one, and handling the
  first version grow into a feature. *Workaround:* D4's decision is the
  documented procedure on existing verbs, with a test.
- **Python in auto-build sessions.** Tests, coverage and ruff run only at
  main-session pauses here. *Workaround:* plan the pauses after S4 and S5.

## No-gos

- No promote or approve from the new path, and no `--promote` with
  `--harness-edit` (the issue's "no auto-publish").
- No model or backend on the path (D2).
- No new page type, frontmatter key or schema version, so no ADR (D3).
- No new exit code; refusals reuse 4, 5, 6, 7 and 9.
- No MCP tool; the adapter's tool list is unchanged.
- No delete action and no change to `PageAction`.
- No rollback verb (D4).
- No change to ingest, query or find.
- No runtime dependency; no import of memkernel.
- No write in code-copilot-team, memkernel, rlm-studio or haa, and no
  design of the epic's patch, trace or experience schemas.
- No release; the work merges under `[Unreleased]`, and a release is a
  separate step on the owner's explicit word. The record is provisional and
  is not released until a real accepted edit has used it.
- `reviewed_by` is a claim the record makes, shown in `## Evidence`; it is
  never an approval of the page and never writes an approval record.

## Circuit breaker

Core is S1 (reviewed before code), S2, S4 and S5: the record, the render and
the proposal, the tests the issue names, and the guide with the rollback
procedure. The extras are cut in this order, each on its trigger:

1. **S6**, any time: the main session writes the owner texts after the
   merge.
2. **S3, the CLI option and the `info` advertisement**, end of week 2 if S3
   has not started: the function ships as a library function, and a
   follow-up issue carries the CLI option.
3. **The up-to-date and already-proposed checks**, end of week 2 if S2 is
   not over the hill (the reader, the render and the create path passing):
   a rerun fails with `propose`'s existing exit 6, and the guide says so.
4. **The render itself**, end of week 3 if S2 and S4 are not downhill:
   shelved. S1's record contract and S5's rollback procedure merge with
   tests on the existing `propose --from` path; issue 154 stays open and is
   named without a closing keyword; a follow-up issue carries the render.

"Exhausted" means review rounds as much as work: with open review findings
at the end of week 4, what is reviewed merges and the rest waits.

## Open decisions

The owner decided D1-D6 on 2026-12-13, each on the default the pitch was
shaped on; each `decided:` line below names that choice (owner, 2026-12-13).

- D1: What input to accept before the epic's patch schema exists — decided:
  **a JSON record that wiki-studio defines and versions
  (`harness_edit_version: 1`), with memkernel lesson field names where the
  meaning is the same, plus the slug, title, acceptance date, full guidance
  text, harness file `path` + `sha`, and a citable task; one reader, so the
  epic's schema gets a second reader later** — alternatives: (a) memkernel's
  lesson-v1 object as it is, with the missing fields in a sidecar (couples
  the input to memkernel's unreleased schema, and its evidence cannot be
  cited); (b) no new format: the host drafts the page and runs `propose
  --from`, and wiki-studio ships only the guide, the rollback procedure and
  tests (about 2w, but nothing enforces the evidence links); (c) wait for
  the epic's Phase 0 schema and shelve the pitch — why it matters: it is the
  one input contract the build depends on, and every other repository in the
  epic will write to it.
- D2: How the page is generated — decided: **model-free, deterministic
  render from the record** — alternatives: an explicit `--backend` draft as
  `nightly` does (better prose from a short edit, but a prompt, bounds and
  output checks to build and test); the host drafts and wiki-studio only
  validates (option D1(b)) — why it matters: a model on the path roughly
  doubles S2 and makes the page depend on a backend at review time.
- D3: The page type — decided: **the existing `workflow` type for both
  skills and tool guidance, `workflows/<slug>.md`, no ADR** — alternatives:
  new `skill` and `tool-guidance` types (schema version 3, an ADR, and a
  check that memkernel's exporter and importer accept them); `playbook` for
  tool guidance — why it matters: a new type changes the contract shared
  with memkernel and code-copilot-team and does not fit in 4w with the rest.
- D4: What rollback means — decided: **a documented procedure on existing
  verbs (earlier bytes from `.applied/` checked against the receipt, or from
  git history; a guarded `update` through propose, promote and approve; the
  first version deprecated), with a test** — alternatives: a helper,
  `api.propose_rollback(path, to=<archive name>)` (about 3h more, one more
  public name); a git-based helper that reads earlier bytes through the
  read-only git layer (extends that layer's allow-list) — why it matters:
  the issue asks for "rollbackable", and a helper is public API that is hard
  to remove.
- D5: The surface — decided: **`api.propose_guidance(...)` plus a
  `propose --harness-edit FILE` option, refused with `--promote`** —
  alternatives: a new verb (`guidance`); a library function only, as the
  owner chose for `gate_check` — why it matters: the code-copilot-team loop
  calls wiki-studio through its CLI wrapper (`exec wiki-studio "$@"`), and a
  CLI name is hard to change after a release.
- D6: The appetite — decided: **4w** — alternatives: 2w with S3 and S6 cut
  and D1(b)'s scope; 6w if D2 or D3 moves off its default — why it matters:
  work content fits 2w, but the record review before code and two PR review
  rounds do not.

## Bet log

| Date | bet_status | Note |
|------|------------|------|
| 2026-12-12 | shaping | Drafted from issue 154 (open) and the owner's comment linking epic gosha70/code-copilot-team#552. Read at main `ed98394`: `api.py` (propose, promote, approve, edits_from_dir, read_page, gate_check), `promoter.py` (archive render, rollback on failure, draft refusal), `proposal.py`, `lint.py`, `schema/__init__.py`, `schema/page-types.md`, `schema/citation-rules.md`, `schema/audit-rules.md`, `findings.py`, `revisions.py`, `cli.py` (propose), `docs/patch-set-format.md`, `docs/knowledge-contract.md`, `docs/roadmap.md`, ADR-0004 and ADR-0005, CHANGELOG. memkernel read with read-only git at `origin/main` `434a511`: `docs/schemas/lesson-v1.md`, README "Experience library", CHANGELOG. code-copilot-team, rlm-studio and haa searched for a harness patch schema: none. |
| 2026-12-12 | shaping → shaped | 6 scopes, 4w, work content 16-22h (core S1, S2, S4, S5 14-19h). Core: a wiki-studio record v1, a model-free render into `workflow`, a proposal that is never promoted, the tests the issue names, and a documented rollback on existing verbs. D1-D6 open for the owner with defaults. |
| 2026-12-13 | shaped | The owner decided D1-D6, each on its default: a wiki-studio JSON record v1; a model-free render; the existing `workflow` type (no ADR); rollback as a documented procedure on existing verbs; `api.propose_guidance` plus `propose --harness-edit FILE`; appetite 4w. |
| 2026-12-13 | shaped | External review (FAIL at blob `ca6e2bd`) fixed: a record needs at least one citable evidence entry; the render keeps the live `page_id` on updates (no `assign_page_ids`), so a rerun after promote is up to date; lint runs in a private staging directory before the proposal is published; the review gate is defined as the proposal-to-promote boundary (procedural, `by` is attribution), approval as a record after publication, with a default-policy test. |
| 2026-12-13 | shaped | Second external review (FAIL at blob `1e82d9a`) fixed: every `page_id` case defined (keep valid, add when absent, refuse malformed) with an ID-less update test; a typed optional `related` field, validated, with `- None.` when empty; staging in the function's own `mkdtemp` directory with `allow_out_of_repo=True`, removed in a `finally`, crash residue documented; the staged lint stated as point-in-time, with `promote` re-linting under its lock. |
| 2026-12-13 | shaped | Third external review (blob `3420665`) fixed: a stale proposal found on rerun is refused with exit 6 naming the folder, never deleted; the proposal holds full pages, so the guide shows `git diff --no-index` against the preview and S4 checks it; `fact_warnings` flags only dropped backticked names, numbers and paths; the harness file must be in the wiki repository or a configured source root; a create's fresh `page_id` is the one byte difference between runs; the record is provisional and unreleased until a real accepted edit uses it; `reviewed_by` is a claim, never an approval. |
| 2026-12-13 | shaped | External review PASS at blob `36f2994`; two wording slips it named fixed afterwards: the exit-code list adds 6, and an update of a page without a `page_id` gains a fresh one (the only byte difference on an update). The S1 exit list names 6 and 9, and the diff check expects exit 1 when the files differ. |
| 2026-12-13 | bet | Bet for cycle 15. |
| 2026-12-13 | building | Cycle 15 started; hill chart initialized. |
| 2026-12-17 | shipped | Cycle 15 closed. S1-S6 done (build PR #186, b03aa54; issue 154 closed). US4 was rebuilt after run 1 took cut 2 without its trigger; no release. |
