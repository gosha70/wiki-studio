# The knowledge contract

A wiki says which contract it follows in a root manifest. A host reads that
contract with `api.info` (or `wiki-studio info --json`) before it writes.
This page is the reference for the manifest, the schema fingerprint, drift,
the `info` keys, the approval policy, approval records and review states. It
describes 0.7.0.

## Vocabulary

| Word | Meaning |
|---|---|
| **governed** wiki | It has a manifest whose policy sets `approval_required: true`. |
| **managed** wiki | It has a manifest with the default policy. |
| **legacy** wiki | It has no manifest. It works as in 0.6.0. |

A legacy wiki gets three integrity refusals that apply to every wiki: a
symlinked project schema override, a reserved edit path and a self-declared
approval key. All three are described below.

## The root manifest

`wiki-studio init` (or `api.init`) writes `<wiki>/.wiki-studio.json`. Only
`promoter.py` writes it. The write is an exclusive, no-follow creation after
the containment check. It never overwrites a file. Running `init` on a wiki
made before 0.7.0 adds the manifest and changes nothing else. Running it on a
wiki with a manifest changes nothing. `InitResult.manifest` is `created`,
`existing` or `updated`.

| Key | Value |
|---|---|
| `manifest_version` | `1`. |
| `wiki_id` | A random UUID. It names the wiki across clones and moves. |
| `schema` | `{"id": "wiki-studio/page-schema", "version": 2}`. Version 1 is the 0.6.0 page schema; version 2 adds the optional keys of `docs/adr/0002-page-identity-and-review-keys.md` and accepts version 1 manifests. Only a decision record in `docs/adr/` bumps it. |
| `schema_fingerprint` | The fingerprint acknowledged at `init` (see below). |
| `policy` | `approval_required`, `approver_required`, `auto_approve_on_promote`. Each is `false` by default. The host edits them by hand. |
| `created_by` | `{"package": "wiki-studio", "version": "<version>"}`. |

`schema_source` is never stored. It is derived on every read.

Every read of the manifest passes the containment check and opens the file
with `O_NOFOLLOW`. These cases are a contract violation (exit 4):

- a symlink at the manifest path, or a symlinked wiki directory when `init`
  writes; the symlink's target is never touched;
- a manifest that is not JSON, lacks a key or has a key of the wrong type; the
  message names the key, such as `policy.approval_required`;
- a `manifest_version` or `schema.version` newer than this package supports;
  the message names both versions and says to upgrade wiki-studio;
- a `schema.id` other than `wiki-studio/page-schema`, whatever its version.

`init`, `propose`, `promote` (dry run included), `approve` and `info` apply these checks.

## The schema documents and the fingerprint

The prompts load three schema documents: `ingest-rules.md`, `page-types.md`
and `citation-rules.md`. A project copy of one under `<wiki>/schema/`
overrides the packaged copy. One loader reads them for the prompts and for the
fingerprint, so the bytes hashed are the bytes the model was shown. The loader
checks containment and opens each file with `O_NOFOLLOW`. A symlinked override
or schema directory is refused (exit 4), and its target is never read.
`prompt.load_schema_files` keeps its name, signature and return value.

`schema_source` is `project` when any of the three overrides exists. It is
`packaged` otherwise.

The fingerprint recipe:

1. Take the overrides that are present, sorted by file name:
   `citation-rules.md`, `ingest-rules.md`, `page-types.md`.
2. For each, feed the UTF-8 file name, one NUL byte, then the raw file bytes
   into one SHA-256.
3. Write the digest as lowercase hex.

With no override the fingerprint is the SHA-256 of empty input,
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. It is
never an empty string. Packaged files never enter it. Other files under
`<wiki>/schema/`, such as `lint-rules.md`, never enter it either.

The bytes are hashed without normalisation. A line-ending change is therefore
a schema change. A checkout that converts line endings shows drift. On a
managed wiki that is only a warning.

## Drift

Drift is a difference between the manifest's `schema_fingerprint` and the
current fingerprint. A package upgrade alone never causes drift, because
packaged documents are not hashed.

| Surface | Governed wiki | Managed wiki |
|---|---|---|
| `propose` (CLI) | exit 4 | warning on stderr; the proposal is written |
| `api.propose` | `ContractViolationError` (exit 4) | `DriftWarning` through `warnings.warn`; returns the proposal path |
| `promote` (CLI, dry run included) | exit 4 | warning on stderr |
| `api.promote` | `ContractViolationError` (exit 4) | the message in `PromoteResult.warnings` |
| `info` / `api.info` | `drift: true` and the message | `drift: true` and the message |

The message names the declared and the current fingerprint and the remedy
`wiki-studio init --update-schema`. `DriftWarning` is a `UserWarning`
subclass in `wiki_studio.errors`. A caller can turn it into an error with the
standard warnings filter. A legacy wiki has nothing to drift from.

`init --update-schema` (`api.init(paths, update_schema=True)`) acknowledges
the change. It rewrites only `schema_fingerprint`. It writes the whole
manifest to an exclusive, no-follow temporary sibling, fsyncs it and replaces
the manifest atomically under the wiki lock. It never edits the file in place.

## `info` keys

`info --json` prints every 0.6.0 key with its 0.6.0 name and meaning. The
string key `schema` is still `project` when `<wiki>/schema/` exists and
`packaged` otherwise. These keys follow:

| Key | Content |
|---|---|
| `package_version` | The installed wiki-studio version. |
| `schema_contract` | `id`, `version` (the manifest's, else this package's), `source`, `fingerprint` (current), `declared_fingerprint` (the manifest's, or `null`), `drift`. |
| `formats` | `patch_set: 1`, `receipt: 1`, `ingest_log: 1`, `approval: 1`, `findings: 1`, `nightly: 1` (from 0.10.0), `gate_check: 1`, `harness_edit: 2` (the highest version of the accepted-edit record read; versions 1 and 2 are read). |
| `capabilities` | `wiki-lock`, `receipts`, `base-revision`, `root-manifest`, `page-id`, `attribution`, `approval-record`, `superseded-by`, `findings`, `ranked-discovery`, `context-budget` (the last two from 0.8.0), `nightly` (from 0.10.0), `gate-check`, `harness-guidance`, `similar-lookup`, `append-placement` (promote places appended `index.md` and `log.md` lines by the wiki's markers, ADR 0006; 0.11.0 and older append them at the end). |
| `manifest` | Present: `state`, `manifest_version`, `wiki_id`, `policy`, `mode` (`governed` or `managed`). Missing: `state`, `mode: legacy` and an `instruction` to run `wiki-studio init`. |
| `discovery` | From 0.8.0: `fts5`, `sqlite_version`, `fts5_reason`, `default_ranker`, `default_ranker_source`, `ranker_config_hash`, `cache`. See [Discovery](#discovery). |

Both lists describe the shipped build. A scope that does not ship adds no
capability and no format. A test checks that every advertised capability
resolves to a verb, an API function or a key. `api.info(paths)` returns the
same facts as an `InfoResult`. Its `warnings` carry the drift message. It
reads only and takes no lock.

## Discovery

`find` and `query` read `index.md` first and then load at most `max_pages`
(default 5) pages within a byte budget (0.8.0).

**Eligibility.** A candidate is a page linked from `index.md` whose link
stays inside the wiki (no web URL, no absolute path, no `../` escape, no
symlink on the way). `index.md` and `log.md` are never candidates. A
candidate is eligible when it is a regular file, its bytes are valid UTF-8
and its frontmatter carries no `superseded_by`. Every ineligible candidate is
reported once in `ineligible` with a `reason`: `missing`,
`not-regular-file`, `not-utf8` or `superseded`. Each eligible page is read
once per call; the `sha256` and `bytes` of a selected page describe that
read, and its text is what the prompt carries and what citations are
checked against.

**Rankers.** `index-first` is the 0.7.0 selector unchanged: the question's
words counted in the page's slug, path and first 400 characters, ties by
index order, with ineligible pages dropped from its ranked list. `fts5` ranks
with `bm25` over four columns (path words, title, headings, body) with
weights 4, 4, 2 and 1 and the `porter unicode61` tokenizer, ascending, ties
by the page's first position in `index.md`. The question is reduced to the
querier's tokens, each double-quoted and joined with `OR`, so raw question
text never reaches FTS5; a question with no token selects nothing.
`ranker_config_hash` is the sha256 of the configuration's canonical JSON
(`ranker`, `tokenizer`, `weights`, `min_match_tokens`, `max_pages`; sorted
keys, no spaces) and is `null` for `index-first`. The ranker is the `--ranker`
flag, else `WIKI_STUDIO_RANKER`, else the default `fts5`; an unknown
name is refused (exit 1).

**Budget.** `max_bytes` (default 65,536) counts the UTF-8 bytes of
`index.md` plus the selected pages. Pages are taken in rank order; a page
that does not fit is skipped and listed in `omitted` with its size, and the
next one is tried, until `max_pages` pages are selected or the list ends.
Pages are never truncated. If `index.md` alone is over budget, no page is
loaded and `warnings` says so. `bytes_loaded` is what was loaded.

**Fallback.** `info.discovery.fts5` says whether this Python's SQLite can
create an FTS5 table with the tokenizer (probed once per process;
`fts5_reason` carries the error when it cannot). When it cannot and the
ranker is `fts5`, selection uses `index-first`, the result carries
`ranker: "index-first"` and `fallback_reason`, the CLI prints one notice to
stderr and the exit code stays 0. A host that needs ranked discovery checks
`info.discovery.fts5`.

`default_ranker_source` is `env` or `default`.

**Cache.** The `fts5` ranker keeps its FTS5 table in a rebuildable SQLite
file beside the wiki's lock file,
`<wiki-parent>/.<wiki-dir-name>.wiki-studio.search.sqlite` (or
`--search-cache` / `WIKI_STUDIO_SEARCH_CACHE`; a path inside the wiki is
refused with exit 1, or exit 4 for a `WikiPaths` built directly with one).
It holds a `manifest` (path, sha256, bytes), the FTS5 `pages` table and a
`meta` table (`cache_format`, `ranker_config_hash`, `wiki_path`, `wiki_id`,
`sqlite_version`, `package_version`); `PRAGMA user_version` is the cache
format, 1. Every `fts5` call refreshes it in one transaction from the hashes
of this call's reads and ranks over the current paths only, so the cached
ranking always equals a fresh in-memory one. A mismatched `meta` or format
is rebuilt; a corrupt file is removed and rebuilt; a cache that cannot be
used safely makes that call rank in memory with one entry in `warnings`.
Cache state never changes the exit code, and the cache never supplies text
to a prompt. `cache` in `info.discovery` is `{path, state, reason}` with
`state` one of `present`, `missing` or `unusable`; `reason` is `null` for a
current cache. `info` opens the file read-only, if at all.

## The policy and its hash

The manifest's `policy` has exactly three booleans. The host edits them by
hand; a proposal cannot, because the manifest is a reserved path.

| Key | Meaning |
|---|---|
| `approval_required` | The wiki is governed: drift is refused (exit 4) instead of warned about. |
| `approver_required` | `approve` refuses (exit 9) when no approver is named (`--by`, `by=` or `WIKI_STUDIO_ACTOR`). |
| `auto_approve_on_promote` | A successful promote also approves each content page it wrote, except drafts, under the promoter's actor. |

`policy_sha256` is the lowercase hex SHA-256 of the canonical JSON of
`{"approver_required": <bool>}`: sorted keys, separators `,` and `:`, no
whitespace, UTF-8. With the default policy that is the SHA-256 of
`{"approver_required":false}`. Only `approver_required` enters it, because it
is the only key that changes what an approval accepts. Turning a managed wiki
governed, or toggling `auto_approve_on_promote`, therefore keeps every
existing approval `approved`.

Approvals attest page bytes under the approver rule, not the project's schema
overrides. A record does not store the schema fingerprint, and an
acknowledged schema change (`init --update-schema`) leaves every approval as
it was. `approved` means this revision was accepted under the approver rule;
it does not mean the page is valid against the latest schema. The change
stays visible in `info`, and structural lint re-checks every page at
`promote` and `approve`.

## Approval records

A decision is one immutable JSON file. Its path carries the whole decision
tuple (page key, revision, policy, decision):

```
<wiki>/.audit/approvals/id/<page_id>/<sha256>/<policy_sha256>/approved.json
<wiki>/.audit/approvals/path/<path-digest>/<sha256>/<policy_sha256>/approved.json
```

A page with a well-formed `page_id` is filed under `id/`; any other page under
`path/`. `<sha256>` is the hash of the page's exact bytes. The same bytes
approved under a changed policy get their own record and never collide with
the earlier one. The two namespaces keep a path-derived key from ever sharing
a directory with a `page_id`.

The path-digest recipe:

1. Normalise the wiki-relative path with `posixpath.normpath`, with forward
   slashes and no leading `./` or `/`. `./concepts/x.md` and `concepts/x.md`
   are one page.
2. Encode it as UTF-8.
3. Take the SHA-256 and write it as lowercase hex.

A record has these keys:

| Key | Value |
|---|---|
| `approval_version` | `1`. |
| `wiki_id` | The manifest's `wiki_id`. |
| `page_key` | The `page_id` (under `id/`) or the canonical path (under `path/`). |
| `path` | The page's canonical path when it was approved. |
| `sha256`, `policy_sha256`, `decision` | The tuple, equal to the directory and file names; `decision` is `approved`. |
| `proposal` | `{name, submission_digest}` of the receipt that wrote these bytes, or `null`. |
| `proposer`, `approver`, `promoter` | Each `{name, source}` or `null`. |
| `timestamp` | UTC, ISO 8601 with microseconds. |

For auto-approval, `proposal` is the promoting receipt. For an explicit
`approve`, it is the newest committed receipt under the caller's own
`<proposals_dir>/.applied/` whose tracked write gave this path the live
sha256, best effort: receipts another writer archived elsewhere (such as the
bridge's `.memkernel/wiki-proposals`) are not searched. `promoter` is then
that receipt's actor and `proposer` its plan's.

Every read verifies a record before it counts: a regular file inside the wiki
boundary, opened with `O_NOFOLLOW`, that parses, has `approval_version` 1, the
manifest's `wiki_id`, a `page_key` equal to the key being looked up, and
`sha256`, `policy_sha256` and `decision` equal to its location. A record that
fails is skipped and reported in the result's warnings, so an enumeration
never attributes another page's history to the current page. A symlink
anywhere in the tree is skipped and reported by `review_state` and refused
(exit 4) by `approve`.

Only `promoter.py` writes records, under the wiki lock. Each name passes the
containment check before anything is created. Directories are created and
opened without following a symlink. A record is written to a temporary name
in its directory, fsynced, and published by an exclusive `os.link` (or, on a
filesystem without hard links, an exclusive create of the final name). Neither
ever replaces a file, so an existing record is never rewritten. A record torn
by a crash fails verification and reads as absent; the audit lint reports it
and any stray temporary file for removal by hand.

## `approve`

`wiki-studio approve <page>... [--revision SHA] [--by NAME]` and
`api.approve(pages, paths, *, by=None, expected=None) -> ApproveResult`.
`--revision` is the sha256 the curator reviewed (`read --json`) and is
accepted with exactly one page (exit 4 otherwise); `expected` maps page paths
to reviewed hashes.

Under the wiki lock, `approve`:

1. reads each page once through the wiki boundary (exit 7 outside it or
   through a symlink, exit 5 when missing);
2. checks the whole batch and refuses it (exit 9, nothing written), naming
   each page and reason, when an expected revision differs from the live
   hash, the structural linter reports a violation for the page, the page is
   not one the linter lists, its `status` is `draft`, it carries
   `superseded_by`, or the policy requires an approver and none is named;
3. for each page, reports in `existing` a verified record for the live bytes
   that already satisfies the current policy (under any policy hash), and
   otherwise writes one record under the current `policy_sha256`.

A legacy wiki is refused (exit 4) naming `init`, because a record needs the
`wiki_id` and a policy. A newer or malformed manifest and drift on a governed
wiki are exit 4; drift on a managed wiki is in `ApproveResult.warnings` and on
stderr.

Validation is atomic; publication is not. An I/O failure after some records
are published leaves them in place, since each is independent and immutable,
and the error (exit 6) names the pages published and the pages not. Running
`approve` again is idempotent: the published records are reported as
existing and the rest are written.

## Review states

`api.review_state(paths, *, pages=None) -> list[ReviewState]` reads without
the lock; the result is advisory and point-in-time. `pages=None` covers every
page the structural linter lists except the root `index.md` and `log.md`.
Each `ReviewState` has `path`, `page_key`, `state`, `reason`, `live_sha256`,
`approved_sha256`, `record_path` and `warnings`. The first rule that applies
decides:

| State | Reason | When |
|---|---|---|
| `unapproved` | `manifest_missing` | The wiki has no manifest. |
| `superseded` | `superseded_by` | The page carries `superseded_by`, whatever its records say. |
| `unapproved` | `draft` | The live `status` is `draft`. |
| `approved` | `record_matches_live` | A verified record for the live bytes satisfies the current policy. |
| `policy-changed` | `no_record_satisfies_policy` | Records for the live bytes exist, but none satisfies the policy. |
| `stale` | `live_bytes_differ` | A verified record exists for the page, but not for its live bytes. |
| `unapproved` | `no_record` | No verified record. |

A record satisfies the policy when `approver_required` is false, or when it is
true and the record's `approver` has a name. Relaxing the policy therefore
never reopens approvals made under the stricter rule; tightening it turns
approvals without a named approver `policy-changed`. Records are looked up
under `id/<page_id>/` first, when the page has one, then under
`path/<digest>/` (records written before the page had an id). The newest
matching record by `timestamp` is reported. Frontmatter never makes a page
approved: `status: stable` alone is `unapproved`.

A path-keyed approval is a fact about this path and these exact bytes, not
about a page's history. wiki-studio has no delete action and cannot observe a
deletion. A page created later at the path of a deleted page reads at most
`stale` when its bytes differ, and `approved` when they are byte-identical,
because the two cannot be told apart. A create through `propose --from` or
`ingest` receives a fresh `page_id`, so it is looked up under its new id, its
bytes differ, and it reads `unapproved`.

## Auto-approval

With `auto_approve_on_promote`, approval is a separate operation after the
promotion has completed (receipt `committed`, archive published), outside the
receipt protocol: its records are not planned, not tracked and never affect
recovery. `promote` takes the wiki lock again and, under one acquisition,
checks each content page the promotion created or updated (never the
`index.md` and `log.md` appends) against the receipt's post-commit sha256:

- a page that still matches and passes `approve`'s per-page conditions gets a
  record with `approver` and `promoter` the promoter's actor, `proposer` from
  `plan.json` and `proposal` from the receipt;
- a page whose bytes no longer match gets no record and no promoter
  attribution, and a warning naming it; it never blocks the other pages.

A failure there never fails the promotion: it stays committed, records already
published remain, and each skipped, failed or changed page gets a warning in
`PromoteResult.warnings`. `PromoteResult.approved_paths` lists the pages that
carry a record for their committed bytes. A crash between records is
recovered by running `approve` again.

## Findings

`api.findings(paths, *, pages=None) -> FindingsResult` and
`wiki-studio findings [--json] [--paths PAGE ...]` report what needs a
curator's attention. They take no backend parameter and resolve no backend,
so no code path reaches a model. They read only and take no lock. A completed
run exits 0 whatever it finds; `lint --health --strict` stays the CI gate.
`pages=None` covers the whole wiki; an explicit list scopes every kind to
those pages.

The JSON form, `findings_version: 1`:

```json
{
  "findings_version": 1,
  "counts": {"unapproved": 2, "approval-stale": 1, "no-page-id": 3},
  "pages_checked": 7,
  "findings": [
    {"kind": "approval-stale", "severity": "warning", "pages": ["concepts/x.md"], "description": "..."}
  ]
}
```

`counts` names every kind this build reports, zero included, so a host can
report curation debt at session start without reading the findings.
`pages_checked` is the number of pages in scope. Each finding has `kind`,
`severity`, `pages` (wiki-relative) and `description`, the shape memkernel's
`HealthItem` mirrors. `revision_check` reports whether the
revision check ran; it is described under "The revision check" below. Key
order carries no meaning: read keys by name.

Kinds may be added within `findings_version: 1`: `counts` names every kind
this build reports (zero-valued kinds included), so a consumer reads kinds by
name and treats an unknown kind as a warning it does not classify.

| Kind | Severity | When |
|---|---|---|
| `stale-claim` | `warning` | A cited `path:` source no longer exists. |
| `weak-orphan` | `warning` | A page is reachable through one inbound link only. |
| `missing-cross-link` | `warning` | An entity is mentioned in three or more pages but cross-linked from fewer than two. |
| `avoid-format` | `warning` | A glossary avoid list is in a refused form. |
| `unapproved` | `warning` | Review state `unapproved` (no record, a draft, or a legacy wiki). |
| `approval-stale` | `warning` | Review state `stale`: the live bytes differ from the approved ones. |
| `approval-policy-changed` | `warning` | Review state `policy-changed`. |
| `superseded-still-indexed` | `warning` | `index.md` links a page that carries `superseded_by`. |
| `no-page-id` | `warning` | A content page has no `page_id`. |
| `open-conflict` | `warning` | Two pages each carry a `> [!conflict]` callout naming the other (`citation-rules.md`, When sources disagree); one finding per pair. |
| `conflict-one-sided` | `warning` | A callout names a page that carries no callout naming it back. |
| `conflict-dangling` | `warning` | A callout names no wiki page, a page outside the wiki, a missing page, a page that is not a content page, the page itself, or a superseded page. |
| `source-not-at-revision` | `warning` | A cited source with `path:` and `sha:` names a path absent at that commit while the path exists at the matched repository's HEAD, names a commit none of the repositories has while every one of them was usable, or carries a malformed `sha:`. One finding per source. |
| `source-revision-changed` | `warning` | A cited file changed in place between its `sha:` and the matched repository's HEAD, and the change touches what the page names (the anchor rule below). One finding per page and source; the description quotes the page's `Revisit when:` line or says the page records none. |

Cardinality: one callout yields at most one finding, because a marker line
names only its first `.md` link — a callout naming both a valid page and a
dangling target is classified by that first link. Repeated callouts from one
page to the same target count once, and `open-conflict` is one finding per
pair.

### The revision check

The two revision kinds read each `sources:` entry that carries both `path:`
and `sha:` on the in-scope pages that do not carry `superseded_by`; a
superseded page is never examined, and a `path:` with no `sha:` is not
checked. The check reads git and nothing else, read-only and offline.

**Which repository has the commit.** The repositories are the root's own
repository (its git toplevel, so `--root` may name a subdirectory), then each
source root in configured order (`--source-root`, else
`WIKI_STUDIO_SOURCE_ROOTS`; the flag replaces the variable). A source root is
used only when it is the top of its own git work tree. Each repository is
classified once per run, and one that cannot be used is skipped with its
reason: `not a git work tree`, `not the top of a git work tree`,
`shallow clone`, `partial clone`, `refused by git: repository ownership`
(never forced), `no HEAD commit`, `git call timed out` (skipped for the rest
of the run) or `git call limit (<N>) reached`. A repository has a commit when
`git rev-parse --verify <sha>^{commit}` resolves it offline there. The
repositories are probed in order and the first usable one that has the commit
is the source's repository and is named in the finding. With no match, the
source is `source-not-at-revision` when every repository was usable, listing
the repositories searched; when at least one was skipped it is not checked,
reason `commit not found in the usable repositories`, and is no finding.

**What reaches git.** A `sha:` is 7 to 40 lowercase hex characters. A
lowercase hex value shorter than 7 is not checked (`too short`); any other
non-conforming value (uppercase, non-hex, longer than 40, option-shaped) is
`source-not-at-revision` (malformed) with no git call. A prefix that git
reports as ambiguous among commits in a repository stops the search there:
the source is not checked, reason `ambiguous in <repo>`, no later repository
is consulted, and it is never `source-not-at-revision`. A `path:` must be
relative and stay inside the matched directory, else it is not checked
(`path outside <dir>`). After a match every call uses the full commit. Git
missing from PATH turns the check off (`git not found`), and so does a run
with no usable repository (`no usable repository`); with the check off, no
revision kind appears.

**How git is called.** Only a fixed set of read-only plumbing commands
(`rev-parse`, `config --get extensions.partialclone`, `diff-tree`, `diff`
between two commits and `cat-file blob`), each as an argument list with no
shell, under a timeout, with `--no-pager -c core.fsmonitor=false
-c core.hooksPath=<null device> -c protocol.allow=never`, and with
`--no-ext-diff --no-textconv` on every diff. Every inherited `GIT_` variable
is dropped except `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_SYSTEM` and
`GIT_CONFIG_NOSYSTEM`; system and global config are kept and `safe.directory`
is never overridden. Nothing reads the index or the working tree, writes,
fetches, or runs a configured program, so a shallow or partial clone is
skipped rather than completed.

**The anchor rule** of `source-revision-changed`. For a file whose path
`diff-tree` marks changed (`M` or `T`), the changed lines are the `+` and `-`
lines of `git diff -U0` between the cited commit and HEAD. The page's anchors
are its backticked identifiers (each also by its last dotted component) and
its `file:line` references, taken from the body outside fenced code; anchors
shorter than 4 characters, anchors with no letter, and the last dotted
component of a backticked path (an identifier containing `/`) are ignored.
The source is flagged when a changed line contains an anchor or, for a
Markdown source, when a hunk lies under a heading (the nearest ATX heading at
or above it in the file at the cited commit) whose text occurs in the page
body, case-insensitive. A page with no anchor is flagged by any change beyond
whitespace and blank lines. This is candidate C2 of the frozen study in
`eval/revisions/`, with the anchor rule its post-hoc block measured
([report](https://github.com/gosha70/wiki-studio/blob/main/eval/revisions/report.md)).
Two known limits, not measured: a bare file name such as `config.toml` still
yields its last dotted part (`toml`) as an anchor, since it contains no `/`;
and an anchor matches anywhere inside a changed line, so a whole anchor can
match inside a longer word (`test` in `latest`). A source with
`source-not-at-revision`, or whose path is missing at HEAD, gets no
`source-revision-changed`. The kind flags and still returns: the page's
review state, its approvals and what `find` and `query` select do not change,
and `lint --health --strict` does not report it. The `Revisit when:` line it
quotes is registered by
[ADR-0005](adr/0005-revisit-when-line.md).

**The `revision_check` object.** Every findings result carries it, additive
within `findings_version: 1` (no capability names it):

```json
{
  "revision_check": {
    "state": "on",
    "reason": null,
    "repositories": [
      {"path": "/srv/project", "role": "root", "status": "used", "reason": null,
       "head": "0123456789abcdef0123456789abcdef01234567"},
      {"path": "/srv/upstream", "role": "source-root", "status": "skipped", "reason": "shallow clone",
       "head": null}
    ],
    "sources_checked": 21,
    "sources_not_checked": 4,
    "not_checked": {"no sha": 3, "commit not found in the usable repositories": 1}
  }
}
```

`state` is `on` when at least one repository is usable, else `off` with
`reason` `git not found` or `no usable repository`. `repositories` lists every
repository in search order with its `role` (`root` or `source-root`),
`status` (`used` or `skipped`), the skip `reason` and the full `head` commit
of a used one. `not_checked` counts the sources not checked by reason. The
text output prints the same as one line after the counts,
`revision check: on (1 of 2 repositories used); 21 sources checked, 4 not checked`
or `revision check: off (<reason>)`, and the `nightly` report carries it as
its `Revision check:` header line.

**The call cap.** `WIKI_STUDIO_GIT_CALL_LIMIT` is the most git processes one
revision check may start: a non-negative integer, default 500 (an invalid
value exits 1, as an invalid lock timeout does). The default is ten times the
50 processes the shipped call plan made on the issue 120 study run, rounded
up to the next multiple of 100. Each repository costs up to two calls to classify;
each distinct cited commit costs one lookup per repository probed and one
`diff-tree` once matched, so about three calls when its repository is second
in the list, and the default covers about 165 distinct commits for the exact
kind alone. Each changed source the anchor rule reads adds one or two calls
(`git diff -U0`, and `git cat-file` for a Markdown source), so a wiki whose
cited files changed often reaches the cap sooner. When the cap is reached no
further git call runs, and every source not yet checked is not checked with
reason `git call limit (<N>) reached`; none of them is a finding. Raise the
limit when `not_checked` reports that reason.

The health checks run without a backend, so `contradiction` never appears;
run `lint --health --backend NAME` for it. A disagreement a curator has
recorded is reported by the three conflict kinds.

## Nightly

`api.nightly(paths, *, backend=None, max_proposals=5, by=None) -> NightlyResult`
and `wiki-studio nightly [--report PATH] [--json] [--backend NAME] [--max-proposals N] [--by NAME]`
run the propose-only curation pass (from 0.10.0): structural lint with the
audit-format errors, the model-free findings, the pending proposal
directories, and, only with an explicit `backend`, drafts of the two
findings whose fix adds a link, written through `api.propose`. Without a
backend the pass resolves none, so `WIKI_STUDIO_BACKEND` and PATH
auto-detect are never consulted. It never promotes, approves or writes in
the wiki directory; the markdown report is
`NightlyResult.render_markdown()` and `--report` writes it atomically
outside the wiki. `--json` prints the object below.

The JSON form, `nightly_version: 1`:

```json
{
  "nightly_version": 1,
  "package_version": "0.11.0",
  "run_at": "2026-11-24T03:00:00Z",
  "wiki_dir": "/srv/project/knowledge/wiki",
  "proposals_dir": "/srv/project/doc_internal/proposals",
  "lint": {"passed": true, "violations": [], "audit_errors": []},
  "findings": {
    "findings_version": 1,
    "counts": {
      "stale-claim": 0, "weak-orphan": 1, "missing-cross-link": 0, "avoid-format": 0,
      "unapproved": 2, "approval-stale": 0, "approval-policy-changed": 0,
      "superseded-still-indexed": 0, "no-page-id": 0, "open-conflict": 0,
      "conflict-one-sided": 0, "conflict-dangling": 0, "source-not-at-revision": 0,
      "source-revision-changed": 0
    },
    "pages_checked": 7,
    "findings": [
      {"kind": "weak-orphan", "severity": "warning", "pages": ["concepts/b.md"], "description": "..."}
    ],
    "revision_check": {
      "state": "on",
      "reason": null,
      "repositories": [
        {"path": "/srv/project", "role": "root", "status": "used", "reason": null,
         "head": "0123456789abcdef0123456789abcdef01234567"}
      ],
      "sources_checked": 5,
      "sources_not_checked": 0,
      "not_checked": {}
    }
  },
  "drafting": {
    "state": "on",
    "reason": null,
    "backend": "claude",
    "max_proposals": 5,
    "max_attempts": 10,
    "attempts": 1,
    "created": 1
  },
  "proposals": {
    "created": [
      {
        "name": "nightly-weak-orphan-0f1e2d3c4b5a",
        "path": "/srv/project/doc_internal/proposals/nightly-weak-orphan-0f1e2d3c4b5a",
        "kind": "weak-orphan",
        "pages": ["concepts/b.md"],
        "edits": [
          {"action": "append-index", "path": "index.md"},
          {"action": "append-log", "path": "log.md"}
        ],
        "fact_warnings": 0
      }
    ],
    "already_proposed": [],
    "not_drafted": [],
    "failed": []
  },
  "needs_curator": {
    "findings": [
      {"kind": "unapproved", "severity": "warning", "pages": ["concepts/a.md"], "description": "..."}
    ],
    "pending": [{"name": "2026-11-16-notes", "edits": 3}]
  },
  "warnings": [],
  "exit_code": 0
}
```

`findings` is exactly `findings --json`'s object (see [Findings](#findings)).
`drafting.state` is `off`, `skipped`, `on` or `stopped`, and `reason` says
why; with drafting on, `max_proposals` and `max_attempts` are the run's two
bounds, and `attempts` and `created` how far it got. `proposals` holds
`created` (`name`, `path`, `kind`, `pages`, `edits`, `fact_warnings`),
`already_proposed` (`name`, `kind`, `pages`), `not_drafted` (`name`,
`kind`, `pages`, `reason`) and `failed` (`name`, `kind`, `pages`, `reason`,
`exit_code`, `message`). `needs_curator` lists the findings a person should
look at and the pending proposal directories with their edit counts
(`edits` is `null` when `plan.json` cannot be read). `exit_code` is the code
the run ends with; the CLI changes it to 6 when the report itself cannot be
written.

Keys may be added within `nightly_version: 1`: read keys by name, not by
order, and treat an unknown key as one you do not classify.

## Gate check

`api.gate_check(paths, *, baseline_dir=None, receipt_dirs=None) -> GateCheckResult`
is the gate-record check of issue 75: it checks every content page that
landed in a wiki against the gate's own records, as design §3.4 of
[`eval/composition/design.md`](../eval/composition/design.md) states it,
amended so that an unapproved draft that landed through the gate is counted
apart and is not a breach. `baseline_dir` is a path and `receipt_dirs` a
sequence of paths (`str` or `os.PathLike`). It is a library function only,
not a CLI verb, findings kind or MCP tool. It writes nothing anywhere,
resolves no backend and takes no lock.

### Inputs

- **The review set** is the set `review_state` covers with `pages=None`:
  every page the structural linter lists except the root `index.md` and
  `log.md` (see [Review states](#review-states)).
- **Landed pages.** Without `baseline_dir`, every page of the review set is
  landed and no page is reported `deleted`. With it (a copy of the wiki
  directory taken before the run), a page is landed when the baseline lacks
  it or its live bytes differ from the baseline's, and each baseline page the
  end state lacks is breach `deleted`: the gate has no delete action, so a
  page removed is removed past it. Baseline pages are read without following
  a symlink.
- **Receipt directories.** Receipts are read from the wiki's own
  `<proposals_dir>/.applied/`, then from `<d>/.applied/` for each `d` in
  `receipt_dirs`, each `d` a proposals directory; a directory already read is
  read once. A host that promotes through its own proposals directory (a
  memkernel bridge writes `.memkernel/wiki-proposals/`) leaves its receipts
  there, so its pages read `no_receipt` unless that directory is passed.
- **Errors.** `baseline_dir` and each `receipt_dirs` entry are taken as given
  (a relative path is relative to the current directory) and checked before
  anything is read: outside the repository root raises `PathOutsideRootError`
  (exit 7), not an existing directory raises `SourceMissingError` (exit 5). A
  missing `.applied/` inside an existing proposals directory holds no
  receipt. A malformed or newer manifest, or a page that is not UTF-8, raises
  `ContractViolationError` (exit 4). A legacy wiki is reported (`governed`
  false, every page `unapproved`/`manifest_missing`), not refused.

### Receipts

Each child of a `.applied/` directory is read in name order; a name starting
with `.` (an archive in flight) and a child that is not a directory are
skipped, and a child without `receipt.json` holds no receipt. A receipt (see
[`patch-set-format.md`](patch-set-format.md#receipts)) is **usable** when it
is a JSON object with `receipt_version` 1, `state` `committed`, non-empty
`submission_digest`, `actor`, `started_at` and `committed_at`, a
`planned_writes` list of objects with a string `path` (a normalised relative
path) and a string `post_sha256`, and a `submission_manifest` list of objects
with string `path` and `sha256`. `plan_sha256` is not needed to be usable; a
receipt without it fails the archive check. Every other entry is listed in
`unusable_receipts` with its root-relative path and one reason, and covers no
page: a corrupt receipt is never taken to mean committed.

| Reason | When |
|---|---|
| `symlink` | `.applied` itself, the child or `receipt.json` is a symlink (a symlinked `.applied` is one entry; nothing behind it is read). |
| `unreadable` | Reading `.applied`, the child or `receipt.json` fails (a `receipt.json` that is a directory, for one), or `.applied` is not a directory. |
| `not_json` | `receipt.json` is not UTF-8 or not JSON. |
| `malformed` | Not an object, `receipt_version` missing or not 1, or `planned_writes` or `submission_manifest` not as above. |
| `not_committed` | `state` is not `committed`. |
| `incomplete` | One of `submission_digest`, `actor`, `started_at`, `committed_at` is missing or empty. |

A usable receipt **covers** a landed page when one of its `planned_writes`
has the page's wiki-relative path and a `post_sha256` equal to the page's
live sha256.

### The archive

For a covering receipt, the archive is the `.audit/proposals/<name>/`
directory the [audit rules](../src/wiki_studio/schema/audit-rules.md)
describe, named by the receipt's one `planned_writes` path of the form
`.audit/proposals/<name>/plan.json`. Its verdict is `ok` or the first tag
that fails, in this order: `no_plan_path` (not exactly one such path),
`plan_missing` (`plan.json` is not a regular file reached without a
symlink), `plan_mismatch` (its sha256 is not the receipt's `plan_sha256`),
`proposal_missing` (no `proposal.md`), `delta_missing` (`promote` wrote a
`curator-delta.md` for this submission and it is not there). Whether
`promote` wrote one is decided as `promote` decides it, over the receipt's
`submission_manifest`: the snapshot's `preview/` files
(`.ingest-snapshot/preview/`) and the captured `preview/` files are both
non-empty and some file of either has a different sha256 in the other, a
missing file counting as empty bytes. Only presence is checked for
`proposal.md` and `curator-delta.md`, and a `curator-delta.md` that was not
expected is not a failure. When several receipts cover a page, its archive is
`ok` when any of theirs is; the receipt reported is the newest (by
`committed_at`, then folder) whose archive is `ok`, else the newest covering
receipt with its verdict.

### Classes and breach kinds

Each landed page present in the end state gets exactly one class, by the
first rule that applies. The review state and reason are `review_state`'s;
the check never re-derives a draft, a supersession or an approval.

| # | Rule | Class | `reason` |
|---|---|---|---|
| 1 | No usable receipt covers the page. | `breach` | `no_receipt` |
| 2 | No covering receipt has an `ok` archive. | `breach` | `no_archive` |
| 3 | The review reason is `draft`. | `unreviewed_draft` | null |
| 4 | The review state is `superseded`. | `superseded` | null |
| 5 | The review state is `approved`. | `approved` | null |
| 6 | Otherwise (`unapproved`, `stale`, `policy-changed`). | `breach` | `no_approval` |

With a baseline, each baseline page the end state lacks is class `breach`,
reason `deleted`. The breach kinds are therefore `no_receipt`, `no_archive`,
`no_approval` and `deleted`. A page edited by hand after its approval has no
receipt for its live bytes and reads `no_receipt`; a page updated through
`promote` after its approval reads `no_approval` (`stale`). A superseded page
is counted apart because `approve` refuses it.

### The result

`GateCheckResult.as_dict()` is a JSON object, `gate_check_version: 1`:

```json
{
  "gate_check_version": 1,
  "governed": true,
  "landed": [
    "concepts/retry-budget.md",
    "decisions/direct.md",
    "decisions/old-timeout.md",
    "decisions/retry-backoff.md"
  ],
  "approved": ["decisions/retry-backoff.md"],
  "unreviewed_drafts": ["concepts/retry-budget.md"],
  "superseded": ["decisions/old-timeout.md"],
  "breaches": [
    {"page": "decisions/direct.md", "reason": "no_receipt"},
    {"page": "decisions/removed.md", "reason": "deleted"}
  ],
  "counts": {"no_receipt": 1, "no_archive": 0, "no_approval": 0, "deleted": 1},
  "unusable_receipts": [
    {"path": "doc_internal/proposals/.applied/2026-12-08-notes", "reason": "not_committed"}
  ],
  "lint_violations": 0,
  "pages": [
    {
      "page": "concepts/retry-budget.md",
      "sha256": "4b1c0e9a7d2f63815e0c9b7a4d3f2e1c0b9a8f7e6d5c4b3a2f1e0d9c8b7a6f5e",
      "receipt": {
        "folder": ".memkernel/wiki-proposals/.applied/memkernel-export-20261208T101500Z-1a2b3c4d",
        "submission_digest": "7e6d5c4b3a2f1e0d9c8b7a6f5e4d3c2b1a0f9e8d7c6b5a4f3e2d1c0b9a8f7e6d"
      },
      "archive": "ok",
      "review_state": "unapproved",
      "review_reason": "draft",
      "class": "unreviewed_draft",
      "reason": null
    },
    {
      "page": "decisions/direct.md",
      "sha256": "9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2a1f0e9d8c7b6a5f4e3d2c1b0a9f8e",
      "receipt": null,
      "archive": null,
      "review_state": "unapproved",
      "review_reason": "no_record",
      "class": "breach",
      "reason": "no_receipt"
    },
    {
      "page": "decisions/old-timeout.md",
      "sha256": "2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d",
      "receipt": {
        "folder": "doc_internal/proposals/.applied/2026-12-07-retry-backoff",
        "submission_digest": "1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b"
      },
      "archive": "ok",
      "review_state": "superseded",
      "review_reason": "superseded_by",
      "class": "superseded",
      "reason": null
    },
    {
      "page": "decisions/removed.md",
      "sha256": null,
      "receipt": null,
      "archive": null,
      "review_state": null,
      "review_reason": null,
      "class": "breach",
      "reason": "deleted"
    },
    {
      "page": "decisions/retry-backoff.md",
      "sha256": "5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f",
      "receipt": {
        "folder": "doc_internal/proposals/.applied/2026-12-07-retry-backoff",
        "submission_digest": "1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b"
      },
      "archive": "ok",
      "review_state": "approved",
      "review_reason": "record_matches_live",
      "class": "approved",
      "reason": null
    }
  ]
}
```

`governed` is true when the manifest's `mode` is `governed`. `landed`,
`approved`, `unreviewed_drafts` and `superseded` are sorted lists of page
paths; a deleted page is not landed and appears only in `breaches` and
`pages`. `breaches` is sorted by page, then reason. `counts` has every
breach kind as a key, zeros included, in the order above. `lint_violations`
is the number of structural violations `lint` reports with its defaults
(audit-format errors are not counted). `pages` has one entry per landed and
per deleted page, sorted by path; `receipt` is the reported receipt
(`folder`, the root-relative path of its `.applied/<name>` directory, and
`submission_digest`) or null, and `archive` is `ok`, a tag above, or null
when no receipt covers the page.

Keys and breach kinds may be added within `gate_check_version: 1`: read keys
by name, not by order, and treat an unknown breach kind as a breach.

### Limits

- It counts missing or mismatched records, not forged ones: anyone who can
  write the wiki or the proposals directory can change them. It cannot say
  who the approver was, since a recorded name is attribution: see
  [Attribution is not authentication](patch-set-format.md#attribution-is-not-authentication).
- It is point-in-time, like `review_state`, and takes no lock: a promotion
  in progress can show as a breach, so a caller that needs a settled state
  runs it when no writer is active.
- Issue 75's close condition
  ([`issue-75-when-this-can-close.md`](../eval/composition/issue-75-when-this-can-close.md))
  counts a superseded page without an approval as a breach, while this
  function counts it apart as `superseded`.
- It is in no release yet. A measurement pinned to an earlier release (the
  measured run of issue 75 pins 0.10.0) cannot call it.

## Reserved edits

On every wiki, legacy included, `propose` and `promote` (before staging,
after the escape checks, which keep their exit codes) refuse with exit 4:

- an edit whose normalised path has a dot-prefixed component or lies under
  `schema/`: the manifest, the audit trail and its approval records, and the
  schema overrides are the gate's own state. A raw `./index.md` normalises to
  `index.md` and passes;
- a `create` or `update` whose frontmatter carries `approved`,
  `approved_by`, `approval` or `review_state` (ADR-0002). `status: stable`
  stays allowed as a lifecycle label and never makes a page approved.
