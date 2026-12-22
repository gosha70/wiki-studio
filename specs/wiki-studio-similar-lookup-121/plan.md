---
spec_mode: full
feature_id: wiki-studio-similar-lookup-121
risk_category: feature
justification: "A new public function in api.py (a semver-bound surface), a new CLI verb (the verb list and exit codes are a contract, and the legacy shim reads the verb list), an info capability, and a ninth MCP tool that amends ADR-0003's tool contract and moves two tool lists, the adapter's trace and the adapter-agnostic conformance suite from eight tools to nine, with recorded host runs that must stay untouched. The lookup must equal the propose hint's ranking without changing discovery.py, write nothing into the wiki, take no lock and reach no model. The owner reviews the api.similar contract before any code. A full spec pins the parity claim and its limits, every refusal, the tool's single argument and error mapping, every eight-to-nine text site, the per-phase truth rule, the hand-opened PR and the cut path before an unattended run."
status: approved
date: 2026-12-18
collaboration_mode: single
origin:
  issue: 121
  urls:
    - https://github.com/gosha70/wiki-studio/issues/121
    - https://github.com/gosha70/wiki-studio/blob/main/specs/pitches/121-similar-lookup/pitch.md
    - https://github.com/gosha70/wiki-studio/pull/188
    - https://github.com/gosha70/wiki-studio/pull/189
  origin_claim: |
    Issue 121 (open) asks whether wiki-studio can tell a curator that two
    pages already in the wiki record the same thing. The owner's comment of
    2026-11-26 keeps it open for the after-the-fact audit. Four cycles worked
    on it: cycle 11 shipped the propose-time hint (the 5 existing pages of a
    new page's type most like it); three after-the-fact alert rules stopped
    at their bars (cycles 10, 12 and 13). The owner's direction of
    2026-12-17, given directly in the session: a lookup, not an alert; a
    curator asks, for one existing page, which pages are most like it, using
    the same ranker as the propose hint; no false-flag bar applies, the
    hint's measurement is the evidence, and issue 121 can then end with the
    record of what was measured, before the next release. The bet pitch
    specs/pitches/121-similar-lookup/pitch.md (merged in PR #188; bet for
    cycle 16 and cycle start in PR #189) carries the owner's decisions of
    2026-12-17: D1 api.similar(page, paths) plus the verb wiki-studio similar
    <page> [--json]; D2 a ninth MCP tool similar taking only path, with
    ADR-0003 amended in place and the adapter, its trace, its tests and the
    conformance suite moved to nine tools (against the default); D3 the info
    capability similar-lookup; D4 WIKI_STUDIO_SIMILAR_PAGES=off does not
    apply to an explicit lookup; D5 no new measurement; D6 the build PR's
    body names issue 121 with GitHub's closing keyword after the owner posts
    S5's final comment. Never: a findings kind, alert, nightly section or
    loop over every page; a model; a write into the wiki or a lock; a change
    to the hint, discovery.similar_pages, RankerConfig, the cache format or
    find's ranking; a schema key, page type, exit code or dependency; an MCP
    tool other than similar or an argument beyond path; an edit to
    scenario.md or a recorded host run; a release; a write in another
    repository.
---

# Plan: similar pages on request (issue 121, cycle 16)

The bet pitch `specs/pitches/121-similar-lookup/pitch.md` is the shaping
record (owner decisions D1-D6 of 17 December; bet and cycle start PR #189).
Its findings were read at main `2e980b9`. The citations were re-checked at
`5adb747` and hold, with the drift listed under "Pitch-citation drift".
Issue 121 was not re-fetched (no shell in the writing session): its words
come from the pitch, and the origin-alignment record at approval reads the
issue itself.

## Facts (checked at 5adb747, 18 December 2026)

The full hash `5adb747dbada28ca16b9de9d322cb8fcfcb7289c` was read from
`.git/refs/heads/specs/wiki-studio-similar-lookup-121`; the local
`.git/refs/heads/main` holds an older `87f6766`. The writing session had no
shell, so nothing was run.

1. **The hint is one function.** `discovery.similar_query` (`discovery.py`
   503-506): the frontmatter title, a space, the body. `similar_pages`
   (509-543): the FTS5 probe first, so no `index-first` fallback (522-524);
   `select` with no page cap and no byte budget (525-532; constants 476-477);
   `ContractViolationError` or `sqlite3.Error` become `not computed: <class>`
   (533-534); pages kept when not in `exclude` and of the query's
   `page_type` (535-542, `PAGE_TYPE_KEY` 482); k = 5 (474); returns
   `selection.warnings` (543). Error prefixes 479-480; `SimilarPage` 487-492;
   `SimilarList` 495-500.
2. **Eligibility.** `select` (377-462): `_read_index` (285-296) gives `""`
   for a missing, non-regular, symlinked, unreadable, non-UTF-8 or empty
   `index.md`, and then an empty selection (409-410); links normalised with
   `posixpath.normpath` (418); `index.md` and `log.md` never candidates
   (82-85, 419); `_read_eligible` drops missing, non-regular, non-UTF-8 and
   superseded pages (268-282).
3. **Ranking and the cache.** `search_index.build_document` (151-163):
   title from the frontmatter (160), body after it (155-162). `SearchIndex.rank`
   ranks only the paths in `order`, ties by `index.md` position (211-239).
   `rank_cached` (611-636): a cache inside the wiki is
   `ContractViolationError` (628, 329-338); any other cache problem ranks in
   memory with one warning (630-636). Only this module opens SQLite, and
   cache state never fails a call (13-25).
4. **The hint's caller writes nothing the ranking reads.** `api.propose`
   (625-738) runs the hint at 707, only when `paths.similar_pages`, before
   `WikiLock` (715), and writes the directory under `paths.proposals_dir`
   (708, 717-719). A proposal's `append-index` is applied only by
   `promote`, so `select` (fact 2) never ranks a proposed page.
   `_similar_for_creates` (741-752) excludes the proposal's normalised paths
   (743) and emits warnings (749-750) through `_warn_advisory` (755-768).
   `plan.json` records `[{"path", "title"}]` (`ingestor_multi.py` 65-66,
   331-333).
5. **The boundary-checked read.** `api.read_page` (1137-1159) through
   `_wiki_relative_page` (1114-1134): 7 for an absolute path, `.` or `..`
   (1124-1125), an escape (1133) or a symlink (1129-1132); 5 when missing
   (1151-1152) or unreadable (1155-1156); 4 when not UTF-8 (1157-1158).
6. **`find`.** `api.find` (1361-1410) raises 5 when `selection.index_md` is
   empty (1384-1387); `FindResult.as_dict` (1322-1345) carries `warnings`.
   `cli._do_find` prints warnings to stderr as `warning: <text>`
   (1152-1153) and `--json` with `indent=2` (1154-1156).
7. **`api.py` imports.** `similar_pages` (65); `SimilarList` under
   `TYPE_CHECKING` (131); `from .review import ReviewState, review_states`
   (123); `__all__` 137-192. Private cross-module imports have precedent
   (`discovery.py` 40, `gate_check.py` 51, `harness_guidance.py` 40-41).
8. **The off switch.** `ENV_SIMILAR_PAGES` (`paths.py` 39-42);
   `_read_switch` raises `ValueError` on any value but `on`/`off`
   (157-168); `WikiPaths.similar_pages` (299-301, 314), read by `for_root`
   (347-348) and `resolve` (435). README 533 describes it as `propose`'s.
9. **The CLI.** The verb list in the top-level description (186-188);
   subparsers (207); `read` (595-608); `find` (611-622);
   `_paths_from_args` (627-636); `_print_similar_pages` (664-682, the line
   forms 679 and 682); `_do_read` (783-790); `_VERBS` (1170-1184); the legacy
   shim consults it (1221-1222); `_report` (1227-1240); dispatch (1252-1266).
   `tests/test_cli_contract.py` keeps its own `_VERBS` (29-43) for the help
   tests (136-156).
10. **`info`.** `contract.py`: "A phase adds its entries when it ships"
    (81-82); `CAPABILITY_*` 106-119; `CAPABILITIES` 120-135.
    `docs/knowledge-contract.md` 119 and 123-127. `tests/test_info_contract.py`
    pins the capabilities (74-92) and requires a resolver for each advertised
    one (218-251).
11. **The adapter.** `config.py`: `TOOL_*` and `TOOL_NAMES` (30-48), "eight
    tools" (101), `--disable-tool` (140-147, 169-171, 204), paths resolved
    with the switch at launch (173-182). `tools.py`: docstring "The eight MCP
    tools" (3), imports (29-38), `error_payload` (67-78), registry (148-160),
    `read_page` (186-189). `server.py`: `as_tool` maps `IngestError` and
    `ValueError` to `{error, exit_code, message}` (58-83); `build_server`
    registers a name and description only (86-92). `trace.py`: "one of the
    eight tools" (18), `TOOL_RESULT_KEYS` (118-147), `TOOL_ARG_KEYS` from
    the signature (150-155), `_tool_names` docstring "The eight tools" (258),
    `_summary` returns None for a tool without one (281-326).
12. **The suite.** `conformance/mcp/run.py`: `TOOL_*` and `TOOL_NAMES`
    (73-91), `FORBIDDEN_PROPERTIES` (92-106), `CASES` (154-167); case 2
    (527-535, "the eight" at 530 and 535); propose-only mode (680-709: the
    expected list follows `TOOL_NAMES` at 686, the calls dict names seven
    tools at 693-701, "the seven work" at 707); `check_host_run`'s
    `scenario_sha256` check (869-871) and surface (887-897: "the eight" at
    894, 896, 897).
13. **The tests that follow the lists.** `tests/test_mcp_conformance.py` 81
    (`run.TOOL_NAMES == TOOL_NAMES`); `record_run` builds a synthetic run
    through the adapter's tools (375-405); 555-564 (a `tools/list` without
    `promote` fails case 2). `tests/test_mcp_adapter.py`:
    `FORBIDDEN_PROPERTIES` (59-73), `FixtureCase` (100-131), known keys
    (661-685, `set(results) == set(TOOL_NAMES)` at 677), the stdio list
    (725-733), every tool (735-778), propose-only (797-818, seven `others`),
    `TestToolWrapper` with `as_tool` in process (929-954, skipped without
    the extra).
14. **The recorded runs.** `conformance/runs/2026-10-28-claude-code-2.1.312/`
    (wiki-studio `910e534`, 0.8.0, verdict `passed: false`) and
    `2026-10-29-claude-code-2.1.312/` (`facfb09`, 0.8.0, `passed: true`);
    `docs/compatibility.md` 50 cites the second. `conformance/runs/README.md`
    15 ("`tools/list` named exactly the eight tools"), 26-28 (a run is never
    overwritten).
15. **The ADRs.** ADR-0002's in-place amendment: the header line (7-8) and
    the Decision text (25-27). ADR-0003: header 1-6, Surface "Exactly eight
    tools" (120-124), in brief (138-149), `--disable-tool` (177-179).
16. **Other eight-tool text** (grep at `5adb747`): `README.md` 677-678 and
    the Status paragraph 700-707 ("one recorded Claude Code run that passed
    `check-host-run`"); `SECURITY.md` 95-97; `docs/mcp-adapter.md` 99,
    108-115 (table), 153-154, 217, 220, 245-248 (the summary's null list),
    290-292, 337. `CHANGELOG.md` 464, 575, 577 are released history.
17. **The house tests.** `tests/test_similar_pages.py`: `DECISION_TEMPLATE`
    (82-87), `decision` (117-118), `add_pages` (319-329), `init_wiki`
    (332-338), `_WikiCase` (341-360), the FTS5 skip (61-62, 207),
    `NeverListedTest` (413-443), the probe patch (515-516), an unusable
    cache (537-538), `rank_cached` patched (569). `tests/test_findings.py`
    212-214 (the no-backend patches); `tests/test_audit.py` 495-508 (the
    single-writer scan).
18. **Release state.** `CHANGELOG.md` `[Unreleased]` 7, `### Added` 9 with
    three entries (the propose hint 11-23). README: `find` 449-477, the
    agent paragraph 479-481, `## Exit codes` 483, `## Library` 581,
    `## MCP` 667-707. `docs/consumers.md` sections at 12, 58 and 231, ending
    at 249. `eval/similar/README.md` 68-71 (the query page left out);
    `report.md` 62 (11 of 13, 1 of 3) and 173-175 (development data, no
    held-out set).

## Pitch-citation drift

Each is a fact, not a fix; the pitch is not edited.

1. **`api.read_page` 1137-1162** (finding 7): the function ends at 1159.
2. **`_summary` returns `None` (281-284)** (finding 13): 281-284 is its
   signature and docstring; the `return None` is at 326.
3. **"the existing single-writer scan and `test_every_capability_resolves`
   pass"** (S3): the second cannot pass unedited. It requires a resolver for
   every advertised capability and the pinned tuple lists them (fact 10), so
   `tests/test_info_contract.py` is edited (spec FR-013; departure 2).
4. **The eight-to-nine sites** (S6): the pitch's list misses `SECURITY.md`
   95-97, `conformance/runs/README.md` 15, `docs/mcp-adapter.md` 245-248
   (the trace summary's null list), README 700-707 (the run "passed"),
   `tests/test_mcp_adapter.py` 797-818 and `run.py` 693-701 (the
   propose-only calls name seven tools, so "the eight work" is true only if
   `similar` is called there) (fact 16; O8, O9).
5. **"Recorded host runs ... the verdict recorded then"** (finding 15): one
   of the two runs recorded a failure (fact 14); the compatibility text says
   each keeps its own verdict, not that both passed.
6. **"api.similar raises `SourceMissingError` when the wiki has no
   `index.md` (as `find`)"** (solution shape): `similar_pages` does not
   report whether `index.md` exists and, without FTS5, never reads it, so
   `api.similar` checks it itself (O3).

Every other file:line the pitch cites holds at `5adb747`.

## Departures from the pitch

Each is recorded so the origin-alignment record at approval can cite it.

1. **Build order and S4's place.** The pitch orders S1, S2, S3, S6, S4, S5.
   Here: US1 the contract (S1), US2 the function and its tests (S1, S3),
   US3 the verb, its tests, the README and the capability (S2, S3, S4), US4
   the tool (S6, with its own documents as the pitch lists), US5 the draft
   (S5). S3 ships with the code it tests because the driver's gate runs
   coverage at 92 percent after every phase; S4's documents ship with the
   surface they describe, so each phase is true on its own diff and cut 3
   can remove US4 whole without touching S4.
2. **`tests/test_info_contract.py` and `tests/test_cli_contract.py` are
   edited** (drift 3; O10): one pinned capability, one resolver, one verb.
3. **The eight-to-nine change covers the sites the pitch missed** (drift 4;
   O9).
4. **The suite's propose-only calls gain `similar`** (O8), so "the eight
   work" is true. No case is added.
5. **One conformance test pins the compatibility note**:
   `test_an_eight_tool_trace_fails_case_2` (spec FR-020).
6. **The parity check is split in two** (spec FR-003, FR-010): the rule
   (the copy's hint without P is a prefix of the lookup) and a fixture-only
   claim (P first). The pitch's S3 wording "the same remaining order as the
   lookup" holds as that prefix relation: the hint stops at 5 with P in it.
7. **The invariant audit is US5's last task**, so cut 3 cannot remove it.
8. **The run ends at the milestone after US5 and the build PR is opened by
   hand** (O12), because the owner posts S5's comment before the merge and
   the PR body carries D6's keyword.

Close target: issue 121, by the hand-opened build PR (D6), unless cut 4 is
taken. No other issue is named for closure.

## Architecture decisions

- **ADR-1: Contract, function, verb, tool, draft.** Each lands before the
  next depends on it; the owner reviews the contract before any code.
- **ADR-2: One rule, one code path.** The lookup is one call to
  `discovery.similar_pages` with `exclude = {rel}`; `discovery.py` does not
  change.
- **ADR-3: Not computed is a result.** No FTS5 or a ranking error is
  `error` with exit 0 on every surface; only the read and the index check
  raise.
- **ADR-4: The tool is the adapter's.** One argument, the existing error
  mapping, no summary, no annotation; both tool lists, the ADR and the suite
  move in one phase.
- **ADR-5: Each phase is true on its own diff;** nothing is released.

## Files

| File | Phase | Change |
|---|---|---|
| `docs/consumers.md` | US1, US3, US4 | FR-001-FR-006; one sentence each for the verb and the tool |
| `src/wiki_studio/api.py` | US2 | FR-008 (additions; import lines extended) |
| `tests/test_similar_lookup.py` (new) | US2, US3 | FR-010, FR-011, FR-015 |
| `CHANGELOG.md` | US2, US3, US4 | FR-009, one sentence each from FR-014 and FR-019 |
| `src/wiki_studio/cli.py` | US3 | FR-012 |
| `src/wiki_studio/contract.py`, `docs/knowledge-contract.md`, `tests/test_info_contract.py` | US3 | FR-013 |
| `README.md` | US3, US4 | FR-014; FR-019 (MCP section) |
| `CLAUDE.md`, `tests/test_cli_contract.py` | US3 | FR-014; FR-015 |
| `src/wiki_studio/mcp_adapter/config.py`, `tools.py`, `trace.py` | US4 | FR-016, FR-017 |
| `conformance/mcp/run.py` | US4 | FR-017 |
| `docs/adr/0003-optional-mcp-dependency-and-tool-contract.md` | US4 | FR-018 |
| `docs/mcp-adapter.md`, `conformance/runs/README.md`, `SECURITY.md` | US4 | FR-019 |
| `tests/test_mcp_adapter.py`, `tests/test_mcp_conformance.py` | US4 | FR-020 |
| `specs/wiki-studio-similar-lookup-121/owner-texts/` (new) | US5 | FR-021 |

## Interfaces

```python
# src/wiki_studio/api.py (US2, additive)
from .discovery import PAGE_TYPE_KEY, _read_index      # added to the existing import block
from .review import frontmatter_value                  # added to the existing import line

@dataclass(frozen=True)
class SimilarResult:
    path: str                         # rel: wiki-relative, normalised (read_page's path)
    page_type: str | None             # frontmatter_value(text, PAGE_TYPE_KEY)
    pages: tuple[SimilarPage, ...]    # discovery.SimilarPage, best first, at most SIMILAR_PAGES_K
    error: str | None                 # None | "FTS5 not available: <reason>" | "not computed: <class>"
    warnings: tuple[str, ...]         # search cache warnings, returned, never emitted
    def as_dict(self) -> dict[str, Any]: ...
    # {"path", "page_type", "pages": [{"path", "title"}], "error", "warnings": [...]}

def similar(page: str | os.PathLike[str], paths: WikiPaths) -> SimilarResult: ...
    # read_page (7, 5, 4) -> _read_index empty: SourceMissingError (5, find's message)
    # -> similar_pages(paths, text, exclude=frozenset({rel})) -> SimilarResult

# src/wiki_studio/cli.py (US3)
SIMILAR_NONE_LINE = "no other index-linked, non-superseded page of this page type matched."
def _do_similar(args: argparse.Namespace) -> int: ...

# src/wiki_studio/contract.py (US3)
CAPABILITY_SIMILAR_LOOKUP = "similar-lookup"

# src/wiki_studio/mcp_adapter/config.py and conformance/mcp/run.py (US4)
TOOL_SIMILAR = "similar"              # appended last to TOOL_NAMES in both

# src/wiki_studio/mcp_adapter/tools.py (US4)
def similar(self, path: str) -> dict[str, Any]:
    return api.similar(path, self.config.paths).as_dict()

# src/wiki_studio/mcp_adapter/trace.py (US4)
TOOL_RESULT_KEYS[TOOL_SIMILAR] = frozenset({"path", "page_type", "pages", "error", "warnings"})
```

The text form, on the fixture of spec FR-010 (paths and titles invented):

```text
$ wiki-studio similar decisions/retry-backoff.md
1. decisions/retry-backoff-jitter.md  Retry backoff jitter
2. decisions/retry-budget.md  Retry budget
...
```

Not computed: stdout empty; stderr
`similar: decisions/retry-backoff.md: not computed (FTS5 not available: <reason>)`;
exit 0. The `--json` object, the MCP result and `as_dict()` are the same
object.

## Phases (one auto-build phase per `## US<n>:` group of tasks.md)

Every phase's gate is the full gate of the spec's Constraints.

| Phase | Scope | FRs | What | Phase tests | Pause after |
|---|---|---|---|---|---|
| US1 | S1 | FR-001-FR-007 | the contract section in `docs/consumers.md` | the full suite (no new test) | **yes**: the owner's review and sign-off |
| US2 | S1, S3 | FR-008-FR-011 | `api.similar`, CHANGELOG, library tests | `test_similar_lookup`, `test_similar_pages`, `test_audit` | no |
| US3 | S2, S3, S4 | FR-012-FR-015 | the verb, the capability, README, `CLAUDE.md`, CLI tests | `test_similar_lookup`, `test_info_contract`, `test_cli_contract` | no |
| US4 | S6 | FR-016-FR-020 | the tool, nine in both lists, ADR-0003, docs, MCP tests | `test_mcp_adapter`, `test_mcp_conformance` | no |
| US5 | S5 | FR-021-FR-022 | the comment draft, the invariant audit | the full suite | **yes**: the run ends; the build PR by hand |

Size estimate: US1 about 80 lines, US2 about 400 (function about 60, tests
about 330), US3 about 300, US4 about 300, US5 about 40.

## Runs, pauses and script runs (the lessons of cycles 11-15, built in)

1. **Sessions cannot run Python; the driver's gate can.** No phase runs a
   script to produce committed data. D5: no measurement in this bet. The
   main session re-runs the gate on the branch head at the end before
   trusting `landed`.
2. **No session decides a cut; only the owner calls one.** Cycle 15's US4
   session applied a cut without its trigger. The tasks header says so, and
   a phase that drops a task without a spec amendment is rebuilt.
3. **Each phase is checked by its changed files against its task group.**
   Every checkpoint lists the files the phase may change; after `done`, the
   main session compares each phase commit's files and test count with its
   group before trusting it, and checks each session's result envelope (a
   session cut by a usage limit can land as a phase).
4. **An edit to `plan.md` at a pause needs a fresh origin-alignment
   record** (`CCT_SPECS_DIR=$PWD/specs ../code-copilot-team/scripts/check-origin-alignment.sh wiki-studio-similar-lookup-121`).
5. **The `--dry-run` printout ignores `--start-phase` and `--max-phases`**:
   it lists every phase, so it does not show what a partial run will build.
   Check a partial run's phases against `tasks.md` by hand.
6. **A rerun uses a renamed ledger**: before a rerun of any phase, the
   previous run's ledger is renamed (kept, never deleted) so the rerun
   starts its own and the first run's record stays readable.
7. **The driver would name `plan.md`'s origin issue for closure** when it
   opens a PR. The run ends at the milestone after US5 (`max_phases: 5`) and
   is never resumed; the build PR is opened by hand (spec FR-023); one the
   driver opened is closed unmerged.
8. **The owner's shell sets `CCT_REVIEW_DIFF_MAX_LINES`.** Every start and
   resume begins with `env -u CCT_REVIEW_DIFF_MAX_LINES CCT_PROJECT_DIR=$PWD`.
9. **The reviewer is DeepSeek, gating** (correctness, both); its health is
   checked before the driver starts.
10. **The hill chart.** This bundle carries `hill.json`, a byte-for-byte copy
    of the pitch's chart (S1-S6 uphill). The mapping: US1→S1, US2→S1 S3,
    US3→S2 S3 S4, US4→S6, US5→S5. The main session copies the statuses into
    the pitch's chart by hand at each amendment and at cycle close; a cut
    scope stays uphill and the amendment says so.
11. **Sign-off is the owner's word** (spec FR-007).

## Owner-run steps

1. **Before the run**: answer O1-O12; approve this bundle; in the approval
   PR write `automation.json` and the origin-alignment record.
2. **Start**: on branch `feature/wiki-studio-similar-lookup-121` from `main`
   after the approval merges, `env -u CCT_REVIEW_DIFF_MAX_LINES
   CCT_PROJECT_DIR=$PWD ../code-copilot-team/scripts/auto-build-loop.sh
   wiki-studio-similar-lookup-121`.
3. **Pause after US1**: read the contract section (the call, the rule and
   what parity does not claim, the refusals, the edges, the writes); any
   change by one main-session commit (with the FR it changes and a fresh
   origin-alignment record); `approved-by:` in your own name; resume with
   the same prefix and `--resume`.
4. **During the run**: a cut only by you, on its trigger (spec FR-024); the
   run is stopped and the spec amended before any resume.
5. **Pause after US5**: do not resume. Re-run the full gate on the branch
   head; `poetry run wiki-studio similar --help` and `poetry run wiki-studio
   info --json` (`similar-lookup` unless cut 2); `poetry run wiki-studio-mcp
   --help` names nine tools (unless cut 3); post the issue 121 comment from
   `owner-texts/`; `pre-pr-check.sh --closes 121`; open the build PR by
   hand; external review; the `reviewed` label after the review of its head;
   merge with a merge commit. Copy `hill.json` into the pitch's chart.
6. **After the merge**: any release only on your explicit word, outside the
   run; release PR #131 is yours.

## Unattended run

The owner writes the configuration at approval. This plan assumes cycle 15's
shape (profile `pr`, the DeepSeek correctness reviewer gating, at most 3
rounds per phase, the gate of the spec's Constraints, `merge.enabled:
false`, `merge.method: "merge"`), with: branch
`feature/wiki-studio-similar-lookup-121`; `milestone_every: 0`,
`max_phases: 5` (the `<!-- milestone -->` markers pause after US1 and US5);
`build.max_turns: 120`; `review.diff_max_lines: 3000`; no `pr.closes`.

## Test strategy

- **Parity, named** (US2; focus 1): `test_parity_fixture_meets_its_conditions`,
  `test_lookup_is_similar_pages_on_one_wiki_state`,
  `test_proposing_the_copy_changes_nothing_the_lookup_reads`,
  `test_copy_hint_without_the_page_is_a_prefix_of_the_lookup` (the rule),
  `test_copy_hint_lists_the_page_first_on_this_fixture` (fixture only).
- **The list and its refusals** (US2): never-listed pages, no FTS5, ranking
  errors, refusals 4, 5, 7, edges, the switch, no write, no lock, no model.
- **The verb** (US3): the text and JSON forms, the empty and not-computed
  lines, warnings, exit codes, the switch, `read` on each listed path, the
  legacy shim, help, the README's lines parsed.
- **The tool** (US4; focus 2): one argument, the library object, the
  adapter's error mapping for 4, 5 and 7, not computed as a normal result,
  the trace by key names only, the switch ignored.
- **Nine** (US4; focus 3): both lists equal, the stdio list, every-tool and
  propose-only sessions, `--disable-tool similar` restores the eight, an
  eight-tool trace fails case 2, the audit's word count.
- **Regression**: coverage at or above 92 percent; existing tests edited only
  as spec FR-013, FR-015 and FR-020 name.

## Risks

- **The parity fixture is fragile.** A tokenizer or weight change could
  reorder it. Mitigation: `test_parity_fixture_meets_its_conditions` fails
  first with a plain message; the rule test does not depend on the order;
  `RankerConfig` is frozen by the never-list.
- **A path typed in another letter case** reads on a case-insensitive file
  system but does not equal the page's index link, so the page can list
  itself. Mitigation: the README and the contract say to pass the path as
  `index.md` links it (as the hint's lines and `read` print it); no
  normalisation beyond `posixpath.normpath`, as the hint.
- **Old host runs fail case 2 at the new head.** By design (spec FR-019);
  the note says so and a test pins it.
- **A third-party adapter fails case 2 at the new suite.** None is known;
  `--disable-tool similar` gives clients the eight-tool surface.
- **The driver opens a PR at the end.** Mitigation: the last milestone,
  never resumed; such a PR is closed unmerged.
- **A third review round** on one phase or on the PR: escalation to the
  owner, per the pitch's circuit breaker.

## Success criteria

1. The contract was signed off by the owner before `api.similar` existed.
2. `api.similar` equals `discovery.similar_pages` on one wiki state, the
   copy rule holds, and every refusal uses 4, 5 or 7 with nothing written.
3. The verb and the tool are thin wrappers with the same object; the tool
   takes only `path` and maps errors through the adapter.
4. Both tool lists, ADR-0003 and every text site say nine in one phase;
   `scenario.md` and the recorded runs are unchanged; the note explains why
   old runs fail case 2.
5. No change to `discovery.py`, `search_index.py` or `promoter.py`; no new
   exit code, schema key or dependency; gate green at 92 percent; no
   release.

## Open items for the spec review

Draft defaults; the spec is written on them. None reopens D1-D6, the circuit
breaker or the never-list.

**Decided (owner, 2026-12-18):** every default O1-O12 is accepted as it
stands, after the external review of the uncommitted draft on `5adb747`
(which accepted all twelve and asked for three wording fixes, applied:
the letter-case sentence in FR-005 and FR-014, the compatibility paragraph
in FR-019 separating the two recorded runs, and FR-001's first paragraph
without the verb and the tool).

1. **O1 — The phase structure.** Default: five phases (US1 contract, pause;
   US2 function and tests; US3 verb, capability, README; US4 tool and
   suite; US5 draft and audit, pause), departure 1. Alternative: the pitch's
   order with S4 as its own phase after S6.
2. **O2 — Where the contract lives.** Default: a new last section of
   `docs/consumers.md`, `## Any host: similar pages on request`, as the
   pitch places the library docs there. Alternatives: a section of
   `docs/knowledge-contract.md` (where `api.gate_check`'s contract lives);
   a new page.
3. **O3 — The `index.md` check.** Default: `api.similar` calls
   `discovery._read_index(paths.wiki_dir)` after the page read, so "no
   `index.md`" means exactly what `find` means (missing, not a regular
   file, unreadable, not UTF-8 or empty), with `find`'s message; a private
   import, with precedent (fact 7). Alternatives: `read_page("index.md")`
   (7 for a symlinked index and 4 for a non-UTF-8 one, unlike `find`); an
   `is_file()` check.
4. **O4 — `SimilarResult` in `api.py`, both names in `__all__`, `pages` as
   `discovery.SimilarPage`.** Default: as the pitch. Alternative: a new
   dataclass for the listed pages.
5. **O5 — The text form's details.** Default: `<rank>. <path>  <title>`;
   the empty-list line of "Interfaces"; nothing on stdout when not
   computed; the not-computed line and cache warnings on stderr in both
   forms. Alternative: print the empty-list line when not computed too.
6. **O6 — The capability's phase and resolver.** Default: US3, resolver
   `callable(api.similar) and "similar" in _VERBS`, not the MCP tool (cut 3
   would otherwise falsify it); under cut 4 the verb check is dropped.
7. **O7 — The tool's position.** Default: `TOOL_SIMILAR` appended last in
   both `TOOL_NAMES` (the eight keep their order, the launch line lists it
   last); the docs table row goes after `read_page`, as the pitch says.
8. **O8 — The propose-only detail.** Default: the suite's propose-only calls
   and the adapter's propose-only test each gain a `similar` call, so "the
   eight work" is true. Alternative: leave the calls at seven and write "the
   seven it calls work".
9. **O9 — Eight-tool sites the pitch did not list.** Default: change
   `SECURITY.md` 95-97 to nine; `conformance/runs/README.md` 15 to "named
   exactly the suite's tools" (true at any commit); README 700-707 to "passed
   `check-host-run` at its own commit" with a pointer to the note; the
   trace summary's null list gains `similar`. Alternative: leave them and
   list them as known stale text.
10. **O10 — Tests edited outside the new file.** Default:
    `tests/test_info_contract.py` (pinned capability and resolver),
    `tests/test_cli_contract.py` (`_VERBS` gains `similar`),
    `tests/test_mcp_adapter.py` and `tests/test_mcp_conformance.py` as spec
    FR-020 lists. Alternative: leave `tests/test_cli_contract.py` alone and
    check `similar --help` only in the new file.
11. **O11 — The ADR amendment's line.** Default: `- Amended: <the US4
    session's date>, [#121](https://github.com/gosha70/wiki-studio/issues/121):
    a ninth tool, \`similar\``, in ADR-0002's form; "no flag or variable adds
    them in 0.8.0" left as it is.
12. **O12 — Who opens the build PR.** Default: the main session by hand,
    after the owner posts the comment, with `pre-pr-check.sh --closes 121`
    (D6). Alternative: the driver opens it (it would name the origin issue
    before the comment is posted).

### Ambiguities in the pitch (recorded, not resolved by adding scope)

- **A1** "Nothing under the wiki directory changes (bytes and mtimes)" is
  read for files under the wiki directory; the search cache and the lock
  file lie beside it, and the cache may change, as with `find`.
- **A2** "Before the next release" (origin) sets no date; no release step is
  in this bet.
- **A3** Cut 1's trigger ("after the build PR is in review") comes after the
  run, so in a normal run US5's draft is already built; the cut then only
  means the main session may rewrite it after the merge.
