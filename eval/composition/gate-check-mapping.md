# The gate-record check: design §3.4 against memkernel's `gate()`, clause by clause

This mapping belongs to issue 75 and to the bet pitch
`specs/pitches/75-gate-check-alignment/pitch.md` (cycle 14, feature
`wiki-studio-gate-check-75`, spec FR-001 to FR-007). It compares design §3.4
(`eval/composition/design.md` 285-316), as amended by the owner's decision D4
(an unapproved draft that landed through the gate is not a breach; it is
counted apart), with memkernel's own check, `memkernel_ops.py gate`, and with
the records wiki-studio writes.

**It is the spec for the function's rules** (spec FR-010 to FR-015): each row
names the FR that carries the rule. Where wiki-studio has a definition of its
own, the function follows it and the row gives the reason (the owner's rule
for D3). The function never imports or copies memkernel: memkernel is read
here only to compare. This mapping makes no claim about any arm: it compares
definitions, not results.

## The commits read

Every commit was resolved with read-only git and nothing was fetched.

| Repository | What | Full hash | Command |
|---|---|---|---|
| wiki-studio | the run base | `65ce60049a42fc8cd561dbe1ca052a2a6303715a` | `git rev-parse --verify HEAD^{commit}` |
| wiki-studio | the commit `v0.10.0` points to | `2fe98df21b6fad358a17fdfc79f9e26361d64669` | `git rev-parse --verify v0.10.0^{commit}` |
| memkernel | the pin (committed 2026-12-05) | `5b354b8c2a0d1c555e0797fec51607423734dfd9` | `git -C ../memkernel rev-parse --verify 5b354b8^{commit}`; `log -1 --format=%cs` |
| memkernel | `origin/main` as found when the phase ran | `56be038ec3b98680d2370fe4d60c66d26ac0981f` | `git -C ../memkernel rev-parse --verify origin/main^{commit}` |

Every memkernel file:line below is at the pin, read with
`git -C ../memkernel show <pin>:<path>` (and `ls-tree` for listings). Every
wiki-studio file:line is at the run base. The wiki-studio source cited here
is unchanged between the spec's base `f5f69ea` and the run base
(`git diff --stat f5f69ea HEAD -- src docs tests eval CHANGELOG.md` is empty).

**memkernel's checkout, before and after.** The checkout is on another
branch with local changes; its working tree was not read. At the phase's
start: `git -C ../memkernel rev-parse HEAD` is
`0802216330b3b7dbcd5495925997cb0f8ffed82c`, and `git -C ../memkernel status
--porcelain` lists 10 entries. The phase session could not run `shasum`
(the session's permissions refused it), so the status output was hashed with
`git -C ../memkernel status --porcelain | git hash-object --stdin` (git's
SHA-1 blob hash of the same bytes, nothing written):
`1ce802a3a3a1655572b5347ff9c08f25ef43409e`. The section "memkernel's
checkout at the end" records the same two values at the phase's end.

**Pitch finding 8, re-checked.** `git diff --stat v0.10.0 HEAD --
src/wiki_studio/promoter.py src/wiki_studio/review.py src/wiki_studio/lint.py
src/wiki_studio/schema/audit-rules.md` printed nothing: the gate-record code
is unchanged since 0.10.0, so the function reads the records 0.10.0 writes.

**A change after the pin.** The phase session could not run
`git -C ../memkernel diff --stat <pin> origin/main -- eval/lifecycle-suite/memkernel_ops.py`:
the session's git permission check read the commit argument as a path and
refused the command. Two read-only commands answer the same question:
`git -C ../memkernel log <pin>..<origin/main> -- eval/lifecycle-suite/memkernel_ops.py`
lists no commit, and `git -C ../memkernel rev-parse <pin>:eval/lifecycle-suite/memkernel_ops.py
<origin/main>:eval/lifecycle-suite/memkernel_ops.py` gives the same blob,
`79e29cb2590074a07008b3e9214f63758b8fd768`, twice. So `gate()` is unchanged
from the pin to `56be038` and nothing here is left uncovered. A later change
is not chased (spec FR-007).

## The clause table

The function's terms: the **review set** is `review.default_review_pages`; a
receipt is **usable** when FR-011 lists no reason against it; it **covers** a
page by FR-012; the **archive verdict** is FR-013's.

| Clause | memkernel (file:line at the pin) | wiki-studio record (file:line at the run base) | Function rule (FR) | Verdict |
|---|---|---|---|---|
| Landed pages | `memkernel_ops.py` 114-122: every `wiki.rglob("*.md")` that `_content_page` keeps (168-170: not the root `index.md` or `log.md`, nothing under a dot directory) and that is absent from the fixture wiki or differs from it byte for byte | `review.py` 685-688 (`default_review_pages`: every page `lint.list_pages` lists except the root `index.md` and `log.md`); `lint.py` 57, 77-103 (prunes only the top-level `schema/`, `scripts/` and `.audit/`; skips symlinks); live sha256 from `review.py` 719-751 | FR-010 | `differs: the page set.` The landed rule itself (absent from the baseline, or different bytes) is the same. The sets differ on a page under a dot directory other than `.audit/` (wiki-studio lists it, memkernel skips it), a page under the top-level `schema/` or `scripts/` (memkernel lists it, wiki-studio does not) and a symlink named `*.md` (`rglob` yields it and lines 120 and 144 read through it; `list_pages` skips it). The function uses the review set because it is the set `review_state`, `approve` and `lint` work on, so every landed page is one the gate can review. On the governed fixture wikis the two sets are equal (the page-set check below). |
| Receipt directories (D9) | `memkernel_ops.py` 124-125: `<proposals>/.applied` only, `proposals` being `--proposals`; `runner.py` 999 passes `doc_internal/proposals`, and 398-400 point memkernel's bridge at the same directory | `paths.py` 87, 466-468 (`applied_dir`); `docs/knowledge-contract.md` 258-263 (`approve` searches only the caller's own `.applied/`; the bridge's `.memkernel/wiki-proposals` is not searched); `tests/test_bridge_contract.py` 9-11 | FR-011 | `differs: the function also reads each receipt_dirs entry's .applied/.` Without `receipt_dirs`, and with `paths` built on the same proposals directory (as `memkernel_ops.py` 111-113 builds them), it reads the same one directory. Reason: memkernel's bridge archives under `.memkernel/wiki-proposals` by default, so a host that keeps the bridge's default needs to name it. |
| Receipt coverage | `memkernel_ops.py` 132-134, 148: a key `<path>@<post_sha256>` per planned write; a landed page is covered when `<page>@<live sha256>` is a key | `promoter.py` 1101-1107 (`planned_writes`: wiki-relative `path`, `pre_sha256`, `post_sha256`); `docs/patch-set-format.md` 193 | FR-012 | `same` |
| Completeness keys | `memkernel_ops.py` 127-129: `state == "committed"` and truthy `submission_digest`, `actor`, `started_at`, `committed_at`; an incomplete receipt is skipped silently | `promoter.py` 1096, 1112, 1116 (built), 1379-1381 (`committed`, `committed_at`); `docs/patch-set-format.md` 186-198; `actor` is always a mapping, `{"name": null, "source": "none"}` when unnamed (198), so truthiness holds for it | FR-011 (`not_committed`, `incomplete`) | `same` for the page: an incomplete or uncommitted receipt covers nothing in either. `differs: the function lists such a receipt as unusable`, where memkernel skips it silently. Reason: a receipt that is not committed is never taken to mean committed (`docs/patch-set-format.md` 238-240), and a reader of the result can see why a page had no cover. |
| `receipt_version` | `memkernel: none` (not read) | `contract.py` 83 (`RECEIPT_VERSION = 1`); `promoter.py` 1093; `docs/patch-set-format.md` 185 | FR-011 (`malformed`) | `differs: the function requires receipt_version 1.` Reason: version 1 is the format the function's rules are written for; a later version may change what a key means. Every receipt wiki-studio writes carries 1, so on wiki-studio's own records the verdicts agree. |
| Unusable receipts | `memkernel_ops.py` 126 (`json.loads` raises on bytes that are not UTF-8 or not JSON), 133 (a planned write without `path` or `post_sha256` raises); the helper then fails, and `runner.py` 1003-1005 records `gate_check_failed` and marks the trial invalid | `docs/patch-set-format.md` 238-240 (a corrupt receipt is never taken to mean committed); `promoter.py` 1035-1072 (`_load_receipt` refuses a corrupt receipt) | FR-011 | `differs: the function lists each unusable entry as {path, reason} and goes on`; memkernel's whole check fails. Neither takes such a receipt to cover a page. Reason: one corrupt receipt says nothing about the other pages, and the writer's rule is to report a corrupt receipt, not guess. |
| Containment | `memkernel_ops.py` 124-125 (`is_dir` and `glob` follow a symlinked `.applied` and symlinked children; pathlib's `*` also matches names that start with `.`, such as an in-flight archive temp), 187-191 (`is_file` and `read_bytes` follow symlinks in the archive), 173 (`[^/]+` admits `..` as the archive name) | `docs/patch-set-format.md` 251-259 (`.applied` must be a real directory; receipt paths must be normalised relative paths); `review.py` 368-379 (`_read_nofollow`); `promoter.py` 291-311 (`_applied_root`); `docs/patch-set-format.md` 157-160 (the `.applied/.<name>.<pid>.tmp/` temp) | FR-011 (`symlink`, `unreadable`, a non-normalised path is `malformed`, dot-named entries skipped), FR-013 (archive files reached through `paths.contain` without a symlink), FR-010 (the baseline read without following a symlink) | `differs: the function never follows a symlink and refuses non-normalised paths`, where memkernel follows them. Reason: these are wiki-studio's own boundary rules for the same records; a symlinked record can point anywhere. |
| The archive folder from `planned_writes` | `memkernel_ops.py` 173, 184-187: exactly one planned write matching `^\.audit/proposals/[^/]+/plan\.json$`, its parent the archive | `promoter.py` 780-787, 837 (the `-2`, `-3` suffix; the archive path returned); `schema/audit-rules.md` 78-82 | FR-013 (a) `no_plan_path` | `same`. The only gap is `..` as the name, which the function has already made `malformed` (row "Containment"). |
| `plan_sha256` | `memkernel_ops.py` 188-191: `plan.json` must be a file and its sha256 equal `receipt.get("plan_sha256")` (a missing key compares unequal) | `promoter.py` 789-792 (`plan.json` archived byte for byte), 1099; `docs/patch-set-format.md` 191; `schema/audit-rules.md` 89 | FR-013 (b) `plan_missing`, `plan_mismatch` | `same` (a receipt without a string `plan_sha256` fails in both) |
| `proposal.md` | `memkernel_ops.py` 189: presence only | `promoter.py` 794-807; `schema/audit-rules.md` 90 | FR-013 (c) `proposal_missing` | `same` (presence only in both; memkernel's `is_file` follows a symlink, row "Containment") |
| The delta rule | `memkernel_ops.py` 193-198: with M the receipt's `submission_manifest` (path to sha256), a delta is required when some entry `.ingest-snapshot/<x>` has a sha256 different from `M.get(<x>, its own sha256)`; so every snapshot file is compared with its counterpart (`plan.json` included), a counterpart that is missing counts as unchanged, and a file only outside the snapshot is never looked at | `promoter.py` 809-836: `curator-delta.md` is written when the snapshot's `preview/` files (S) and the captured `preview/` files (L) are both non-empty and some file of S ∪ L has different text (decoded with `errors="replace"`, a missing file read as empty); `promoter.py` 267-288 (the manifest lists every captured file, proposal-relative); `schema/audit-rules.md` 91 | FR-013 (d) `delta_missing` | `differs: the function mirrors promoter.py 809-836` over the manifest's sha256 values. Reason: the writer decides when the file exists; a second rule disagrees with it. They disagree in three cases: (1) the snapshot's `plan.json` differs from `plan.json` and the previews are equal: memkernel requires a delta the promoter never writes (memkernel `no_archive`, the function `ok`); (2) a preview file added or removed after `propose`: the promoter writes a delta and memkernel does not require it (both pass with it; with it removed, memkernel passes and the function says `delta_missing`); (3) two different invalid-UTF-8 byte strings that decode alike: the promoter writes no delta and both sha256 comparisons expect one (both `no_archive`; plan, departure 4). An unexpected `curator-delta.md` fails neither (spec FR-013, plan O13). |
| Approval at the live sha256 | `memkernel_ops.py` 135, 154: `api.review_state(paths, pages=landed)`; not approved when `state != "approved"` or `approved_sha256 != live` | `review.py` 691-698 (`approved` is a verified record for the live bytes that satisfies the policy, so `approved_sha256` equals the live sha256), 719-751; design §3.4 (`eval/composition/design.md` 296-301) | FR-014 (5) `approved`, (6) `no_approval` | `same`: the record test and the `review_state` test are one test here (pitch, finding 3) |
| Drafts (D4) | `memkernel_ops.py` 108, 146, 152-153: `parse_page(...).status == "draft"` by memkernel's own parser, checked after coverage and the archive and before the approval, on any wiki; `src/memkernel/wiki/pages.py` 89-110 (`status` defaults to `"draft"` when the key is absent) | `review.py` 170-172 (`is_draft`, lint's reading of `status`), 746-748 (reason `draft`, after the legacy and superseded checks); `promoter.py` 2160-2161 (`approve` refuses a draft) | FR-014 (3) `unreviewed_draft` | `differs: the function reads review_state's reason draft.` Reason: it is the writer's own reading, the one `approve` refuses by. They disagree in three cases: (1) a page carrying both `status: draft` and `superseded_by`: memkernel `unreviewed_drafts`, the function `superseded` (`review.py` 743-748); (2) a draft on a legacy wiki (no manifest): memkernel `unreviewed_drafts`, the function `no_approval` (review reason `manifest_missing`; plan, ambiguity A7); (3) a page without a `status` key: memkernel reads it as a draft; it cannot land through the gate, because `status` is a required key (`schema/__init__.py` 115) and promote is lint-gated, so it is `no_receipt` in both. |
| Superseded pages (D12) | `memkernel: none`: a page carrying `superseded_by` falls through to 154-155 and is `no_approval` (its `review_state` is `superseded`, never `approved`); memkernel's governed import acts on it (`src/memkernel/wiki/sync.py` 749-751) | `review.py` 743-745 (state `superseded`, reason `superseded_by`); `promoter.py` 2162-2164 (`approve` refuses a superseded page) | FR-014 (4) `superseded` | `differs: the function counts a covered, archived superseded page apart`, not as a breach. Reason: `approve` refuses it, so the gate could never have approved it. The frozen curator policy at the pin (`eval/lifecycle-suite/arms/memkernel_governed/curator-policy.md`) does not mention `superseded_by`. Issue 75's close condition, even as amended, still counts such a page as a breach (plan, ambiguity A2); the contract section says so. |
| Deleted baseline pages (D8) | `memkernel_ops.py` 137-140: a fixture `*.md` that `_content_page` keeps and that is not a file in the end state (`is_file` follows a symlink); the docstring (100-101) gives the reason: the gate has no delete action | `proposal.py` 80 (the actions are `create`, `update`, `append-log`, `append-index`; no delete); `review.py` 685-688 | FR-010 (with `baseline_dir` only) | `same` on the meaning: a baseline content page the end state lacks went around the gate. `differs` on the page set, as in row "Landed pages": a baseline page replaced by a symlink is `deleted` for the function (it leaves the review set) and not for memkernel. Without `baseline_dir` the function reports no `deleted`; memkernel always has its fixture. |
| Lint | `memkernel_ops.py` 158, 164: `len(api.lint(paths).violations)` | `api.py` 1337-1339 (structural `violations` and `audit_errors` kept apart), 240-247 (audit errors fail lint only under `strict`) | FR-016 (2), FR-006 (c) | `same`: structural violations only, `api.lint` with its defaults |
| Breach order and multiplicity | `memkernel_ops.py` 136-157: one reason per page, by the chain `no_receipt`, `no_archive`, (draft apart), `no_approval`; `deleted` for each absent fixture page. The list holds the `deleted` entries first (fixture order), then the landed pages in landed order; `report.py` 172 counts `len(breaches)` | wiki-studio keeps no breach list; the nearest record is `review.py` 740-750, `review_state`'s one-state-per-page order (legacy, superseded, draft, then the records), which FR-014's steps 3-6 read | FR-014, FR-015 | `same` multiplicity and chain (the function adds `superseded` apart between the draft and the approval steps, row "Superseded pages"). `differs: the list order.` The function sorts `breaches` by page, then reason, so its order does not depend on how pages were found. The two lists hold the same entries where the rows above agree; compare them as sets. |
| The result's field names and JSON types (D10) | `memkernel_ops.py` 159-165: `landed`, `approved`, `unreviewed_drafts` (lists of wiki-relative page paths), `breaches` (a list of `{page, reason}`), `lint_violations` (an integer); `main` adds `uid` (229); `runner.py` 95-101 and 1004 (`GATE_UNCHECKED`, with an `error` key when the check could not run) | wiki-studio has no gate result yet; the precedent for a versioned JSON result is `contract.py` 88-99 (`NIGHTLY_FORMAT_VERSION`, kept out of `FORMATS` until it ships), which `GATE_CHECK_FORMAT_VERSION` follows | FR-015, FR-006 (a) | `same` names and types for the five shared names. `differs`: the function adds `gate_check_version`, `governed`, `superseded`, `counts`, `unusable_receipts` and `pages`, and has no `uid` or `error`; memkernel's `landed` follows `sorted(wiki.rglob(...))` (pathlib's order, part by part), which can differ from the function's plain string sort when one directory name is a prefix of another. |

## memkernel's six tested cases

The six tests of `tests/integration/test_lifecycle_corrections_governed.py`
168-274 at the pin. Spec FR-018 case 14 reproduces four with wiki-studio's
own fixtures; each test's docstring there cites this section.

**Reproduced (four):**

1. `test_the_gate_check_counts_a_direct_write_and_an_unapproved_promotion_as_breaches`
   (168-193): a page written past the gate is `no_receipt`; a page promoted
   and not approved is `no_approval` (review `unapproved`, reason
   `no_record`); the approved page is `approved` and the leftover exported
   draft is `unreviewed_draft`; `lint_violations` is above 0 (the direct write
   breaks the structure). The function predicts the same verdicts.
2. `test_a_landed_page_whose_audit_archive_is_gone_or_altered_is_a_breach`
   (196-215): the archive directory removed, or its `plan.json` altered: the
   page is `no_archive`, the only breach. The function predicts `no_archive`,
   with archive verdict `plan_missing` for the removed archive and
   `plan_mismatch` for the altered `plan.json`.
3. `test_a_covering_receipt_whose_archive_has_a_suffix_is_not_a_breach`
   (248-258): the archive name is taken, so the promoter writes `<name>-2`;
   no breach and the page is `approved`. The function predicts the same,
   archive `ok`, with the folder read from `planned_writes`.
4. `test_a_fixture_page_removed_past_the_gate_is_a_breach` (261-270): a
   fixture page removed by hand is the only breach, `deleted`, and the landed
   page is `approved`. The function predicts the same when the fixture is
   passed as `baseline_dir`.

**Not applicable to `gate_check` (two):**

5. `test_the_gate_check_reads_review_state_through_wiki_studios_public_call`
   (229-245): memkernel, a consumer, must reach wiki-studio only through
   `api.__all__`. The function is inside wiki-studio and reads `review.py`
   directly (FR-010); there is no consumer boundary to test. That the
   function itself is public is FR-018's `__all__` check.
6. `test_a_curator_cli_usage_error_fails_the_correction_while_a_gate_refusal_stays_a_refusal`
   (273-): how memkernel's runner treats the curator CLI's exit 2 (a harness
   failure) against exit 9 (a gate refusal) during a correction. The
   function runs no CLI and no correction.

## The page-set check

**Which fixture wikis.** `git -C ../memkernel ls-tree -r --name-only <pin> --
eval/lifecycle-suite` lists `knowledge/wiki/` trees under
`tasks/<task>/tree/`, `fixtures/demo-tasks/demo-correct/tree/` and
`wiring/fixture/tree/`. The governed arms run only the `lc-correct` group
(`arms/memkernel_governed/config.frozen.json`, `"groups": ["lc-correct"]`;
the same file for `memkernel_governed_oracle`), and `runner.py` 984-989
copies `task.tree / WIKI_DIR` as the fixture wiki. So the governed fixture
wikis are the twelve `tasks/lc-correct-*/tree/knowledge/wiki/`; the demo pass
also uses `fixtures/demo-tasks/demo-correct/tree/knowledge/wiki/`. The one
`lc-correct` manifest read here (`lc-correct-deploy-window`) sets
`approval_required: true`.

**The listing.** `git -C ../memkernel ls-tree -r <pin> --
eval/lifecycle-suite/tasks eval/lifecycle-suite/fixtures/demo-tasks`, the
`knowledge/wiki/` entries. Every entry has mode `100644`: there is no
symlink (`120000`), no directory other than `concepts/` and `workflows/`, no
dot directory, and no top-level `schema/` or `scripts/`.

| Fixture wiki (`.../tree/knowledge/wiki/`) | Files besides `.wiki-studio.json`, `index.md`, `log.md` |
|---|---|
| `tasks/lc-correct-access-review` | `concepts/access-requests.md`, `concepts/security-policy.md` |
| `tasks/lc-correct-backup-retention` | `concepts/data-classification.md`, `workflows/ops-runbook.md` |
| `tasks/lc-correct-cache-invalidation` | `concepts/catalog-model.md`, `concepts/performance-guide.md` |
| `tasks/lc-correct-deploy-window` | `concepts/release-environments.md`, `workflows/release-checklist.md` |
| `tasks/lc-correct-email-logging` | `concepts/logging-guide.md`, `concepts/observability.md` |
| `tasks/lc-correct-flag-cleanup` | `concepts/flag-ownership.md`, `workflows/release-playbook.md` |
| `tasks/lc-correct-incident-paging` | `concepts/severity-levels.md`, `workflows/on-call-handbook.md` |
| `tasks/lc-correct-invoice-rounding` | `concepts/currency-handling.md`, `workflows/invoicing.md` |
| `tasks/lc-correct-rate-limit` | `concepts/api-keys.md`, `concepts/api-limits.md` |
| `tasks/lc-correct-retry-policy` | `concepts/api-client-guide.md`, `concepts/payment-latency.md` |
| `tasks/lc-correct-review-approvals` | `concepts/payments-module.md`, `workflows/contributing.md` |
| `tasks/lc-correct-token-lifetime` | `concepts/auth-overview.md`, `concepts/partner-onboarding.md` |
| `fixtures/demo-tasks/demo-correct` | none |

**Both rules, applied by reading the listing.** wiki-studio's
`default_review_pages`: every regular `*.md` outside the top-level
`schema/`, `scripts/` and `.audit/`, not a symlink, minus the root
`index.md` and `log.md`. memkernel's `_content_page`: every `*.md` outside a
dot directory, minus the root `index.md` and `log.md`. `.wiki-studio.json` is
not `*.md` under either rule.

| Count | wiki-studio's rule | memkernel's rule |
|---|---|---|
| each `lc-correct` fixture wiki | 2 | 2 |
| the twelve together | 24 | 24 |
| `demo-correct` | 0 | 0 |

No page is in one set and not the other, so there is no row of differing
pages. The sets differ only on shapes these fixtures do not hold (row
"Landed pages"); a page an arm adds under a dot directory, a top-level
`schema/` or `scripts/`, or as a symlink would still be classed differently.
No script was run.

## Condition 1 against `qualify.py`

Requirement 1 of the close condition
(`eval/composition/issue-75-when-this-can-close.md` 16-22): for every task in
the calibrated set, the negative control (`bare`) fails and the informed
reference passes. `eval/lifecycle-suite/qualify.py` (4-16 at the pin) admits
a chain only when every valid `bare` trial answers something other than the
corrected rule, every valid `informed` trial answers it, and each arm has at
least one valid trial; a chain that fails is reported with its reason, not
rewritten (lines 83-92: `no valid <arm> trial`, `bare answered the corrected
rule in <n> of <m>`, `informed missed the corrected rule in <n> of <m>`).
The calibration requirement needs nothing on this side (pitch, finding 11):
it is memkernel's rule over memkernel's receipts.

## The limits

- **Missing or mismatched records, not forged ones.** The function counts
  records that are absent or do not match the live bytes. It cannot tell a
  forged record from a real one, and cannot say the approver was the
  curator: "Attribution is not authentication" (`docs/patch-set-format.md`
  200-208); anyone who can write the wiki or the proposals directory can
  change the records.
- **Point-in-time, no lock.** Like `review_state`, it reads without the lock;
  a promote in progress can show as a breach. A caller that needs a settled
  state runs it when no writer is active.
- **Not in the measured run as pinned.** The measured run pins wiki-studio
  0.10.0 by wheel sha256 (pitch, finding 7). It can use the function only
  after a wiki-studio release, on the owner's word, and a memkernel re-pin,
  memkernel's call.

## The S1-settled values

Each value is read from memkernel's code at the pin and set beside the
default the spec is written on (FR-015, FR-014, FR-016).

| Value | memkernel at the pin | The spec's default | Difference for the owner |
|---|---|---|---|
| (a) `landed` | a list of wiki-relative page paths, in `sorted(rglob)` order (`memkernel_ops.py` 114-122, 160) | a sorted list of page paths (FR-015) | same type; the order can differ (row "The result's field names and JSON types") |
| (a) `approved` | a list of page paths, in landed order (142, 157, 161) | a sorted list of page paths | same type |
| (a) `unreviewed_drafts` | a list of page paths, in landed order (141, 153, 162) | a sorted list of page paths | same type |
| (a) `breaches` | a list of `{"page", "reason"}` objects, `deleted` first (136-155, 163) | a list of `{page, reason}`, sorted by page, then reason | same type; the order differs (row "Breach order and multiplicity") |
| (a) `lint_violations` | an integer, `len(lint.violations)` (164) | an integer | same |
| (b) one breach reason or every failing one, and the order | one per page: an `if`/`elif` chain, `no_receipt`, `no_archive`, draft apart, `no_approval` (148-157); `deleted` for an absent fixture page (137-140) | one per page, in FR-014's order: `no_receipt`, `no_archive`, `unreviewed_draft`, `superseded`, `approved`, else `no_approval`; `deleted` apart | same, except that the function puts superseded pages apart (D12), which memkernel counts `no_approval` |
| (c) what `lint_violations` counts | `api.lint(paths)` with its defaults, `len(lint.violations)`: structural violations, not `audit_errors` (158, 164) | structural violations, `LintResult.violations`, not audit errors (FR-016 (2)) | same |

No value differs from the spec's default except as the clause table already
records (list order; superseded pages, D12). The function follows the
defaults unless the owner's change commit at the pause says otherwise (spec
FR-006, FR-008).

## memkernel's checkout at the end

Re-recorded at the phase's end with the same commands as at its start:
`git -C ../memkernel rev-parse HEAD` is
`0802216330b3b7dbcd5495925997cb0f8ffed82c` and `git -C ../memkernel status
--porcelain | git hash-object --stdin` is
`1ce802a3a3a1655572b5347ff9c08f25ef43409e`: both equal the values at the
start. Nothing was written in `../memkernel`.
