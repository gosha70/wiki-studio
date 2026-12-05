# Tasks: a near-copy audit in findings (issue 121, cycle 13)

<!-- status: approved -->
<!-- date: 2026-12-04 -->
<!-- One `## US<n>:` group = one auto-build phase = one commit. [US#]/FR tags trace to spec.md. The (S<n>) token in each heading is the pitch scope the phase moves. Run 1 (the evidence) is US1-US8, every phase ending at a pause; with `Development stage: stop` it ends at the pause after US3. The evidence PR is opened by hand. Run 2 exists only with a winner recorded by the spec amendment of FR-039: a fresh run with --start-phase 9, US9-US11. Every run-2 resume is `--resume --start-phase 9`. The build PR is opened by hand. -->
<!-- Read first: CLAUDE.md, spec.md, plan.md (facts, drift, departures, "Runs, pauses and script runs", open items), specs/pitches/121-near-copy-audit/pitch.md, specs/wiki-studio-duplicates-121/spec.md (FR-004-FR-007, FR-013-FR-016: the extraction and labelling rules this cycle reuses), eval/duplicate_audit/README.md, eval/duplicate_audit/protocol.json, eval/duplicate_audit/audit.py (137-380, 470-479, 518-525, 623-625), tests/test_duplicate_audit_frozen.py, eval/duplicates/extract.py (126, 231-277, 323-401, 517-543, 642-660), eval/duplicates/sample.py, eval/duplicates/corpus.json (1-210), eval/similar/rank.py (187-215), src/wiki_studio/wiki_state.py (41-43), src/wiki_studio/conflicts.py (68-136), src/wiki_studio/review.py (frontmatter_value), tests/test_duplicates_frozen.py. The labelling phases (US5, US6) read only what their own comments allow. Run 2 also: src/wiki_studio/paths.py (30-60, 150-170, 250-440), src/wiki_studio/findings.py, src/wiki_studio/revisions.py (RevisionCheck, summary), src/wiki_studio/cli.py (425-450, 875-886), src/wiki_studio/api.py (findings docstring), src/wiki_studio/mcp_adapter/trace.py (118-150), docs/knowledge-contract.md (372-560), README.md (findings section, 420-425, 525-540, 600-612), tests/conftest.py, tests/test_paths.py, tests/test_findings.py, tests/test_package_boundaries.py. -->
<!-- Run per phase: poetry run ruff check src/ tests/ eval/ examples/ conformance/ && poetry run ruff format --check src/ tests/ eval/ examples/ conformance/ && poetry run mypy src/ && poetry run pytest -q -p no:cacheprovider --cov=wiki_studio --cov-fail-under=92 -->
<!-- Script runs are main-session steps (plan, "Runs, pauses and script runs", item 1): no phase runs audit.py, extract.py, sweep.py or sample.py to produce committed data. Those runs happen at the pauses below, in the main session, each committed as its own commit. Hashes a phase records come from a shell `shasum -a 256`. Sessions may run read-only git. -->
<!-- Each phase is reviewed on its own diff: every file a phase writes must be true at the end of that phase. No README, report, docstring, help text, doc, ADR or CHANGELOG line states later-phase work as done. Each behaviour is stated once, in its owning FR (spec, Constraints, "One owning FR per behaviour"); code comments and tests cite the FR. -->
<!-- Invariants: no model on any path from findings, approve or review_state; findings writes nothing, takes no lock and exits 0 on a completed run; the kind never blocks promote or approve and never joins lint --health; no change to lint, lint --health, --strict, discovery.py, search_index.py, RankerConfig, similar_pages or the search cache; findings_version stays 1; no new frontmatter key, manifest key, page type, directory, exit code, capability, MCP tool or runtime dependency; no user-tunable w, floor or guard. Nothing is scored on either set before the owner's review of the protocol; no candidate runs on the held-out set before freeze.json; only the selected candidate ever runs on the held-out set; the labeller never sees a candidate's flags, results or scores; nothing in the protocol, the labels or a verdict changes after its run. No edit to eval/duplicates/, eval/similar/, eval/patterns/ or eval/duplicate_audit/; nothing written to memkernel; no network read. Package modules spell none of tests/test_package_boundaries.py's forbidden layout strings. Every new .py file starts with the two-line EGOGE / Apache-2.0 header; from __future__ import annotations; type hints. Every shown command gets a real check. No closing keyword before an issue reference in any file, commit message or PR text; issue 121 is closed by no PR. No version bump, no CHANGELOG version section, no tag, no release in any phase (FR-050). No commit, push or branch change inside the session; the driver owns git. Never weaken or skip a test. -->

## US1: The protocol, frozen before any score (S1)

<!-- milestone -->
<!-- This phase writes no scoring code and computes no triple, flag, score or count on either set: eval/near_copy/audit.py does not exist. Hashes come from `shasum -a 256`; the wiki-studio pin from read-only `git rev-parse`. memkernel's pin is not resolved here (FR-008: it is resolved when the extraction runs). -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 1 | | `eval/near_copy/__init__.py` (header only) and the README opening per FR-001 (issue 121, the pitch, the branch base's full hash, what is and is not measured, the four frozen studies read only, no model, everything else after the review). `CLAUDE.md` Layout gains `eval/near_copy/           the near-copy study (issue 121): protocol, scorer, held-out set, results, report` after the `eval/duplicate_audit/` line (FR-001; plan, O15) | `eval/near_copy/__init__.py`, `eval/near_copy/README.md`, `CLAUDE.md` | build | [ ] |
| 2 | | With `shasum -a 256`, re-check `eval/duplicates/corpus.json` and `labels.json` against FR-002's values (stop if either differs) and compute `eval/duplicate_audit/audit.py`'s and `eval/similar/rank.py`'s. With read-only git: `git rev-parse --verify 7aed012c8ad3f3f34243c14dec47fe4a62e46689^{commit}`; `git log -1 --format=%cs` on it for the commit date (FR-002, FR-008; plan, O4) | `eval/near_copy/README.md` | build | [ ] |
| 3 | | README protocol, in words: the text rule, tokens, w and the triple set, the too-short rule (FR-003); the three candidates with their integer forms, the guard, the same-type rule (FR-004); dispositions true, neutral, false and unlisted, restatements and pair scope by import (FR-005); the development stage, its stop rule, the selection rule, the stage and selected lines, the caveat that its counts are not evidence (FR-006); the bar, both testability rules, verdicts, winner lines (FR-007); the held-out sources, the wiki-studio pin and the rule that this bundle's merge is never the pin, memkernel's pin rule and three directories, the extraction rule by reference, slugs, `corpus.json` fields, families, `--wiki-studio-only` (FR-008); blinding, isolation, the grouping pass, the sweep pass and `sweep.json`, the sample, the owner's review, the freeze, triggers 2 and 3 (FR-009); the time bound and its synthetic wiki (FR-010); the readings that are not binding, the development-data caveat, finding 7's disclosure as development leakage, post hoc (FR-011) | `eval/near_copy/README.md` | build | [ ] |
| 4 | | `eval/near_copy/protocol.json` per FR-012 (`study`, `branch_base`, `development`, `text_rule`, `same_page_type`, `min_shared`, `candidates`, `dispositions`, `restatement`, `pair_scopes`, `bar`, `testability`, `verdicts`, `winner_lines`, `held_out`, `time_bound`, `not_binding`, `caveat`, `leakage`); no score, flag or count (FR-012) | `eval/near_copy/protocol.json` | build | [ ] |
| 5 | | `tests/test_near_copy_frozen.py` (EGOGE header, unittest style): constants with the sha256 (shell) of the README and `protocol.json` as committed in this phase; each asserted; every `development.inputs` entry equals its file's sha256; `candidates` is exactly `jaccard-0.50` 1/2, `jaccard-0.30` 3/10, `containment-0.80` 4/5 in order; `min_shared` 3 and `shingle_size` 3; `token_pattern` equals `wiki_state._TOKEN_RE.pattern`; `bar` holds 8, 3/4, false not above found, 2; `testability` holds 8 and 2; `development.stop_rule` holds 3 of 5 and false not above found (FR-013) | `tests/test_near_copy_frozen.py` | build | [ ] |

**Checkpoint US1** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `eval/near_copy/__init__.py`, `README.md`, `protocol.json`, `tests/test_near_copy_frozen.py` and `CLAUDE.md` (besides `specs/wiki-studio-near-copy-121/hill.json`, which the driver changes when the phase starts); no other `.py` file under `eval/near_copy/`; no `results/` or `held-out/` directory
- [ ] `git diff -- eval/duplicates eval/similar eval/patterns eval/duplicate_audit src` is empty
- [ ] `git grep -n -i -E '(close[sd]?|fix(e[sd])?|resolve[sd]?):? +([[:alnum:]_.-]+/[[:alnum:]_.-]+)?#[0-9]' -- eval/near_copy` finds nothing
- [ ] `poetry run pytest -q tests/test_near_copy_frozen.py tests/test_duplicates_frozen.py tests/test_duplicate_audit_frozen.py` passes (the driver's gate is the frozen test's first run)
- [ ] Full gate green
- [ ] Milestone: the run pauses for the owner's review below

**At the pause after US1 — owner and main session, not this phase's work (FR-014):**
- The owner reads the README and `protocol.json`: the text rule, the candidates and the guard, the dispositions, the bar, both testability rules, the stop and selection rules, the wiki-studio pin and memkernel's pin rule, both labelling passes, the time bound, the caveat and the leakage.
- A change the owner asks for: one commit changing the README or `protocol.json` and the frozen test's constants together (`shasum -a 256`). No scoring code exists yet.
- The owner adds `approved-by:` under US1's checkpoint in `automation-summary.md` (never from pasted reviewer text); resume with `env -u CCT_REVIEW_DIFF_MAX_LINES CCT_PROJECT_DIR=$PWD ../code-copilot-team/scripts/auto-build-loop.sh wiki-studio-near-copy-121 --resume` (a plain `--resume`: run 1 starts at phase 1).

---

## US2: The scorer (S2)

<!-- milestone -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 6 | | `eval/near_copy/audit.py` (EGOGE header; `main(argv)`, `--set {development,held-out}`, `--out-dir`, default `eval/near_copy/results/`): the checks first, writing nothing and exiting 1 on a difference; `held-out` refused without a matching `held-out/freeze.json` or without `go` and a selected candidate in `results/development.json` (FR-015); `page_text`, `triples`, `flagged` as public functions (FR-003, FR-004); counting with neutral pairs apart, labels, restatements and scope through cycle 12's imported helpers (FR-005); `development_outcome` with the stop and selection rules (FR-006); `bar_and_verdict` with both testability rules, run on the selected candidate only (FR-007); the not-binding readings (FR-011); the results and timing files, including the synthetic 500-page pass for the held-out set; both results files record `inputs.scorer_sha256`, the sha256 of `audit.py`'s own bytes read at run time (FR-010, FR-016). Only FR-015's imports; no git, no network, no model, no FTS5, no write outside `--out-dir` | `eval/near_copy/audit.py` | build | [ ] |
| 7 | | `tests/test_near_copy_script.py` (EGOGE header): FR-017 in full on synthetic inputs in a temporary directory (the text rule; tokens and triples; too short; each candidate at its edge; the guard; other types; neutral apart; unlisted false; the stop rule both ways and the empty candidate; selection; both testability rules and the bar at their edges; refusals writing nothing; a changed token pattern refused; the same bytes twice; an `eval/` snapshot equal before and after; `--help`) (FR-017) | `tests/test_near_copy_script.py` | build | [ ] |

**Checkpoint US2** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `eval/near_copy/audit.py` and `tests/test_near_copy_script.py` (besides `specs/wiki-studio-near-copy-121/hill.json`, which the driver changes when the phase starts); no file under `eval/near_copy/results/` exists yet
- [ ] `git diff <US1 commit or the owner's protocol commit> -- eval/near_copy/README.md eval/near_copy/protocol.json tests/test_near_copy_frozen.py` is empty
- [ ] `grep -n "subprocess\|urllib\|socket\|sqlite3\|search_index" eval/near_copy/audit.py` finds nothing
- [ ] `poetry run pytest -q tests/test_near_copy_script.py tests/test_near_copy_frozen.py` passes
- [ ] Full gate green
- [ ] Milestone: the run pauses for the development stage below

**At the pause after US2 — main session, not this phase's work (FR-018):**
- Run `python -m eval.near_copy.audit --set development` once (the session sandbox cannot run Python). Commit `results/development.json` and `results/development-timing.json`, exactly as written, as their own commit.
- Read `stop_rule.outcome` (`go` or `stop`) and `selected`; note them for the pause after US3.
- Add `approved-by:` and resume with the plain `--resume` (same prefix as above).

---

## US3: The development stage, recorded (S2)

<!-- milestone -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 8 | | `eval/near_copy/report.md`: how to rerun both sets; the development section per FR-019 (the table per candidate, the stop rule per candidate, exactly one `Development stage: go` or `Development stage: stop` line, with `go` exactly one `Selected: <candidate>` line, the caveat and the leakage, numbers "as recorded"); it says the held-out stage has not run; with `stop`, that the bet stops here and issue 121 stays open (FR-019) | `eval/near_copy/report.md` | build | [ ] |
| 9 | | `tests/test_near_copy_development.py` (EGOGE header): the development stage rerun into a temporary directory equals the committed `development.json` byte for byte; timing keys present; one stage line, equal to the file's outcome; one `Selected:` line equal to `selected` with `go`, none with `stop`; the report's table equals the file's numbers; every `python -m eval.near_copy.…` line parses (FR-020) | `tests/test_near_copy_development.py` | build | [ ] |
| 10 | | The development-stage audit (FR-021), against the run-1 base: `git diff <base> --stat` lists only FR-038's allowed paths; `git diff <base> -- src/ eval/duplicates eval/similar eval/patterns eval/duplicate_audit` empty; with `R=$(git log --diff-filter=A --format=%H -- eval/near_copy/audit.py)`, `git log --format=%H $R^..HEAD -- eval/near_copy/README.md eval/near_copy/protocol.json tests/test_near_copy_frozen.py` prints nothing and `git merge-base --is-ancestor $R $(git log --diff-filter=A --format=%H -- eval/near_copy/results/development.json)` succeeds. Any other path is removed before the milestone, or the run stops | — | build | [ ] |

**Checkpoint US3** — verify before continuing:
- [ ] Task 10's audit passes
- [ ] The driver's gate runs `tests/test_near_copy_development.py`, which reruns the development stage into a temporary directory (the session itself runs no Python); `git status --porcelain eval/` is clean
- [ ] Full gate green
- [ ] Milestone: the run pauses for trigger 0 below

**At the pause after US3 — main session and owner (FR-021; plan, owner step 4):**
- **`Development stage: stop`** (trigger 0): do not resume run 1. Run `pre-pr-check.sh --closes none`, open the evidence PR by hand (FR-038), confirm `closingIssuesReferences` is empty, review, label, merge with a merge commit. The amendment records `stop` (FR-039); US4-US11 are cut; there is no run 2.
- **`Development stage: go`**: add `approved-by:` and resume with the plain `--resume`.

---

**Set by the spec amendment (2026-12-05):** the verdict is `stop` (FR-039, evidence PR #171; trigger 0). US4-US8 below and US9-US11 are cut. Run 1 ended at the pause after US3 and was not resumed; there is no run 2.

---

## US4: The held-out extraction, sweep and sample code (S3)

<!-- milestone -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 11 | | Read `results/development.json`'s `stop_rule.outcome`: if it is not `go`, stop and report: this phase does not run (FR-021) | — | build | [ ] |
| 12 | | `eval/near_copy/extract.py` (EGOGE header; `main(argv)`; `--wiki-studio`, `--memkernel`, `--wiki-studio-only`, `--out`, default `eval/near_copy/held-out/`): the wiki-studio pin and the three memkernel directories as constants equal to `protocol.json`'s; memkernel's pin resolved at run time from its local `main` with read-only git; cycle 10's functions imported read-only as FR-022 lists; the source lists (spec bundles, `specs/pitches/<id>/pitch.md`, memkernel's three directories), the slug rule, `origin_issue` from each bundle's `plan.md` at the pin, `source_kind`, `section_heading`, `corpus.json` with both pins and `left_out` by id only (FR-008, FR-022) | `eval/near_copy/extract.py` | build | [ ] |
| 13 | | `eval/near_copy/sweep.py` (EGOGE header; `main(argv)`, `--out`, default `held-out/sweep.json`): refuses unless the corpus matches and `held-out/labels.json` exists; `Page`s at their title-slug paths; `eval.duplicate_audit.audit.page_lists` once over the whole held-out set; each page's first 5; the distinct unordered pairs sorted, no rank; the hashes of `corpus.json` and `labels.json`; refuses without FTS5 (FR-023; plan, O6) | `eval/near_copy/sweep.py` | build | [ ] |
| 14 | | `eval/near_copy/sample.py` (EGOGE header; `main(argv)`, `--out`, default `held-out/review-sample.json`): within-family false pairs from `labels.json` and `sweep-labels.json` (when present), 20 as a fixed 16 from `wiki-studio` and 4 from `memkernel` (a family short of its share gives all it has, the rest from the other), `random.Random(121)`, each label file's sha256 in the output (FR-024; plan, O7) | `eval/near_copy/sample.py` | build | [ ] |
| 15 | | `tests/test_near_copy_extract.py` (EGOGE header): FR-025 in full (slugs; `section_heading`; `origin_issue` cases; `source_kind`; pitch paths; `--wiki-studio-only`; the closing-keyword item listed by id only; git reading on a temporary repository, git-gated, memkernel's pin from `main`, nothing written there; the imported functions are cycle 10's objects, or any reimplemented one rebuilds the six fixed pages of `tests/test_duplicates_extract.py` byte for byte; `sweep.py` on a synthetic corpus, FTS5 cases skipped with the reason when it is missing; `sample.py` on synthetic labels; `--help` for all three) (FR-025) | `tests/test_near_copy_extract.py` | build | [ ] |

**Checkpoint US4** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `extract.py`, `sweep.py`, `sample.py` and `tests/test_near_copy_extract.py` (besides `specs/wiki-studio-near-copy-121/hill.json`, which the driver changes when the phase starts); no `held-out/` data file exists yet
- [ ] `git diff -- eval/duplicates eval/duplicate_audit` is empty; `git -C ../memkernel status --porcelain` as before
- [ ] `grep -n "shell=True" eval/near_copy/extract.py` finds nothing
- [ ] `poetry run pytest -q tests/test_near_copy_extract.py tests/test_duplicates_extract.py` passes
- [ ] Full gate green
- [ ] Milestone: the run pauses for the extraction run below

**At the pause after US4 — main session, not this phase's work (FR-026):**
- End of week 1: if the owner takes trigger 1, add `--wiki-studio-only` below.
- Run `python -m eval.near_copy.extract` once. Commit `held-out/corpus/` and `held-out/corpus.json`, exactly as written, as their own commit. Check `git -C ../memkernel status --porcelain` is unchanged.
- Add `approved-by:` and resume with the plain `--resume`.

---

## US5: The grouping pass (S3)

<!-- milestone -->
<!-- The labelling session: read the protocol's labelling rule (eval/near_copy/README.md, FR-009), specs/wiki-studio-duplicates-121/spec.md FR-013-FR-016, held-out/corpus.json and the pages under held-out/corpus/. Do not open eval/near_copy/audit.py, any report.md, or any results/ directory under eval/; do not open eval/patterns/duplicates.py or eval/revisions/. Run no script; compute no token set, triple, overlap, rank or score. Label from the pages' content only. A family's pages may be read with read-only shell commands (cat of its directory). Hashes from `shasum -a 256`. -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 16 | | Per family (`wiki-studio`, `memkernel`; only `wiki-studio` if trigger 1 was taken): read every page; group pages that answer the same question, each group named by its question; every in-group pair gets one disposition of six and a one-line reason naming the question, labelled once; a pitch decision and the spec decision it restates are labelled by content (FR-009, FR-027) | `eval/near_copy/held-out/labels.json` | build | [ ] |
| 17 | | The summary of all families (one line per group, one per page in no group); one pass over it; the cross-repository pairs found, each read before labelling, with disposition and reason (FR-009, FR-027) | `eval/near_copy/held-out/labels.json` | build | [ ] |
| 18 | | `labels.json` keys per FR-027 (`corpus_sha256` via `shasum -a 256`, `families`, `groups`, `pairs`, `summary`, `cross_pairs`, `defaults`, `true_pairs`, `neutral_pairs`). `held-out/README.md`, labelling section: the six dispositions and which are true, neutral and false, grouping by question, the defaults, how restated pitch and spec decisions are labelled, the counts beside the testability minimums (FR-027) | `eval/near_copy/held-out/labels.json`, `eval/near_copy/held-out/README.md` | build | [ ] |
| 19 | | `tests/test_near_copy_labels.py` (EGOGE header): FR-028 in full (keys; groups within one family; in-group pairs labelled exactly once; no pair without a common group; dispositions and reasons; cross pairs across repositories; one summary line per group and per ungrouped page; counts recomputed and equal to the README; `corpus_sha256`; the closing-keyword scan) (FR-028) | `tests/test_near_copy_labels.py` | build | [ ] |

**Checkpoint US5** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `held-out/labels.json`, `held-out/README.md` and `tests/test_near_copy_labels.py` (besides `specs/wiki-studio-near-copy-121/hill.json`, which the driver changes when the phase starts)
- [ ] No file under `eval/near_copy/` other than those three changed; `audit.py`, `sweep.py` and `sample.py` unchanged since US4
- [ ] `poetry run pytest -q tests/test_near_copy_labels.py` passes
- [ ] Full gate green
- [ ] Milestone: the run pauses for the sweep list below (FR-029)

**At the pause after US5 — main session and owner, not this phase's work (FR-029):**
- Middle of week 2 (trigger 2): if the sweep pass cannot start in time, the owner drops it; render nothing and resume (US6 then records the drop only).
- Otherwise run `python -m eval.near_copy.sweep` once and commit `held-out/sweep.json`, exactly as written, as its own commit, before any label change.
- Add `approved-by:` and resume with the plain `--resume`.

---

## US6: The sweep pass (S3)

<!-- milestone -->
<!-- The labelling session: the same isolation as US5's comment. Read held-out/sweep.json, held-out/labels.json and the pages it lists. Run no script; compute nothing. Label from the pages' content only. -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 20 | | If `held-out/sweep.json` does not exist (trigger 2): add to `held-out/README.md` the sentence that the sweep pass was dropped and the labels are the grouping pass alone; skip task 21; task 22 still runs, and its test skips with the reason (FR-030, FR-031) | `eval/near_copy/held-out/README.md` | build | [ ] |
| 21 | | For every `sweep.json` pair that `labels.json` does not label: read both pages; one disposition of six and a one-line reason; a pair across repositories scoped `cross-repository`. `sweep-labels.json` keys per FR-030 (`corpus_sha256`, `labels_sha256`, `sweep_sha256` via `shasum -a 256`, `pairs`, `true_pairs`, `neutral_pairs`). `held-out/README.md`, sweep section: how many listed pairs were already labelled, how many the sweep labelled, the combined counts beside the testability minimums. `labels.json` is not changed (FR-009, FR-030) | `eval/near_copy/held-out/sweep-labels.json`, `eval/near_copy/held-out/README.md` | build | [ ] |
| 22 | | `tests/test_near_copy_sweep_labels.py` (EGOGE header): FR-031 in full (skipped with the reason without `sweep.json`; keys; hashes; every `sweep.json` pair labelled in exactly one file; no extra pair; dispositions and reasons; counts equal to the README; the review sample's shape when it exists) (FR-031) | `tests/test_near_copy_sweep_labels.py` | build | [ ] |

**Checkpoint US6** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `held-out/sweep-labels.json`, `held-out/README.md` and `tests/test_near_copy_sweep_labels.py` (only `held-out/README.md` and `tests/test_near_copy_sweep_labels.py` under trigger 2), besides `specs/wiki-studio-near-copy-121/hill.json`
- [ ] `git diff <the grouping commit> -- eval/near_copy/held-out/labels.json eval/near_copy/held-out/sweep.json` is empty
- [ ] `poetry run pytest -q tests/test_near_copy_sweep_labels.py tests/test_near_copy_labels.py` passes
- [ ] Full gate green
- [ ] Milestone: the run pauses for the steps below (FR-032)

**At the pause after US6 — main session and owner, not this phase's work (FR-032):**
- Run `python -m eval.near_copy.sample` once and commit `held-out/review-sample.json` as its own commit, before any label change.
- **The owner's review**: every true, neutral and `companion` label in both files, every listed cross pair, the 20 sampled pairs. Change any label by a commit now, updating the file's counts and the README with it; never after the freeze.
- End of week 2: if the freeze cannot land in time, the labels freeze as reviewed by now (trigger 3).
- Add `approved-by:` and resume with the plain `--resume`.

---

## US7: The freeze (S3)

<!-- milestone -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 23 | | `held-out/freeze.json` per FR-033 (`protocol_sha256`, `corpus_sha256`, `labels_sha256`, `sweep_sha256`, `sweep_labels_sha256`, `review_sample_sha256`, `development_results_sha256` and `scorer_sha256` (copied from `results/development.json`'s `inputs.scorer_sha256`, after checking it equals `shasum -a 256 eval/near_copy/audit.py`) from `shasum -a 256`; `sweep_pass`; `redundant_pairs`; `non_restatement_redundant_pairs`, counted from both label files and `corpus.json` by FR-005's restatement rule; `testable`; `owner_changed_labels_after_the_draw`; the `not testable` sentence and the failing rule when it applies). `held-out/README.md` corpus section from `corpus.json`: both pins, pages per repository, source kind and form; left-out items by id; badly extracted items; pitches and bundles with and without `origin_issue`; held-out pages with a conflict or related marker line (plan, O9); the pages per `section_heading`, naming the sections that are not decision lists (plan fact 14) with their counts; whether trigger 1 narrowed the base. No label changes (FR-033) | `eval/near_copy/held-out/freeze.json`, `eval/near_copy/held-out/README.md` | build | [ ] |
| 24 | | `tests/test_near_copy_corpus.py` and `tests/test_near_copy_heldout_frozen.py` (EGOGE headers): FR-034 in full (files equal entries; page hashes; `source_kind` and `origin_issue` agree with `spec_path`; README counts; structural lint on a temporary wiki with only listed violations; marker-line pages counted and listed; both testability counts recomputed with `is_restatement`; constants with the sha256 of `freeze.json`, `corpus.json`, `labels.json`, `sweep.json`, `sweep-labels.json`, `review-sample.json`, `held-out/README.md` from a shell; `freeze.json`'s hashes match). The frozen test is written once, never edited after this phase (FR-034) | `tests/test_near_copy_corpus.py`, `tests/test_near_copy_heldout_frozen.py` | build | [ ] |

**Checkpoint US7** — verify before continuing:
- [ ] `git status --porcelain` (this phase's changes) lists only `held-out/freeze.json`, `held-out/README.md` and the two tests (besides `specs/wiki-studio-near-copy-121/hill.json`)
- [ ] `git diff <the last label commit> -- eval/near_copy/held-out/labels.json eval/near_copy/held-out/sweep-labels.json` is empty
- [ ] `freeze.json`'s `scorer_sha256` equals both `development.json`'s `inputs.scorer_sha256` and `shasum -a 256 eval/near_copy/audit.py`
- [ ] `poetry run pytest -q tests/test_near_copy_corpus.py tests/test_near_copy_heldout_frozen.py tests/test_near_copy_labels.py tests/test_near_copy_sweep_labels.py` passes
- [ ] Full gate green
- [ ] Milestone: the run pauses for the held-out run below

**At the pause after US7 — main session, not this phase's work (FR-035):**
- Run `python -m eval.near_copy.audit --set held-out` once (it runs only the candidate `results/development.json` selected). Commit `results/held-out.json` and `results/held-out-timing.json`, exactly as written, as their own commit.
- Add `approved-by:` and resume with the plain `--resume`.

---

## US8: The measurement and the evidence PR (S4)

<!-- milestone -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 25 | | `report.md` held-out section per FR-036: the selected candidate's table with each bar condition; both testability counts; exactly one winner line (`Winner: <the selected candidate>` or `Winner: none`) and the verdict; the not-binding readings, recall by pass with the note on the sweep ranker; the development section unchanged; the timings and whether the synthetic pass took over 10 s; the limits stated plainly; a sentence when trigger 2 dropped the sweep; numbers "as recorded"; no post-hoc section unless FR-011 applies (FR-036) | `eval/near_copy/report.md` | build | [ ] |
| 26 | | `tests/test_near_copy_results.py` (EGOGE header): the held-out run rerun into a temporary directory equals the committed `held-out.json` byte for byte; timing keys; one winner line equal to the file's; the table equals the file's numbers; `held-out.json` names only `development.json`'s selected candidate (FR-037) | `tests/test_near_copy_results.py` | build | [ ] |
| 27 | | The evidence PR's scope and history audit (FR-038), against the run-1 base: task 10's checks; with `D`, `X`, `G`, `S`, `W`, `M`, `F`, `H` as FR-038 defines them, each an ancestor of the next (`git merge-base --is-ancestor`; `S` absent under trigger 2, and `W` then the US6 commit); `git show --stat G` lists only the three grouping files and the driver's `hill.json`; `git show --stat W` lists only the three sweep files (the README and the test under trigger 2) and the driver's `hill.json`; `git log --format=%H D^..H -- eval/near_copy/audit.py` prints nothing (`D` included), and `shasum -a 256 eval/near_copy/audit.py` equals the `scorer_sha256` in `development.json`, `freeze.json` and `held-out.json`; `git log --format=%H F..HEAD -- eval/near_copy/held-out/corpus eval/near_copy/held-out/corpus.json eval/near_copy/held-out/labels.json eval/near_copy/held-out/sweep.json eval/near_copy/held-out/sweep-labels.json eval/near_copy/held-out/review-sample.json eval/near_copy/held-out/freeze.json eval/near_copy/held-out/README.md eval/near_copy/results/development.json tests/test_near_copy_heldout_frozen.py` prints nothing. Any other path is removed before the milestone, or the run stops | — | build | [ ] |

**Checkpoint US8** — verify before continuing:
- [ ] Task 27's audit passes
- [ ] The driver's gate runs `tests/test_near_copy_results.py` and `tests/test_near_copy_development.py`; `git status --porcelain eval/` is clean
- [ ] The closing-keyword grep of US1's checkpoint still finds nothing
- [ ] Full gate green
- [ ] Milestone: run 1 ends here and is never resumed

**At the pause after US8 — main session and owner (FR-038, FR-039; plan, owner step 9):**
- Do not resume run 1 (a resume could reach the driver's own PR, which would name issue 121 for closure). If the driver opened a PR anyway, close it unmerged.
- Run `../code-copilot-team/scripts/pre-pr-check.sh --closes none --title <title> --body-file <file> --base main`; open the evidence PR by hand, its body naming issue 121 without a closing keyword; confirm `gh pr view <n> --json closingIssuesReferences` lists nothing; external review, the `reviewed` label after the review of its head, merge with a merge commit, never squash.
- A flaw found in review goes into `results/post-hoc.json` (`"binding": false`), computed by `eval/near_copy/post_hoc.py` with its own test and never by a change to `audit.py`; `development.json` and `held-out.json` are never edited (FR-011), plus a "Post hoc (not binding)" report section; nothing in the protocol, the labels or the winner line changes.
- The spec amendment: FR-039's slot, the triggers that fired, the winner, run 2's `automation.json`, re-approval. With `none` or `not testable` the kind is cut (trigger 4) and there is no run 2.

---

<!-- Run 2 starts here, only with a winner recorded by the amendment (FR-039). -->

## US9: The near-copy scan and its switch (S5)

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 28 | | Read FR-039: if it names no winner, stop and report: this phase does not run (FR-039) | — | build | [ ] |
| 29 | | `src/wiki_studio/near_copies.py` (EGOGE header; standard library only; no forbidden layout string): the winner's text rule, tokens, w, guard and floor as fixed constants; `COMPARED_PAGE_TYPES`; pages from the default review set, superseded skipped; triple sets built once; shared counts through an inverted index over triples; the conflict-callout and related-line skips; `NearCopyPair`, `NearCopyCheck`, `near_copy_scan` (FR-040); the related-line parser reusing `conflicts.py`'s helpers, and `conflicts.py`'s "only importer" sentence naming `near_copies.py` too, no other line (FR-041) | `src/wiki_studio/near_copies.py`, `src/wiki_studio/conflicts.py` | build | [ ] |
| 30 | | `paths.py`: `ENV_NEAR_COPY_CHECK`, `WikiPaths.near_copy_check: bool = True` with its docstring entry, `for_root` and `resolve` taking `near_copy_check: bool \| None = None`, both reading it through `_read_switch`. `tests/conftest.py` pops `ENV_NEAR_COPY_CHECK` beside `ENV_SIMILAR_PAGES` (FR-042) | `src/wiki_studio/paths.py`, `tests/conftest.py` | build | [ ] |
| 31 | | `tests/test_near_copy_scan.py` (EGOGE header): FR-043 in full (the replay on the frozen held-out pages against `held-out.json`'s pairs with s, u and m; the inverted-index count equal to a pairwise count; the parser cases; the switch cases for both constructors; the filters) (FR-043) | `tests/test_near_copy_scan.py` | build | [ ] |

**Checkpoint US9** — verify before continuing:
- [ ] `git diff <run-2 base> -- src/wiki_studio/findings.py src/wiki_studio/discovery.py src/wiki_studio/search_index.py src/wiki_studio/wiki_state.py eval` is empty; `git diff <run-2 base> -- src/wiki_studio/conflicts.py` changes one docstring sentence
- [ ] `poetry run pytest -q tests/test_near_copy_scan.py tests/test_conflict_callouts.py tests/test_paths.py tests/test_package_boundaries.py` passes
- [ ] Full gate green

---

## US10: The near-copy kind (S5)

<!-- milestone -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 32 | | `findings.py`: `KIND_NEAR_COPY` in `FINDING_KINDS` right after the conflict kinds (plan, O10); when the switch is on, one warning per pair through the conflict loop's scope rule, the description per FR-044 ending with the exact related line; `FindingsResult.near_copy_check` and its `as_dict` key after `revision_check`; off never calls the scan. `cli.py`: the `near-copy check:` line after the revision check line, the `findings` and `--json` help. `api.findings`' docstring and `findings.py`'s module docstring. `mcp_adapter/trace.py`: `TOOL_RESULT_KEYS[TOOL_FINDINGS]` gains `near_copy_check` (FR-044, FR-045) | `src/wiki_studio/findings.py`, `src/wiki_studio/cli.py`, `src/wiki_studio/api.py`, `src/wiki_studio/mcp_adapter/trace.py` | build | [ ] |
| 33 | | `tests/test_near_copy_kind.py` (EGOGE header): FR-046 in full (the line round trip on either page; brackets; conflict-joined pairs skipped and reported once as conflicts; a dangling related line; superseded pages; scope; switch off with a spy; strict lint, review state, `approve`, `find` unchanged; nightly lists and drafts nothing; the MCP result and trace key, gated on the extra; the no-backend and single-writer tests unedited; a snapshot of the wiki, proposals and cache location; the 10 s bound on the synthetic wiki). `tests/test_findings.py`: the fixture yields exactly one `near-copy`; key sets expect the new entries; never by turning the switch off (FR-046) | `tests/test_near_copy_kind.py`, `tests/test_findings.py` | build | [ ] |

**Checkpoint US10** — verify before continuing:
- [ ] `git diff <run-2 base> -- src/wiki_studio/health_lint.py src/wiki_studio/lint.py src/wiki_studio/review.py src/wiki_studio/discovery.py src/wiki_studio/search_index.py src/wiki_studio/promoter.py src/wiki_studio/nightly.py src/wiki_studio/mcp_adapter/tools.py` is empty
- [ ] `grep -n "FINDINGS_FORMAT_VERSION = 1" src/wiki_studio/contract.py` still matches; `tests/test_info_contract.py` passes unedited
- [ ] On a temporary wiki with two near-identical decision pages linked from `index.md`, `poetry run wiki-studio findings --json` reports one `near-copy` and `near_copy_check.state` `ran`; with `WIKI_STUDIO_NEAR_COPY_CHECK=off` zero and `off`; the description's last line pasted into the first page makes it zero; `poetry run wiki-studio lint --health --strict` exits as before
- [ ] Full gate green
- [ ] Milestone: the run pauses for trigger 5 below

**At the pause after US10 — owner (FR-050; plan, owner step 10):**
- Middle of week 4 (trigger 5): if S5 is not downhill or the time-bound test fails, cut US9-US11 (committed code removed by a follow-up commit, never an amend or force push); the kind becomes a follow-up bet from the frozen winner. Otherwise resume with `env -u CCT_REVIEW_DIFF_MAX_LINES CCT_PROJECT_DIR=$PWD … --resume --start-phase 9`, never a plain `--resume`.

---

## US11: ADR-0006 and the documents (S6)

<!-- milestone -->

| # | [P] | Task | File(s) | Owner | Done |
|---|-----|------|---------|-------|------|
| 34 | | `docs/adr/0006-related-line.md`: the optional `> [!related]` body line (FR-041's rule), no frontmatter key, page type or schema version change, memkernel's bridge carrying the body; `not_duplicate_of:` weighed and refused (FR-047) | `docs/adr/0006-related-line.md` | build | [ ] |
| 35 | | Packaged `citation-rules.md`: a short section after "When sources disagree". `docs/knowledge-contract.md` Findings: the kind's row, the `near_copy_check` object, the switch, what was measured. README: the `findings` section names the kind; the environment table gains `WIKI_STUDIO_NEAR_COPY_CHECK`. `docs/patterns.md`: the three answers to a flag. `CLAUDE.md` Layout gains the `near_copies.py` line after the `findings.py` line. Every changed shown command checked (FR-048) | `src/wiki_studio/schema/citation-rules.md`, `docs/knowledge-contract.md`, `README.md`, `docs/patterns.md`, `CLAUDE.md` | build | [ ] |
| 36 | [P] | `CHANGELOG.md` `[Unreleased]`: **Added** `near-copy`, `near_copy_check`, the related line and the switch, with one sentence on what was measured; **Docs** ADR-0006 and `docs/patterns.md`; no version section, no date, no closing keyword (FR-049) | `CHANGELOG.md` | build | [ ] |
| 37 | | Invariant audit (FR-050): the untouched-files `git diff` is empty; `git diff <base> --stat -- src/` lists only FR-050's files; `FINDINGS_FORMAT_VERSION`, `SCHEMA_VERSION`, `CAPABILITIES`, `FORMATS` unchanged; `FINDING_KINDS` is the base tuple plus `near-copy` after the conflict kinds; exit codes unchanged (`tests/test_cli_contract.py`); no runtime dependency; the closing-keyword check of the lines and commit messages run 2 adds finds nothing (FR-050); no version bump, CHANGELOG version section or tag | — | build | [ ] |

**Checkpoint US11** — verify before continuing:
- [ ] Task 37's audit passes
- [ ] `poetry run wiki-studio findings --help` succeeds and names the kind; `poetry run wiki-studio --version` prints the run-2 base's version; `docs/compatibility.md` unchanged
- [ ] `poetry run pytest -q tests/test_schema_fingerprint.py tests/test_quickstart.py` passes
- [ ] Full gate green
- [ ] Milestone: run 2 ends here and is never resumed

**At the pause after US11 — main session and owner (FR-050; plan, owner step 10):**
- Do not resume run 2. Re-run the gate on the branch head before trusting `landed`; check no phase was bypassed without its record.
- Run `../code-copilot-team/scripts/pre-pr-check.sh --closes none --title <title> --body-file <file> --base main`; open the build PR by hand, naming issue 121 without a closing keyword; confirm with `gh pr view` that it is open and `closingIssuesReferences` lists nothing; external review, label after the review of its head, merge with a merge commit.
- Issue 121 stays open; the owner decides by hand. Any release only on the owner's explicit word.

---

## Final Verification

- [ ] Type checker: 0 errors; linter and formatter: 0 errors on `src/ tests/ eval/ examples/ conformance/`
- [ ] Full suite green with coverage at or above 92 percent; the git-gated tests ran in CI
- [ ] The protocol froze and was reviewed before `audit.py` existed; the development stage ran and selected a candidate before any held-out page was extracted; the grouping and sweep labels were made without any candidate output, reviewed by the owner and frozen before the held-out run; only the selected candidate ran on the held-out set; every results file was produced by the main session at a pause and CI reproduces it byte for byte
- [ ] The evidence PR has one commit per phase and per main-session step, merged with a merge commit, never squashed, no change under `src/`, no closing keyword, opened by hand
- [ ] With a winner: `near-copy` reproduces S4's flagged pairs on the frozen held-out pages, is silenced by the related line, stays within 10 s on 500 pages and writes nothing; every place that documents it says what was measured as FR-048 words it: the sections cycle 10's rule takes as decisions, with the count of requirement items among them
- [ ] No new exit code, frontmatter key, manifest key, page type, capability, MCP tool or dependency; `findings_version` 1; `find`, the hint and `lint --health --strict` unchanged
- [ ] No version bump, CHANGELOG version section, tag or release from any run; issue 121 open, closed by no PR
