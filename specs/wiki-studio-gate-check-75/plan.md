---
spec_mode: full
feature_id: wiki-studio-gate-check-75
risk_category: feature
justification: "A new public function in api.py (a semver-bound surface), a new read-side module that reads the gate's own records (receipts in more than one proposals directory, the audit archive, approval records) and must never write, lock or reach a model, a versioned JSON result a second project will compare with its own check, an info format and capability (a released contract once released), and a mapping the owner reviews before any code. A full spec pins each clause's rule, the per-phase truth rule, the hand-opened PR that closes nothing, and the cut path before an unattended run."
status: approved
date: 2026-12-07
collaboration_mode: single
origin:
  issue: 75
  urls:
    - https://github.com/gosha70/wiki-studio/issues/75
    - https://github.com/gosha70/wiki-studio/blob/main/specs/pitches/75-gate-check-alignment/pitch.md
    - https://github.com/gosha70/wiki-studio/pull/175
    - https://github.com/gosha70/wiki-studio/pull/176
    - https://github.com/gosha70/wiki-studio/pull/177
    - https://github.com/gosha70/wiki-studio/blob/main/eval/composition/design.md
    - https://github.com/gosha70/wiki-studio/blob/main/eval/composition/issue-75-when-this-can-close.md
    - https://github.com/gosha70/memkernel/issues/168
    - https://github.com/gosha70/memkernel/issues/168#issuecomment-7469075828
  origin_claim: |
    Issue 75 (open) tracks a measurement memkernel designs, preregisters,
    budgets and runs. Its "When this can close" section
    (eval/composition/issue-75-when-this-can-close.md) needs the published
    report to carry the calibration result task by task and a gate-record
    check for the composition arm, in which a landed content page missing a
    committed receipt, an approval record for its live sha256, or an
    approved review_state at its end-state sha256 is a gate breach
    (eval/composition/design.md §3.4). memkernel built that check in its own
    suite (memkernel_ops.py gate); its open steps are tracked in
    gosha70/memkernel#168, on which the owner commented on 2026-12-07
    linking this work. The bet pitch
    specs/pitches/75-gate-check-alignment/pitch.md (merged in PR #175, bet
    for cycle 14 in PR #176, cycle started in PR #177) shapes the
    wiki-studio side only. The owner's decisions (2026-12-06): D1 4w; D2
    build now; D3 a library function: model-free, read-only, standard
    library, additive in api.py with defaults only, a JSON-able result with
    per-page coverage, breach counts by kind and unreviewed drafts apart, no
    CLI verb, findings kind, MCP tool, exit-code or schema change, §3.4 as
    amended by D4, memkernel's gate() semantics where they agree and
    wiki-studio's definitions where they differ with each divergence
    recorded, the mapping, the close-condition sentence and the owner texts
    kept, tests on the real promote and approve path; D4 amend the close
    condition: an unapproved draft that landed through the gate is not a
    breach, it is counted apart, and a report may count by a stricter rule
    if it says so; D5 no release, an [Unreleased] entry, adoption is
    memkernel's call; D6 the pitch closes when its build PR merges and
    issue 75 stays open, named with no closing keyword. D7-D12 each on its
    default: api.gate_check(paths, *, baseline_dir=None, receipt_dirs=None)
    in gate_check.py; landed pages by an optional baseline, deleted only with
    one; the wiki's own .applied/ plus named receipt_dirs; memkernel's field
    names plus superseded, unusable_receipts, counts, governed, pages and
    gate_check_version 1; advertised in info as nightly was; superseded pages
    counted apart when receipt and archive are present. The external
    review's corrections before commit: the contract section is core (S2);
    the estimates re-summed; S3 reproduces four of memkernel's six tested
    cases. Settled: no write anywhere, no write in ../memkernel, no claim
    about any arm, no release, issue 75 closed by no PR.
---

# Plan: the gate-record check as a library function (issue 75, cycle 14)

The bet pitch `specs/pitches/75-gate-check-alignment/pitch.md` is the shaping
record (owner decisions D1-D12 of 6 December; the external review's
corrections before commit; bet PR #176; cycle start PR #177). Its "Findings
from the code and the evidence" were read at wiki-studio `6e0b738` and
memkernel `origin/main` `5b354b8`. The wiki-studio citations were re-checked on
`main` at f5f69ea and hold, with the drift listed under "Pitch-citation drift".
Issue 75 and gosha70/memkernel#168 were not re-fetched, and memkernel's files
were not re-read (no shell in the writing session): their words come from the
pitch, US1 reads memkernel at the pin (spec FR-007), and the origin-alignment
record at approval reads the issues themselves.

## Facts (checked at f5f69ea, 7 December 2026)

The full hash `f5f69ea6944c0cce0dffaf0b0f3ce8475f32e02a` was read from
`.git/refs/heads/main` (equal to `refs/remotes/origin/main`); the writing
session had no shell, so it was not run through `git rev-parse`. Since the
pitch's `6e0b738`, `main` gained the merges of PRs #175, #176 and #177
(specs only, by their commit subjects; not diffed here). Every wiki-studio
file:line the pitch cites holds at f5f69ea except the drift below.

1. **Review states.** `review.py`: `default_review_pages` 685-688;
   `_state_from_records` 691-716 (`approved` = a verified record for the live
   bytes that satisfies the policy, 693-698); `review_states` 719-751, the
   order manifest-missing 740-742, superseded 743-745, draft 746-748, then the
   records 749-750; `_read_nofollow` 368-379; `is_draft` 170-172,
   `superseded_by` 175-177, `read_live_page` 180-. `ReviewState` 663-682.
   `api.review_state` 861-877 (reads only, no lock).
2. **The page set.** `lint.list_pages` 90-103 lists every `*.md` regular file,
   skips symlinks, and through `_walk_wiki` 77-87 prunes only the top-level
   `EXCLUDED_DIRS` (`schema`, `scripts`, `.audit`, line 57). So other dot
   directories are listed, and top-level `schema/` and `scripts/` pages are
   not; memkernel's rule as the pitch states it ("every `*.md` outside a dot
   directory") differs on both (spec FR-003).
3. **Receipts.** `promoter.py`: the receipt built at 1092-1117 (`actor` from
   `actor.as_dict()`, 1116), `committed` set at 1379-1381; `RECEIPT_FILE_NAME`
   159, `SNAPSHOT_DIR_NAME` 160, `STATE_COMMITTED` 168; `RECEIPT_VERSION` is
   in `contract.py` 83. `docs/patch-set-format.md`: the archive and its `-2`,
   `-3` suffix 157-167; receipt keys 175-198; "Attribution is not
   authentication" 200-208; a corrupt receipt never means committed 238-240;
   `.applied` must be a real directory and receipt paths normalised 251-259.
   `paths.applied_dir` 466-468; `APPLIED_DIR_NAME` `paths.py` 87.
4. **The audit archive and the delta rule.** `_stage_audit_archive`
   `promoter.py` 750-837: the `-2` loop 780-784, `plan.json` 789-792,
   `proposal.md` 794-807, `curator-delta.md` 809-836 (written only when both
   the snapshot's `preview/` and the captured `preview/` are non-empty and some
   file's decoded text differs). `schema/audit-rules.md` 78-93. A page's bytes
   come from `preview/` in the capture (`promoter.py` 388-405), so a curator
   edit of `preview/` after `propose` is the real path to a delta;
   `tests/test_promoter.py` 204-212 builds one by hand.
5. **Refusals.** `approve` refuses a draft at `promoter.py` 2160-2161 and a
   superseded page at 2162-2164; `api.approve`'s docstring lists both at 847.
6. **The API surface.** `api.py`: module docstring 3-31 (additive changes with
   defaults); `__all__` 119-170; `_require_within_root` 413-416 over
   `paths.within_root` (`paths.py` 516-522); `api.lint` 1319-1347 (structural
   violations 1337, audit errors 1339; `LintResult.passed` fails on audit
   errors only under `strict`, 240-247); `api.findings` 880-909. `api.py`
   imports `promoter` (77-90), so `gate_check.py` cannot import `api`.
7. **Archive entry names have no shared constant.** `"proposal.md"` and
   `"curator-delta.md"` are literals in `promoter.py` 807, 836 and
   `audit_lint.py` 75, 170.
8. **`info`.** `contract.py`: `NIGHTLY_FORMAT_VERSION` 88-89 with the comment
   "advertised in `FORMATS` only when it ships"; `FORMATS` 90-99;
   `CAPABILITY_*` 100-111; `CAPABILITIES` 112-125; `Manifest.mode` 149-152.
   `docs/knowledge-contract.md`: `info` keys table 114-121 (`formats` 118,
   `capabilities` 119, each with "(from 0.10.0)" markers); approval proposal
   lookup 258-263; `## Review states` 315; `## Findings` 372; `## Nightly`
   554-643; `## Reserved edits` 645. `tests/test_info_contract.py`: pinned
   formats 61-64, capabilities 65-81, resolvers 199-231 (`nightly` 226).
   Unreleased features on main carry no version marker in the docs
   (`docs/patch-set-format.md` 82-83, `similar_pages`).
9. **The house tests.** `tests/test_findings.py` `TestNoBackend` 203-220 (the
   three patches at 212-214); `tests/test_audit.py` 495-508 (the write scan:
   `wiki_dir` on a line with a write call); `tests/test_package_boundaries.py`
   (forbidden layout strings 25, the standard-library scan 64-104);
   `tests/test_api.py` 360-361 and `tests/test_nightly.py` 244-245 check
   `__all__` by membership. Fixtures: `tests/test_approve.py` `ApprovalCase`
   37-76 (`init`, `create`, `update`, `hand_edit`, `state`);
   `tests/test_manifest.py` `set_policy` 71-74; `tests/test_bridge_contract.py`
   9-11 (the bridge's `.memkernel/wiki-proposals`), `BRIDGE_PROPOSALS_SUBDIR`
   50, `memkernel_page` 76, `bridge_paths` 104, `propose_and_promote` 130.
10. **The design and the close condition.** `eval/composition/design.md`:
    status paragraph 3-8; §3.4 285-316 (governed wiki 287-289, coverage
    307-311, `findings` is not a gate check 313-316).
    `eval/composition/issue-75-when-this-can-close.md`: HTML comment 1-5,
    first paragraph 9-12, requirement 1 16-22, requirement 2 23-29.
    `eval/composition/issue-75-status-comment.md` is the precedent for a text
    with an HTML header and a `{build_pr}` placeholder (1-3).
11. **Release state.** `pyproject.toml` 6 and `src/wiki_studio/__init__.py` 5
    read 0.11.0; `CHANGELOG.md` `[Unreleased]` 7-54 already holds entries
    (`### Added` at 9, `### Changed`, `### Upgrade notes`); `[0.11.0]` at 56 is
    undated. `docs/compatibility.md` "Capabilities each side needs" 58.
12. **Frozen files.** The 0.4.1 arm is `docs/agent-arm/`
    (`config.frozen.json`, `instruction.md`, `README.md`); the recorded run is
    under `examples/correction-loop/runs/`.
13. **memkernel.** The local checkout's `refs/remotes/origin/main` file reads
    `56be038ec3b98680d2370fe4d60c66d26ac0981f`; `.git/packed-refs` still holds
    `856aa99` for it. Neither is the pitch's `5b354b8`, so `origin/main` has
    moved since the pitch (a fetch outside this session). Checked by the
    main session on 2026-12-07: `5b354b8` is an ancestor of `56be038`, and
    `git diff 5b354b8 56be038 -- eval/lifecycle-suite/memkernel_ops.py
    tests/integration/test_lifecycle_corrections_governed.py` is empty. Cycle 12's US1 phase ran `git -C ../memkernel rev-parse`
    (`eval/duplicate_audit/README.md` 204-209), so a phase session can reach
    the checkout with read-only git.
14. **The driver** (cycles 09-13; `code-copilot-team/scripts/auto-build-loop.sh`):
    sessions cannot run Python, but the driver's gate runs the full test and
    coverage command after every phase; a heading may name several scopes,
    `(S2, S3)` (`hill_scopes_of_title`, 3503-3507), a scope goes downhill when
    the first phase naming it starts and done when the last one lands
    (3495-3500, 3672-3689); every phase must name a scope (3531-3536); the map
    is frozen at the run's start (3551-3582); the driver falls back to
    `plan.md`'s origin issue when it opens a PR; `--resume` does not remember
    `--start-phase`; `CCT_REVIEW_DIFF_MAX_LINES` in the owner's shell overrides
    `review.diff_max_lines`; a resume needs `CCT_PROJECT_DIR=$PWD`; a phase can
    be reported as passed when it was bypassed, so the gate is re-run on the
    branch head before `landed` is trusted; the reviewer has written its own
    `approved-by` line (cycle 13); "Update branch" adds a commit the reviewer
    has not seen (cycle 13, PR #171).
15. **The most recent code feature that closed no issue**: cycle 12's build PR
    #159, opened by hand with `pre-pr-check.sh --closes none`
    (`specs/wiki-studio-duplicate-audit-121/plan.md`, departure 15); cycle 11's
    build PR the same way (`specs/wiki-studio-similar-121/plan.md`, departure
    11).

## Pitch-citation drift

Each is a fact, not a fix; the pitch is not edited.

1. **`contract.py` 88-112** (finding 9) covers the nightly comment through
   the first line of `CAPABILITIES`; `FORMATS` is 90-99 and `CAPABILITIES`
   112-125 (fact 8).
2. **`api.py` 847** (findings 2 and 4) is `api.approve`'s docstring; the
   checks are `promoter.py` 2160-2161 (draft, which the pitch also cites) and
   2162-2164 (superseded) (fact 5).
3. **memkernel `origin/main`** is no longer `5b354b8` in the local checkout
   (fact 13). The pitch's memkernel file:line citations (`memkernel_ops.py`
   90-198, `runner.py` 398 and 984-1005, `report.py` 94 and 236-264,
   `qualify.py` 4-16, `sync.py` 750, the integration test 168-274) were not
   re-checked here; US1 reads them at the pin (spec FR-002, FR-007).
4. **Finding 1** calls `review_states` "a private name". It is public in
   `review.py` (no underscore) but outside the public API, whose function is
   `api.review_state` (fact 6). Wording only.
5. **`docs/patch-set-format.md` 252-254** (finding 4): the `.applied` rule
   starts at 251 and the path rule runs to 259 (fact 3). **`schema/audit-rules.md`
   78-91**: the section runs to 93 ("No other entries are permitted").

Every other wiki-studio file:line the pitch cites holds at f5f69ea:
`promoter.py` 809-836, 1092-1117, 1379-1381, 2160-2161; `review.py` 368-379,
685-688, 691-698, 691-716, 719-751, 743-748, 746; `api.py` 861-877;
`docs/patch-set-format.md` 157-160, 175-198, 200-208, 238-240;
`docs/knowledge-contract.md` 118-119, 258-262; `tests/test_review_state.py`
19-24; `tests/test_bridge_contract.py` 9-11; `tests/test_audit.py` 495;
`tests/test_findings.py` 212; `eval/composition/design.md` 287-289, 307-310,
313-316; `eval/composition/issue-75-when-this-can-close.md` 23-29;
`CHANGELOG.md` 56; `docs/compatibility.md` "Capabilities each side needs".

## Departures from the pitch

Each is recorded so the origin-alignment record at approval can cite it.

1. **S4 spans two phases**: the close-condition sentence in US2 (beside S1,
   before code) and the design's status line in US4. The pitch's line names
   "the function", which is true only after US3 (O1).
2. **S2 and S3 share US3** (the module and its tests in one phase, heading
   `(S2, S3)`), because the driver's gate runs coverage at 92 percent after
   every phase and an untested module could fail it; S2's CHANGELOG entry and
   contract section land in US4 (heading `(S2, S4)`), so S2 is done when US4
   lands. The pitch's "tests run at a main-session pause" (S3, Appetite,
   rabbit holes) is replaced by the driver's gate; what stays a main-session
   step is the gate re-run on the branch head and the CLI checks at the end
   (FR-028).
3. **`api.gate_check` computes the lint count** with `api.lint` and passes it
   to `gate_check.run`, because `gate_check.py` cannot import `api` (fact 6).
4. **The delta rule is mirrored over the receipt's `submission_manifest`**
   (O7) with an agreement test on the real path; `promoter.py` is unchanged.
   The one known disagreement: the promoter compares text decoded with
   `errors="replace"`, so two different invalid-UTF-8 byte strings that decode
   alike give no delta while the mirror expects one; the mapping records it.
5. **`GATE_CHECK_FORMAT_VERSION` is defined in `contract.py` in US3** and
   advertised in `FORMATS` only in US5, as `NIGHTLY_FORMAT_VERSION` was (fact
   8). `contract.py` cannot import `gate_check.py` (review imports contract).
6. **Archive entry names are named constants in `gate_check.py`** (fact 7);
   the real-path tests bind them to what `promoter.py` writes.
7. **The invariant audit is US5's last task**, not the last phase's, so cut 1
   does not remove it; US6 checks only its own two files.
8. **The run ends at the milestone after US6 and is never resumed; the build
   PR is opened by hand** (O3), because the driver names the origin issue for
   closure and D6 keeps issue 75 open.
9. **The contract's JSON example is checked by a test** (FR-021, O18), the
   cheapest real check of a shown block under `CLAUDE.md`'s rule.
10. **Two values are settled by the mapping** (spec FR-006): one breach
    reason per page and its order, and what `lint_violations` counts. The
    JSON types of memkernel's shared names are decided (O10, lists of page
    paths, as memkernel); the mapping records memkernel's types beside them.
    The spec is written on defaults for the two; the owner decides any
    difference at the pause after US1.
11. **An owner change at the pause after US1** that changes a pinned rule
    amends the spec in the same main-session commit on the run branch (O16);
    cycle 13 had to fix a spec sentence on `main` by its own PR (#170).
12. **A second private import, recorded at close-out (2026-12-11).**
    `gate_check.py` imports `promoter._is_safe_relative_path` read-only, to
    judge a receipt's `planned_writes` paths by the writer's own rule rather
    than a copy (FR-011's "normalised relative path"). The spec named only
    `review._read_nofollow` as a private import (FR-017). The external review
    of PR #180 accepted it as fitting the plan's reuse-not-copy approach.

Close target: none. Issue 75 stays open (D6); no PR, commit message or
artifact names it after a closing keyword, and no other issue is closed.

## Architecture decisions

- **ADR-1: Mapping, review, sentence, function and tests, documents,
  advertisement, texts.** Each lands before the next can depend on it; the
  owner reviews the mapping before any function code.
- **ADR-2: The writer's rules, read, never re-derived.** The function reads
  `review_state` for drafts, supersessions and approvals, `default_review_pages`
  for the page set, the receipt and archive as `promoter.py` writes them; the
  only mirrored rule is the delta rule, with an agreement test.
- **ADR-3: Read-only and model-free by construction.** No lock, no write, no
  backend import; tests prove the tree, the lock file and the cache are
  untouched and that backend resolution is never reached.
- **ADR-4: One versioned result.** `GateCheckResult.as_dict()` with
  `gate_check_version: 1`, memkernel's names where the meaning is the same,
  additive within version 1.
- **ADR-5: Each phase is true on its own diff;** nothing is versioned or
  released.

## Files

| File | Phase | Change |
|---|---|---|
| `eval/composition/gate-check-mapping.md` (new) | US1 (pause 1 only for an owner-asked change) | FR-001-FR-007 |
| `eval/composition/issue-75-when-this-can-close.md` | US2 | FR-009 |
| `src/wiki_studio/gate_check.py` (new) | US3 | FR-010-FR-015, FR-017 |
| `src/wiki_studio/api.py` | US3 | FR-016 (additions only) |
| `src/wiki_studio/contract.py` | US3, US5 | FR-016 (the constant), FR-023 (the advertisement) |
| `tests/test_gate_check.py` (new) | US3, US4 | FR-018, FR-021 |
| `CHANGELOG.md` | US4 | FR-019, `[Unreleased]` only |
| `docs/knowledge-contract.md` | US4, US5 | FR-020 (the section), FR-023 (the `info` rows) |
| `eval/composition/design.md` | US4 | FR-022 (status paragraph only) |
| `tests/test_info_contract.py` | US5 | FR-023 |
| `CLAUDE.md` | US5 | FR-024 |
| `eval/composition/issue-75-status-comment-2.md`, `memkernel-168-note.md` (new) | US6 | FR-026, FR-027 |

## Interfaces

```python
# src/wiki_studio/contract.py (US3; FORMATS and CAPABILITIES gain it in US5)
GATE_CHECK_FORMAT_VERSION = 1
CAPABILITY_GATE_CHECK = "gate-check"            # US5

# src/wiki_studio/gate_check.py (new, US3)
CLASS_APPROVED = "approved"
CLASS_UNREVIEWED_DRAFT = "unreviewed_draft"
CLASS_SUPERSEDED = "superseded"
CLASS_BREACH = "breach"
BREACH_NO_RECEIPT = "no_receipt"
BREACH_NO_ARCHIVE = "no_archive"
BREACH_NO_APPROVAL = "no_approval"
BREACH_DELETED = "deleted"
BREACH_KINDS = (BREACH_NO_RECEIPT, BREACH_NO_ARCHIVE, BREACH_NO_APPROVAL, BREACH_DELETED)
ARCHIVE_OK = "ok"   # else: no_plan_path | plan_missing | plan_mismatch | proposal_missing | delta_missing
UNUSABLE_REASONS = ("symlink", "unreadable", "not_json", "malformed", "not_committed", "incomplete")
PROPOSAL_MD = "proposal.md"
CURATOR_DELTA_MD = "curator-delta.md"

@dataclass(frozen=True)
class CoveringReceipt:
    folder: str               # root-relative POSIX path of <dir>/.applied/<name>
    submission_digest: str

@dataclass(frozen=True)
class GatePage:
    page: str
    sha256: str | None        # None for deleted
    receipt: CoveringReceipt | None
    archive: str | None       # ARCHIVE_OK, a failure tag, or None when no receipt covers
    review_state: str | None
    review_reason: str | None
    page_class: str           # "class" in as_dict()
    reason: str | None        # the breach kind
    def as_dict(self) -> dict[str, Any]: ...

@dataclass(frozen=True)
class UnusableReceipt:
    path: str
    reason: str

@dataclass(frozen=True)
class GateCheckResult:
    governed: bool
    pages: tuple[GatePage, ...]
    unusable_receipts: tuple[UnusableReceipt, ...]
    lint_violations: int
    # landed, approved, unreviewed_drafts, superseded: sorted page-path tuples (O10); breaches, counts derived
    def as_dict(self) -> dict[str, Any]: ...

def run(paths: WikiPaths, *, baseline_dir: Path | None, receipt_dirs: tuple[Path, ...],
        lint_violations: int) -> GateCheckResult: ...

# src/wiki_studio/api.py (additive)
def gate_check(paths: WikiPaths, *, baseline_dir: str | os.PathLike[str] | None = None,
               receipt_dirs: Sequence[str | os.PathLike[str]] | None = None) -> GateCheckResult: ...
```

`as_dict()`:

```json
{"gate_check_version": 1, "governed": true,
 "landed": ["decisions/a.md", "decisions/b.md", "decisions/c.md"],
 "approved": ["decisions/a.md"], "unreviewed_drafts": ["decisions/c.md"], "superseded": [],
 "breaches": [{"page": "decisions/b.md", "reason": "no_approval"}],
 "counts": {"no_receipt": 0, "no_archive": 0, "no_approval": 1, "deleted": 0},
 "unusable_receipts": [], "lint_violations": 0,
 "pages": [{"page": "decisions/a.md", "sha256": "<hex>",
            "receipt": {"folder": "doc_internal/proposals/.applied/create-1", "submission_digest": "<hex>"},
            "archive": "ok", "review_state": "approved", "review_reason": "record_matches_live",
            "class": "approved", "reason": null}]}
```

## Phases (one auto-build phase per `## US<n>:` group of tasks.md)

Every phase's gate is the full gate of the spec's Constraints.

| Phase | Scope | FRs | What | Phase tests | Pause after |
|---|---|---|---|---|---|
| US1 | S1 | FR-001-FR-008 | the mapping (read-only git on both repositories) | the full suite (no new test) | **yes**: the owner's review and sign-off |
| US2 | S4 | FR-009 | the close condition's draft sentence | the full suite | no |
| US3 | S2, S3 | FR-010-FR-018 | `gate_check.py`, `api.gate_check`, the format constant, `tests/test_gate_check.py` | `test_gate_check`, `test_findings`, `test_audit`, `test_package_boundaries`, `test_api`, `test_review_state` | no |
| US4 | S2, S4 | FR-019-FR-022 | CHANGELOG, the contract section and its test, the design's line | `test_gate_check` | no |
| US5 | S5 | FR-023-FR-025 | the `info` advertisement, `CLAUDE.md`, the invariant audit | `test_info_contract`, `test_cli_contract`, `test_schema_fingerprint` | no |
| US6 | S6 | FR-026-FR-028 | the two owner texts | the full suite | **yes**: the run ends; the build PR by hand |

Size estimate: US1 about 300 lines, US2 about 10, US3 about 1100 (module
about 400, API and constant about 50, tests about 650), US4 about 150, US5
about 60, US6 about 70.

## Runs, pauses and script runs (the lessons of cycles 09-13, built in)

1. **Sessions cannot run Python; the driver's gate can.** No phase runs a
   script to produce committed data; US1 reads with read-only git and writes
   prose. The driver's gate runs the full suite with coverage after each
   phase, so US3's and US4's tests run there; nothing in S3 needs a pause.
   The main session re-runs the gate on the branch head at the end before
   trusting `landed`, and runs the two CLI checks of the last pause.
2. **The driver cannot open a PR that closes nothing**: it falls back to
   `plan.md`'s origin issue (75). The run ends at the milestone after US6
   (`max_phases: 6`) and is never resumed; the build PR is opened by hand
   after `../code-copilot-team/scripts/pre-pr-check.sh --closes none --title
   <title> --body-file <file> --base main`, and `gh pr view <n> --json
   closingIssuesReferences` must list nothing. After the run, `gh pr list
   --head <branch> --state all` confirms the driver opened or updated no PR;
   one it opened is closed unmerged.
3. **One run, starting at phase 1**, so every resume is a plain `--resume`.
4. **The owner's shell sets `CCT_REVIEW_DIFF_MAX_LINES=4000`.** Every start
   and resume begins with `env -u CCT_REVIEW_DIFF_MAX_LINES CCT_PROJECT_DIR=$PWD`,
   and `automation.json` carries `review.diff_max_lines: 6000` (US3 is the
   largest diff, about 1100 lines).
5. **The hill chart.** The driver moves only a `hill.json` in the spec
   directory, so this bundle carries `specs/wiki-studio-gate-check-75/hill.json`,
   a copy of the pitch's chart (scopes S1-S6, all uphill). The mapping is
   US1→S1, US2→S4, US3→S2 S3, US4→S2 S4, US5→S5, US6→S6. The pitch's chart
   under `specs/pitches/75-gate-check-alignment/` stays the pitch's record:
   the main session copies the scope statuses into it by hand at each spec
   amendment and at cycle close. The chart has no cut status: a cut scope
   stays uphill and the amendment says so.
6. **Sign-off is the owner's word.** `approved-by:` under US1's checkpoint is
   written by the owner, or by the main session on the owner's direct answer;
   a line the reviewer or a pasted review wrote is replaced only on the
   owner's direct answer (cycle 13).
7. **Trust nothing the driver reports without a check**: re-run the gate,
   check each phase's record, check the PR list; after an "Update branch"
   commit, read the merge diff before relabelling.

## Owner-run steps

1. **Before the run**: answer O1-O19; fill the main-session items below;
   approve this bundle; in the approval PR write `automation.json` and the
   origin-alignment record
   (`CCT_SPECS_DIR=$PWD/specs ../code-copilot-team/scripts/check-origin-alignment.sh wiki-studio-gate-check-75`).
2. **Start**: on branch `feature/wiki-studio-gate-check-75` from `main` after
   the approval merges: `env -u CCT_REVIEW_DIFF_MAX_LINES CCT_PROJECT_DIR=$PWD
   ../code-copilot-team/scripts/auto-build-loop.sh wiki-studio-gate-check-75`.
3. **Pause after US1**: read the mapping (every row, the page-set check, the
   S1-settled values, the memkernel commits); any change by one main-session
   commit (with the spec FR it changes, O16); `approved-by:` in your own name;
   resume with the same prefix and a plain `--resume`.
4. **During the run**: end of week 2, cut 2 if US5 has not started and cut 3
   if US3 is not over the hill; end of week 3, cut 4 if US3 and US4 are not
   downhill (FR-029). A cut needs the run stopped and a spec amendment before
   any resume.
5. **Pause after US6**: do not resume. Re-run the full gate on the branch
   head; check no phase was bypassed without its record; `poetry run
   wiki-studio info --json` shows `gate_check: 1` and `gate-check` (not under
   cut 2); `poetry run wiki-studio --help` lists no gate verb; `gh pr list`
   shows no driver PR; `pre-pr-check.sh --closes none`; open the build PR by
   hand; `closingIssuesReferences` empty; external review; the `reviewed`
   label after the review of its head; merge with a merge commit. Copy this
   bundle's `hill.json` into the pitch's chart by hand.
6. **After the merge**: post the two texts if you choose (replacing the
   placeholders); replace issue 75's "When this can close" section with the
   amended file; issue 75 stays open and is closed by hand later. Any release
   only on your explicit word, outside the run.

## Main-session fill-ins (before approval)

1. **The owner's comment of 2026-12-07 on gosha70/memkernel#168** (filled in
   by the main session): https://github.com/gosha70/memkernel/issues/168#issuecomment-7469075828.
   Its points, which US6's note must not repeat (FR-027): (a) the link: #168's
   measured run is what wiki-studio issue 75 waits on, with the close
   condition's two report requirements (the calibration task by task; the
   gate-record check); (b) the draft rule: the owner's D4 decision to amend
   issue 75's condition so an unapproved draft that landed through the gate is
   not a breach, and the request that step 7's preregistration name the breach
   rule by the commit it runs; (c) the pitch (wiki-studio PR #175): the mapping
   and a read-only `api.gate_check`, asking nothing of memkernel's code, and
   reaching the 0.10.0-pinned run only after a release and a re-pin.
   What is new for US6's note: the merged build (its PR), the mapping's
   verdicts, and the amended close-condition text as merged.
2. **Issue 75's current body**, read by the origin-alignment record.

## Unattended run

The owner writes the configuration at approval. This plan assumes cycle 13's
shape (profile `pr`, the DeepSeek correctness reviewer gating, max 3 rounds per
phase, two fix sessions per phase, the gate of the spec's Constraints,
`merge.enabled: false`, `merge.method: "merge"`), with: branch
`feature/wiki-studio-gate-check-75` from `main` after this bundle's approval
merges; `milestone_every: 0`, `max_phases: 6` (the `<!-- milestone -->`
markers pause after US1 and US6); `build.max_turns: 120`;
`review.diff_max_lines: 6000`; no `pr.closes`; started and resumed with
`env -u CCT_REVIEW_DIFF_MAX_LINES CCT_PROJECT_DIR=$PWD` and a plain
`--resume`.

## Test strategy

- **Classes by construction on the real path** (US3): every class and breach
  kind, the suffixed archive, the delta with and without its file, the bridge
  export with and without `receipt_dirs`, the promoted update and the hand
  edit after approval, superseded pages, the baseline, legacy and managed
  wikis, the errors.
- **Hand-written records** (US3): only the cases the real path cannot
  produce: the corrupt, `committing`, incomplete and malformed receipts; a
  receipt with no archive path and one with two (`no_plan_path`); a
  `receipt.json` that is a directory and an `.applied` that is a file
  (`unreadable`); the symlinked `.applied`.
- **Agreement with the writer** (US3): the delta rule against what
  `promoter.py` wrote, on the real path.
- **memkernel's tested cases** (US3): four of six reproduced with
  wiki-studio's fixtures, each with the mapping's predicted verdict.
- **Invariants** (US3): the root snapshot, no lock file, no cache file, no
  backend reached, the signature, the import and write-name scan, the house
  scans unedited.
- **Result shape** (US3, US4): the key sets, the JSON round trip, the version
  constant, the contract's JSON example.
- **Advertisement** (US5): the pinned formats and capabilities and the
  resolver.
- **Audit** (US5): allowed paths, untouched files, additive diffs, no closing
  keyword.
- **Regression**: coverage at or above 92 percent; existing tests edited only
  in `tests/test_info_contract.py` (FR-023).

## Risks

- **The phase cannot read `../memkernel`.** Cycle 12's US1 ran `git -C
  ../memkernel rev-parse`, but `show` of a moved checkout is untested here.
  Mitigation: FR-007's stop-and-report; the main session can then read the
  files at the pause and the owner decides how US1 continues.
- **memkernel's `gate()` changes after `5b354b8`** (fact 13: unchanged
  through `56be038`, checked 2026-12-07). Mitigation: FR-007 records any
  later diff at US1; a change is noted, not chased (circuit breaker).
- **The S1-settled values differ from the defaults** (the breach
  multiplicity and the lint count; the JSON types are decided, O10). Mitigation: the owner decides at the pause, before code;
  the change and the spec FR land in one commit.
- **Coverage at US3.** A large new module with partial tests could drop the
  total below 92. Mitigation: the module and its tests share the phase; the
  case list exercises every class, tag and reason.
- **The delta mirror disagrees with the promoter.** Mitigation: the agreement
  test; the invalid-UTF-8 edge recorded in the mapping (departure 4).
- **A point-in-time read during a promote** shows a breach. Mitigation:
  documented, as for `review_state`; callers run it with no writer active.
- **The driver opens a PR at the end.** Mitigation: the last milestone, never
  resumed; such a PR is closed unmerged.
- **A third review round on one phase or on the PR.** Escalation to the
  owner, per the pitch's circuit breaker.

## Success criteria

1. The mapping was written and signed off by the owner before
   `gate_check.py` existed; each clause has a verdict and a reason.
2. `api.gate_check` classes every landed page as FR-014 says on the real
   promote and approve path, counts drafts and superseded pages apart, writes
   nothing, takes no lock and reaches no backend.
3. The CHANGELOG entry sits under `[Unreleased]`; the contract section
   documents the result with a checked example; `info` advertises
   `gate_check: 1` and `gate-check` (unless cut 2).
4. No new exit code, CLI verb, findings kind, MCP tool, schema or manifest
   key, or dependency; gate green at 92 percent; no version bump, dated
   CHANGELOG section, tag or compatibility row; nothing written in
   `../memkernel`; issue 75 open.

## Open items for the spec review

Draft defaults; the spec is written on them. None reopens D1-D12 or the
review's corrections.

**The owner's answers (2026-12-07, main session).** Eighteen on their
defaults; O10 on the alternative (lists of page paths, as memkernel, below).
Asked one by one: O9 (one breach per page, the first that applies), O6 (a
missing `receipt_dirs` entry refuses with exit 5), O4 (the mapping pins
memkernel `5b354b8`) and, after the external review of `fc148e9`, O10. The main session checked on 2026-12-07 that
memkernel's `origin/main` has moved to `56be038` and that
`git diff 5b354b8 56be038 -- eval/lifecycle-suite/memkernel_ops.py
tests/integration/test_lifecycle_corrections_governed.py` is empty, so the
pin loses nothing; US1 records it. The other fifteen were taken as written.

1. **O1 — The phase structure and S4's place.** Default: six phases: US1 (S1)
   the mapping, pause; US2 (S4) the close sentence; US3 (S2, S3) the function
   and its tests; US4 (S2, S4) CHANGELOG, contract section, design line; US5
   (S5) `info`, `CLAUDE.md`, audit; US6 (S6) texts, pause. Alternatives: the
   close sentence inside US1 as `(S1, S4)`, so the owner reads it at the
   pause; or all of S4 after the function. Pitch: "S4 beside it" (Scopes,
   build order) and S4's line names "the function".
2. **O2 — Where S6 is written.** Default: US6, a driver phase, texts with
   `{build_pr}` placeholders, reviewed by the gating reviewer and in the build
   PR (cycle 12 precedent). Alternatives: a main-session commit at the final
   pause; or after the merge (cut 1's words). Pitch: cut 1 and "week 4,
   review rounds and S6".
3. **O3 — Who opens the build PR.** Default: the main session, by hand, with
   `pre-pr-check.sh --closes none`, after the run ends at the milestone after
   US6 (cycle 12's PR #159, cycle 11's build PR). Alternative: none workable:
   the driver's PR names `plan.md`'s origin issue for closure. Pitch: D6.
4. **O4 — memkernel's pin for the mapping.** Default: `5b354b8` (the pitch's
   reading, on which D1-D12 were decided), with the diff to `origin/main`
   recorded and not chased. Alternative: memkernel's `origin/main` as found
   when US1 runs (the ref file reads `56be038` today). Pitch: S1 "memkernel
   `origin/main` as pinned by the build".
5. **O5 — What a `receipt_dirs` entry names, and relative paths.** Default:
   a proposals directory, whose `.applied/` is read (the shape of
   `proposals_dir` and of the bridge's `.memkernel/wiki-proposals`); a
   relative path is taken from the current directory, as `promote`'s
   `proposal_dir` is. Alternatives: the `.applied/` directory itself;
   relative to the root. Pitch: D9 ("extra receipt directories").
6. **O6 — A missing `receipt_dirs` entry.** Default: `SourceMissingError`
   (exit 5), as a missing baseline, so a typo cannot turn covered pages into
   breaches silently. Alternative: skipped and listed. Pitch: S2 names 5 for
   the baseline only.
7. **O7 — The delta rule.** Default: mirrored over the receipt's
   `submission_manifest`, `promoter.py` untouched, with an agreement test.
   Alternative: a pure helper factored out of `promoter.py` and used by both
   (a change to the single writer). Pitch: rabbit hole "reuse or mirror its
   exact test".
8. **O8 — Several receipts cover one page.** Default: archived when any
   covering receipt's archive is complete; the newest such is reported, else
   the newest covering one. Alternative: the newest covering receipt alone
   decides. Pitch: silent.
9. **O9 — Breach multiplicity and order.** Default: one class per page, by
   FR-014's order (no_receipt, no_archive, draft apart, superseded apart,
   no_approval), confirmed against memkernel by US1. Alternative: every
   failing reason listed. Pitch: silent (finding 1's line order suggests a
   chain).
10. **O10 — JSON types of the shared names.** Draft default: integers.
    **Decided (owner, 2026-12-07): lists, as memkernel**: `landed`,
    `approved` and `unreviewed_drafts` are sorted lists of page paths, as
    memkernel's `gate()` returns them (`memkernel_ops.py` at `5b354b8`:
    `landed = []`, `approved: list[str] = []`); `superseded` takes the same
    shape; `breaches` a list of `{page, reason}`; `lint_violations` an
    integer; counts by breach kind stay in `counts`. US1 records memkernel's
    types at the pin beside these. Pitch: "Totals" (The result), D10.
11. **O11 — What `lint_violations` counts.** Default: structural violations
    (`LintResult.violations`), not audit errors, which fail lint only under
    `--strict`. Alternative: both. Pitch: "lint count ── api.lint(paths)".
12. **O12 — Unusable receipts.** Default: reasons `symlink`, `unreadable`,
    `not_json`, `malformed`, `not_committed`, `incomplete`; `receipt_version`
    must be 1; dot-prefixed entries and folders without `receipt.json` are
    skipped, not listed. Alternative: no `receipt_version` check (memkernel
    has none, by the pitch); list folders without a receipt. Pitch: "a
    corrupt or unreadable receipt ... unusable", "a symlinked `.applied`".
13. **O13 — How much of the archive is checked.** Default: `plan.json`'s hash
    against `plan_sha256`; presence of `proposal.md`, and of
    `curator-delta.md` when the rule expects one; an unexpected delta is not
    a failure. Alternative: every archive file against its `post_sha256`.
    Pitch: S1's archive row lists exactly the default.
14. **O14 — Whether the result says a baseline was given.** Default: no key
    (D10's list read literally); `counts.deleted` is 0 without a baseline.
    Alternative: a `baseline` boolean, additive within version 1. Pitch: D10.
15. **O15 — Placement and version markers in the documents.** Default: `##
    Gate check` after `## Nightly`; the `info` rows gain `gate_check: 1` and
    `gate-check` with no version marker until a release (fact 8); the
    `CLAUDE.md` layout line after `review.py`. Alternatives: the section after
    `## Review states`; an "(unreleased)" marker. Pitch: silent.
16. **O16 — An owner change at the pause after US1.** Default: one
    main-session commit on the run branch changing the mapping and the spec
    FR it touches, with a departure here, before the resume. Alternative:
    the spec fixed on `main` by its own PR and merged into the branch (cycle
    13's #170). Pitch: silent.
17. **O17 — The note's file name.** Default:
    `eval/composition/memkernel-168-note.md`; the status text keeps the
    pitch's `issue-75-status-comment-2.md`. Pitch: "name set by the build".
18. **O18 — The contract's JSON example tested.** Default: yes (FR-021).
    Alternative: no test (a JSON block is not a command). Pitch: silent;
    `CLAUDE.md`'s shown-commands rule.
19. **O19 — A pause for the week-2 triggers.** Default: none; cuts 2-4 are
    taken by stopping the run (the driver also stops after three review
    rounds). Alternative: a milestone after US3, as cycle 11 paused for its
    cut 2. Pitch: the circuit breaker's triggers are dated, the run is not.

### Ambiguities in the pitch (recorded, not resolved by adding scope)

- **A1** S3's "a page edited after approval (no_approval, review state
  `stale`)": a hand edit leaves no receipt for the live bytes, so by the
  coverage rule it is `no_receipt`; only an update promoted through the gate
  after the approval reads `no_approval`/`stale`. FR-018 case 8 tests both.
- **A2** After S4 the close condition still counts a superseded page with no
  approval as a breach, while the function counts it apart (D12). Not
  reachable in the pinned arms (the frozen curator never sets
  `superseded_by`). S4 adds only D4's sentence; the mapping row and the
  contract section say the two differ.
- **A3** S4's line names "the function" but S4 is planned beside S1, before
  the function exists (departure 1).
- **A4** "Tests run at a pause" against the driver's gate, which runs them
  (departure 2).
- **A5** Cut 3 removes `baseline_dir`, which D7 fixes in the signature; FR-029
  reads cut 3 as changing the signature to `gate_check(paths, *,
  receipt_dirs=None)`.
- **A6** Errors: a baseline outside the root is exit 7 with no
  allow-out-of-root flag; a host whose fixture wiki lives outside the trial
  root copies it in. Not reopened.
- **A7** On a legacy wiki `review_state` reads every page `manifest_missing`,
  so drafts and superseded pages there class as `no_approval` (FR-014).
