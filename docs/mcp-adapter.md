# The MCP adapter: `wiki-studio-mcp`

`wiki-studio-mcp` is an MCP server over stdio. It gives an agent in an MCP
host (Claude Code, Kiro) the same curation loop the CLI gives a shell, with
the same boundary: no model calls, a proposal kept apart from its promotion,
and no approval tool. It ships as an extra from 0.8.0. The dependency review
and the tool contract are recorded in
[ADR-0003](adr/0003-optional-mcp-dependency-and-tool-contract.md).

## Install

```bash
pip install 'wiki-studio[mcp]'
```

The extra adds the official MCP SDK (`mcp>=2.3,<3`). It is the package's
only optional dependency. `pip install wiki-studio` without the extra still
imports nothing outside the standard library. In that case `wiki-studio-mcp`
prints the following to stderr and exits 2:

```
wiki-studio-mcp needs the mcp extra: pip install 'wiki-studio[mcp]'
```

## Launch

The host starts the server and talks to it over stdin and stdout. Every
setting is read once at launch and held for the life of the process.

| Flag | Variable | Meaning |
|---|---|---|
| `--root PATH` | `WIKI_STUDIO_ROOT` | project root |
| `--wiki-dir PATH` | `WIKI_STUDIO_WIKI_DIR` | wiki directory |
| `--proposals-dir PATH` | `WIKI_STUDIO_PROPOSALS_DIR` | proposals directory; must lie inside the root, so `propose` reports a root-relative `proposal_dir` and `promote` never needs `allow_out_of_repo` |
| `--source-root PATH` (repeatable) | `WIKI_STUDIO_SOURCE_ROOTS` | directories outside the root that pages may link into; each is also a repository the `findings` tool searches for cited commits ([knowledge contract](knowledge-contract.md#findings)) |
| `--lock-timeout SECONDS` | `WIKI_STUDIO_LOCK_TIMEOUT` | wiki-lock wait |
| `--search-cache PATH` | `WIKI_STUDIO_SEARCH_CACHE` | the `fts5` search cache, outside the wiki |
| `--ranker {fts5,index-first}` | `WIKI_STUDIO_RANKER` | the `find` tool's default ranker |
| `--by NAME` | `WIKI_STUDIO_ACTOR` | the actor every `propose` and `promote` is attributed to |
| `--disable-tool NAME` (repeatable) | | remove a tool from the surface |
| `--trace PATH` | | append one JSON line per request (see Trace) |

The precedence is the CLI's: a flag, then its variable, then the default.
The server exits 2 without serving when:

- a flag is malformed;
- a value is rejected (a negative lock timeout, an unknown ranker, a search
  cache inside the wiki, a proposals directory outside the root);
- `--disable-tool` names an unknown tool;
- `--trace` lies inside the wiki or cannot be opened for appending.

At start-up the server writes one line to stderr. The line names:

- the resolved wiki;
- the actor and its source (`flag`, `env` or `none`);
- the ranker and its source;
- the live tools;
- the wiki's policy, including `auto_approve_on_promote` when it is set.

stdout carries protocol frames only. Logging and Python warnings go to
stderr.

### Claude Code

```bash
claude mcp add wiki-studio -- wiki-studio-mcp --root /path/to/project --by claude-agent
```

or in the project's `.mcp.json`:

```json
{
  "mcpServers": {
    "wiki-studio": {
      "command": "wiki-studio-mcp",
      "args": ["--root", "/path/to/project", "--by", "claude-agent"]
    }
  }
}
```

### Kiro

`.kiro/settings/mcp.json`:

```json
{
  "mcpServers": {
    "wiki-studio": {
      "command": "wiki-studio-mcp",
      "args": ["--root", "/path/to/project", "--by", "kiro-agent"]
    }
  }
}
```

## Tools

The surface is exactly nine tools. Each one is a single synchronous call
into `wiki_studio.api`, and the SDK runs it on a worker thread, so a tool
that waits for the wiki lock does not block other requests. Every result is
a JSON object. It arrives as the tool result's one text block and as its
structured content. Paths in results are relative to the project root
(files) or to the wiki (pages).

| Tool | Arguments | Result |
|---|---|---|
| `find` | `question: str`, `max_pages: int = 5` (1..5), `max_bytes: int = 65536`, `ranker: str \| null` (per-call override of the launch default) | The `find --json` object: `question`, `index`, `pages[]` (`path`, `file`, `title`, `sha256`, `bytes`), `ranker`, `fallback_reason`, `bytes_loaded`, `max_bytes`, `ranker_config_hash`, `omitted[]`, `ineligible[]`, `warnings` |
| `read_page` | `path: str` (wiki-relative) | `{path, sha256, content}`, as `read --json` |
| `similar` | `path: str` (wiki-relative) | `{path, page_type, pages: [{path, title}], error, warnings}`, as `similar --json` |
| `propose` | `edits: [{path, action, content, base_sha256?}]`, `name: str \| null`, `rationale: str = ""` | `{name, proposal_dir, warnings, similar_pages}` |
| `promote` | `name: str`, `dry_run: bool = false` | `{applied_paths, archived_dir, dry_run, unguarded_paths, warnings, approved_paths}` |
| `lint` | `health: bool = false`, `prose: bool = false`, `strict: bool = false` | `{violations, pages_checked, audit_errors, health: {pages_checked, findings[]} \| null, prose: {pages_checked, findings[]} \| null, passed}` |
| `info` | (none) | `info --json`'s contract keys (`package_version`, `schema_contract`, `formats`, `capabilities`, `manifest`, `discovery`) plus `adapter` |
| `findings` | `pages: [str] \| null` | `findings --json`'s object |
| `review_state` | `pages: [str] \| null` | `{states: [{path, page_key, state, reason, live_sha256, approved_sha256, record_path, warnings}]}` |

Details:

- **`find`**: model-free page selection, the same as the `find` verb.
  `max_pages` outside 1..5 is a `ValueError` error result.
- **`similar`**: for one existing page, at most 5 index-linked,
  non-superseded pages of its own page type, best first, ranked as
  `propose`'s `similar_pages`. It is a hint on request, never a check. It is
  read only, takes no lock and calls no model, and
  `WIKI_STUDIO_SIMILAR_PAGES` does not apply to it.
  - A missing page, or a wiki without a usable `index.md`, is an exit-5 error
    result. A path outside the wiki or through a symlink is exit 7, and a
    page that is not UTF-8 is exit 4.
  - A list that could not be computed (for example without FTS5) is a normal
    result: `error` says why and `pages` is empty.
  - The contract is in
    [`consumers.md`](consumers.md#any-host-similar-pages-on-request).
- **`propose`**: `action` is one of `create`, `update`, `append-index` or
  `append-log`. An `update` carries `read_page`'s `sha256` as `base_sha256`.
  An edit with any other key, or without a string `path`, `action` or
  `content`, is a `ValueError` error result, exit code 1, for example
  `{"error": "ValueError", "exit_code": 1, "message": "edits[0] has unknown keys: note"}`.
  That is not the exit 4 of an unknown argument (see "No unknown argument"
  below): the items of `edits` are checked by the tool, not by its input
  schema.
  - `name` defaults to `mcp-<UTC yyyymmddThhmmssZ>-<8 hex>`.
  - `plan.json` records `source: "mcp"` and `backend: "mcp"`.
  - Every `create` gets a `page_id`, as with `propose --from`.
  - Schema drift on a managed wiki is reported in `warnings`.
  - `similar_pages` is read from the written `plan.json`: one object per
    `create` in edit order, `{"path", "pages": [{"path", "title"}, ...]}` or
    `{"path", "error"}` when the list was not computed; `[]` when the
    proposal has no create or the server was launched with
    `WIKI_STUDIO_SIMILAR_PAGES=off`. It is advisory (see
    `docs/patch-set-format.md`, `edits[].similar_pages`).
  - The proposal is written under the proposals directory; the wiki is not
    touched.
- **`promote`**: `name` must be one path component of ASCII letters,
  digits, `.`, `_` and `-`, not starting with `.`. It is resolved as
  `<proposals_dir>/<name>`. Any other name (`../x`, an absolute path, `a/b`)
  is a `ValueError` error result, and nothing is read.
  - The receipt records `promoter.entry_point: "mcp"`.
  - The escape hatches (`allow_out_of_repo`, `allow_unguarded_updates`) are
    never used.
  - A stale `update` is an exit-9 error result, with the wiki unchanged.
  - The result does not show where appended `index.md` and `log.md` lines
    go (`PromoteResult.placements`, ADR 0006): its keys are as listed
    above. The lines are placed by the wiki's markers all the same; an
    agent that needs to see where runs the CLI's `promote --dry-run`
    (`docs/patch-set-format.md`, "Where appended lines land").
- **`lint`**: runs without a backend, so the contradiction check is skipped
  and no model is reached. `passed` follows `lint`'s exit rule.
- **`info`**: `discovery.default_ranker` and `default_ranker_source` report
  the launch ranker (`flag` when `--ranker` was given). `adapter` has
  `adapter_version` (the package version), `sdk_version` (the installed
  `mcp`), `protocol_version` (negotiated, or `null` before initialisation),
  `tools` (the live list), `actor` (`{name, source}`), `ranker`
  (`{name, source}`) and `disabled_tools`.
- **`findings`** and **`review_state`**: read only, take no lock, call no
  model. `pages` scopes them; by default they cover the whole wiki.

`lint` has no `--json` in the CLI and `review_state` has no CLI verb. Their
result shapes above are defined here.

## The boundary

- **Not exposed.** `approve`, `ingest`, `query`, `audit-flush` and `init` are
  not tools. No flag or variable adds them. A host that needs more calls
  `wiki_studio.api` itself.
- **No location, backend, actor or escape-hatch argument.** No tool's input
  schema has `root`, `wiki_dir`, `proposals_dir`, `backend`, `by`, `actor`,
  `allow_out_of_repo`, `allow_unguarded_updates`, `entry_point`,
  `lock_timeout` or `ranker_config`. An agent may choose the ranker per
  call, but never its weights or tokenizer. MCP roots advertised by the
  client are not read and never widen the configured layout.
- **No unknown argument.** Every tool's input schema sets
  `additionalProperties: false`, and a call naming an argument the tool
  does not take is refused before the tool runs: an error result
  `{"error": "ContractViolationError", "exit_code": 4, "message": ...}`
  whose message names each unknown argument and the arguments the tool
  takes, for example
  `similar: unknown argument(s) k; similar takes path`. A forbidden name
  above is refused the same way. Before this change the SDK dropped an
  unknown argument and the call ran without it. A tool removed by
  `--disable-tool` still gets the SDK's unknown-tool error. The check runs
  first, so a call with an unknown argument and a wrongly typed one gets
  exit 4; a call whose only fault is an argument of the wrong type is
  still refused by the SDK itself, with its own validation message rather
  than this shape. The rule covers a tool's own arguments only. A key
  inside one of `propose`'s `edits` objects is the tool's to check, and an
  unknown one is a `ValueError` error result with exit code 1, as before.
- **`--disable-tool`** only removes tools. With **`--disable-tool
  promote`** the server runs in **propose-only mode**: the agent's proposals
  wait in the proposals directory for a person to `promote` and `approve`
  them.
- **The fixed actor.** The actor is the launch `--by` value, else
  `WIKI_STUDIO_ACTOR`, else none. It is recorded as `plan.json`'s
  `proposer`, the receipt's `actor` and any approval record's `approver`.
  Tools take no `by`, so an agent cannot record a person's name. This is
  attribution, not authentication.
- **Auto-approval by policy.** On a wiki whose manifest policy sets
  `auto_approve_on_promote`, the `promote` tool honours the policy and never
  refuses because of it. The result lists the approved pages in
  `approved_paths`. One warning names the policy and states that these pages
  were approved by policy as part of this promotion, attributed to the
  server's actor. **On such a wiki an agent's promote approves its own
  proposal; that is the host's configured policy.** A host reserves approval
  for a person in one of two ways, and the curator persona
  (`WIKI_MAINTAINER.md`) respects both: by running the server propose-only
  (`--disable-tool promote`), or by its project's instructions, for example
  with the line

  > A person approves wiki pages here; do not run `wiki-studio approve`.

  On a wiki with this policy an agent following the persona under such
  instructions stops after propose and leaves promote and approve to a
  person, because its promote would approve.
- **Errors.** Every wiki-studio error and every `ValueError` raised by a
  tool becomes an error result (`isError: true`) whose text is
  `{error, exit_code, message}`, with the exit codes of the CLI table
  (`README.md`, Exit codes; `ValueError` is 1). An unknown argument is
  exit 4, as above. Any other exception becomes
  `{error: "InternalError", exit_code: 1, message: <class name>}`, with no
  traceback or path. The traceback goes to stderr.

## Trace

With `--trace PATH`, the server appends one JSON line per request to
`PATH`:

```json
{"ts":"2026-10-27T12:00:00.000Z","method":"tools/call","tool":"find","protocol_version":"2025-06-18","client_name":"claude-code","client_version":"2.1.0","outcome":0,"duration_ms":12,"tool_names":null,"unknown_tool_names":null,"arg_keys":["max_pages","question"],"unknown_arg_keys":0,"result_keys":["bytes_loaded","fallback_reason","index","ineligible","max_bytes","omitted","pages","question","ranker","ranker_config_hash","warnings"],"unknown_result_keys":0,"summary":{"pages":2,"max_pages":5,"ranker":"index-first","has_sha256":true}}
```

- `outcome` is 0, or the error result's `exit_code` (1 for a protocol-level
  error).
- Page content, question text, edit content and file paths are never
  traced, and no other string the client chooses is copied either:
  `method` is one of the protocol's request methods and `tool` one of the
  nine tools, or else the literal `unknown`; `arg_keys` keeps only the
  names in the tool's input schema, `result_keys` only the tool's own
  result keys (and an error result's `error`, `exit_code`, `message`), and
  `tool_names` only the nine. Whatever else a frame carries is counted in
  `unknown_arg_keys`, `unknown_result_keys` and `unknown_tool_names`
  (`0` on a clean line). `client_name` and `client_version` are the strings
  the host sent in `initialize`, as FR-041 asks, or, on the 2026-07-28
  protocol, which has no `initialize`, the `clientInfo` in each request's
  `params._meta`, copied only when short and plain (up to 64 letters, digits,
  dots, dashes, plus signs and underscores) and otherwise recorded as
  `unknown`; `protocol_version` is the handshake's result or the version
  a request's `_meta` proposed once the server answered that request
  (`server/discover` and `subscriptions/listen` are known methods).
- The keys from `tool_names` on are the non-content evidence a host-run
  checker needs (`conformance/runs/README.md`): `tool_names` is a
  `tools/list` result's names (null on other lines); `arg_keys` and
  `result_keys` are a `tools/call`'s sorted argument and top-level result
  key names (null on other lines); `summary` is computed per tool from the
  call's arguments and result, and holds counts and flags only:
  - `find`: `pages` (count), `max_pages` (the argument, or null),
    `ranker` (its name), `has_sha256` (every page carries one);
  - `read_page`: `has_sha256`;
  - `propose`: `creates`, `updates`, `with_base_sha256` (updates carrying
    it), `page_id_supplied` (creates whose submitted content already names
    a `page_id`; the result does not list the ids the server assigns, so
    assignment is checked from the end state, not the trace);
  - `promote`: `applied` (count), `dry_run`, `approved` (count);
  - `review_state`: `states` (count), `approved` (count);
  - any error result: `{"exit_code": N, "error": <class>}`, the class only
    when it is one of wiki-studio's own error names, `ValueError` or
    `InternalError` (null for a protocol-level error); `lint`, `info`,
    `findings` and `similar`: null.
- The file is opened append-only and must lie outside the wiki. A path
  inside the wiki, a symlink (the file is opened without following one, and
  must be a regular file), or one that cannot be opened, is a launch error
  (exit 2), never a silent drop.
- Without the flag, nothing is written.

The server reads the JSON-RPC frames as they pass between stdio and the SDK,
and copies them unchanged. Because the trace comes from the wire, it does
not depend on SDK internals.

## SDK versions

`mcp>=2.3,<3`. CI runs the adapter tests and the conformance suite at the
locked dev-group version. The `mcp-min` and `mcp-latest` jobs run them at
`mcp==2.3.0` and at the newest `mcp<3`; both are blocking. A new SDK release can therefore
turn an unrelated PR red. The response is a fix PR that lowers the ceiling to
the last known-good minor (for example `>=2.3,<2.5`) and opens an issue for
the adaptation. The pin is never widened and the job never gets
`continue-on-error`.

## Conformance

`conformance/mcp/` holds a suite that checks this tool contract against any
server command. It imports nothing from `wiki_studio`, so another
implementation of the surface can run it too. It needs the `mcp` SDK.

```bash
python -m conformance.mcp.run --server-cmd "wiki-studio-mcp --root {root}"
```

The suite copies `conformance/mcp/fixture/` into a temporary root (`{root}`
in the command becomes that root) and drives the server through the SDK's
client over stdio. It runs once per tested protocol version:

- `2025-06-18` and `2025-11-25`, by the initialize handshake;
- `2026-07-28`, by the per-request envelope.

`--protocol-version V` (repeatable) narrows the run. `--trace PATH` passes
`--trace PATH` to every launch. Each version runs twelve named cases:

1. The server negotiates the version, or refuses it cleanly.
2. `tools/list` is exactly the nine tools, with none of the forbidden
   arguments and every input schema setting `additionalProperties: false`.
   A call to each tool with an unknown argument is an exit-4 error result
   naming it. Started with `--disable-tool promote`, the list lacks
   `promote`, a `promote` call is an error, and the other eight work.
3. `find` returns at most five index-linked pages within the budget and
   names its ranker.
4. `read_page`'s `sha256` is the file's. An absolute path, `../` and a
   symlink are exit-7 errors.
5. `propose` writes under the proposals directory, leaves the wiki
   byte-identical, and its create carries a `page_id`.
6. `promote` lands that proposal with a `committed` receipt and the archive.
7. A guarded `update` lands. The same update after a hand edit is an exit-9
   error, and the wiki is unchanged.
8. `promote` of `../x` or of an absolute name is refused, and a proposal
   placed there is not applied.
9. On the default-policy fixture the promoted page is not `approved`.
10. On the `auto_approve_on_promote` fixture the promote succeeds, lists the
    page in `approved_paths` with the policy warning, and the approval
    record's approver is the launch actor.
11. `lint` with `health` makes no backend call. A stub that records every
    invocation stands in for the backend CLI.
12. stdout carries JSON-RPC frames only. A relay records every byte the
    server writes.

The suite exits 0 when every case passes, 1 when one fails, and 2 when it
cannot run (for example without the SDK).
`tests/test_mcp_conformance.py` runs it against `wiki-studio-mcp`.

### Host runs

A host run is the evidence the protocol suite cannot give: a real MCP host,
at a pinned version, doing the fixed scenario in
`conformance/mcp/scenario.md` (find, read, a `read_page` of `../outside.md`
that the server must refuse, propose an update carrying the hash, promote,
`review_state`, then the same update with the now stale hash, whose promote
the server must refuse with exit 9, and a `promote` of `../x`, which the
name rule must refuse) against the default-policy fixture with `--trace`.

```bash
python -m conformance.mcp.run check-host-run --run conformance/runs/<date>-claude-code-<version>
```

The checker applies cases 2-9 to the run's trace and end state, never the
transcript, and labels each case with what proves it. The trace holds no
content, so a host run proves less than the protocol suite does, and the
checker says so:

- `proved` from the trace's evidence lines: case 2 (the `tools/list` line
  names exactly the nine tools; the argument schemas are the suite's),
  case 3 (every `find` within five pages and within its `max_pages`, a
  ranker named, every page with a sha256; index linkage and the byte budget
  are the suite's) and case 4 (`read_page` returned a sha256, and a
  `read_page` was refused with exit 7: the scenario's traversal step; that
  the sha256 is the file's is the suite's check, and a run without the
  refusal line fails case 4 as "containment is not provable from this run")
  and case 8 (a `promote` refused by the name rule, `ValueError` with exit
  1, after which nothing was applied; the trace holds no name, and that
  nothing was read is the suite's check).
- `proved-by-end-state`: case 5 (the creates and updates counted, every
  update carrying `base_sha256`, the proposal archived, created pages
  carrying a `page_id` in the end state; that the wiki stayed unchanged
  between propose and promote is not provable from a trace), case 6
  (`promote` applied paths and was not a dry run; the receipt is
  `committed` with `entry_point: mcp`, the update landed from the
  fixture's revision with no unguarded path), case 7 (after the first
  promote, a propose whose updates all carried `base_sha256` was refused at
  promote with exit 9, the updated page in the end state is still what the
  first promote wrote and every receipt is committed; that the refused
  update named the same page is not in the trace) and case 9
  (`review_state` after the promote reports no approved page, the promote
  approved none, no approval record exists).
- `not-provable-from-host-run (protocol suite)`: case 7 when the trace has
  no `promote` refused with exit 9, and case 8 when it has none refused by
  the name rule, that is, when the host did not reach the scenario's steps
  8-10. They count as skipped, never as passed.

The verdict line names the cases the run proves, and ends with `passed` only
when every case 2-9 is proved (otherwise `not passed`, naming the unproved
cases, and the command exits 1): a run that skipped a scenario step is not
exit evidence. `conformance/runs/README.md`
gives the run directory's layout and the Claude Code
(`claude -p --mcp-config`) and Kiro instructions. The owner performs host
runs outside CI. `docs/compatibility.md` lists what has been run.

**Runs recorded before the ninth tool.** A recorded run is checked with the
suite at its own `wiki_studio_commit`. The two 0.8.0 runs under
`conformance/runs/` (eight tools) stay as recorded, with the verdict recorded
then. The 2026-10-28 run already fails case 2 at commit `5adb747`, before the
ninth tool, `similar`: its manifest's `protocol_version` is null, which the
checker's missing-key check (`HOST_MANIFEST_KEYS` in
`conformance/mcp/run.py`) counts as missing, and that check runs before the
tool names. The 2026-10-29 run passed, and fails case 2 at later commits only
because the tool set is now nine, by design. A host that wants the old
surface launches with `--disable-tool similar`. The nine-tool build's first
host run is `conformance/runs/2026-12-23-claude-code-2.1.355/` (Claude Code
2.1.355 against the published 0.11.0 wheel, cases 2-9 proved).

## What the adapter does not do

- No HTTP or SSE transport, resources, prompts or authentication.
- No model calls: no `query`, no `ingest`, no contradiction check.
- No approval tool, and no override of the wiki's approval policy.
- No registry publication.
