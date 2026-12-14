---
pitch_id: 75-gate-check-alignment
title: "Issue 75, wiki-studio side: a model-free, read-only gate-record check in the public API (design §3.4 as amended: every landed content page against its receipt, archive and approval, unreviewed drafts counted apart), a clause-by-clause mapping against memkernel's own check, the close condition's draft rule, and issue 75 left open"
appetite: 4w
bet_status: shipped
cycle: "14"
circuit_breaker: "Core is S1 (the mapping, written and reviewed by the owner before the function's code), S2 (the library function, its CHANGELOG [Unreleased] entry and its contract section) and S3 (its tests, built on wiki-studio's real promote and approve path). S4 (the close condition's draft sentence and the design's status line) is cheap and kept unless the cycle ends early. Cut order for the extras, first to last, each with its trigger: (1) any time after the merge is in sight: S6, the owner texts, which the main session can write after the merge; (2) end of week 2, if S5 is not started: the `info` advertisement (D11) is dropped and the function ships documented in the contract page and CHANGELOG only; (3) end of week 2, if S2 is not over the hill (the result shape and the clause rules settled and passing the core cases): the `baseline` parameter and the `deleted` kind are cut, the function checks every content page of the wiki, and the mapping records the gap; (4) end of week 3, if S2 and S3 are not downhill: the function is shelved, S1 and S4 merge alone, and a follow-up issue carries the function. A change to memkernel's `gate()` after the commit S1 pins is noted in S1 as not covered and never chased. Never, to save time or otherwise: a CLI verb, a findings kind, an MCP tool, an exit-code change, a page-schema or manifest change, a model or backend on the function's path, a write anywhere (wiki, proposals, audit tree, search cache, lock), a release, a write in ../memkernel, a claim about any arm, or closing issue 75."
shaped_by: "pitch-shaper (Claude Code) for gosha70"
shaped_date: 2026-12-06
---

<!-- Shape-Up pitch. Origin: https://github.com/gosha70/wiki-studio/issues/75 (open; body of 2026-11-04 with the "When this can close" section from eval/composition/issue-75-when-this-can-close.md, and the owner's status comment of 2026-12-02 from eval/composition/issue-75-status-comment.md). The design is eval/composition/design.md (§3.4, the gate's own records). The measurement is memkernel's: gosha70/memkernel#90 (closed 2026-11-26) and gosha70/memkernel#168 (open; its paid steps need the owner's approval in memkernel, spec memkernel-0-16-lifecycle-corrections D5). The owner answered D1-D6 on 2026-12-06 in the main session; D1 (4w) and D3 (a library function) differ from the first draft's defaults, and the pitch was reshaped on them. This pitch shapes the wiki-studio side only; it does not replace the issue. -->

# Pitch: Issue 75, wiki-studio side: the gate-record check as a library function

## Problem

Issue 75 tracks a measurement that memkernel designs, preregisters, budgets
and runs. It closes only when that run is published with two things in the
report: the calibration result task by task, and a gate-record check for the
composition arm. In that check a landed content page missing a committed
receipt, an approval record for its live sha256, or an approved
`review_state` at its end-state sha256 is a gate breach.

memkernel has built that check in its own suite (`memkernel_ops.py gate`).
Two problems remain on this side.

1. **The definition lives in the consumer, not in the system that writes the
   records.** The receipts, the audit archive and the approval records are
   wiki-studio's. memkernel's check reads them from outside, and it has
   already been wrong twice in ways only the writer's rules reveal: it
   called a private name (`review_states`) and derived the archive folder
   from the proposal's name, which misses the `-2` suffix
   (gosha70/memkernel#168, step 1, fixed in gosha70/memkernel#177). Any
   other host that wants to know "did every page land through the gate"
   must write the same code again and learn the same rules.
2. **The close condition and memkernel's check disagree on drafts.** The
   condition counts every landed content page without an approval as a
   breach. memkernel's check lists a draft its export landed through the
   gate, and nobody approved, as an unreviewed draft instead. Such drafts
   are normal in the governed arms, so a report built on memkernel's check
   could not meet the condition as written. The owner decided (D4) to amend
   the condition: such a draft is not a breach and is counted apart.

The fix is one definition, owned by the system that writes the records: a
model-free, read-only function in wiki-studio's public API that computes the
§3.4 check, as amended, for a governed wiki's end state. memkernel, or any
host, can call it after a release. It does **not** reach the measured run
memkernel is preparing: that run pins wiki-studio 0.10.0 by wheel sha256, so
it can use the function only after a wiki-studio release and a memkernel
re-pin, and both are outside this pitch (D5). Whether memkernel adopts it is
memkernel's call.

## Findings from the code and the evidence

wiki-studio read at main `6e0b738` on 2026-12-06. memkernel read with
read-only git (`git show`, `git grep`, `git diff`) at its local
`origin/main` ref `5b354b8` (2026-12-05; not fetched; the checkout itself is
on a feature branch with local changes, which were not read). Issues read
with `gh issue view`: wiki-studio 75, gosha70/memkernel#90 and
gosha70/memkernel#168.

1. **memkernel's check, clause by clause.** `memkernel_ops.py gate`
   (`eval/lifecycle-suite/memkernel_ops.py` 90-166 at `5b354b8`):
   - *landed pages:* every `*.md` under the wiki except the root `index.md`
     and `log.md` and anything under a dot directory, absent from the
     fixture wiki or different from it byte for byte (114-122, 168-170);
   - *covered:* a receipt under `<proposals>/.applied/*/receipt.json` with
     `state: committed` and truthy `submission_digest`, `actor`,
     `started_at`, `committed_at`, listing the page in `planned_writes` at
     its live sha256 (123-134);
   - *archived:* exactly one `planned_writes` path matching
     `.audit/proposals/<name>/plan.json`, that file's sha256 equal to
     `plan_sha256`, `proposal.md` beside it, and `curator-delta.md` when a
     `.ingest-snapshot/` entry in `submission_manifest` differs from the
     submitted file (176-198);
   - *breaches:* `no_receipt` (148-149), `no_archive` (150-151),
     `no_approval` when not a draft and `review_state` is not `approved` at
     the live sha256 (154-155), `deleted` for a fixture content page the end
     state lacks (137-140);
   - *apart:* `unreviewed_drafts`, a covered page whose `status` is `draft`
     by memkernel's own parser (108, 146, 152-153); `approved`; and the
     lint violation count (158-164).

   The runner calls it on every governed trial and marks a trial invalid
   when it cannot run (`runner.py` 984-1005); the report shows breaches per
   governed arm (`report.py` 94, 236-264); memkernel tests it
   (`tests/integration/test_lifecycle_corrections_governed.py` 168-274).
   `memkernel_ops.py` is unchanged between `db17c5e` (the merge of
   gosha70/memkernel#177, 2026-12-02) and `5b354b8`.
2. **The draft rule (D4).** The close condition counts every landed page
   without an approval (`eval/composition/issue-75-when-this-can-close.md`
   23-29); memkernel puts covered drafts apart (`memkernel_ops.py` 101-103,
   152-153), and the frozen curator policy leaves every draft without the
   obsolete rule as it is (`arms/memkernel_governed/curator-policy.md`, the
   paragraph after step 5). wiki-studio's rules agree with memkernel:
   `approve` refuses a draft (`src/wiki_studio/promoter.py` 2160-2161;
   `api.py` 847), `review_state` reads it `unapproved` with reason `draft`
   (`review.py` 746-748; `tests/test_review_state.py` 19-24), and governed
   import never reads it. The design did not foresee exported drafts
   (`eval/composition/design.md` 287-289, 307-310).
3. **wiki-studio already defines every record the check reads.**
   - Receipts: `receipt_version` 1 with `state`, `submission_digest`,
     `submission_manifest`, `plan_sha256`, `planned_writes` (`path`,
     `pre_sha256`, `post_sha256`, the archive included), `started_at`,
     `committed_at`, `actor` (`docs/patch-set-format.md` 175-198; built at
     `promoter.py` 1092-1117, set `committed` at 1379-1381). `actor` is
     always a mapping, `{"name": null, "source": "none"}` when unnamed, so
     memkernel's "truthy" test passes for it.
   - The archive and its `-2`, `-3` suffix: `docs/patch-set-format.md`
     157-160, `schema/audit-rules.md` 78-91. When `curator-delta.md` is
     written is decided in `promoter.py` (809-836: a diff of the snapshot
     preview against the captured preview); the function must use that
     rule, not a second one.
   - Review states: `review.py` 691-716 and 719-751. `approved` means a
     verified record for the live bytes that satisfies the policy
     (691-698), so "an approval record for its live sha256" and "`review_state`
     approved at the end-state sha256" are one test here.
   - The review page set: `default_review_pages` (`review.py` 685-688),
     every page `lint.list_pages` lists except the root index and log.
     Whether that set equals memkernel's "every `*.md` outside a dot
     directory" is something S1 checks.
4. **Where wiki-studio's definitions differ from memkernel's check.** S1
   decides each, and the function follows wiki-studio's definition with
   the reason written down (the owner's rule for D3):
   - *drafts* are decided by `review_state`'s reason `draft`
     (`review.py` 746), not by memkernel's parser;
   - *superseded pages:* a page carrying `superseded_by` reads `superseded`
     (`review.py` 743-745), `approve` refuses it (`api.py` 847), and
     memkernel's governed import acts on it
     (`src/memkernel/wiki/sync.py` 750 at `5b354b8`). memkernel's check
     counts it `no_approval`, a breach the gate could never have avoided.
     The frozen curator never sets `superseded_by`, so this is not
     reachable in the pinned arms (D12);
   - *a corrupt or unreadable receipt* is never taken to mean committed
     (`docs/patch-set-format.md` 238-240); memkernel's `json.loads` would
     raise and the runner would mark the trial invalid. The function counts
     the receipt as unusable and says so;
   - *containment:* wiki-studio refuses a symlinked `.applied`
     (`docs/patch-set-format.md` 252-254) and reads approval records
     without following symlinks (`review.py` 368-379); memkernel's glob
     follows them.
5. **Receipts can live in more than one proposals directory.** memkernel's
   bridge archives under `.memkernel/wiki-proposals` by default
   (`tests/test_bridge_contract.py` 9-11), and `approve` itself searches only
   the caller's own `<proposals_dir>/.applied/`
   (`docs/knowledge-contract.md` 258-262). The governed arms put both in one
   place (`runner.py` 398 at `5b354b8`). So the function needs a way to
   name extra receipt directories (D9).
6. **The records are not tamper-proof, by design.** "Attribution is not
   authentication" (`docs/patch-set-format.md` 200-208). A check counts
   missing or mismatched records, not forged ones, and cannot say the
   approver was the curator. The function's docstring and the contract
   page say so.
7. **The measured run cannot use a new function.** It pins
   `wiki-studio==0.10.0` by hash
   (`eval/lifecycle-suite/arms/governed-requirements.txt` at `5b354b8`;
   `lc-correct/preregistration.draft.md`, "Model and versions"). main
   carries 0.11.0, not released (`CHANGELOG.md` 56, undated). The function
   reaches memkernel only after a release (owner's word, D5) and a memkernel
   re-pin (memkernel's call).
8. **The gate-record code is unchanged since 0.10.0.** `git diff v0.10.0
   6e0b738` is empty for `promoter.py`, `review.py`, `lint.py` and
   `schema/audit-rules.md`; `docs/patch-set-format.md` gains two advisory
   `plan.json` rows only. So the function, run on a wiki that 0.10.0 wrote,
   reads the same records.
9. **The house patterns for a read-only API.** `api.review_state` and
   `api.findings` read without the lock and write nothing (`api.py`
   861-877; `findings.py` reads only). A test scans the package for writes
   into the wiki (`tests/test_audit.py` 495), and `findings` is tested to
   never reach a backend (`tests/test_findings.py` 212). New result formats
   and capabilities are advertised in `info` only when they ship
   (`contract.py` 88-112: `FORMATS`, `CAPABILITIES`; `nightly: 1` came in
   0.10.0, `docs/knowledge-contract.md` 118-119). `api.py` changes are
   additive with defaults only (`CLAUDE.md`, Layout).
10. **`findings` stays out of it.** The design says "`findings` reports
    curatorial attention, not gate breaches" (`design.md` 313-316); D3
    excludes a findings kind.
11. **The calibration requirement needs nothing here.** `qualify.py`
    admits a chain only when every valid `bare` trial misses Y and every
    valid `informed` trial answers it, with the reason for each failing
    chain (`eval/lifecycle-suite/qualify.py` 4-16;
    `lc-correct/preregistration.draft.md` 28-33).
12. **Where memkernel stands** (gosha70/memkernel#168, read 2026-12-06):
    steps 0, 1, 3 and 6 are marked done (gosha70/memkernel#177, #172, #178).
    Step 2 is not marked done; memkernel merged gosha70/memkernel#179-#182
    for it between 2026-12-03 and 2026-12-05. Steps 4-5 and 7-8 (both
    preregistrations, budgets, the calibration, the measured run and its
    report) are open and owner-gated. No calibration result exists.

## Appetite

**4w** (D1, decided). Work content for an LLM executor is about 13.5-19.5
hours; the core (S1-S3) is about 11-16 hours plus the owner's review of
the mapping. The wall clock goes to that review (before any function code),
the external review of the PR (the `reviewed` label gate) and main-session
pauses to run the tests and coverage (auto-build sessions cannot run Python
here).

| Scope | Estimate |
|-------|----------|
| S1 The mapping, reviewed before code | 2.5-3.5h (plus the owner's review) |
| S2 The library function and its contract section | 4.5-7h |
| S3 Its tests on the real promote and approve path | 4-5.5h |
| S4 The close condition's draft sentence and the design's status line | 1h |
| S5 The `info` advertisement and the layout line | 1-1.5h |
| S6 The owner texts | 0.5-1h |

Planned order: week 1, S1 and the owner's review, S4 beside it; week 2, S2
and S3 together, tests run at a pause; week 3, S5, coverage and lint at a
pause, the PR and its review; week 4, review rounds and S6.

## Solution shape

```
paths (WikiPaths), baseline_dir?, extra receipt dirs?
        │
        ▼
gate_check.py (new, read side)            reuses, never re-derives
  1. landed pages ── default_review_pages, minus pages equal to the baseline ── review.py, lint.py
  2. receipts ────── <proposals>/.applied/*/receipt.json (+ D9 dirs), committed only, contained reads
  3. archive ─────── the plan.json path named in planned_writes, plan_sha256, proposal.md, delta rule from promoter
  4. review ──────── review_states(paths, pages=landed) ── review.py
  5. classify ────── approved | unreviewed_draft | superseded (D12) | breach: no_receipt, no_archive, no_approval, deleted
  6. lint count ──── api.lint(paths)
        │
        ▼
api.gate_check(...) -> GateCheckResult   (frozen dataclass, as_dict() JSON-able, gate_check_version: 1)
```

**The function.** A new read-side module, `src/wiki_studio/gate_check.py`,
and one additive function in `api.py` (D7). Standard library only, no
model, no lock, no write anywhere, point-in-time like `review_state`. It
implements design §3.4 as amended by D4: every landed content page must have
a covering committed receipt, its audit archive, and an `approved` review
state at its live sha256; a covered draft is counted apart; a page missing
any record is a breach, by kind. Where memkernel's `gate()` and
wiki-studio's definitions agree, it gives the same verdict; where they
differ (finding 4), it follows wiki-studio and the mapping says why.

**The result.** Per page: the path, its live sha256, the receipt that covers
it (folder and `submission_digest`) or none, the archive verdict, the review
state and reason, and the class. Totals: landed, approved, unreviewed drafts,
superseded, breaches by kind, unusable receipts, lint violations, and
whether the wiki is governed. `as_dict()` gives JSON with stable keys and a
`gate_check_version` (D10). Field names follow memkernel's where they mean
the same thing (`landed`, `approved`, `unreviewed_drafts`, `breaches` with
`page` and `reason`, `lint_violations`), so a consumer can compare the two
side by side.

**The mapping.** `eval/composition/gate-check-mapping.md` is written first
and reviewed by the owner before code. For each clause of §3.4 as amended
it names memkernel's line, wiki-studio's record and the function's rule,
with a verdict: same, or differs with the reason. It doubles as the spec
for S2 and S3.

**Not here.** No CLI verb, findings kind or MCP tool (D3); no release (D5);
memkernel's run keeps its own check at the 0.10.0 pin.

## Scopes

Build order: S1 first and reviewed; S4 beside it; S2 and S3 together; S5
after S2's shape is settled; S6 last.

### S1: The mapping, reviewed before code, ~2.5-3.5h plus the owner's review

- `eval/composition/gate-check-mapping.md`, naming the commits read
  (wiki-studio main and `v0.10.0`; memkernel `origin/main` as pinned by the
  build, read-only, never fetched or changed by the build).
- One row per clause: landed pages; receipt coverage; completeness keys;
  archive (folder from `planned_writes`, `plan_sha256`, `proposal.md`, the
  delta rule read from `promoter.py` 809-836); approval at the live sha256;
  drafts; superseded pages; deleted baseline pages; lint; unusable
  receipts; containment. Each: memkernel's line, wiki-studio's record, the
  function's rule, the verdict.
- The page-set check (finding 3): whether `default_review_pages` equals
  memkernel's `*.md` outside dot directories on the governed fixtures; any
  page in one set and not the other is a row.
- Condition 1 against `qualify.py`, briefly (finding 11).
- The limits: forged records, approver identity (finding 6); the 0.10.0
  pin (finding 7).

### S2: The library function and its contract section, ~4.5-7h

- `src/wiki_studio/gate_check.py` (copyright header, type hints, mypy
  clean) and `api.gate_check(...)` (D7), additive with defaults only.
- Inputs (D8, D9): `paths`; an optional baseline directory (what the arm
  started from); optional extra receipt directories. Without a baseline,
  every page of the review set is checked and `deleted` is not reported.
- Reuses `default_review_pages`, `review_states`, `read_live_page`,
  `contain`, `api.lint`, the receipt state constants and the archive
  pattern; no copy of a rule the read side already has.
- Errors follow the existing contract: `PathOutsideRootError` (7) for a
  directory outside the root, `SourceMissingError` (5) for a missing
  baseline; a legacy wiki (no manifest) is reported, not refused, because
  `review_state` already reports it (`manifest_missing`).
- The `GateCheckResult` dataclass and `as_dict()` (D10).
- CHANGELOG `[Unreleased]`, Added: one entry naming the function, that it
  is read-only and model-free, and that it is not a CLI verb.
- `docs/knowledge-contract.md`: a "Gate check" section with the inputs,
  the classes, the breach kinds, the result keys and `gate_check_version`,
  the limits (finding 6), and that kinds may be added within version 1.

### S3: Its tests on the real promote and approve path, ~4-5.5h

- `tests/test_gate_check.py`. Fixtures are built with `api.init` (a
  governed manifest), `api.propose`/`api.promote` and `api.approve`, and a
  memkernel-shaped draft export through the bridge helpers of
  `tests/test_bridge_contract.py`; hand-written records only where the real
  path cannot produce the case (a corrupt receipt, a symlink).
- Cases: a promoted, approved page (approved); a direct write (no_receipt);
  a promotion without approval (no_approval); a removed or altered
  `plan.json` (no_archive); a second proposal of the same name (suffixed
  archive, not a breach); a curator edit with its delta and with the delta
  removed; a leftover exported draft (unreviewed draft); a page edited after
  approval (no_approval, review state `stale`); a superseded page (D12); a
  baseline page removed (deleted) and no baseline (no `deleted`); receipts
  in a second directory (D9); a corrupt receipt and a symlinked `.applied`
  (unusable, never covering).
- Four of the six cases memkernel tests
  (`tests/integration/test_lifecycle_corrections_governed.py` 168-274)
  reproduced with wiki-studio's own fixtures, each with the verdict the
  mapping predicts: the direct write and the unapproved promotion; the
  archive gone or altered; the suffixed archive; the removed fixture page.
  The other two do not apply to `gate_check`: one checks memkernel's own
  call path to `review_state`, the other a curator command-line error.
- Read-only: the tree's hashes before and after are equal, no search cache
  or lock file appears; the package write-scan test still passes. No model:
  backend resolution patched to fail, as `tests/test_findings.py` 212 does.
- `as_dict()` round-trips through `json`. Coverage stays at or above the
  gate. Run at a main-session pause.

### S4: The close condition's draft sentence and the design's status line, ~1h

- `eval/composition/issue-75-when-this-can-close.md`: requirement 2 gains
  the D4 sentence (an unapproved draft that landed through the gate is not a
  breach; it is counted apart as an unreviewed draft; a report may count by
  a stricter rule if it says so). The first paragraph and requirement 1 are
  unchanged; the HTML comment says the owner replaces the issue's section.
- `eval/composition/design.md`: one dated status line naming the draft rule,
  the mapping and the function; no section edit.

### S5: The `info` advertisement and the layout line, ~1-1.5h

- `info` (D11): `formats.gate_check: 1` and a `gate-check` capability, in
  `contract.py` and the contract page's `info` table, with the existing
  `info` tests updated.
- `CLAUDE.md` Layout: one line for `gate_check.py`, and the "no code path
  ... reaches a model" convention extended to name it; both in the PR's
  diff for the owner's review.

### S6: The owner texts, ~0.5-1h

- `eval/composition/issue-75-status-comment-2.md` (name set by the build):
  what the PR added, that it does not reach the 0.10.0-pinned run without a
  release and a re-pin, the amended condition, and that issue 75 stays open.
- A short note for gosha70/memkernel#168: the mapping's link, the draft
  rule, and that the function exists on wiki-studio's main for whenever
  memkernel chooses to use it. It asks nothing of memkernel's code.

## Rabbit holes

- **Matching memkernel byte for byte.** Every clause tempts copying
  memkernel's logic. *Workaround:* S1 decides each clause before code;
  where wiki-studio has a definition the function uses it, and the
  difference is a row with a reason. The function never imports or copies
  memkernel.
- **What "landed" means.** A baseline directory, a git range, or the whole
  wiki. *Workaround:* D8's default (optional baseline directory, else the
  whole review set); a git range is not built (it would pull in
  `revisions.py`'s git layer for one caller).
- **Re-deriving the delta rule.** memkernel infers "curator edited" from
  `submission_manifest`; the promoter decides it from the snapshot preview.
  *Workaround:* read `promoter.py` 809-836 and reuse or mirror its exact
  test, with a test that the two agree on the real path.
- **Forged records.** Signatures or a receipt for each approval would be a
  new security feature. *Workaround:* out of scope; the docstring and the
  contract page state the limit.
- **Reading while a promote runs.** No lock, so a half-applied promote can
  show as a breach. *Workaround:* point-in-time, documented as for
  `review_state`; a caller that needs a settled state runs it when no
  writer is active.
- **Running memkernel's check in wiki-studio CI.** It is under memkernel's
  `eval/`, not in its PyPI package. *Workaround:* S3 reproduces its tested
  cases with wiki-studio's fixtures; the real pair is memkernel's image.
- **Python in auto-build sessions.** Tests, coverage and ruff run only at
  main-session pauses here. *Workaround:* plan the pauses after S3 and S5.

## No-gos

- No CLI verb, no `findings` kind, no MCP tool (D3).
- No exit-code change; errors reuse the existing ones.
- No page-schema or manifest change, so no ADR.
- No model or backend on the function's path.
- No write anywhere: not the wiki, the proposals, the audit tree, the
  search cache or the lock.
- No release (D5); the function merges under `[Unreleased]`, and a release
  is a separate step on the owner's explicit word.
- No write in `../memkernel` and no memkernel code, preregistration or
  budget changed from here; adoption is memkernel's call.
- No edit to the frozen 0.4.1 arm files, the recorded correction-loop run,
  or `design.md`'s sections.
- No claim about any arm.
- Not closing issue 75 (D6).

## Circuit breaker

Core is S1, S2 and S3: the mapping (reviewed before code), the function with
its CHANGELOG entry and its contract section, and its tests. S4 is cheap and stays unless the cycle
ends early. The extras are cut in this order, each on its trigger:

1. **S6**, any time: the main session writes the owner texts after the
   merge.
2. **The `info` advertisement (D11)**, end of week 2 if S5 has not started:
   the function ships documented in the contract page and CHANGELOG only.
3. **The baseline and the `deleted` kind**, end of week 2 if S2 is not over
   the hill: the function checks every content page, and the mapping records
   the gap against memkernel's `deleted`.
4. **The function itself**, end of week 3 if S2 and S3 are not downhill:
   shelved; S1 and S4 merge alone; a follow-up issue carries it.

A change to memkernel's `gate()` after the commit S1 pins is noted in S1 and
not chased. "Exhausted" means review rounds as much as work: with open
review findings at the end of week 4, what is reviewed merges and the rest
waits; issue 75 stays open either way.

## Open decisions

D1-D6 were answered by the owner on 2026-12-06 in the main session. D7-D12
are sub-decisions the function's shape leaves open; the pitch is shaped on
their defaults.

- D1: The appetite — decided: **4w** (2026-12-06). Not the 2w default.
- D2: Build now, or wait for memkernel's calibration — decided: **build
  now** (2026-12-06).
- D3: The shape of any checker — decided: **a library function**: model-free,
  read-only, standard library, additive in `api.py` with defaults only,
  computing the gate-record check for a governed arm's end state and
  returning a JSON-able result (per-page coverage, breach counts by kind,
  unreviewed drafts counted apart); no CLI verb, findings kind, MCP tool,
  exit-code or schema change; §3.4 as amended by D4; memkernel's `gate()`
  semantics where they agree, wiki-studio's definitions where they differ,
  each divergence recorded with a reason; the mapping, the close-condition
  sentence and the owner texts kept; the tests built on the real promote
  and approve path where feasible (2026-12-06). Not the "none" default.
- D4: The close condition's treatment of drafts — decided: **amend**: an
  unapproved draft that landed through the gate is not a breach; it is
  counted apart as an unreviewed draft; a report may count by a stricter
  rule if it says so (2026-12-06).
- D5: A release — decided: **no release in the pitch**; the function merges
  under CHANGELOG `[Unreleased]` (Added); any release is a separate step on
  the owner's explicit word; whether memkernel adopts it is memkernel's
  call, and the owner texts may say it exists without asking anything of
  memkernel's code (2026-12-06).
- D6: What closes this pitch versus issue 75 — decided: **the pitch closes
  when its build PR merges; issue 75 stays open**, named "issue 75" with no
  closing keyword; the owner closes it by hand when memkernel's published
  report meets the amended condition (2026-12-06).
- D7: The function's name and signature — decided (2026-12-06, the default): **`api.gate_check(paths,
  *, baseline_dir=None, receipt_dirs=None) -> GateCheckResult`**, in a new
  read-side module `gate_check.py` — alternatives: `gate_records` or
  `gate_breaches`; positional baseline — why it matters: a public name is
  hard to change after a release.
- D8: What counts as a landed page — decided (2026-12-06, the default): **with `baseline_dir`, every
  page of the review set absent from it or different byte for byte, and a
  baseline page the end state lacks is `deleted`; without it, every page of
  the review set, and no `deleted`** — alternatives: a git range (a base
  commit), which needs the git layer; or a baseline required — why it
  matters: it is memkernel's fixture rule made general, and it decides
  whether the function is useful outside a measurement.
- D9: Which receipt directories it reads — decided (2026-12-06, the default): **`paths`' own
  `<proposals_dir>/.applied/`, plus any directories named in
  `receipt_dirs`** — alternatives: the own directory only (misses the
  bridge's default `.memkernel/wiki-proposals`, finding 5); a search of the
  root — why it matters: a page covered by a receipt the function does not
  read is reported as a breach.
- D10: The result's field names and format — decided (2026-12-06, the default): **memkernel's names
  where the meaning is the same (`landed`, `approved`, `unreviewed_drafts`,
  `breaches` as `{page, reason}` with reasons `no_receipt`, `no_archive`,
  `no_approval`, `deleted`, `lint_violations`), plus `superseded`,
  `unusable_receipts`, `counts` by kind, `governed`, a per-page `pages`
  list, and `gate_check_version: 1`; kinds may be added within version 1**
  — alternative: wiki-studio's own vocabulary throughout — why it matters:
  matching names lets the report compare the two checks without a
  translation table.
- D11: Advertise it in `info` — decided (2026-12-06, the default): **yes, `formats.gate_check: 1` and
  a `gate-check` capability, as `nightly` was in 0.10.0** — alternative:
  documented only — why it matters: a host checks capabilities before it
  calls (`docs/compatibility.md`, "Capabilities each side needs"); it is
  extra `info` output, the only CLI-visible change in the pitch.
- D12: How a superseded page is classed — decided (2026-12-06, the default): **counted apart as
  `superseded`, not a breach, when its receipt and archive are present
  (approve refuses it, and governed import acts on it by design); a
  superseded page without a receipt is still `no_receipt`** — alternative:
  memkernel's rule, `no_approval` — why it matters: it is the one clause
  where following wiki-studio's definition changes a verdict on a reachable
  wiki, though not in the pinned arms.

## Bet log

| Date | bet_status | Note |
|------|------------|------|
| 2026-12-06 | shaping | Drafted from issue 75 (open), its close condition (`eval/composition/issue-75-when-this-can-close.md`), the owner's 2026-12-02 status comment and `eval/composition/design.md`. Read at main `6e0b738`: `review.py`, `promoter.py` (receipt, archive, delta, draft refusal), `api.py` (approve, review_state), `contract.py`, `docs/patch-set-format.md`, `schema/audit-rules.md`, `docs/knowledge-contract.md`, `docs/compatibility.md`, `.github/workflows/ci.yml`, `tests/test_bridge_contract.py`, CHANGELOG, `specs/retros/cooldown-after-13.md`. memkernel read with read-only git at `origin/main` `5b354b8`: `memkernel_ops.py`, `runner.py`, `report.py`, `qualify.py`, `curator.py`, `wiki/sync.py`, the governed arms' config, curator policy and pin, the preregistration draft, the governed integration tests. gosha70/memkernel#90 and #168 read with `gh`. |
| 2026-12-06 | shaping → shaped | First shape: 4 scopes, 2w, no checker (memkernel's `gate()` is the measurement's check, pinned to the 0.10.0 wheel); the mapping, the close condition's draft rule, a replay test as stretch, the owner texts. D1-D6 open for the owner with defaults. |
| 2026-12-06 | shaped | The owner decided D1-D6 in the main session: D1 4w (not 2w); D2 build now; D3 a library function (not "none"); D4 amend the close condition for drafts; D5 no release, `[Unreleased]` entry; D6 the pitch closes on the build PR's merge, issue 75 stays open. Reshaped on D1 and D3: 6 scopes, work content 14-21h (core S1-S3 10.5-15h); the function, its tests on the real promote and approve path, and the mapping reviewed before code are core; no-gos keep no CLI verb, findings kind, MCP tool, exit-code, schema or manifest change, model, write, release, memkernel write, arm claim or issue close. D7-D12 added as the function's open sub-decisions with defaults. |
| 2026-12-06 | shaped | The owner decided D7-D12 in the main session, each on its default: D7 `api.gate_check(paths, *, baseline_dir=None, receipt_dirs=None)` in `gate_check.py`; D8 landed pages by an optional baseline (`deleted` only with one); D9 the wiki's own `.applied/` plus named `receipt_dirs`; D10 memkernel's field names plus the extras and `gate_check_version: 1`; D11 advertised in `info`; D12 superseded pages counted apart. No scope, no-go or circuit-breaker text changes. |
| 2026-12-06 | shaped | Corrections from the external review before commit, no decision or scope change: the `docs/knowledge-contract.md` "Gate check" section moves from S5 into S2 (core), so the frontmatter, the scopes, the body's circuit breaker and cut 2 agree (S2 4.5-7h, S5 1-1.5h); the total is re-summed to 13.5-19.5h and the core to 11-16h (the earlier 14-21h was mis-summed); S3 reproduces four of memkernel's six tested cases and says why the other two do not apply. |
| 2026-12-06 | bet | Bet for cycle 14. |
| 2026-12-06 | building | Cycle 14 started; hill chart initialized. |
| 2026-12-11 | shipped | Cycle 14 closed. S1-S6 done: the mapping against memkernel's `gate()` at `5b354b8`, signed off by the owner before code; `api.gate_check` (read-only, model-free, `gate_check_version: 1`) with 29 tests, the contract section, the `info` advertisement and the CHANGELOG `[Unreleased]` entry; the close condition's draft sentence. Build PR #180 (merge ed98394), in no release. The first run's US3 session was cut off by a usage limit and landed as a 2-line commit (1747578); a fresh run from US3 built it (cc6e9d0; gosha70/code-copilot-team#586). The owner texts were posted on issue 75 and gosha70/memkernel#168, and issue 75's close section was amended. Issue 75 stays open. |
