# Origin alignment check — wiki-studio-gate-check-75

Gate: the bet pitch `specs/pitches/75-gate-check-alignment/pitch.md` was
shaped on 2026-12-06. The owner decided D1-D12 in the main session (D1 4w and
D3 a library function, both on the alternative; the rest on their defaults).
The external review's three corrections were applied before commit. It merged
in PR #175 and was bet for cycle 14 in PR #176, on the owner's direct "Yes,
bet for cycle 14". The cycle started in PR #177. On 2026-12-07 the owner had
memkernel's measurement issue linked to issue 75
(gosha70/memkernel#168, comment 7469075828).

The spec bundle was reviewed on PR #178:
- **The first review** (`fc148e9`) found that the owner's O10 decision
  (lists, as memkernel) was missing, plus a wrong cross-reference, a stale
  memkernel fact and a fragile design-file bound. The owner confirmed O10
  directly in the main session. Applied in `74427e4`, with three leftovers
  the reviewer then listed.
- **The advisory DeepSeek review** of `74427e4` led to nine spec
  clarifications in `d164a9f` (receipt directories, deleted pages, the lint
  count, memkernel's six cases, the run's end under cut 1, cut 3's timing,
  the no-follow read, `receipt_version`, `plan_sha256`). The rest was
  answered on the PR.
- **The last review** (`d164a9f`) asked for two test cases (`no_plan_path`,
  `unreadable`), added in `9dab58f`, which passed. The PR merged as
  `f3bbcd2`.
- The spec's open items O1-O19 were decided by the owner on 2026-12-07
  (plan, "Open items for the spec review"): eighteen on their defaults, and
  O10 on the alternative (lists of page paths, as memkernel's `gate()`
  returns them).
- The owner approved the bundle directly on 2026-12-07.

Origin: wiki-studio issue #75, "Measure the governed composition with a task
set that can discriminate the arms", still open. The measurement is
memkernel's (gosha70/memkernel#168: calibration and the measured run, paid
and owner-gated there). Issue 75's close condition
(`eval/composition/issue-75-when-this-can-close.md`) needs a published
measured run whose report carries the calibration task by task and the
gate-record check for the composition arm (design §3.4).

Working claim:
> wiki-studio provides the gate-record check's definition, owned by the
> system that writes the records. The comparison step maps issue 75's two
> report requirements onto memkernel's `gate()` and `qualify.py` at
> `5b354b8`, clause by clause, and the owner reviews it before any code.
> Then a read-only, model-free, standard-library
> `api.gate_check(paths, *, baseline_dir=None, receipt_dirs=None)` returns,
> for a governed arm's end state, each landed page's class (approved,
> unreviewed draft, superseded or breach). Breaches are `no_receipt`,
> `no_archive`, `no_approval` or `deleted`, one per page. Unusable receipts
> are listed, and `landed`, `approved` and `unreviewed_drafts` are page-path
> lists, as memkernel's are. The function is tested on the real promote and
> approve path, documented in the knowledge contract, advertised in `info`,
> and merged under CHANGELOG `[Unreleased]`. The close condition gains D4's
> sentence: an unapproved draft that landed through the gate is not a
> breach. It adds no CLI verb, findings kind, MCP tool, exit code, schema or
> manifest change, model, write, dependency or release, writes nothing in
> memkernel, and claims nothing about any arm. It reaches memkernel's
> 0.10.0-pinned measured run only after a release and a re-pin, which are
> the owner's and memkernel's calls. Issue 75 stays open and is closed by no
> PR.

Origin items, mapped:
- The mapping, reviewed before code (pitch S1): US1, FR-001 to FR-008.
- The close condition's draft sentence (S4, D4): US2, FR-009; the design's
  status line in US4, FR-022.
- The library function and its contract section (S2, D3, D7-D12): US3 and
  US4, FR-010 to FR-017 and FR-019 to FR-021.
- Its tests (S3): US3, FR-018.
- The `info` advertisement and the layout line (S5, D11): US5, FR-023 to
  FR-024; the invariant audit of every never-rule, FR-025.
- The owner texts (S6): US6, FR-026 to FR-027.
- The run's end, the build PR by hand, issue 75 open, no release (D5, D6):
  FR-028; the cut order and triggers: FR-029.

Mismatches: none beyond the departures recorded in plan.md (1-11) and the
owner's O10 choice above.

Verdict: aligned
Confidence: high
