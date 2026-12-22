---
spec_mode: full
feature_id: wiki-studio-harness-guidance-154
risk_category: feature
justification: "A new versioned input format that every other repository of the Harness² epic would write to, a new public function in api.py (a semver-bound surface), a new CLI option on propose (the exit codes are a contract), a render whose output is a page under the schema shared with memkernel, refusals that must stay inside the existing exit codes, a proposal path that must never promote, approve, reach a model or write the wiki outside promoter.py, and an info format and capability. The owner reviews the record contract before any code. A full spec pins each field and refusal, the four answers the external reviewer asks for, the per-phase truth rule, the hand-opened PR and the cut path before an unattended run."
status: approved
date: 2026-12-14
collaboration_mode: single
origin:
  issue: 154
  urls:
    - https://github.com/gosha70/wiki-studio/issues/154
    - https://github.com/gosha70/wiki-studio/blob/main/specs/pitches/154-harness-guidance-pages/pitch.md
    - https://github.com/gosha70/wiki-studio/pull/182
    - https://github.com/gosha70/wiki-studio/pull/183
    - https://github.com/gosha70/code-copilot-team/issues/552
  origin_claim: |
    Issue 154 (open, written by the owner on 2026-11-27) asks, as the pitch
    records it, for a workflow that receives an accepted harness edit and
    its evidence, generates or updates the matching skill or tool-guidance
    page, lints it, opens a reviewable change with links to the evidence,
    publishes and versions it on approval, and keeps what a rollback needs.
    Human review before publish is the default; auto-publish and a new
    ingest or query path are out of scope. The owner's comment of the same
    day says it supports the Harness² epic gosha70/code-copilot-team#552,
    where wiki-studio is the "Skills / tool guidance" component and the
    shared harness patch schema does not exist yet. The bet pitch
    specs/pitches/154-harness-guidance-pages/pitch.md (merged in PR #182;
    bet for cycle 15 and cycle start in PR #183) shapes the wiki-studio side
    only. The owner's decisions (2026-12-13, each on its default): D1 a JSON
    record wiki-studio defines and versions (harness_edit_version 1), with
    memkernel lesson field names where the meaning is the same, plus the
    slug, title, acceptance date, full guidance text, the harness file as
    path + sha and a citable task, one reader so the epic's schema gets a
    second reader later; D2 a model-free, deterministic render; D3 the
    existing workflow page type for skills and tool guidance, no ADR; D4
    rollback as a documented procedure on existing verbs with a test; D5
    api.propose_guidance plus propose --harness-edit FILE, refused with
    --promote; D6 4w. Settled by three external-review rounds: at least one
    citable evidence entry; the live page_id kept on updates, added when
    absent, refused when malformed; lint in a private staging directory
    before the proposal exists; the review gate is the proposal-to-promote
    boundary and approval a record after publication; a stale proposal
    refused with exit 6, never deleted; reviewed_by a claim, never an
    approval; no promote, approve, model, new page type, frontmatter key,
    schema version, exit code, MCP tool, delete action, dependency, release
    or write in another repository.
---

# Plan: skill and tool-guidance pages from accepted Harness² edits (issue 154, cycle 15)

The bet pitch `specs/pitches/154-harness-guidance-pages/pitch.md` is the
shaping record (owner decisions D1-D6 of 13 December; three external-review
rounds, the last a PASS at blob `36f2994` with two wording fixes; bet and
cycle start PR #183). Its findings were read at wiki-studio `ed98394`. The
wiki-studio citations were re-checked at `5443206` and hold, with the drift
listed under "Pitch-citation drift". Issue 154 and
gosha70/code-copilot-team#552 were not re-fetched (no shell in the writing
session): their words come from the pitch, and the origin-alignment record at
approval reads the issues themselves.

## Facts (checked at 5443206, 14 December 2026)

The full hash `544320649880be3f45d1144fcc26df825e66dade` was read from
`.git/refs/heads/main` and equals the run branch's ref file
(`.git/refs/heads/specs/wiki-studio-harness-guidance-154`); `.git/packed-refs`
holds an older `main`. The writing session had no shell, so nothing was run
through git.

1. **`api.propose`** (`api.py` 609-722): `assign_page_ids` defaults to False
   (618; applied only when set, 677); the contract check comes first and
   managed drift is a `DriftWarning` (674-675); set-level, reserved and
   per-edit validation raise `ContractViolationError` (681-690); the
   similar-pages hint runs when `paths.similar_pages` (691); the directory is
   created under `WikiLock` (699) and an existing one is `OutputWriteError`,
   exit 6 (704-705). Names must match `_PROPOSAL_NAME_RE` (194; checked
   596-606).
2. **`api.promote`** (`api.py` 770-826): the root check with
   `allow_out_of_repo` (816). The promoter's dry run takes the lock, stages,
   checks the preconditions, releases the lock and validates the staged tree
   (`promoter.py` 1629-1634, 1767-1784; the docstring 1694-1699: it writes
   nothing, the lock file may be created). Validation is per-edit semantics,
   set checks and the structural lint (`_validate_staged_tree` 625-665,
   `_lint_staged_tree` 668-676), all `PromoteValidationError`, exit 9. The
   archive root is checked against `paths.proposals_dir` (`_applied_root`
   291-311). The preconditions: a create needs the target absent, an update
   its `base_sha256` (`_check_preconditions` 700-747).
3. **`api.read_page`** (`api.py` 1042-1064): 7 for an absolute path, `..` or
   a symlink (1019-1039), 5 when missing (1056-1061), 4 when not UTF-8
   (1062-1063); `ReadResult` 1005-1016. **`api.edits_from_dir`** 1113-1166,
   `.base.json` 180 and 1169-1183. **`api.gate_check`** 918-962. `api.py`
   imports `gate_check` (70-71), so a module `api` imports cannot import
   `api`.
4. **The linter** (`lint.py`): six checks 5-22; `EXCLUDED_DIRS` 57; the
   frontmatter must close by line 50 (`MAX_FRONTMATTER_CLOSE_LINE` 59, check
   338-340); `_frontmatter` 142-154 (line 1 exactly `---`, closing
   `^---\s*$`); `_field` 157-172 strips a leading and a trailing double quote,
   not single quotes; the slug rule for `<dir>/index.md` 352-356; `page_id`
   checks 375-381; links found by the regex `\]\(([^)]+)\)` (69, 189-205),
   which does not skip code spans; the link rule 218-265; reachability
   408-433. Page lines are split with `str.splitlines()` (330).
5. **Frontmatter readers disagree on quoting.** `yaml_lite.parse_frontmatter`
   splits with `splitlines()` (39) and `unquote` strips either quote and
   unescapes `''` (123-136); it has no block scalars (17-20).
   `review.frontmatter_value` strips one pair of double quotes (136-154).
   `api._page_title` strips both kinds without unescaping (1253-1263).
   `lint._field` (fact 4). The init templates write `title:` plain
   (`promoter.py` 1793-1798).
6. **Edits and page ids** (`proposal.py`): `PageAction` 80; `PageEdit` 83-126
   (`base_sha256` 112-126); `is_page_id` 268-270, `new_page_id` 273-275,
   `with_page_id` puts `page_id` last before the closing marker 278-296;
   per-edit validation 304-428 (an existing create target 419-426);
   `_frontmatter_keys` (column-0 keys) 431-442; reserved paths and approval
   keys 445-483; `validate_patch_set` 486-542.
7. **The promoter**: `_apply_edit` appends a newline to an append line
   (587-622, 618-620); the audit archive writes `plan.json` verbatim and
   `proposal.md` with each edit's content in a fenced block (750-837,
   794-807); `_apply_planned` rolls back a failed commit (900-952);
   `_is_safe_relative_path` 1013-1023; `approve` refuses a draft (2160-2161)
   and a page with `superseded_by` (2162-2164).
8. **`fact_warnings`** are written into `plan.json` for an update whose live
   page exists, as a list of strings (`ingestor_multi.py` 239-244, 309-326;
   `fact_diff.removed_facts_checked` 128). `docs/patch-set-format.md` 80.
9. **The schema.** `PAGE_TYPES` (`schema/__init__.py` 47-77; `workflow`
   49-51 with H2s `When to use this`, `Steps`, `Verification`, `Related`);
   `SCHEMA_VERSION = 2` (96); `PAGE_ID_PATTERN` 101; `SUPERSEDED_BY_KEY` 104;
   `RESERVED_APPROVAL_KEYS` 108; `REQUIRED_KEYS` 115 (`page_type`, `slug`,
   `title`, `status`, `last_reviewed`). `schema/page-types.md`: the universal
   frontmatter 7-25 (`status: draft | stable | deprecated`, `last_reviewed:
   <YYYY-MM-DD>`); optional keys 31-48, memkernel's kept byte for byte 43-48;
   `workflow` 72-81; the log line form 216-221. `schema/citation-rules.md`:
   the three source kinds 8-60; "Do not invent a `private_path:` source
   kind" 96-98; an example page with an H1 after the frontmatter 183-216.
10. **Review and findings.** `review.py`: `STATUS_KEY`, `STATUS_DRAFT` 59-60;
    `frontmatter_value` 136-154; `frontmatter_page_id` 157-159; `is_draft`
    170-172; `superseded_by` 175. `findings.py`: `source-not-at-revision` and
    `source-revision-changed` 19-30, kinds 90-91. `revisions.py`: sha length
    7-40 (53-57); `_ATX_HEADING_RE` 175 and `_FENCE_OPEN_RE` 176.
11. **Paths.** `WikiPaths` is a frozen dataclass (`paths.py` 262-314) with
    `proposals_dir` and `similar_pages` fields (306, 314); `with_wiki_dir`
    448-459; `applied_dir` 465-468; `within_root` 516-522.
12. **The CLI.** The exit-code comment 12-22; `_ERROR_PREFIXES` 90-95; the
    propose parser 553-581 (`--from` is `required=True`, 563; `--name` 564;
    `--promote` 566); `_print_fact_warnings` 631; `_do_propose` 1050-1096
    (`assign_page_ids=True` 1067; the directory printed first, 1076);
    `_VERBS` 1124-1138; `_report` maps a `ValueError` to exit 1 (1192-1194);
    `main` 1197-1227 calls `parse_args` with argparse's default usage-error
    exit (1204). `tests/test_cli_contract.py` 160 records that a usage error
    exits 2.
13. **`info`.** `contract.py`: `DEFAULT_POLICY` all false 67; the format
    versions 81-91 (`GATE_CHECK_FORMAT_VERSION` 90-91); `FORMATS` 92-102;
    `CAPABILITY_*` 103-115; `CAPABILITIES` 116-130.
    `docs/knowledge-contract.md`: the `info` table 108-127 (`formats` 118,
    `capabilities` 119; `gate_check: 1` and `gate-check` carry no version
    marker; "A scope that does not ship adds no capability" 123-125);
    "Auto-approval" 351; "Nightly" 554; "Gate check" 645; "Reserved edits"
    877. `tests/test_info_contract.py`: pinned formats near 70, capabilities
    near 88, resolvers 220-240.
14. **Errors and the lock.** `errors.py`: 4 `ContractViolationError`, 5
    `SourceMissingError`, 6 `OutputWriteError`, 7 `PathOutsideRootError`, 9
    `PromoteValidationError`, 10 `PromoteApplyError` (6-92). `WikiLock` is not
    reentrant (`wikilock.py` 19, 172); a timeout is `PromoteApplyError`
    (185).
15. **The house tests.** `tests/test_findings.py` `TestNoBackend` 203 (the
    three patches 212-214); `tests/test_approve.py` `ApprovalCase` 37-76;
    `tests/test_manifest.py` `set_policy` 71; `tests/test_audit.py` 495-508
    (the single-writer scan: `wiki_dir` on a line with a write call);
    `tests/test_package_boundaries.py` `FORBIDDEN_STRINGS` 25 (includes
    `code-copilot-team`, `specs/`, `doc_internal`).
16. **Release state.** `CHANGELOG.md` `[Unreleased]` 7, `### Added` 9 with
    two entries (similar pages 11-23, the gate check from 24). The README has
    no feature list; its sections run from `## Install` (20) to `## License`
    (879), with `### wiki-studio propose --from <dir>` at 385 and `## Library`
    at 581.
17. **memkernel's lesson** (working tree only, a branch the file's status
    line names as `feature/171-experience-library`; not the pitch's
    `434a511`): `component`, `decision`, `applicability`, `schema_version`
    (the string `"1"`), `repo`, `task_type`, `task_ref` (free text),
    `confidence`, `expires_at`, `evidence` (a list of strings, opaque),
    `evidence_schemas` (an object of strings to strings, the version of each
    schema the references follow, for example `{"haa-trace": "2"}`),
    `reviewed_by` (free text), `created_at` (set by memkernel). US1 reads it
    at `434a511` (spec FR-007); these words only set the defaults.

## Pitch-citation drift

Each is a fact, not a fix; the pitch is not edited.

1. **`api.py` 770-829** (finding 4): `api.promote` ends at 826; 828-829 is
   the next section's comment.
2. **`promoter.py` 901-949** (finding 7): `_apply_planned` is 900-952, its
   rollback block 919-950.
3. **"the existing feature list"** (S5): the README has none (fact 16);
   the paragraph goes under `## Library` (O16).
4. **`--harness-edit` with `--promote` exits 4** (S3): a flag-combination
   `ValueError` exits 1 today (fact 12), so the refusal raises
   `ContractViolationError`; and `--from` is `required=True`, so it joins a
   required mutually exclusive group (spec FR-023).
5. **`harness_guidance.py` "writes only through `api.propose`"** (S2): the
   module cannot import `api` (fact 3); `api.propose_guidance` holds the
   staging and the two proposes (departure 1).

Every other wiki-studio file:line the pitch cites holds at `5443206`:
`api.py` 609-722, 1042, 1113-1166, 918; `cli.py` 566; `lint.py` 5-22;
`contract.py` 67; `promoter.py` 794-807, 2161; `proposal.py` 80;
`schema/__init__.py` 46-85; `schema/audit-rules.md` 3-8; `findings.py` 19-24,
90-91.

## Departures from the pitch

Each is recorded so the origin-alignment record at approval can cite it.

1. **The orchestration is in `api.py`.** `harness_guidance.py` holds the
   reader, the render, the edits and the stale check, and writes nothing;
   `api.propose_guidance` reads the live page, stages, dry-runs and
   proposes (O13). The cycle-14 module had the same import constraint.
2. **S2 and S4 share US2** (the module and its tests, heading `(S2, S4)`),
   because the driver's gate runs coverage at 92 percent after every phase.
   The pitch's "tests run at a pause" is replaced by the driver's gate; the
   main session re-runs it on the branch head at the end.
3. **The CHANGELOG entry lands in US2** with the function (S2 lists it); S5
   in US3 is the guide, the rollback procedure and the README.
4. **S4's rollback, diff-command and shown-command tests land in US3** with
   the procedure they test (heading `(S5, S4)`).
5. **The four review answers add refusals the pitch does not list**: the
   text rules (spec FR-004), the target-page rules (FR-005 (a)-(e)) and the
   older-record rule (FR-006). Each is exit 4, a malformed record or a
   refused target, inside the pitch's codes. FR-005 (f) is the pitch's.
6. **`--from` joins a required mutually exclusive group** and the
   combinations with `--harness-edit` raise `ContractViolationError` (drift
   4). `--rationale` is refused beside `--name` (O15).
7. **The run ends at the milestone after US5 and the build PR is opened by
   hand** (O19), so the main session checks issue 154's criteria before
   choosing whether the PR names it for closure.
8. **The invariant audit is US4's last task**, so cut 1 does not remove it.
9. **An owner change at the pause after US1** that changes a pinned rule
   amends the spec in the same main-session commit (O18), as cycle 14 did.
10. **A live page without `last_reviewed` is refused by name** (FR-006),
   added at the pause after US1 from the external review of the spec
   (2026-12-14). Before, the case fell only under "not a calendar date";
   the outcome (exit 4) is the same, and the message now names the missing
   key.

Close target: issue 154, by the hand-opened build PR, and only when every
acceptance criterion is met (pitch S6); otherwise none. No other issue is
named for closure.

## Architecture decisions

- **ADR-1: Contract, review, code and tests, guide, CLI, texts.** Each lands
  before the next can depend on it; the owner reviews the record before any
  code.
- **ADR-2: The page is a function of the record.** The record carries the
  whole guidance; the render is deterministic; the one byte difference
  between two runs is a create's fresh `page_id`, or the id an update adds to
  a page that had none. No prose merge, no model.
- **ADR-3: Refuse, do not repair.** Unsafe text, a target page the render
  cannot own, and an older record are refused with exit 4; nothing is
  escaped, kept or dropped silently.
- **ADR-4: Reuse the gate.** Lint is promote's dry run; the guard is
  `base_sha256`; publication, versions and approval are the existing verbs.
- **ADR-5: Each phase is true on its own diff;** nothing is released.

## Files

| File | Phase | Change |
|---|---|---|
| `docs/harness-guidance.md` (new) | US1, US3, US4 | FR-001-FR-007; FR-019, FR-020; FR-025 (the CLI lines) |
| `src/wiki_studio/harness_guidance.py` (new) | US2 | FR-009-FR-013, FR-015 (`GuidanceResult`) |
| `src/wiki_studio/api.py` | US2 | FR-014, FR-015 (additions only) |
| `src/wiki_studio/contract.py` | US2, US4 | FR-015 (the constant), FR-024 (the advertisement) |
| `tests/test_harness_guidance.py` (new) | US2, US3, US4 | FR-018, FR-022, FR-026 |
| `CHANGELOG.md` | US2 | FR-017, `[Unreleased]` only |
| `README.md` | US3, US4 | FR-021, FR-025 (one sentence) |
| `src/wiki_studio/cli.py` | US4 | FR-023 |
| `docs/knowledge-contract.md`, `tests/test_info_contract.py` | US4 | FR-024 |
| `CLAUDE.md` | US4 | FR-025 |
| `specs/wiki-studio-harness-guidance-154/owner-texts/` (new) | US5 | FR-028, FR-029 |

## Interfaces

```python
# src/wiki_studio/contract.py (US2; FORMATS and CAPABILITIES gain it in US4)
HARNESS_EDIT_FORMAT_VERSION = 1
CAPABILITY_HARNESS_GUIDANCE = "harness-guidance"          # US4

# src/wiki_studio/harness_guidance.py (new, US2)
VERSION_KEY = "harness_edit_version"
COMPONENTS = ("skill", "tool_guidance")
DECISION_ACCEPTED = "accepted"
GUIDANCE_PAGE_TYPE = "workflow"
STATE_PROPOSED = "proposed"
STATE_ALREADY_PROPOSED = "already_proposed"
STATE_UP_TO_DATE = "up_to_date"
PROPOSAL_PREFIX = "harness-"
NAME_HASH_LENGTH = 12
STAGING_PREFIX = "wiki-studio-guidance-"
RELATED_NONE_LINE = "- None."
MAX_RECORD_BYTES = 262144
# and one named constant per limit of spec FR-002 (lengths, counts, patterns)

@dataclass(frozen=True)
class Citation:
    kind: str                  # "issue" | "pr" | "url" | "path"
    value: str                 # the number as text, owner/repo#n, the URL or the path
    detail: str | None         # retrieved (url) or sha (path), else None
    def sources_lines(self) -> list[str]: ...     # the frontmatter lines
    def evidence_text(self) -> str: ...           # the text inside the Evidence code span

@dataclass(frozen=True)
class HarnessEdit:
    version: int
    component: str
    slug: str
    title: str
    accepted_on: str
    change_summary: str
    when_to_use: str           # trimmed
    steps: str
    verification: str
    related: tuple[str, ...]
    harness_file: Citation
    task_ref: Citation
    evidence: tuple[Citation | str, ...]
    evidence_schemas: tuple[tuple[str, str], ...]
    reviewed_by: str | None
    sha256: str                # of the canonical JSON
    @property
    def page_path(self) -> str: ...        # workflows/<slug>.md
    @property
    def proposal_name(self) -> str: ...    # harness-<slug>-<12 hex>

@dataclass(frozen=True)
class LivePage:
    text: str
    sha256: str

@dataclass(frozen=True)
class GuidancePlan:
    page: str
    action: str                # "create" | "update"
    content: str               # the rendered page
    edits: tuple[PageEdit, ...]
    up_to_date: bool

@dataclass(frozen=True)
class GuidanceResult:
    state: str
    proposal_dir: Path | None
    page: str
    action: str | None
    fact_warnings: tuple[str, ...]

def read_record(record: str | os.PathLike[str] | Mapping[str, Any], paths: WikiPaths) -> HarnessEdit: ...
def render_page(edit: HarnessEdit, page_id: str) -> str: ...
def plan_guidance(edit: HarnessEdit, live: LivePage | None) -> GuidancePlan: ...
def existing_proposal(proposal_dir: Path, plan: GuidancePlan, live: LivePage | None) -> GuidanceResult: ...
    # OutputWriteError (6) when a receipt.json shows an interrupted promotion;
    # already_proposed, or OutputWriteError (6) when stale

# src/wiki_studio/api.py (additive)
def propose_guidance(record: str | os.PathLike[str] | Mapping[str, Any], paths: WikiPaths, *,
                     by: str | None = None) -> GuidanceResult: ...
```

An example record and its page (the shape of FR-001's example; the ids and
names are invented):

```json
{"harness_edit_version": 1, "component": "skill", "decision": "accepted",
 "slug": "release-notes-skill", "title": "Release notes skill", "accepted_on": "2026-12-14",
 "change_summary": "Check the tag before drafting release notes.",
 "when_to_use": "When a release tag exists and its notes are not written yet.",
 "steps": "1. Run `git tag --list`.\n2. Draft the notes from the CHANGELOG section of that tag.",
 "verification": "The notes name the tag and every entry of its section.",
 "related": ["concepts/release-tags.md"],
 "harness_file": {"path": ".claude/skills/release-notes/SKILL.md", "sha": "0123abc"},
 "task_ref": {"issue": "example-org/harness#12"},
 "evidence": [{"pr": "example-org/harness#14"}, "contrast:report-12"],
 "evidence_schemas": {"contrast": "1"}, "reviewed_by": "maintainer"}
```

```markdown
---
page_type: workflow
slug: release-notes-skill
title: Release notes skill
status: stable
last_reviewed: 2026-12-14
sources:
  - path: .claude/skills/release-notes/SKILL.md
    sha: 0123abc
  - issue: example-org/harness#12
  - pr: example-org/harness#14
page_id: pg-<32 hex>
---

# Release notes skill

## When to use this

When a release tag exists and its notes are not written yet.

## Steps

1. Run `git tag --list`.
2. Draft the notes from the CHANGELOG section of that tag.

## Verification

The notes name the tag and every entry of its section.

## Related

- [concepts/release-tags.md](../concepts/release-tags.md)

## Evidence

- Change: Check the tag before drafting release notes.
- Component: skill
- Accepted on: 2026-12-14
- Task: `issue: example-org/harness#12`
- Evidence: `pr: example-org/harness#14`
- Evidence: `contrast:report-12`
- Evidence schema: `contrast` 1
- Reviewed by (the record's claim, not an approval): maintainer
```

The create's other two edits: `append-index` on `index.md`,
`- [Release notes skill](workflows/release-notes-skill.md)`; `append-log` on
`log.md`, `- 2026-12-14 — create release-notes-skill (workflow): accepted harness edit (skill)`.
An update has the `update` (with `base_sha256`) and the log line with
`update`. A `url` evidence entry reads `` `url: <U> (retrieved <D>)` ``; a
`path` entry `` `path: <P> at <S>` ``.

`api.propose_guidance`, in order: `read_record` (4, 5, 7); `read_page` of the
page path (absent on `SourceMissingError`; 4, 7 propagate); `plan_guidance`
(FR-005, FR-006: 4); `existing_proposal` when `<proposals_dir>/<name>`
exists (6 when it holds a `receipt.json`: an interrupted promotion, run
`promote` on it again; otherwise `already_proposed`, or 6 when stale); with
no such directory, `up_to_date` → return (FR-013: the directory is inspected
before the live page is compared, after the second external review); `mkdtemp`,
`propose` and `promote(dry_run=True, allow_out_of_repo=True)` into it (9), the
`finally` removal; `propose` into `paths.proposals_dir`; read the page edit's
`fact_warnings` from the new `plan.json`; return `proposed`.

## Phases (one auto-build phase per `## US<n>:` group of tasks.md)

Every phase's gate is the full gate of the spec's Constraints.

| Phase | Scope | FRs | What | Phase tests | Pause after |
|---|---|---|---|---|---|
| US1 | S1 | FR-001-FR-008 | the record contract and the mapping (read-only git on memkernel) | the full suite (no new test) | **yes**: the owner's review and sign-off |
| US2 | S2, S4 | FR-009-FR-018 | `harness_guidance.py`, `api.propose_guidance`, the format constant, CHANGELOG, tests 1-20 | `test_harness_guidance`, `test_audit`, `test_package_boundaries`, `test_api`, `test_promoter` | no |
| US3 | S5, S4 | FR-019-FR-022 | the guide, the rollback procedure, the README paragraph, tests 21-25 | `test_harness_guidance` | no |
| US4 | S3 | FR-023-FR-027 | the CLI option, `info`, `CLAUDE.md`, the invariant audit, tests 26-28 | `test_harness_guidance`, `test_info_contract`, `test_cli_contract`, `test_schema_fingerprint` | no |
| US5 | S6 | FR-028-FR-030 | the two owner texts | the full suite | **yes**: the run ends; the build PR by hand |

Size estimate: US1 about 200 lines, US2 about 1300 (module about 450, API
and constant about 80, tests about 750), US3 about 250, US4 about 150, US5
about 50.

## Runs, pauses and script runs (the lessons of cycles 09-14, built in)

1. **Sessions cannot run Python; the driver's gate can.** No phase runs a
   script to produce committed data; US1 reads memkernel with read-only git
   and writes prose. The driver's gate runs the suite with coverage after each
   phase. The main session re-runs it on the branch head at the end before
   trusting `landed`.
2. **The driver would name `plan.md`'s origin issue for closure** when it
   opens a PR. The run ends at the milestone after US5 (`max_phases: 5`) and
   is never resumed; the build PR is opened by hand after
   `../code-copilot-team/scripts/pre-pr-check.sh` with `--closes 154` only
   when every criterion of issue 154 is met, else `--closes none`; `gh pr
   view <n> --json closingIssuesReferences` must list exactly that. `gh pr
   list --head <branch> --state all` confirms the driver opened no PR; one it
   opened is closed unmerged.
3. **One run, starting at phase 1**, so every resume is a plain `--resume`.
4. **The owner's shell sets `CCT_REVIEW_DIFF_MAX_LINES`.** Every start and
   resume begins with `env -u CCT_REVIEW_DIFF_MAX_LINES CCT_PROJECT_DIR=$PWD`;
   `automation.json` carries `review.diff_max_lines: 6000` (US2 is about 1300
   lines).
5. **The hill chart.** This bundle carries `hill.json`, a byte-for-byte copy
   of the pitch's chart (S1-S6 uphill). The mapping: US1→S1, US2→S2 S4,
   US3→S5 S4, US4→S3, US5→S6. The pitch's chart stays the pitch's record; the
   main session copies the statuses into it by hand at each amendment and at
   cycle close. A cut scope stays uphill and the amendment says so.
6. **Sign-off is the owner's word** (spec FR-008).
7. **Trust nothing the driver reports without a check**: re-run the gate,
   check each phase's record, check the PR list; after an "Update branch"
   commit, read the merge diff before relabelling.

## Owner-run steps

1. **Before the run**: answer O1-O19; approve this bundle; in the approval PR
   write `automation.json` and the origin-alignment record
   (`CCT_SPECS_DIR=$PWD/specs ../code-copilot-team/scripts/check-origin-alignment.sh wiki-studio-harness-guidance-154`).
2. **Start**: on branch `feature/wiki-studio-harness-guidance-154` from
   `main` after the approval merges, `env -u CCT_REVIEW_DIFF_MAX_LINES
   CCT_PROJECT_DIR=$PWD ../code-copilot-team/scripts/auto-build-loop.sh
   wiki-studio-harness-guidance-154`.
3. **Pause after US1**: read the record section (every field, the four
   answers, the exit codes, the mapping and memkernel's commit); any change
   by one main-session commit (with the FR it changes); `approved-by:` in
   your own name; resume with the same prefix and `--resume`.
4. **During the run**: end of week 2, cut 2 if US4 has not started and cut 3
   if US2 is not over the hill; end of week 3, cut 4 if US2 and US3 are not
   downhill (spec FR-031). A cut needs the run stopped and a spec amendment
   before any resume.
5. **Pause after US5**: do not resume. Re-run the full gate on the branch
   head; `poetry run wiki-studio info --json` shows `harness_edit: 1` and
   `harness-guidance` (not under cut 2); `poetry run wiki-studio propose
   --help` lists `--harness-edit`; check issue 154's criteria against the
   status text; `pre-pr-check.sh`; open the build PR by hand; external
   review; the `reviewed` label after the review of its head; merge with a
   merge commit. Copy `hill.json` into the pitch's chart by hand.
6. **After the merge**: post the two texts if you choose (replacing the
   placeholders). Any release only on your explicit word, outside the run.

## Unattended run

The owner writes the configuration at approval. This plan assumes cycle 14's
shape (profile `pr`, the DeepSeek correctness reviewer gating, at most 3
rounds per phase, the gate of the spec's Constraints, `merge.enabled:
false`, `merge.method: "merge"`), with: branch
`feature/wiki-studio-harness-guidance-154`; `milestone_every: 0`,
`max_phases: 5` (the `<!-- milestone -->` markers pause after US1 and US5);
`build.max_turns: 120`; `review.diff_max_lines: 6000`; no `pr.closes`.

## Test strategy

- **The four review questions, named** (US2): `test_record_field_rules` and
  the file cases (question 1, cases 4-5); `test_unsafe_text_refused` and the
  accepted-structure case (question 2, cases 3, 6); `test_existing_page_refusals`
  (question 3, case 7); `test_older_record_refused` (question 4, case 8).
- **Generation on the real path** (US2): create, `tool_guidance`, the guarded
  update with `fact_warnings`, rerun, stale, up to date, identity.
- **Lint before the proposal** (US2): the two lint failures and the empty
  proposals directory; the staging directory gone after success and failure.
- **The gate after the path** (US2): approval and `gate_check` on a governed
  wiki; the default policy; drift through `findings`.
- **Rollback and the guide** (US3): the procedure from `.applied/`, the
  `base_sha256` refusal, a deprecated first version, the diff command, every
  shown CLI line parsed.
- **CLI and advertisement** (US4): the refused combinations, the output
  lines, the pinned formats, capabilities and resolver.
- **Invariants**: no backend reached, the import and write-name scan, promote
  only as a dry run, no approve, the signature, `__all__`, the house scans
  unedited.
- **Regression**: coverage at or above 92 percent; existing tests edited only
  in `tests/test_info_contract.py` (FR-024).

## Risks

- **The text rules are too strict for a real harness.** A rule M or R refusal
  on an honest record. Mitigation: the owner reviews the rules before code;
  each refusal names field, line and rule; a later minor version may relax a
  rule within version 1 (accepting more never breaks a writer).
- **The live wiki already fails lint.** Every guidance proposal then fails at
  staging with 9, as `promote` would. Mitigation: the guide says so; the
  message lists the violations.
- **A same-day older record replaces a newer one** (FR-006 orders by day).
  Mitigation: the reviewer's diff, the `base_sha256` guard, the guide;
  O9's alternative if the owner prefers it.
- **Coverage at US2.** Mitigation: the module and its tests share the phase.
- **The driver opens a PR at the end.** Mitigation: the last milestone, never
  resumed; such a PR is closed unmerged.
- **A third review round** on one phase or on the PR: escalation to the
  owner, per the pitch's circuit breaker.

## Success criteria

1. The record section was written and signed off by the owner before
   `harness_guidance.py` existed; it answers the four review questions.
2. `api.propose_guidance` turns an accepted record into a reviewable
   proposal on the real path, refuses every case of FR-002-FR-006 with the
   named code and writes nothing then, lints before the proposal exists,
   never promotes or approves, and reaches no backend.
3. The guide documents review, diff, drift, stale proposals and the tested
   rollback procedure; the CHANGELOG entry is under `[Unreleased]`; `info`
   advertises `harness_edit: 1` and `harness-guidance` (unless cut 2).
4. No new exit code, page type, frontmatter key, schema version, MCP tool or
   dependency; gate green at 92 percent; no release; nothing written in
   another repository.

## Open items for the spec review

Draft defaults; the spec is written on them. None reopens D1-D6, the circuit
breaker or the review fixes.

**Decided (owner, 2026-12-14):** every default O1-O19 is accepted as it
stands, with O6 and O9 as changed after the external review of the
uncommitted draft on `5443206`.

**Decided (owner, 2026-12-15), after the second external review of
`48c142f`:** O6 as changed again (rule (e)), accepting that a top-level
`    ## x` line is refused; O20 on its default (markdown-it-py from the dev
group as locked, the test failing if it is missing, no `pyproject.toml` or
lock change).

1. **O1 — The phase structure.** Default: five phases: US1 (S1) the record
   contract, pause; US2 (S2, S4) the module, the API, CHANGELOG and tests;
   US3 (S5, S4) the guide, rollback, README and their tests; US4 (S3) CLI,
   `info`, `CLAUDE.md`, audit; US5 (S6) texts, pause. Alternative: S3 before
   S5. Pitch: "S3 after S2's signature is settled; S5 beside S3".
2. **O2 — The acceptance date's name and form.** Default: `accepted_on`, a
   `YYYY-MM-DD` date, the value `last_reviewed` takes. Alternatives: an RFC
   3339 timestamp (finer order, but only the date reaches the page, so the
   order check could not use the rest); another name. Pitch: "the date the
   edit was accepted".
3. **O3 — `task_ref` holds a citation object under the lesson's name.**
   Default: yes, as the pitch lists `task_ref` among the shared names; the
   mapping says "same name, different shape" (the lesson's is free text,
   fact 17). Alternative: a new name such as `task`.
4. **O4 — The limits.** Default: spec FR-002's numbers (slug 64, title 120,
   summary 1000, each block 16384, related 20, evidence 32 with 16
   citations, schemas 16, the file 262144 bytes) and character sets (rules
   C, P, R). The 16-citation cap follows from lint's 50-line frontmatter rule
   (fact 4). Pitch: silent.
5. **O5 — The title is refused, not quoted.** Default: rules S and T, a plain
   scalar, because the package's readers disagree on quoted values (fact 5).
   Alternative: always single-quote it (`proposal._yaml_single_quote`).
6. **O6 — Rule M.** Default: refuse H1 and H2, setext underlines and `-`/`=`
   lines, unclosed fences, HTML blocks of CommonMark types 1-5, `\r` and the
   hidden line breaks; allow H3-H6 and anything inside a closed fence.
   Changed after the external review (2026-12-14), which broke the
   five-heading guarantee with markdown-it: also refuse (a) a backtick fence
   line with a backtick after its opening run, (b) a line inside a fence
   indented less than the fence, (c) a fence on a list marker, (d) any other
   line starting an HTML tag (types 6 and 7). A fence indented under a
   numbered step still passes (FR-004). Changed again after the second
   external review (2026-12-15), which found H2 headings behind quote and
   list markers: (e) a heading of level 1 or 2 or a `=`/`-` line at any
   indent, checked again after each leading `>` or list marker is removed;
   this also refuses a top-level indented `    ## x`.
   Alternative: escape (a backslash before `#`); or refuse only H2.
7. **O7 — A live page with keys the render does not produce.** Default:
   refused (4), naming the keys (memkernel's included). Alternatives: keep
   them in place (the page is then not a function of the record); drop them
   (another writer's data lost).
8. **O8 — A deprecated target page.** Default: refused (4); a human brings it
   back. Alternative: the update sets `status: stable` and the diff shows it.
9. **O9 — Older records.** Default: ordered by `accepted_on` against the live
   `last_reviewed`; earlier is refused (4); the same day is allowed; a live
   date that is not a calendar date is refused (4). Changed after the
   external review (2026-12-14): the refusal names the page's review date and
   the edit's acceptance date and gives a remedy (check the edit against the
   current page, accept it again with a new date); it never claims a newer
   edit is live, because a curator moves `last_reviewed` by hand too
   (`schema/citation-rules.md` 22-23). Alternatives: refuse a same-day
   record whose text differs; use exit 6.
10. **O10 — A live page at the page path that is not a `workflow`, or has no
    frontmatter.** Default: refused (4). Alternative: replaced (lint already
    fails such a page).
11. **O11 — The page shape the pitch leaves open.** Default: an H1 with the
    title after the frontmatter (as the house example, fact 9); `page_id` as
    the last frontmatter line (as `with_page_id`, fact 6); `## Related` link
    text is the path (no other page is read); the `## Evidence` lines, the
    index line and the log line of "Interfaces"; the log line does not carry
    the summary (a link in it would resolve from `log.md`).
12. **O12 — The record hash.** Default: sha256 of the canonical JSON of the
    parsed record (sorted keys, no spaces, UTF-8), so formatting does not
    change the proposal name. Alternative: the file's bytes.
13. **O13 — Where the steps run.** Default: `harness_guidance.py` pure,
    `api.propose_guidance` orchestrates (departure 1). Alternative: a
    function-level import of `api` inside the module.
14. **O14 — The staging propose.** Default: `similar_pages=False` there, and
    its warnings are not re-emitted (the final propose emits its own).
    Alternative: identical `WikiPaths` and duplicate warnings.
15. **O15 — CLI details.** Default: `--from`/`--harness-edit` a required
    mutually exclusive group (a usage error exits 2 through argparse, as a
    missing `--from` does today); `--promote`, `--name` and `--rationale`
    with `--harness-edit` are 4; `up_to_date` prints nothing on stdout; the
    state on stderr as `harness-edit: <state> <page>`; exit 0 in every state.
    Alternatives: exit 4 for `--from` too, checked by hand; ignore
    `--rationale`.
16. **O16 — The README paragraph's place.** Default: under `## Library`
    (fact 16). Alternative: at the end of the `propose --from` section.
17. **O17 — Where the owner texts live.** Default:
    `specs/wiki-studio-harness-guidance-154/owner-texts/`, which the phase
    owns. Alternative: a new `docs/` page (user-facing, wrong place).
18. **O18 — An owner change at the pause after US1.** Default: one
    main-session commit on the run branch changing the section and the spec
    FR it touches, with a departure here. Alternative: a spec PR on `main`
    merged into the branch.
19. **O19 — Who opens the build PR, and whether it names issue 154 for
    closure.** Default: the main session by hand, after checking every
    criterion; a closing keyword only when all are met (pitch S6).
    Alternative: the driver opens it (it names the origin issue whatever the
    criteria say).
20. **O20 — The parser behind rule M's tests (added after the second
    external review, 2026-12-15).** Default: `test_rule_m_parser_agrees`
    imports `markdown_it` from the dev group as the lock has it today
    (markdown-it-py 4.2.0, required by `rich`, which `pip-audit` requires),
    and fails, never skips, when it is missing, so a lock change that drops
    it is noticed; `pyproject.toml` and `poetry.lock` are not changed, so no
    lock refresh runs inside the build. Alternative: declare `markdown-it-py`
    in `[tool.poetry.group.dev.dependencies]` (a lock refresh, done by the
    main session before the run).

### Ambiguities in the pitch (recorded, not resolved by adding scope)

- **A1** "A record equal to the live page (`up_to_date`)" is read as: the
  rendered bytes equal the live bytes (spec FR-013).
- **A2** "The harness file ... in the wiki's repository or a configured
  source root" is not checked at propose; `findings` reports it (FR-002 rule
  P). The pitch says the guide says so.
- **A3** A rollback of a newer edit is undone by resubmitting that record;
  the guide tells the host to stop sending it (FR-020). No code tracks
  rolled-back records.
- **A4** The pitch's S3 "`--name` is not accepted" gives no code; the spec
  uses 4, as for `--promote`.
