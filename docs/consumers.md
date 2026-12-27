# Consumer recipes

`wiki_studio` ships one CLI (`wiki-studio`) and one library module (`wiki_studio.api`).
Every location it reads or writes resolves through one object,
`WikiPaths`, from (highest precedence first) the global options
`--root`, `--wiki-dir`, `--proposals-dir`, the environment variables
`WIKI_STUDIO_ROOT`, `WIKI_STUDIO_WIKI_DIR`, `WIKI_STUDIO_PROPOSALS_DIR`, and the defaults:
the git toplevel of the current directory, `knowledge/wiki` and
`doc_internal/proposals` under it. With no flags and no variables the
layout is byte-identical to the original code-copilot-team layout.

## code-copilot-team

**Today.** code-copilot-team installs one hash-locked wiki-studio wheel
(`scripts/wiki-requirements.txt`) into its repository `.venv` with
`scripts/setup-wiki.sh`. Its `scripts/wiki` launcher runs that interpreter
only after checking that the installed version is the locked one, and never
falls through to a `wiki-studio` on `PATH`. The lock is at 0.11.0 since
2026-12-23 (gosha70/code-copilot-team#620).

**What 0.12.0 changes for it.** Nothing until it moves its lock. With
0.12.0 it can add the layout markers to its wiki's root `index.md` (one
under each page-type section) and `log.md` (which keeps its newest entries
at the top), and `promote` then places index and log lines where its
curator now moves them by hand
([`patch-set-format.md`](patch-set-format.md)). It must also sync its
copies of the packaged `page-types.md`, `lint-rules.md` and
`WIKI_MAINTAINER.md`, which describe the markers, and redo the recorded
patch its `tests/test-wiki-schema.sh` compares them with. Its harness
records may use version 2 ([`harness-guidance.md`](harness-guidance.md)).

**The original extraction (wiki-studio 0.5.0).** The rest of this section,
up to the 0.11.0 paragraph at its end, is the recipe the code was extracted
with. It is kept as history and describes that step, not the repository
today: `scripts/wiki_ingest/` is gone and the wrappers have since grown.

The repository the code was extracted from keeps its two wrapper
scripts; each becomes a two-line `exec`.

`scripts/wiki`:

```bash
#!/usr/bin/env bash
exec wiki-studio "$@"
```

`scripts/wiki-ingest` (the v1 single-source alias):

```bash
#!/usr/bin/env bash
exec wiki-studio ingest --legacy-single-source "$@"
```

Install step for `.github/workflows/wiki-ingest-tests.yml` (and for
developers, once):

```yaml
      - name: Install the wiki maintainer
        run: pip install "wiki-studio==0.5.0"
```

`tests/test-wiki-ingest.sh` passes unchanged: the verbs, flags and exit
codes are the same, and the defaults reproduce `knowledge/wiki` and
`doc_internal/proposals`. The structural linter now runs in Python inside
`wiki-studio lint` and `wiki-studio promote`; `knowledge/wiki/scripts/lint-wiki.sh`
can stay for direct use until it is retired.

Two renames, both backward compatible:

- `WIKI_INGEST_BACKEND` is now `WIKI_STUDIO_BACKEND`. The old name still works
  and prints a one-line deprecation warning on stderr.
- `pi` is auto-detected only with `WIKI_STUDIO_ENABLE_PI=1` (the
  `shared/capabilities/pi.yaml` lookup is gone). `--backend pi` works as
  before.

Once the version is pinned and the workflow is green, delete
`scripts/wiki_ingest/` from code-copilot-team; `knowledge/wiki/schema/`
stays there as the project's own copy of the schema (it takes precedence
over the packaged copy whenever `<wiki-dir>/schema/` exists).

From 0.11.0, a harness loop that accepts an edit to one of its skills or to
a tool's guidance can record it as a guidance page:
`api.propose_guidance(record, paths)`, or
`wiki-studio propose --harness-edit <record.json>` on the command line,
renders a `workflows/<slug>.md` page from the accepted-edit record and
writes a proposal. It never promotes or approves and calls no model; a
person reviews and promotes it. The record format (0.11.0 reads version 1;
0.12.0 reads versions 1 and 2; the first
real record, from code-copilot-team PR 614, landed as a page
with code-copilot-team PR 635) and the review and rollback steps are in
[`harness-guidance.md`](harness-guidance.md).

## memkernel

The [memkernel composition quickstart](quickstart-memkernel.md) walks the
whole loop with executed blocks — retain, export through the gate, a reviewed
correction, a governed import and a handoff clone — against memkernel 0.6.0.
The recipes below stay as reference.

**What 0.12.0 changes for it.** No memkernel change is needed. Its gated
export sends its index and log lines in one `append-index` and one
`append-log` edit; in a wiki with layout markers, `promote` places them by
the markers ([`patch-set-format.md`](patch-set-format.md)). Its direct
writer, used when wiki-studio is not installed, still appends at the end of
both files.

memkernel's `WikiExporter` writes draft pages in the same schema
(`status: draft`, the extra keys `memkernel_ref` and `memory_type`, a
`memkernel://<project>/<ref>` source). Point both tools at the same
directory and lint after every export. `wiki_export` is one of memkernel's
MCP tools, not a shell command: call it from the agent session, or run the
exporter from Python.

```bash
export MEMKERNEL_WIKI_DIR="$PWD/knowledge/wiki"
export WIKI_STUDIO_WIKI_DIR="$MEMKERNEL_WIKI_DIR"
```

```python
from pathlib import Path
from memkernel.factory import build_service
from memkernel.wiki.sync import WikiExporter

WikiExporter(build_service(), Path("knowledge/wiki")).export()   # draft pages, index and log entries
```

```bash
wiki-studio lint                     # zero violations expected
wiki-studio lint --health            # stale sources, weak orphans, missing cross-links
```

From Python, the lint result is typed:

```python
import os
from pathlib import Path
from wiki_studio import api
from wiki_studio.paths import WikiPaths

paths = WikiPaths.for_root(Path.cwd(), wiki_dir=Path(os.environ["MEMKERNEL_WIKI_DIR"]))
result = api.lint(paths, health=True)
for violation in result.violations:
    print(violation)
```

`WikiPaths.for_root` now reads `WIKI_STUDIO_SIMILAR_PAGES` when it is given
no `similar_pages` value, as `WikiPaths.resolve` and the CLI do: unset or
empty (`""`) is on, `on` or `off`, in any letter case, with spaces around it allowed; a value
of only spaces is not empty and raises. A mistyped value (`WIKI_STUDIO_SIMILAR_PAGES=of`)
raises `ValueError` in every call that builds paths this way, memkernel's
lint, info, findings, review-state and export calls included. To keep the environment out
of it, pass the switch explicitly, `WikiPaths.for_root(root, similar_pages=True)`,
or pass `env={}` (or your own mapping) instead of `os.environ`. `env={}`
means the variable is unset, so the list is on; pass `similar_pages=False`
to turn it off in code.

From 0.11.0, `api.gate_check(paths, *, baseline_dir=None, receipt_dirs=None)`
checks every content page that landed in a wiki against the gate's own
records: its receipt, its audit archive and an approved review state. A
memkernel bridge promotes through its own proposals directory
(`.memkernel/wiki-proposals/`) and leaves its receipts there, so pass that
directory in `receipt_dirs`; without it those pages read `no_receipt`. The
check is read-only, calls no model and takes no lock. Inputs, breach kinds
and the result format:
[Gate check](knowledge-contract.md#gate-check).

### Through the promote gate (memkernel ≥ 0.5, wiki-studio ≥ 0.2)

With the `memkernel[wiki]` extra installed, the exporter no longer writes
the wiki itself: it hands its pages to `api.propose` and applies them with
`api.promote`, so a page that fails the structural lint never lands and the
wiki is left untouched. The same flow, written out:

```python
from pathlib import Path
from wiki_studio import api
from wiki_studio.api import PageEdit
from wiki_studio.paths import WikiPaths

paths = WikiPaths.for_root(Path.cwd(), wiki_dir=Path("knowledge/wiki"))
edits = [
    PageEdit("concepts/retry-budget.md", "create", page_markdown, "Draft compiled from memory mem-1."),
    PageEdit("index.md", "append-index", "- [Retry budget](concepts/retry-budget.md) — draft (fact).", "Index it."),
    PageEdit("log.md", "append-log", "- 2026-10-15 — created `retry-budget` (concept): from mem-1", "Log it."),
]
proposal = api.propose(edits, paths, name="2026-10-15-memkernel-export", source="memkernel")
api.promote(proposal, paths)        # PromoteResult; PromoteValidationError leaves the wiki untouched
```

This `for_root` call reads `WIKI_STUDIO_SIMILAR_PAGES` too (see the lint
example above): a mistyped value makes it raise `ValueError` before
`propose` runs; `similar_pages=False` there turns the similar-pages list off
for these edits without reading the variable.

`propose` validates the edits before writing anything (the same checks
`ingest` and `promote` run) and raises `ContractViolationError` listing every
problem. The directory it writes is described in
[`patch-set-format.md`](patch-set-format.md).

memkernel keeps its own `PAGE_SECTIONS`, `EXPORT_MAP` and `IMPORT_MAP` so the
bridge works without the extra; with it installed, a contract test compares
them with `wiki_studio.schema.PAGE_TYPES` (directory and required H2
sections per page type). On 0.1.0 `import wiki_studio.schema` succeeds as an
empty namespace package, so probe for `PAGE_TYPES`, not for the import.

#### Since wiki-studio 0.6.0: the lock, receipts, no outer rollback

`api.propose` and `api.promote` take the wiki lock themselves, and `promote`
writes only the paths the patch-set names, archives the proposal under
`<proposals>/.applied/<name>/` with a `receipt.json`, and rolls back its own
writes on failure. A bridge therefore needs no rollback of its own:

- **The gate path** is `api.propose` then `api.promote`, as above. Do not
  take a whole-wiki snapshot around it and restore it on failure: that
  restore runs outside the lock and can undo another writer's committed
  pages (memkernel #48). On a `GateError` report the error and leave the
  wiki to `promote`'s own rollback.
- **Recovery is by receipt.** A promotion interrupted between its commit
  and its archive leaves `receipt.json` in the proposal directory; calling
  `api.promote` on that directory again resolves it from the receipt and
  never re-applies an append. See the recovery rules in
  [`patch-set-format.md`](patch-set-format.md).
- **The scaffold comes from `api.init`.** It creates `index.md` and
  `log.md` only when absent and never overwrites; a bridge should call it
  rather than write the scaffold itself.
- **Ignore the lock file and the search cache.** The lock is
  `.<wiki-dir-name>.wiki-studio.lock` beside the wiki directory and, from
  0.8.0, the `fts5` ranker's search cache is
  `.<wiki-dir-name>.wiki-studio.search.sqlite` beside it. Where the wiki
  lives in a git checkout, one `.gitignore` pattern covers both:
  `.<wiki-dir-name>.wiki-studio.*`. The cache is derived data that is
  refreshed on every `fts5` call; deleting it is a safe reset.

#### Since wiki-studio 0.7.0: approval records and review state

- **Call `api.init` once per wiki.** It writes the root manifest
  `<wiki>/.wiki-studio.json`. Without a manifest every page reads
  `unapproved` (reason `manifest_missing`) and `approve` refuses (exit 4).
  On an older wiki `init` adds the manifest and nothing else.
- **Import approved revisions only.** `api.review_state(paths, pages=...)`
  returns one `ReviewState` per page; its `state` is `approved`, `stale`
  (a record exists, but not for the live bytes), `policy-changed` (records
  for the live bytes exist, but none satisfies the current policy),
  `unapproved` (no manifest, a draft, or no record) or `superseded` (the
  page carries `superseded_by`, whatever its records say). Frontmatter
  never makes a page approved: `status: stable` alone is `unapproved`.
- **Import only the approved bytes.** `review_state` is read without the
  lock, so the page can change after the call. For a page that reads
  `approved`, read it with `api.read_page`, and import it only if the
  sha256 of the bytes you read equals the state's `approved_sha256`. If it
  differs, skip the page until the next run.
- **`corrects` is memkernel's key, and its syntax is not final.**
  wiki-studio keeps it byte for byte through `propose` and `promote` and
  does not interpret it. The comma-separated single line is the starting
  proposal; the syntax becomes final when memkernel defines its reference
  grammar and ADR-0002 records it.
- **`memkernel_ref`, `memkernel_sha256` and `memkernel_hash_scheme` are
  memkernel's keys too.** ADR-0002 registers them as memkernel-owned:
  wiki-studio keeps each byte for byte through `propose` and `promote` and
  does not interpret it, so the governed import can link a page's memory to
  the memory it was exported from.
- **Page ids are opt-in for the bridge.** `api.propose` adds a `page_id` to
  creates only with `assign_page_ids=True`; by default (`False`) it writes
  the caller's bytes unchanged.

Details: [`knowledge-contract.md`](knowledge-contract.md) and
[`adr/0002-page-identity-and-review-keys.md`](adr/0002-page-identity-and-review-keys.md).
The loop cases in `tests/integration/test_release_b_loop.py` (CI job
`memkernel-loop`) check a bridge against these rules.

The contract tests in `tests/test_bridge_contract.py` replay the bridge's
calls against wiki-studio, and `tests/test_snapshot_hazard.py` reproduces
the outer-rollback hazard with a copy of the bridge's snapshot. The
clean-install CI job `memkernel-compat` runs the real packages against a
pinned memkernel revision named in the workflow.

The fixture `tests/fixtures/wiki/` in this repository contains three
exporter-shaped pages (`decision`, `concept`, `workflow`); the test suite
asserts they lint clean, which pins the schema contract between the two
packages. Changing frontmatter keys, page types or directory names needs a
decision record in `docs/adr/` here first.

## document-assistant

A wiki at a custom path, outside `knowledge/wiki`:

```bash
export WIKI_STUDIO_WIKI_DIR="$HOME/assistant/kb"
export WIKI_STUDIO_PROPOSALS_DIR="$HOME/assistant/inbox"

wiki-studio ingest notes/2026-10-12-meeting.md --backend claude
wiki-studio promote "$HOME/assistant/inbox/2026-10-12-2026-10-12-meeting"
wiki-studio query "what did we decide about retrieval order?" --backend claude
```

The same three settings can be passed as `--root`, `--wiki-dir` and
`--proposals-dir`, before or after the verb. Sources and proposal
directories are confined to `--root` (the git toplevel by default);
`--allow-out-of-repo` lifts that for a deliberate external file. Pages
inside the wiki may still cite repo-relative `path:` sources; those are
resolved against `--root`.

## TOHA

TOHA (Task Oriented Harness Automator) is a driver that builds a Jira epic
one ticket at a time with Kiro CLI sessions. Its source is not public; its
use of wiki-studio is described in
[issue 196](https://github.com/gosha70/wiki-studio/issues/196), and this
section records what it relies on. It was measured with wiki-studio 0.10.0;
the same calls were replayed against 0.11.0 with the Python MCP client (not
a Kiro session) and gave the same results, but for the additions listed
below.

**Sessions only propose.** At the start of a run TOHA copies the team wiki,
without `.audit/`, into the run's own folder, and gives every session this
server (install the `mcp` extra as [`mcp-adapter.md`](mcp-adapter.md)
shows; without it `wiki-studio-mcp` exits 2):

```json
{
  "epic-wiki": {
    "command": "<tools_dir>/wiki/bin/wiki-studio-mcp",
    "args": ["--root", "<run folder>",
             "--wiki-dir", "<run folder>/wiki",
             "--proposals-dir", "<run folder>/wiki-proposals",
             "--disable-tool", "promote",
             "--by", "<user>"]
  }
}
```

The host is set to run `find`, `read_page` and `propose` without asking and
to refuse every other tool. A session finds pages with `find(question)`,
reads one with `read_page(path)`, and proposes a correction as one
`propose` call: an `update` edit carrying the whole new page and the
`sha256` that `read_page` returned as `base_sha256`, or a `create` edit, and
a `rationale`. The search cache and the lock are written into `--root`, the
run folder. Before a run, TOHA probes `wiki-studio-mcp --help` (exit 0 when
the server can start).

**The driver reads the proposals.** After each session TOHA lists the new
folders under `wiki-proposals/`, skipping names that start with a dot
(`.applied/` is wiki-studio's own), and reads from each `plan.json` the
`rationale` and, per edit, `path`, `action`, `preview` and `base_sha256`
([`patch-set-format.md`](patch-set-format.md)). Two updates of one page
with the same `base_sha256` cannot both be promoted, and TOHA says so.

**A person promotes.** After the run a person copies a proposal into the
team wiki's proposals folder and promotes it there, a dry run first:

```bash
wiki-studio promote --root . --wiki-dir wiki --proposals-dir proposals --by "$USER" --dry-run proposals/<name>
```

The dry run prints `dry-run: staged snapshot validated; would apply N
edit(s)`; the real run prints `applied N edit(s) from <name>; archived to
.../proposals/.applied/<name>`. When the page changed in the team wiki
after the run, the promote is refused (exit 9) and nothing is written.

**What 0.11.0 changes for this use.** None of the above changes. Three
things are added:

- A tool call with an argument the tool does not take is refused (exit 4;
  0.10.0 ignored the argument). The error names the arguments the tool
  takes.
- The server lists a ninth tool, `similar`.
- The `propose` result and each `create` edit in `plan.json` gain a
  `similar_pages` key (`WIKI_STUDIO_SIMILAR_PAGES=off` turns the hint off).

## Any host: similar pages on request

`api.similar` ships from 0.11.0 ([CHANGELOG](../CHANGELOG.md)). For one page
already in the wiki
it lists the pages most like it, ranked as the `propose` hint ranks them (the
`similar_pages` of a `create` in `plan.json`). It is a hint on request, never
a check or an alert: a listed page may have nothing to do with the one asked
about. On the command line, `wiki-studio similar <page> [--json]` makes the
same call. Over MCP, the `similar` tool of `wiki-studio-mcp` takes the page
as `path` and returns the same object ([`mcp-adapter.md`](mcp-adapter.md)).

### The call and its result

```python
def similar(page: str | os.PathLike[str], paths: WikiPaths) -> SimilarResult: ...

@dataclass(frozen=True)
class SimilarResult:
    path: str                                 # the page, wiki-relative and normalised as read_page does
    page_type: str | None                     # the page's page_type as the hint reads it
    pages: tuple[discovery.SimilarPage, ...]  # best first, at most 5; each has path and title
    error: str | None                         # None, or why the list was not computed (the hint's text)
    warnings: tuple[str, ...]                 # search cache warnings
```

`page` and `paths` are the only parameters: the number of pages, the ranker,
a page cap, a byte budget and an on/off switch cannot be passed. `warnings`
are returned to the caller and never emitted as Python warnings.

`as_dict()` returns the same result as JSON-ready data, keys in this order:

```text
{"path", "page_type", "pages": [{"path", "title"}], "error", "warnings": [...]}
```

`pages` has exactly the shape of `edits[].similar_pages` in `plan.json`
([`patch-set-format.md`](patch-set-format.md)). There is no score: the ranker
returns an order, not a number.

### The rule

With `rel` the normalised path and `text` the page's text as `api.read_page`
read it, `api.similar` makes exactly one ranking call and returns its list,
error and warnings unchanged:

```python
discovery.similar_pages(paths, text, exclude=frozenset({rel}))
```

This is the function the hint calls, so the ranker, the query (the
frontmatter title, one space, the body), which pages are eligible, the
page-type rule, the limit of 5 and the behaviour without FTS5 are the hint's.

**What is claimed.** On one wiki state (the same index-linked pages with the
same bytes, and the same search cache path), `api.similar(page, paths)`
equals that call.

**What is not claimed.** The list need not equal the hint the page got when
it was proposed. Then the page was not in the wiki. Now it is indexed, so its
words count in the ranker's (bm25) word statistics, and it is dropped only
after the ranking; other pages may also have been added, changed or
superseded since. The [similar-pages study](../eval/similar/README.md)
measured the hint's case, with the query page left out of the index. This is
the one difference between what was measured and what the lookup does; its
effect has not been measured.

**A copy of the page.** Let P be a page in the wiki, and Q a `create` under
another path with P's `page_type`, frontmatter `title` and body. Q is
proposed with the hint on, and its proposal edits no other content page (an
`index.md` or `log.md` append is allowed). Proposing Q changes nothing the
ranking reads, so on one wiki state Q's hint and P's lookup rank the same
pages with the same query:

- **The rule:** Q's hint with P removed is the start of P's lookup, in the
  same order. When P is in Q's hint, the hint holds P and the lookup's first
  4 pages; otherwise it equals the lookup's first 5. Either list is shorter
  when fewer pages match.
- **Not a rule:** that P comes first in Q's hint. bm25 normalises by length
  and weights the fields, so a denser page can outrank an identical copy.

### Refusals and exit codes

Checked in this order. A refusal raises an existing error class, whose exit
code is the one shown, and writes nothing. The last three rows are results,
not refusals.

| Case | Raised | Exit code |
|---|---|---|
| `page` is absolute, is `.`, or escapes the wiki with `..` | `PathOutsideRootError` | 7 |
| a symlink on `page`'s path | `PathOutsideRootError` | 7 |
| no such page, or it cannot be read | `SourceMissingError` | 5 |
| the page is not valid UTF-8 | `ContractViolationError` | 4 |
| no usable `index.md`: missing, not a regular file (a symlink included), unreadable, not UTF-8 or empty | `SourceMissingError`, with `find`'s message | 5 |
| FTS5 is not available | nothing: `pages` is empty, `error` is `FTS5 not available: <reason>` | 0 |
| the ranking raises `ContractViolationError` or `sqlite3.Error` (for example, a `WikiPaths` built directly with the search cache inside the wiki) | nothing: `pages` is empty, `error` is `not computed: <class>` | 0 |
| the search cache cannot be used | nothing: the pages are ranked in memory, with one entry in `warnings` | 0 |

A list that could not be computed is a result, never an exception, and there
is no fallback to the `index-first` ranker. Check `error` before reading an
empty `pages` as "nothing similar".

A mistyped `WIKI_STUDIO_SIMILAR_PAGES` fails earlier, while the paths are
built, as it does for every call: `WikiPaths.for_root` and
`WikiPaths.resolve` raise `ValueError`, and the CLI exits 1.

### Edges

- **Nothing to list.** When no other index-linked, non-superseded page of the
  page's type matches, `pages` is empty and `error` is None.
- **No `page_type`.** A page without one is compared with the other pages
  without one, as in the hint.
- **A superseded page, or one `index.md` does not link,** can be looked up
  like any other. It is never listed for another page, so the older page of a
  `superseded_by` pair never appears in a list.
- **`index.md` and `log.md`** are accepted, as `api.read_page` accepts them,
  and never listed.
- **The page itself** is left out by its normalised path. Index links are
  normalised the same way, so a page linked as `./decisions/x.md` is left out
  too.
- **Letter case.** Give the path as `index.md` links it (as `read` and the
  hint's lines print it). On a case-insensitive file system another letter
  case reads the same file but does not equal the page's index link, so the
  page can list itself first: `decisions/Retry-Backoff.md` can list
  `decisions/retry-backoff.md`.
- **The off switch does not apply.** `WIKI_STUDIO_SIMILAR_PAGES=off` (or
  `similar_pages=False` on the paths) turns off the hint in `propose`, not a
  lookup someone asked for.
- **The figures are the hint's.** Any figure given for the lookup, in the
  README or elsewhere, comes from the
  [hint's measurement](../eval/similar/report.md), with the one difference
  stated under "The rule". Nothing new was measured for the lookup.

### What it reads and writes

It reads the page once for the query, `index.md` for the check above, and,
through the ranking, `index.md`, the pages it links and the wiki's manifest
(its `wiki_id` identifies the search cache).

It writes only the search cache (beside the wiki by default, or where
`--search-cache` or `WIKI_STUDIO_SEARCH_CACHE` puts it), through
`search_index.py` and only when FTS5 is available, as `find` does with the
`fts5` ranker.
Nothing in the wiki directory changes, and no proposal, query log or ingest
log is written. It takes no wiki lock, resolves no backend and calls no
model.

It is one page per call, and it is not an alert. Nothing runs unless asked,
and nothing is flagged or counted in `findings`, `nightly` or `lint`. Do not
loop it over every page to find duplicates: the
[duplicate-audit study](../eval/duplicate_audit/report.md) measured a rule of
that kind, and it flagged 284 pairs to find 6 of the 8 real ones.
