---
pitch_id: 121-similar-lookup
title: "Similar pages on request: for one existing page, list the 5 pages of its page type most like it, ranked exactly as the propose-time hint ranks them; a read-only, model-free lookup a curator runs (a CLI verb), a host calls (the library) and an agent calls over MCP (a ninth tool), not an alert, so no false-flag bar applies and the hint's measurement is the evidence"
appetite: 2w
bet_status: shipped
cycle: "16"
circuit_breaker: "Core is S1 (api.similar: one existing page in, the hint's list out, through discovery.similar_pages with the page itself excluded), S2 (the wiki-studio similar verb with --json), S3 (the library and CLI tests: ranking parity with the hint, the exclusions, every error path, nothing written into the wiki, no model, no lock) and S4's README section and CHANGELOG [Unreleased] entry. S6 (the ninth MCP tool similar, the ADR-0003 amendment, the eight-to-nine changes in the adapter, its trace and tests and the conformance suite, docs/mcp-adapter.md and the host-run note) is in the bet by the owner's D2 and is cut before the verb. Cut order for the extras, first to last, each with its trigger: (1) any time after the build PR is in review: S5, issue 121's final-comment draft, which the main session can write after the merge; (2) end of week 1, if S1 is not downhill: the info capability (D3) is dropped, and the docs say a host detects the lookup by package version; (3) middle of week 2, if S6 is not downhill: the MCP tool is cut whole (tool, ADR-0003 amendment and suite change go together, so ADR-0003, the adapter and the suite stay at eight), a follow-up issue carries it, and issue 121 still ends with the build PR as D6 decided; (4) end of week 2, if S2 is not downhill: the library function ships with its tests and docs (with the MCP tool if S6 is done), issue 121 stays open and is named in the PR only as 'issue 121', and a follow-up issue carries the verb. End of week 2: what has merged waits under [Unreleased]. Only the owner calls a cut; a build session never takes one on its own reading of a trigger. Never, to save time or otherwise: a findings kind, an alert, a nightly section or a loop over every page; a model or backend on the path; a write into the wiki (promoter.py stays the only writer; the search cache is written only by search_index.py, as find writes it); a WikiLock; a change to the propose hint's behaviour, to discovery.similar_pages' ranking, RankerConfig, the search cache format or find's ranking; a new page-schema key, page type or body convention; a new exit code; a runtime dependency; an MCP tool other than similar, an argument on it beyond path, or the tool without the ADR-0003 amendment and the suite change in the same PR; an edit to conformance/mcp/scenario.md or to a recorded host run under conformance/runs/; a release or any edit to release PR #131; a write in another repository; a closing keyword before an issue number anywhere but the one D6 places in the build PR body; weakening or skipping a test."
shaped_by: "pitch-shaper (Claude Code) for gosha70"
shaped_date: 2026-12-17
---

<!-- Shape-Up pitch. Origin: https://github.com/gosha70/wiki-studio/issues/121 (open). The owner's comment there of 2026-11-26 keeps it open "for the after-the-fact audit". The owner's direction of 2026-12-17, given directly in the session: a lookup, not an alert; a curator asks, for one existing page, which pages are most like it, using the same ranker as the propose hint; no false-flag bar applies, the hint's measurement is the evidence, and issue 121 can then be closed with the record of what was measured, before the next release. Evidence: eval/duplicates/report.md (cycle 10), eval/similar/report.md (cycle 11, the one pass), eval/duplicate_audit/report.md (cycle 12), eval/near_copy/report.md (cycle 13). Templates: specs/pitches/121-similar-pages-at-propose/pitch.md and specs/pitches/154-harness-guidance-pages/pitch.md. -->

# Pitch: Similar pages on request

## Problem

Issue 121 asks whether wiki-studio can tell a curator that two pages
already in the wiki record the same thing. Four cycles worked on it.
Cycle 11 shipped the only thing that passed its bar: when a page is
proposed, `propose` lists the 5 existing pages of the same page type most
like it. That helps at writing time. It does nothing for pages that are
already in the wiki, and copies arrive over time: two agents writing the
same decision weeks apart, a page written before the hint shipped, a
proposal whose `similar:` lines nobody read.

Three after-the-fact alert rules were measured on cycle 10's frozen
corpus (299 pages, 8 true pairs) and all three stopped at their bars:
title-and-summary word overlap found 3 of 8 (cycle 10); mutual rank over
the hint's ranker found at best 6 of 8 with 278 false pairs (cycle 12);
word-triple overlap found 1 of 5 near-copies (cycle 13). On this corpus,
a rule that flags pages unasked either flags too much or almost nothing.

So a curator who suspects a page has a twin has no tool today. `find`
takes a question, not a page; feeding it a page's text by hand gives a
list that includes the page itself, mixes page types and is cut by the
byte budget. The hint's ranking exists only inside `propose`.

## Findings from the code and the evidence

wiki-studio read at main `2e980b9` on 2026-12-17. No score was computed
by the shaper.

1. **The hint's whole rule is one function that takes text, not a
   proposal.** `discovery.similar_pages(paths, text, *, exclude)`
   (`discovery.py` 509-543) builds the query with `similar_query`
   (503-506: the frontmatter title, one space, the body after the
   frontmatter), ranks every eligible page with the `fts5` ranker through
   `select` with no page cap and no byte budget (525-532, constants
   476-477), keeps pages whose `page_type` equals the query page's
   (535-540, `PAGE_TYPE_KEY` 482) and whose path is not in `exclude`, and
   stops at `SIMILAR_PAGES_K = 5` (474). A lookup for an existing page is
   this call with `exclude = {that page's path}`.
2. **Eligibility is `find`'s.** `select` (`discovery.py` 377-462) takes
   only pages linked from `index.md`, never `index.md` or `log.md` (82-85),
   and skips missing, non-regular, non-UTF-8 and superseded pages
   (`_read_eligible` 268-282). Paths are normalised with
   `posixpath.normpath` (418), so an `exclude` built the same way matches.
3. **Without FTS5 the hint does not fall back.** It returns no pages and
   the error `FTS5 not available: <reason>` (522-524); a
   `ContractViolationError` or `sqlite3.Error` from ranking gives
   `not computed: <class>` (533-534). `find`, by contrast, falls back to
   `index-first` (400-404).
4. **No scores exist to show.** `rank_cached` returns ranked paths and at
   most one warning (`search_index.py` 314-318, 611-636); `SimilarPage`
   holds only `path` and `title` (`discovery.py` 487-492). The cycle 11
   pitch chose no score floor because bm25 scores are not comparable
   across queries.
5. **Reading ranks writes only the search cache, as `find` does.**
   `select` "writes nothing into the wiki; the `fts5` ranker refreshes its
   search cache beside it" (`discovery.py` 389-392). The cache is written
   only by `search_index.py`, which falls back to an in-memory index with
   one warning on any cache problem and never fails the call
   (`search_index.py` 25, 630-636). No `WikiLock` is taken on this path;
   `api.propose` runs the hint (`api.py` 707) before it takes its lock (715).
6. **The hint's callers.** `api._similar_for_creates` (`api.py` 741-752)
   calls `similar_pages` once per `create`, excluding the proposal's own
   paths, and passes cache warnings through `_warn_advisory` (755-768).
   `write_patch_set_dir` records `[{"path", "title"}]` best first, or the
   error (`ingestor_multi.py` 65-66, 331-333). The CLI prints
   `similar: <edit path>: <listed path>  <title>` to stderr
   (`cli.py` 664-682); the MCP `propose` result carries the same list
   (`mcp_adapter/tools.py` 117-134).
7. **An existing page is read with the wiki boundary checked.**
   `api.read_page` (`api.py` 1137-1162) normalises the path and refuses an
   absolute path, a `..` escape or a symlink with `PathOutsideRootError`
   (exit 7, via `_wiki_relative_page` 1114-1134), a missing page with
   `SourceMissingError` (exit 5) and non-UTF-8 bytes with
   `ContractViolationError` (exit 4). `api.find` raises exit 5 when the
   wiki has no `index.md` (1384-1387).
8. **The off switch is scoped to `propose`.** `WIKI_STUDIO_SIMILAR_PAGES`
   is read into `WikiPaths.similar_pages` by both constructors
   (`paths.py` 335-348, 435); README 533 describes it as "whether
   `propose` lists similar pages". `propose_guidance` turns it off for its
   staging copy (`api.py` 908). A mistyped value already exits 1 on every
   CLI verb, because `_paths_from_args` resolves the paths first
   (`cli.py` 627-636).
9. **A new verb is cheap and has precedent.** Verbs are an argparse
   subparser each (`cli.py` 207-622) plus an entry in `_VERBS`
   (1170-1184), which the legacy single-source shim consults
   (1221-1223). `find` and `read` were added the same way.
10. **MCP is fixed at eight tools, in one list per side.** ADR-0003's
    tool contract says "Exactly eight tools" (`docs/adr/0003-...md` 120).
    On the adapter side the set is `config.TOOL_NAMES` (`mcp_adapter/config.py`
    31-48), which drives the registry (`tools.py` 148-160), `--disable-tool`
    (config.py 141-171, 197-205), the launch line and `info`'s
    `adapter.tools`; the parser's description says "eight tools" (101). The
    adapter-agnostic suite keeps its own copy, `run.TOOL_NAMES`
    (`conformance/mcp/run.py` 74-91), and `tests/test_mcp_conformance.py` 81
    asserts the two are equal. `tests/test_mcp_adapter.py` 725-733 compares
    the listed tools with `TOOL_NAMES`, so it follows the constant.
11. **Capabilities.** `contract.CAPABILITIES` (`contract.py` 106-135) is
    what `info` advertises; `docs/knowledge-contract.md` 119-127 lists them
    and says a test checks each resolves to a verb, an API function or a
    key (`tests/test_info_contract.py` 210). The propose hint added no
    capability; cycle 15's `harness-guidance` did.
12. **The measurement fits a lookup closely, with one difference.** The
    cycle 11 study ranked each query page against the other 298 pages, the
    query page itself left out of the index (`eval/similar/README.md`
    68-71), same page type, k = 5, title plus body: the partner was in the
    top 5 in 11 of 13 tries (`eval/similar/report.md`). That is the lookup's
    question. The difference: in a live wiki the looked-up page is in the
    index and is dropped from the list after ranking, so bm25's collection
    statistics include it. The ranking of the other pages can shift
    slightly; nobody has measured by how much.
13. **Every tool needs a result-key entry in the trace.** The trace keeps
    only the known keys of each tool's result, from `TOOL_RESULT_KEYS`
    (`mcp_adapter/trace.py` 118-147). Argument keys come from the method
    signature (`_argument_keys`, 150-155), and `_summary` returns `None` for a
    tool that has no summary (281-284). `tests/test_mcp_adapter.py` 677-680
    calls every tool and checks its result keys against that table, so a
    ninth tool without an entry fails CI. The trace records key names and
    counts, never a path or page text (ADR-0003, Trace), so a `similar` call
    leaks nothing new.
14. **Errors and arguments come from the adapter, not each tool.**
    `server.as_tool` turns an `IngestError` or `ValueError` into an error
    result `{error, exit_code, message}` and anything else into
    `InternalError` (`mcp_adapter/server.py` 58-83, `tools.error_payload`
    67-78). The input schema is built from the method's signature, and
    case 2 refuses any property in `FORBIDDEN_PROPERTIES` (`run.py` 92-106).
    No tool carries MCP annotations such as a read-only hint: `build_server`
    registers each one with only a name and description (`server.py`
    86-91). Read-only is a property of the contract, not of an annotation.
15. **Recorded host runs are checked against the current tool set
    exactly.** `check_host_run` case 2 requires every `tools/list` in the
    trace to name exactly `sorted(TOOL_NAMES)` and every call to be in that
    set (`run.py` 887-897). It also requires the manifest's
    `scenario_sha256` to equal the current `scenario.md` (868-871). The two
    recorded runs under `conformance/runs/` (2026-10-28 and 2026-10-29,
    Claude Code 2.1.312) listed eight tools. The 2026-10-29 run's recorded
    verdict is `passed`, cases 2-9 proved, and `docs/compatibility.md` 50
    cites it for 0.8.0. No test re-checks the committed runs: the tests
    build synthetic runs (`tests/test_mcp_conformance.py` 422-560).
    `scenario.md` names no tool set; it lists ten steps over `find`,
    `read_page`, `propose`, `promote` and `review_state`.
16. **The suite has no case per tool.** Its twelve cases (`run.py` 154-167)
    cover the surface (2), `find`, `read_page`, `propose`, `promote`, the
    guarded update, name containment, approval, lint and stdout. `info`,
    `findings` and `review_state` have no case of their own.

## Appetite

**2w, still.** Work content for an LLM executor is about 9.5-13 hours:
6-9 hours for S1-S5, plus 3.5-4 hours for S6, the MCP tool the owner added
under D2. That is about one and a half working days of executor time,
well inside two weeks. The owner suggested 1w or 2w; 1w is not an
allowed appetite (`validate-pitch.sh` accepts `2w`, `4w`, `6w`). The
wall-clock time goes to review gates, not code: the spec bundle's
external review, the approval, the build PR's external review and the
`reviewed` label. S6 adds one review surface, the ADR-0003 amendment, and
that surface is the reason the tool is cut before the verb (circuit
breaker 3). If the build PR merges in week 1, the cycle ends early.

| Scope | Estimate |
|-------|----------|
| S1 `api.similar` | 1-1.5h |
| S2 The `similar` verb | 1-1.5h |
| S3 The library and CLI tests | 2-3h |
| S4 Documents, capability, CHANGELOG | 1.5-2h |
| S5 Issue 121's final-comment draft | 0.5h |
| S6 The MCP tool `similar`, ADR-0003, the suite | 3.5-4h |
| **Total** | **9.5-13h** |

Lessons carried from cycles 11 to 15: auto-build sessions cannot run
Python, so any reading on the frozen corpus (only with D5's alternative)
is a main-session step at a pause; only the owner calls a cut (cycle 15's
US4 session took one on its own); after `done`, check each phase's files
and test count before trusting it.

## Solution shape

```
wiki-studio similar <page> [--json]          (S2; curator)
MCP tool similar {path}                      (S6; agent over MCP)
api.similar(page, paths) -> SimilarResult   (S1; host, library; both above call it)
  -> read the page with read_page's boundary checks       exit 7 / 5 / 4 as read
  -> no index.md                                           exit 5 as find
  -> discovery.similar_pages(paths, text, exclude={page})  unchanged; the hint's rule
       query  = title + body after the frontmatter
       pages  = index-linked, not superseded, same page_type, not the page itself
       list   = top 5, best first, no score
  -> stdout: "1. <wiki path>  <title>" ... | --json object
```

**Ranking parity.** The lookup calls `discovery.similar_pages` itself,
so there is one rule and one code path: the same ranker, query rule,
eligibility, page-type rule, k and FTS5 behaviour as the hint. The only
argument that differs is `exclude`, which holds the looked-up page's
normalised path. Nothing in `discovery.py` changes.

**The library function.** `api.similar(page, paths)` returns a frozen
`SimilarResult`: `path` (wiki-relative, normalised), `page_type` (or
`None`), `pages` (a tuple of `discovery.SimilarPage`, best first),
`error` (`None`, or the hint's own error text) and `warnings` (search
cache warnings, as `find` returns them), with an `as_dict()` that is the
`--json` object. It reads the page with `read_page`'s checks, raises
`SourceMissingError` when the wiki has no `index.md` (as `find`), calls
no model, takes no lock and writes nothing but the search cache. Added to
`api.__all__` (`api.py` 137) and documented for hosts in
`docs/consumers.md`. The name `similar` avoids clashing with
`discovery.similar_pages`, which `api.py` already imports (65).

**The CLI verb (D1).** `wiki-studio similar <page> [--json]`, with the
global location options. Text form on stdout: one line per page,
`<rank>. <wiki path>  <title>`, wiki-relative as in the hint's `similar:`
lines and as `read` takes them, so a curator can pass a line straight to
`read`. An empty list prints one line saying no other index-linked,
non-superseded page of that page type matched. When the list was not
computed (no FTS5, a ranking error), stderr gets
`similar: <page>: not computed (<error>)`, as the hint prints it, and the
exit is 0: the hint never fails on this, `find` never fails on FTS5, and
no new exit code is allowed. Search cache warnings print to stderr as
`find` prints them (`cli.py` 1152-1153). No `--ranker`, `--max-pages` or
`--max-bytes`: they would break parity with the measured rule.

**Behaviour at the edges.**

- A missing page: exit 5. Outside the wiki or through a symlink: exit 7.
  Not UTF-8: exit 4. All from `read_page`, no new code.
- A page with no peers of its type: an empty list, exit 0.
- A page with no `page_type`: the rule compares `None` with `None`, as the
  hint does, so it lists other pages without a `page_type`. Kept for
  parity and documented.
- A page that is superseded, or not linked from `index.md`: looked up like
  any page; it is a query, not a candidate. `index.md` and `log.md` are
  accepted as `read` accepts them and are never listed (finding 2).
- A pair already marked with `superseded_by`: the older page is never
  listed, as in `find`. That pair is already recorded; the lookup is for
  pairs nobody has marked.
- `WIKI_STUDIO_SIMILAR_PAGES=off` does not turn off an explicit lookup
  (D4); a mistyped value exits 1 as on every verb (finding 8).

**The MCP tool (D2).** A ninth tool, `similar`, as thin as `read_page`:
`WikiTools.similar(self, path: str)` returns
`api.similar(path, self.config.paths).as_dict()`. It follows ADR-0003's
rules for every tool:

- *One argument, `path`*, wiki-relative, named as `read_page` names it.
  It has no `ranker`, `max_pages`, `max_bytes`, `k`, root, directory,
  backend or actor argument, so case 2's forbidden-argument check passes
  unchanged (finding 14).
- *The result is the CLI's `--json` object*: `{path, page_type, pages,
  error, warnings}`, with `pages` as `[{path, title}]` best first, the
  shape of `propose`'s `similar_pages` entries. A list that could not be
  computed (no FTS5, a ranking error) is a normal result whose `error` is
  set. It is not an error result, just as the CLI exits 0 for it.
- *Errors through the adapter*: a missing page is `SourceMissingError`
  exit 5, a page outside the wiki or through a symlink is
  `PathOutsideRootError` exit 7, a non-UTF-8 page is
  `ContractViolationError` exit 4, and a wiki with no `index.md` is exit 5,
  each as `{error, exit_code, message}` through `as_tool`. The tool adds no
  error handling of its own.
- *Read-only and model-free*: the same call as the CLI. It takes no lock,
  writes only the search cache, and its results carry no warnings that
  need capturing, because `api.similar` returns them rather than emitting
  them. It gets no MCP annotation, since no tool has one (finding 14).
- *The off switch*: the server resolves `WIKI_STUDIO_SIMILAR_PAGES` at
  launch (`mcp_adapter/config.py` 173), and the tool ignores it, as D4
  decided for every surface.
- *The surface around it*: `TOOL_SIMILAR` joins `config.TOOL_NAMES`, so
  `--disable-tool similar`, the launch line and `info`'s `adapter.tools`
  follow without new code. `trace.TOOL_RESULT_KEYS` gains the five keys,
  and the trace keeps no summary for it (`_summary` returns `None`).

**ADR-0003 is amended in place.** The amendment follows the repository's
one precedent: ADR-0002's 2026-12-01 amendment added an `Amended:` line
under its header and changed the Decision text where the contract lives
(`docs/adr/0002-...md` 7-8, 25-27). No accepted ADR here has been
superseded by a new one. The amendment adds `- Amended: <date>, issue 121:
a ninth tool, similar`. It changes "Exactly eight tools" to nine in the
Surface paragraph (120) and adds a `similar` bullet beside `find` and
`propose`. The bullet says the tool takes only `path`, is read-only, calls
no model and returns the `similar --json` object. Nothing else in the ADR
changes: transport, arguments, errors, actor, trace and `--disable-tool`
already cover it.

**What nine tools mean for the conformance suite and its users.** The
suite's `run.TOOL_NAMES` moves to nine together with the adapter's, and
its messages change from "the eight" to "the nine" (`run.py` 530, 535,
894-897). Who is affected:

- *CI*: `mcp-min`, `mcp-latest` and `tests/test_mcp_conformance.py` run
  the suite against this build's server, so they stay green once both
  lists change in the same PR.
- *A third-party adapter* that implements this tool contract would fail
  case 2 at the new suite until it adds `similar`. None is known: the
  only recorded runs are of `wiki-studio-mcp` itself. A client or host
  that wants the old surface launches with `--disable-tool similar`,
  which lists exactly the eight.
- *The two recorded host runs* listed eight tools. Re-checked with
  `check-host-run` at the new head, case 2 fails (finding 15). They remain
  valid evidence for the commit and version they ran: their manifests
  carry `wiki_studio_commit` and the verdict recorded then, and
  `docs/compatibility.md`'s 0.8.0 row does not change. They are never
  edited or re-recorded; `conformance/runs/README.md` already says a run
  is never overwritten.
- *`scenario.md` is not edited.* It names no tool set, and editing it
  would change the `scenario_sha256` every recorded run is checked
  against.

**Yes, a compatibility note is needed**, and it is short. One paragraph
in `conformance/runs/README.md` and in `docs/mcp-adapter.md`, "Host
runs", says three things. A recorded run is checked with the suite at its
own `wiki_studio_commit`. Runs recorded before the ninth tool fail case 2
at later commits by design. The nine-tool build has no host run until the
owner records one, which is outside CI and needs a model, so it is not in
this bet. The CHANGELOG entry names the ninth tool and
`--disable-tool similar`. `docs/compatibility.md` gains no row: rows are
added at release, and releases are the owner's.

**No new conformance case.** Case 2 proves the surface. The tool's
behaviour is tested in `tests/test_mcp_adapter.py`, as `info`, `findings`
and `review_state` are tested today (finding 16).

**`info` (D3).** One capability, `similar-lookup`, so a host can tell the
build has `api.similar`, the verb and the tool without reading the
version.

**What this is not.** A lookup is not an audit. Nothing runs unless a
curator, a host or an agent asks about one named page, nothing is
flagged, nothing is counted in `findings`, `nightly` or `lint`, and no
after-the-fact alert is built. That is why no false-flag bar applies, and why the
hint's measurement (finding 12) is the evidence (D5). Running the lookup
over every page would be cycle 12's mutual-rank audit again, which
flagged 284 pairs to find 6.

**Issue 121 (D6).** The build PR's body names issue 121 with GitHub's
closing keyword, the one place this bet writes one, so the merge records
it as done. Before the merge, the owner posts the final comment drafted
in S5: what was measured in cycles 10-13, the propose hint, and this
lookup. The PR is checked with `scripts/pre-pr-check.sh` and
`gh pr view <n> --json closingIssuesReferences`, which must list issue
121 and nothing else.

## Scopes

Build order: S1, S2, S3 alongside both, S6, S4, S5. S6 needs only S1.

### S1: `api.similar`, ~1-1.5h

`SimilarResult` and `api.similar(page, paths)` in `api.py`, beside
`read_page`: the boundary-checked read, the `index.md` check, one call to
`discovery.similar_pages` with `exclude=frozenset({rel})`, warnings
returned, not emitted. `as_dict()` gives `{"path", "page_type", "pages":
[{"path", "title"}], "error", "warnings"}`; `pages` has exactly the shape
of `edits[].similar_pages`. `__all__` updated. No change to
`discovery.py`.

### S2: The `similar` verb, ~1-1.5h

The `similar` subparser with `page` and `--json`, `_do_similar`, the
entry in `_VERBS`, help text that says it is a hint on request, never a
check, and names the 5-page, same-page-type rule. Text and JSON output as
in the solution shape; the not-computed line and cache warnings on
stderr; exit codes only from the existing table.

### S3: The library and CLI tests, ~2-3h

In-process CLI tests through `wiki_studio.cli.main(argv)` and library
tests on small fixture wikis:

- parity: for a fixture page, `api.similar` returns exactly what
  `discovery.similar_pages(paths, text, exclude={page})` returns, and a
  page proposed as a copy under a new path gets the looked-up page first
  in its propose hint, with the same remaining order as the lookup;
- the page itself never listed; only its page type; superseded and
  non-index-linked pages never listed; at most 5, best first;
- no FTS5 (the probe patched): no list, the error text, exit 0, no
  fallback to `index-first`;
- a missing page (5), a page outside the wiki or through a symlink (7),
  a non-UTF-8 page (4), no `index.md` (5), an empty list (0);
- `WIKI_STUDIO_SIMILAR_PAGES=off` does not change the lookup;
- nothing under the wiki directory changes (bytes and mtimes compared
  before and after), no lock file is taken, no backend is imported; the
  existing single-writer scan and `test_every_capability_resolves` pass;
- `--json` parses and has the documented keys.

Coverage stays at or above the CI floor.

### S4: Documents, capability and CHANGELOG, ~1.5-2h

A README section `wiki-studio similar <page>` beside `find` (what it
lists, that it is a hint on request and noise-prone, that it misses
rulings that only move a location, the measured figures with a link to
`eval/similar/report.md`, and that it is not an alert); the `similar`
line in README's `WIKI_STUDIO_SIMILAR_PAGES` row (the switch does not
apply); `docs/consumers.md` (the library call); `similar-lookup` in
`contract.CAPABILITIES` and `docs/knowledge-contract.md` 119; the verb in
the CLAUDE.md layout line; `CHANGELOG.md` under `[Unreleased]`, Added.
Every command a page shows gets its cheapest real check (`--help` for
the verb). Release PR #131 is not touched; the owner updates it when
releasing.

### S5: Issue 121's final-comment draft, ~0.5h

`specs/<feature-id>/owner-texts/issue-121-final-comment.md`: one short
comment in plain words, for the owner to post before the build PR
merges. It summarises the record: cycle 10 (3 of 8, bar 6), cycle 11's
hint (11 of 13 tries, shipped), cycle 12 (best 6 of 8 with 278 false),
cycle 13 (1 of 5), the limits (one extracted corpus, development data,
no held-out set), and the lookup as the after-the-fact answer the owner
chose instead of an alert, reachable from the CLI, the library and MCP.
Links to the four reports. It contains no closing keyword.

### S6: The MCP tool `similar`, ADR-0003 and the suite, ~3.5-4h

- *The tool* (~0.75h): `TOOL_SIMILAR` in `mcp_adapter/config.py`
  `TOOL_NAMES`, with "eight" changed to "nine" in the parser description
  (101), the `tools.py` module docstring (3) and the `trace.py` docstrings
  (18, 258).
  `WikiTools.similar(path)` and its registry entry, with a docstring that
  says it is a hint on request, not a check, and names the 5-page,
  same-page-type rule. The `trace.TOOL_RESULT_KEYS` entry.
- *The tests* (~1-1.25h), in `tests/test_mcp_adapter.py`:
  - `similar` is added to the known-keys test (677-680) and to the
    every-tool session (735-778), with a successful call and the error
    results for exit 5, 7 and 4. The exactly-the-tools test (725) follows
    `TOOL_NAMES`; its name, and that of the conformance test at 555, says
    "eight" and is renamed.
  - The result equals `api.similar(...).as_dict()` on the same wiki.
  - An FTS5-less result has `error` set and is not an error result.
  - `--disable-tool similar` lists the eight.
  - A trace line for a `similar` call holds no path.
- *The suite* (~0.5h): `run.TOOL_NAMES` in `conformance/mcp/run.py`, its
  "the eight" messages (530, 535, 894-897) and the propose-only detail
  "the seven work" (707). The equality test
  (`tests/test_mcp_conformance.py` 81) and case 2's tests (555) pass
  unchanged. `scenario.md` and `conformance/runs/` are not touched.
- *ADR-0003* (~0.5-0.75h): the in-place amendment described in the
  solution shape.
- *Documents* (~0.75h): in `docs/mcp-adapter.md`, "exactly eight" (99) and
  a tool-table row for `similar` after `read_page` (108-110). The trace
  section's "eight tools" (217-220), case 2's lines (290-292: "the eight",
  "the other seven") and the host-run section (337) change to nine and
  eight. The compatibility paragraph goes in
  `conformance/runs/README.md` and in `docs/mcp-adapter.md`. README's MCP
  section changes "serves eight tools" (677) and gains the tool. The
  CHANGELOG line names the ninth tool and `--disable-tool similar`.

## Rabbit holes

- **Re-measuring to prove parity.** The study left the query page out of
  the index; a lookup keeps it in and drops it from the list (finding 12).
  *Workaround:* say so in the README and the report link; no new
  measurement by default (D5); never rebuild a private in-memory index per
  lookup to remove the page, which would bypass the cache and differ from
  the hint's code path.
- **Showing scores.** `rank_cached` returns paths only (finding 4).
  *Workaround:* order is the answer; numbering in the text form; no score
  field, no change to `search_index.py`.
- **Growing it into an audit.** An `--all` flag, a `nightly` section or a
  findings kind is cycle 12's mutual rank again. *Workaround:* one page per
  call; anything wider needs new evidence and its own pitch.
- **Tuning the list.** A `--k`, a ranker flag, a floor, a stop list.
  *Workaround:* none; each is an unmeasured rule that breaks parity.
- **The legacy shim.** `_VERBS` decides whether a first positional is a
  verb (finding 9), so `python3 -m wiki_studio similar` now means the verb,
  not a legacy ingest of a source file named `similar`. *Workaround:*
  accept it, as `find` and `read` did; one CHANGELOG line.
- **Making old host runs pass again.** It is tempting to teach
  `check-host-run` the tool set of each run's version, or to re-record
  the runs. *Workaround:* neither. The runs stay as recorded, evidence for
  their own commit, and the compatibility note says so (finding 15). A
  new host run is the owner's, after this bet.
- **A conformance case for `similar`.** A thirteenth case would need fixture
  pages with known neighbours and FTS5 in every tested environment.
  *Workaround:* none in this bet; the adapter tests carry the behaviour,
  as they do for `info`, `findings` and `review_state` (finding 16).
- **Annotating tools.** Adding a read-only hint to `similar` invites doing
  it for all nine. *Workaround:* no annotations; that is a separate
  ADR-0003 question.

## No-gos

- No findings kind, no alert, no `nightly` or `lint` change, no loop over
  every page.
- No model or backend on any path; no change to the rule that `findings`,
  `approve`, `review_state` and `gate_check` reach no model.
- No write into the wiki; `promoter.py` stays the only writer. The search
  cache is refreshed by `search_index.py` exactly as `find` refreshes it.
  No `WikiLock`.
- No change to the propose hint's behaviour, `discovery.similar_pages`,
  `RankerConfig`, the search cache format or `find`'s ranking.
- No page-schema key, page type or body convention (no ADR); no new exit
  code; no runtime dependency; no `patch_set` format change.
- One MCP tool, `similar`, with one argument, `path`, and nothing else on
  the MCP surface: no annotation, no new case, no edit to `scenario.md` or
  to a recorded host run, and no tool without the ADR-0003 amendment and
  the suite change in the same PR.
- No release step and no edit to release PR #131; the owner alone
  decides releases.
- No write in another repository (memkernel, code-copilot-team).
- No closing keyword before an issue number anywhere except the one D6
  places in the build PR body.

## Circuit breaker

Core is S1, S2, S3 and S4's README section and CHANGELOG entry: a
curator can run the lookup, a host can call it, and it is tested and
documented. S6, the MCP tool, is in the bet by the owner's D2. It is cut
before the verb, because a curator needs the verb and an MCP agent is the
newer, wider surface (an ADR amendment and the suite).

1. **Any time after the build PR is in review:** S5 is cut; the main
   session drafts the comment after the merge.
2. **End of week 1, if S1 is not downhill:** the `info` capability (D3)
   is cut; the docs say the lookup is detected by package version.
3. **Middle of week 2, if S6 is not downhill:** the MCP tool is cut whole.
   The tool, the ADR-0003 amendment and the suite change go together, so
   ADR-0003, the adapter and the suite stay at eight. A follow-up issue
   carries the tool. Issue 121 still ends with the build PR, as D6
   decided: the lookup ships for curators and library hosts.
4. **End of week 2, if S2 is not downhill:** the library function ships
   with its tests and docs, and with the MCP tool if S6 is done. Issue 121
   stays open and the PR names it only as "issue 121"; a follow-up issue
   carries the verb.
5. **End of week 2:** what has merged waits under `[Unreleased]`.

Only the owner calls a cut. "Exhausted" means two working weeks. A
third review round on one PR is an escalation to the owner: a fix
session, a cut from the list above, or a hold. The never-list is in the
frontmatter.

## Decisions

Settled by the project or the owner's direction, listed so the spec does
not reopen them:

- **S-1. A lookup, not an alert** (the owner, 2026-12-17). Nothing is
  flagged unasked; no false-flag bar.
- **S-2. The hint's rule, unchanged.** Same function, ranker, query rule,
  eligibility, page-type rule and k = 5; the page itself excluded.
- **S-3. Read-only and model-free.** Writes only the search cache, through
  `search_index.py`, as `find` does; no lock.
- **S-4. Existing exit codes only.** 0, 1, 4, 5, 7 as above.
- **S-5. No release** in this bet; release PR #131 is untouched.

## Open decisions

The owner decided D1-D6 on 2026-12-17, in the main session. D1 and D3-D6
take the default the pitch was shaped on. D2 goes against it: a ninth MCP
tool, now S6. Each `decided:` line below names the choice (owner,
2026-12-17); the alternatives stay as a short record.

- D1: The surface — decided: **`api.similar(page, paths)` plus a new
  verb `wiki-studio similar <page> [--json]`** (owner, 2026-12-17) —
  alternatives not taken: (a) `find --like <page>` (`find`'s `index.md`
  line, byte budget and ranker flags do not apply, and its `--json` object
  would gain a second meaning); (b) `read <page> --similar` (breaks
  `read`'s read-once contract and object); (c) the library function only
  (a curator gets no command).
- D2: MCP — decided: **a ninth tool, `similar`**, a thin wrapper over
  `api.similar` that takes `path` and returns the CLI's `--json` object,
  with ADR-0003 amended in place and the adapter, its trace, its tests and
  the conformance suite moved from eight tools to nine (S6) (owner,
  2026-12-17; against the default) — alternatives not taken: no tool in
  this bet (the default; an MCP-only agent could not run the lookup); an
  optional `like` argument on the MCP `find` tool (`find`'s result would
  gain a second meaning).
- D3: `info` — decided: **one new capability, `similar-lookup`** (owner,
  2026-12-17) — alternative not taken: none, as the propose hint added
  none, with hosts checking the package version.
- D4: The off switch — decided: **`WIKI_STUDIO_SIMILAR_PAGES=off` does
  not apply to an explicit lookup**, on the CLI, the library or MCP; it
  stays the propose hint's switch (owner, 2026-12-17) — alternative not
  taken: `off` turns the lookup off too.
- D5: Evidence — decided: **no new measurement**; the hint's measurement
  is the evidence, with the one difference (finding 12) stated in the
  README (owner, 2026-12-17) — alternative not taken: a non-binding
  reading through the shipped `api.similar` on cycle 10's frozen corpus,
  run by the main session at a pause.
- D6: How issue 121 ends — decided: **the build PR's body names issue
  121 with GitHub's closing keyword, so the merge ends it; the owner posts
  S5's final comment before the merge**; checked with `pre-pr-check.sh`
  and `closingIssuesReferences`, which must list issue 121 alone (owner,
  2026-12-17) — alternative not taken: the PR names it only as "issue
  121", and the owner ends it by hand after the merge.

## Bet log

| Date | bet_status | Note |
|------|------------|------|
| 2026-12-17 | shaping | Drafted from issue 121 (open), the owner's comment of 2026-11-26 and the owner's direction of 2026-12-17 (a lookup, not an alert). Read at main `2e980b9`: `discovery.py` (`similar_query`, `similar_pages`, `select`, eligibility), `search_index.py` (`rank_cached`), `api.py` (`propose`, `_similar_for_creates`, `read_page`, `find`), `cli.py` (`find`, `read`, `_print_similar_pages`, `_VERBS`), `paths.py` (the switch), `contract.py` (capabilities), `mcp_adapter/tools.py`, ADR-0003, `conformance/mcp/run.py`, `docs/knowledge-contract.md`, `docs/patch-set-format.md`, README; `eval/similar/README.md` and `report.md`; the four earlier 121 pitches; cooldowns after cycles 11, 12, 13 and 15. No score computed by the shaper. |
| 2026-12-17 | shaping → shaped | 5 scopes, 2w, work content 6-9h. Core: `api.similar` and the `similar` verb over the unchanged `discovery.similar_pages`, the tests, the README and CHANGELOG. D1-D6 open for the owner with defaults (the shaping agent cannot ask). |
| 2026-12-17 | shaped | The owner decided D1-D6 in the main session. D1, D3, D4, D5 and D6 take their defaults: `api.similar` plus the `similar` verb; the `similar-lookup` capability; the off switch does not apply to a lookup; no new measurement; the build PR's body names issue 121 with GitHub's closing keyword, after the owner posts S5's comment. D2 goes against the default: a ninth MCP tool, `similar`. That adds S6 (3.5-4h): the tool, the ADR-0003 amendment in place (ADR-0002's precedent), the trace's result keys, the eight-to-nine changes in the adapter tests and the conformance suite, `docs/mcp-adapter.md`, and a host-run compatibility note. Recorded host runs fail case 2 at later commits by design; `scenario.md` is untouched. Read for S6: `mcp_adapter/` (`config.py`, `tools.py`, `server.py`, `trace.py`), ADR-0002 and ADR-0003, `tests/test_mcp_adapter.py`, `tests/test_mcp_conformance.py`, `conformance/mcp/` (`run.py`, `scenario.md`, `fixture/`), `conformance/runs/`, `docs/mcp-adapter.md`, `docs/compatibility.md`. Total work content 9.5-13h; 2w still holds. Cut order: S5, then `info`, then S6, then the verb. bet_status unchanged. |
| 2026-12-18 | bet | Bet for cycle 16. |
| 2026-12-18 | building | Cycle 16 started; hill chart initialized. |
| 2026-12-19 | shipped | Cycle 16 closed. S1-S6 done (build PR #192, 128a32b; issue 121 closed). One driver run, no cuts; no release. |
