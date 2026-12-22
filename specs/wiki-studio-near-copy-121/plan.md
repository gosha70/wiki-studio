---
spec_mode: full
feature_id: wiki-studio-near-copy-121
risk_category: feature
justification: "A measurement whose value rests on a text rule, three candidates, a bar, two testability rules and a stop and selection rule frozen and reviewed before any score; a development stage that can end the bet and alone selects the one candidate the held-out set may see; a fresh held-out set extracted at pinned commits and labelled in two passes by a session blind to every candidate's output; five main-session script runs between phases. Then, only with a pass, an on-by-default findings kind run at session start and over MCP, a new findings object, a new environment switch read by both constructors, and a body-line convention needing ADR-0006. A full spec pins each rule, the per-phase truth rule, the hand-opened PRs that close nothing and the cut path before two unattended runs."
status: approved
date: 2026-12-04
collaboration_mode: single
origin:
  issue: 121
  urls:
    - https://github.com/gosha70/wiki-studio/issues/121
    - https://github.com/gosha70/wiki-studio/blob/main/specs/pitches/121-near-copy-audit/pitch.md
    - https://github.com/gosha70/wiki-studio/pull/165
    - https://github.com/gosha70/wiki-studio/pull/166
    - https://github.com/gosha70/wiki-studio/pull/167
    - https://github.com/gosha70/wiki-studio/blob/main/eval/duplicates/report.md
    - https://github.com/gosha70/wiki-studio/blob/main/eval/similar/report.md
    - https://github.com/gosha70/wiki-studio/blob/main/eval/duplicate_audit/report.md
    - https://github.com/gosha70/wiki-studio/blob/main/specs/retros/cooldown-after-12.md
  origin_claim: |
    Issue 121 (open) asks for a way to tell a curator that two pages record
    the same thing. The issue body (2026-11-19) holds the owner's preferred
    shape for a finding. Cycle 10 measured word overlap of title and first
    paragraph and found 3 of 8 true pairs against a bar of 6, so nothing was
    built (eval/duplicates/report.md). Cycle 11 measured and shipped a hint
    at writing time: propose lists the 5 most similar pages of the same type
    (eval/similar/report.md). Cycle 12 measured mutual rank after the fact and
    stopped at its development stage: mutual top-1 flagged 51 pairs on 299
    pages, 4 true and 47 false (eval/duplicate_audit/report.md). The owner's
    call on 2026-12-03: try a near-copy audit by word shingles, scoped to the
    redundant disposition, over a score floor on mutual rank and over closing
    the issue. The bet pitch specs/pitches/121-near-copy-audit/pitch.md
    (merged in PR #165, bet for cycle 13 in PR #166, cycle started in PR
    #167) shapes it, measured before anything is built. The owner's
    decisions (2026-12-03, each on its default): D1 word triples (w = 3) over
    the title and the body with heading lines dropped, no stop-word drop, the
    candidates jaccard-0.50, jaccard-0.30 and containment-0.80, each also
    needing at least 3 shared triples, ties to the one listed first; D2
    cycle 12's four-condition bar with true meaning redundant (at least 8,
    three quarters found, false not above true, at least 2 found that are not
    restatements); D3 the development stop rule (go only if one candidate
    finds at least 3 of cycle 10's 5 redundant pairs with its false pairs not
    above the pairs it finds). The owner's protocol clarifications
    (2026-12-03): selection is frozen from the development results alone
    (most of the 5 found, then fewest false, then table order) and only the
    selected candidate runs on the held-out set; a second testability rule
    (fewer than 2 held-out redundant pairs that are not restatements makes
    the verdict not testable, not a failure); the floors and the guard are
    development choices, finding 7's hand count is development leakage, and
    the development counts are not evidence of generalisation. After the
    external review of PR 165 (2026-12-03): supersessions are not targeted
    and not scored as true (neutral, with supersedes and conflicting excluded
    from both true and false); labelling is blind to every candidate's
    output (flags, results, scores) until the freeze, not to the candidate
    rules. After the re-review: no promise that the kind never flags a
    supersession. Settled: no model, findings writes nothing, no new
    frontmatter key, manifest key, page type, exit code, MCP tool or
    dependency, findings_version 1, lint --health and --strict unchanged,
    the frozen eval files never edited, the related line gets ADR-0006, no
    release step, issue 121 closed by no PR.
---

# Plan: a near-copy audit in findings (issue 121, cycle 13)

The bet pitch `specs/pitches/121-near-copy-audit/pitch.md` is the shaping
record (owner decisions D1-D3, the owner's protocol clarifications and the two
review revisions, all of 3 December; bet PR #166; cycle start PR #167). Its
"Findings from the code and the evidence" were read at `2f78a10`. They were
re-checked on `main` at 7aed012 and hold, with the drift listed under
"Pitch-citation drift" below. Issue 121 itself was not re-fetched (no shell
in the writing session); its words come from the pitch, and the
origin-alignment record at approval reads the issue itself.

## Facts (checked at 7aed012, 4 December 2026)

The full hash `7aed012c8ad3f3f34243c14dec47fe4a62e46689` was read from
`.git/refs/heads/main` (equal to `refs/remotes/origin/main`); the writing
session had no shell, so it was not run through `git rev-parse`.

1. **`findings` and its kinds.** `findings.py`: docstring 3-35 ("Nothing here
   takes a backend or resolves one, takes the wiki lock or writes", 32);
   `KIND_*` 78-91; `FINDING_KINDS` 93-108, the conflict kinds at 103-105 and
   the two revision kinds after them at 106-107; `FindingsResult` 138-159,
   `as_dict` 151-159 ending with `revision_check`; `findings` 263-309; the
   conflict scope loop 291-297 (whole review set, kept when it touches the
   scope).
2. **The marker helpers.** `conflicts.py`: docstring 3-21 ("`findings.py` is
   its only importer", 20); `CONFLICT_MARKER` 44, `CONFLICT_MARKER_RE` 45;
   `_body_lines` 68-77; `_marker_target` 80-86; `_resolve_target` 89-102;
   `scan_callouts` 105-136, reading `default_review_pages` and skipping
   superseded pages at 114-117.
3. **The switch reader.** `paths.py`: `ENV_SIMILAR_PAGES` 40; `_read_switch`
   157-168 (generic in its name argument; its message spells the `on` and
   `off` values through `SIMILAR_PAGES_ON`/`OFF`); the field `similar_pages`
   314; `for_root` 317-, reading the switch at 347-348 with its `env`
   keyword at 328; `resolve` 364-, reading it at 435.
4. **The manifest rejects unknown policy keys.** `contract.py` 235-237.
5. **The tokeniser.** `wiki_state.py`: `_TOKEN_RE` at **43**
   (`[a-z0-9][a-z0-9-]*`; line 42 is the comment above it); `_STOPWORDS`
   48-78; `_tokenise` 142-146 (a set, stop words dropped).
6. **`nightly`.** `nightly.py` 47 imports only `KIND_MISSING_CROSS_LINK` and
   `KIND_WEAK_ORPHAN` (its drafts); 293 puts the revision check in the report
   header.
7. **The contract text.** `docs/knowledge-contract.md`: Findings 372; "Kinds
   may be added within `findings_version: 1`" 403-405; the kinds table
   407-422; "The revision check" 430; the `revision_check` object 504-.
   `docs/adr/` holds 0001-0005, so the related line takes ADR-0006. The
   packaged `schema/citation-rules.md` has "When sources disagree" at 129.
8. **The other surfaces.** `cli.py` 883 prints `revision_check.summary()`;
   431 and 444 are the `findings` help lines naming `revision_check`;
   `api.py` 901 documents it; `mcp_adapter/trace.py` 145 lists the `findings`
   result keys, so a new top-level key must join it. README 533 is the
   `WIKI_STUDIO_SIMILAR_PAGES` row of the environment table.
   `tests/conftest.py` 22 and 28 pop `ENV_SIMILAR_PAGES` so the suite does not
   depend on the shell (cycle 12, PR #159).
9. **Cycle 12's study, reusable by import.** `eval/duplicate_audit/audit.py`:
   `Page` 137, `StudySet` 147, `load_json` 159, `sha256_of` 166,
   `check_pages` 196-204 (generic over a `StudySet`), `check_development`
   207-215 (reads the given protocol's inputs but its message names cycle
   12's `protocol.json`), `check_held_out` 218-231 (fixed to cycle 12's
   `held-out/freeze.json` and `FREEZE_PINS`, 55 and 75-80), `check_ranker`
   234, `checked_hashes` 255; `page_lists` 285-310 (FTS5; each page removed
   for its own query); `flagged` 313; `pair_labels` 326-329 (reads `pairs`
   and `cross_pairs` only); `is_restatement` 362-371; `pair_scope` 374-380;
   `count_candidate` 429-467 (every label not in the true set counts as
   false, so neutral dispositions cannot be expressed); `bar_conditions`
   470-479 (reads `found`, `false`, `true`, `non_restatement_found`);
   `select_winner` 482; `verdict_of` 493-498 (testability rule (a) only);
   `stop_rule` 501-506 (cycle 12's rule); `synthetic_pages` 518-525;
   `render` 623-625. The pitch's finding 8 citations (196-255, 285, 326,
   362, 374, 470, 493, 518) hold. So the new scorer imports the generic
   pieces and writes its own held-out check, counting, verdict and stop rule
   (departure 6).
10. **The protocol-freezing pattern.** `tests/test_duplicate_audit_frozen.py`:
    `README_SHA256` 25, `PROTOCOL_SHA256` 26, the four tests 57-80.
    `eval/duplicate_audit/README.md`: restatement rules 116-131, rule (a)
    120-122, the pins and pin rule 201-211, the extraction rule 224-233.
11. **Cycle 10's extraction code.** `eval/duplicates/extract.py`:
    `CLOSING_KEYWORD_RE` 126, `verify_pin` 231, `read_snapshot` 239,
    `spec_names` 270-277 (three-part `specs/<name>/<file>` paths only, so
    pitches are listed apart), `decision_sections` 323-333 (an H2 outside
    fenced code whose text contains "decision" in any case), `section_items`
    368-392 (H3, then bold paragraph, then list items that start `- **`),
    `file_items` 395-401, `build_page` 526, `write_corpus` 642.
12. **The development data.** `eval/duplicates/report.md` 28-32 (299 pages,
    44,551 pairs; 8 true pairs, 5 `redundant` and 3 `supersedes`), 90-93
    (the three `effective-endpoint` pairs B0 found), 106-121 (each true
    pair's overlap; the paraphrased `context-limit` and `shadow` pairs at
    110 and 114). `eval/duplicates/README.md` 291-293 (the body is `## Decision`
    and the item's text; an `h3-adr` page carries the sections of step 7.3),
    468-494 (the two pages with
    an empty `## Decision` section, titles quoted at 490-492).
    `eval/similar/report.md` 54-56 (the hint's 3 `supersedes` tries).
    `eval/duplicate_audit/report.md` 47-49 (the development table), 72-77
    (no held-out set built). `eval/duplicate_audit/results/development.json`
    lists one `supersedes` pair in two candidates' pair lists (275, 581),
    which agrees with the pitch's "top-3 and top-5 each flagged 1 of the 3".
13. **The held-out sources at 7aed012.** 20 spec directories under `specs/`
    holding a `plan.md` (19 also hold a `spec.md`; `wiki-studio-0-4-0` has
    none). 13 pitch files under `specs/pitches/`. 33 of these
    `plan.md`, `spec.md` and `pitch.md` files hold an H2 naming a decision:
    18 `plan.md` ("Architecture decisions"), 2 `spec.md`
    (`wiki-studio-memkernel-gate-150` 74, `wiki-studio-patterns-54` 229) and
    13 pitches. This cycle's own pitch is one of them: its `## Open
    decisions` (488) holds list items that start `- D1:`, with no bold label,
    so cycle 10's item rule, read and not run, yields no item from it.
    `plan.md` `origin.issue` is absent in `wiki-studio-0-1-0` and
    `wiki-studio-0-6-0` (cycle 12 fact 12; unchanged).
14. **memkernel.** The local checkout's `main` points at
    `856aa99832d6433e13bbf9fadb0d283d3c03eac0` (read from `.git/packed-refs`,
    not verified with git), the commit the pitch named. Decision H2 lines:
    `memkernel-0-17-supersede-and-canonical-hash/spec.md` 84;
    `memkernel-0-18-imported-page-collapse/spec.md` 112 and 124;
    `memkernel-0-19-experience-library/plan.md` 282 and `spec.md` 58 and
    178. The `spec.md` 58 heading is "Requirements (draft; each names the
    decision it depends on)": cycle 10's rule treats it as a decision section
    because the H2 contains "decision", and the pitch's count ("spec 2")
    includes it. The rule is not tuned, so its items are extracted as
    decision pages.
15. **The driver** (cycles 09-12): sessions cannot run Python; a phase's
    review diff base is fixed when the phase starts, so a main-session commit
    at a pause is reviewed in the PR; `CCT_REVIEW_DIFF_MAX_LINES` in the
    owner's shell (4000) overrides `review.diff_max_lines`; a resume needs
    `CCT_PROJECT_DIR=$PWD`; the driver falls back to `plan.md`'s origin issue
    when it opens a PR, and it opened PR #156 with no description in cycle
    12; `--resume` does not remember `--start-phase`; a phase can be reported
    as passed when it was bypassed, so the gate is re-run on the branch head
    before `landed` is trusted; the driver moves only a `hill.json` in the
    spec directory it runs on, so this bundle carries its own `hill.json`
    (a copy of the pitch's) and the pitch's chart is copied from it by hand
    at each spec amendment and at cycle close.

## Pitch-citation drift

Each is a fact, not a fix; the pitch is not edited.

1. `wiki_state._TOKEN_RE` is at line 43, not 42 (finding 5, solution shape).
2. Finding 9 counted 12 pitches and 32 files with a decision H2 at
   `2f78a10`. At the pin 7aed012 there are 13 and 33: this cycle's own pitch
   merged in PR #165. By cycle 10's item rule it yields no page (fact 13).
3. Finding 8 says the study imports cycle 12's "frozen-input checks
   (196-255)" and its counting helpers. The lines hold, but only
   `check_pages` and the label, restatement, scope, bar, synthetic-wiki and
   rendering helpers can be used as they are: `check_held_out` is fixed to
   cycle 12's held-out paths, and `count_candidate`, `verdict_of`,
   `stop_rule` and `select_winner` encode cycle 12's dispositions and rules
   (fact 9).
4. Finding 9 counts memkernel 0-19's `spec.md` as 2 decision sections. One
   of the two is a "Requirements" section whose H2 contains the word
   "decision" (fact 14). The count is right under cycle 10's rule; the
   reviewer should know those pages are requirements, not decisions.

Every other file:line the pitch cites holds at 7aed012: `findings.py` 32,
263-273, 291-297; `conflicts.py` 44-45, 68-77, 80-86, 89-102, 105-117;
`paths.py` 157-168, 347-348, 435; `contract.py` 235-237; `wiki_state.py`
142-146; `nightly.py` 47; `docs/knowledge-contract.md` 403-405;
`eval/duplicates/report.md` 28-32, 90-93, 106-121; `eval/duplicates/README.md`
291-293, 468-494; `eval/similar/report.md` 54-56;
`eval/duplicate_audit/README.md` 116-131, 120-122, 203-211, 224-233;
`eval/duplicate_audit/report.md` 72-77; `audit.py` 196-255, 285, 326, 362,
374, 470, 493, 518; `specs/pitches/121-duplicate-audit/pitch.md` 94-98,
271-274; `specs/wiki-studio-duplicate-audit-121/spec.md` 131-132.

## Departures from the pitch

Each is recorded so the origin-alignment record at approval can cite it.

1. **The sweep pass is its own phase (US6)** between two main-session steps
   (the sweep render and the sample), because the pitch requires the
   grouping commit, the sweep list and the sweep commit in that order and
   sessions cannot run Python (O1).
2. **The sweep list is rendered by `eval/near_copy/sweep.py`** (O6). The
   pitch's S3 names `extract.py` and `sample.py` but no script for the
   sweep list.
3. **The sweep labels live in their own file, `held-out/sweep-labels.json`**
   (O5), so the grouping file is never touched by the sweep commit and the
   recall split by pass is read from which file holds a label.
4. **memkernel's pin is resolved when the extraction runs** (the pitch's
   words), not in US1 as cycle 12 did. The protocol holds the wiki-studio
   pin and memkernel's pin rule; `corpus.json` and `held-out/README.md`
   record memkernel's full hash, and the owner sees it at the label review.
5. **`freeze.json` pins `results/development.json`**, and `audit.py --set
   held-out` runs only the candidate that file selects. So no candidate but
   the selected one can run on the held-out set, mechanically (O8).
6. **The scorer imports cycle 12's generic helpers and writes its own
   held-out check, counting, verdict and stop rule** (fact 9; drift 3).
7. **`audit.py` imports two private names**, `wiki_state._TOKEN_RE` and
   `conflicts._body_lines`, read-only, and refuses to run if the regex
   pattern differs from `protocol.json`'s (O3).
8. **The verdict spellings stay cycle 12's** (`winner`, `no candidate clears
   the bar`, `not testable`) with one candidate on the held-out set, so the
   verdicts compare across cycles 10, 12 and 13.
9. **S5 spans two phases (US9 the scan and switch, US10 the kind)** for
   review size, as cycle 12 planned (O1).
10. **`near_copy_check`'s CLI line and `TOOL_RESULT_KEYS`** are set here
    (O12; fact 8): the trace would otherwise count the new key as unknown.
11. **`tests/conftest.py` pops the new switch** (FR-042), as it pops the
    similar-pages switch since cycle 12.
12. **The `eval/near_copy/` layout line lands in US1** (O15); the pitch's S6
    adds only the `near_copies.py` line, which lands in US11.
13. **The marker-line check on held-out pages** (O9): the scorer applies no
    conflict or related-line skip; US7's test lists any held-out page with a
    marker line, and the replay test names any pair such a line joins.
14. **Both runs end at a pause and both PRs are opened by hand** with
    `pre-pr-check.sh --closes none`, since the driver names the origin issue
    for closure and issue 121 must stay open.
15. **The development stage, selected and winner lines** have fixed
    spellings (`Development stage: go|stop`, `Selected: <candidate>`,
    `Winner: <candidate>|none`) so tests can check them.
16. **The verdict is stop** (spec amendment, 2026-12-05). The development
    stage (evidence PR #171, merged as c95fe32) found almost nothing on cycle
    10's frozen corpus: `jaccard-0.50` 0 flagged, `jaccard-0.30` 1 flagged
    (1 of 5 found, 0 false), `containment-0.80` 0 flagged. The rules are
    precise but miss most of the known near-copies; one of the 5 has an
    empty body (finding 7), so at most 4 were reachable. Trigger 0 fired:
    S3-S6 are cut (US4-US11) and there is no run 2, so `automation.json`
    keeps run 1's settings. The hill charts: S1 and S2 done (the protocol
    froze and was signed off; the scorer ran the development stage and its
    evidence PR merged); S3-S6 cut and left uphill (no cut status). S4
    stays uphill because the binding held-out measurement never ran; the
    evidence PR it names carried the development stage. The pitch's chart
    is copied from this bundle's chart. Two records for the review history:
    FR-009's review-sample sentence was clarified on main in PR #170 (the
    run's branch could not touch `spec.md`); and PR #171's last commit,
    `aba0df3`, is a merge of main into the branch made by "Update branch"
    before the merge, bringing in only PR #170's two lines.

Close target: none. Issue 121 stays open whatever the verdict; no PR, commit
message or artifact names it after a closing keyword, and no other issue is
closed.

## Architecture decisions

- **ADR-1: Protocol, review, scorer, development stage, extraction, grouping,
  sweep list, sweep, sample, review, freeze, run, report.** Each step lands
  before the next can exist; the history audit checks the order.
- **ADR-2: Data is produced by scripts the main session runs** at pauses,
  and CI reruns the results byte for byte.
- **ADR-3: The rule is set arithmetic on word triples.** No index, no FTS5,
  no ranker in the rule; the sweep alone uses cycle 11's ranker, and only to
  choose pairs to label.
- **ADR-4: The kind replays the measurement.** The package scan is tested
  against S4's flagged pairs on the frozen held-out pages.
- **ADR-5: Each phase is true on its own diff;** nothing is versioned.

## Files

| File | Phase | Change |
|---|---|---|
| `eval/near_copy/__init__.py`, `README.md`, `protocol.json` (new) | US1 (pause 1 only for an owner-asked change) | FR-001-FR-012 |
| `tests/test_near_copy_frozen.py` (new) | US1 | FR-013 |
| `CLAUDE.md` | US1, US11 | Layout lines for `eval/near_copy/` and `near_copies.py` |
| `eval/near_copy/audit.py` (new) | US2 | FR-015, FR-016 |
| `tests/test_near_copy_script.py` (new) | US2 | FR-017 |
| `eval/near_copy/results/development.json`, `development-timing.json` (new) | pause 2 (main session) | FR-018, as written |
| `eval/near_copy/report.md` (new) | US3, US8 | FR-019, FR-036 |
| `tests/test_near_copy_development.py` (new) | US3 | FR-020 |
| `eval/near_copy/extract.py`, `sweep.py`, `sample.py` (new) | US4 | FR-022-FR-024 |
| `tests/test_near_copy_extract.py` (new) | US4 | FR-025 |
| `eval/near_copy/held-out/corpus/`, `corpus.json` (new) | pause 4 (main session) | FR-026, as written |
| `eval/near_copy/held-out/labels.json`, `README.md` (new) | US5 | FR-027 |
| `tests/test_near_copy_labels.py` (new) | US5 | FR-028 |
| `eval/near_copy/held-out/sweep.json` (new) | pause 5 (main session) | FR-029, as written |
| `eval/near_copy/held-out/sweep-labels.json` (new), `held-out/README.md` | US6 | FR-030 |
| `tests/test_near_copy_sweep_labels.py` (new) | US6 | FR-031 |
| `eval/near_copy/held-out/review-sample.json` (new) | pause 6 (main session) | FR-032, as written |
| `eval/near_copy/held-out/freeze.json` (new), `held-out/README.md` | US7 | FR-033 |
| `tests/test_near_copy_corpus.py`, `tests/test_near_copy_heldout_frozen.py` (new) | US7 | FR-034 |
| `eval/near_copy/results/held-out.json`, `held-out-timing.json` (new) | pause 7 (main session) | FR-035, as written |
| `tests/test_near_copy_results.py` (new) | US8 | FR-037 |
| `src/wiki_studio/near_copies.py` (new), `conflicts.py` (one docstring sentence) | US9 | FR-040, FR-041 |
| `src/wiki_studio/paths.py`, `tests/conftest.py` | US9 | FR-042 |
| `tests/test_near_copy_scan.py` (new) | US9 | FR-043 |
| `src/wiki_studio/findings.py`, `cli.py`, `api.py` (docstring), `mcp_adapter/trace.py` | US10 | FR-044, FR-045 |
| `tests/test_near_copy_kind.py` (new), `tests/test_findings.py` | US10 | FR-046 |
| `docs/adr/0006-related-line.md` (new), `src/wiki_studio/schema/citation-rules.md`, `docs/knowledge-contract.md`, `README.md`, `docs/patterns.md`, `CHANGELOG.md` | US11 | FR-047-FR-049 |

## Interfaces

```python
# eval/near_copy — run by the main session at pauses, rerun by CI
#   python -m eval.near_copy.audit --set {development,held-out} [--out-dir DIR]
#   python -m eval.near_copy.extract [--wiki-studio PATH] [--memkernel PATH] [--wiki-studio-only] [--out DIR]
#   python -m eval.near_copy.sweep [--out PATH]
#   python -m eval.near_copy.sample [--out PATH]
def page_text(text: str) -> str: ...                                   # FR-003: title, newline, body, heading lines dropped
def triples(text: str) -> frozenset[tuple[str, str, str]]: ...         # FR-003: distinct word triples of page_text
def flagged(
    sets: Mapping[str, frozenset[tuple[str, str, str]]],
    page_types: Mapping[str, str | None],
    candidate: Mapping[str, Any],
) -> list[tuple[str, str, int, int, int]]: ...                          # FR-004: (a, b, s, u, m), a < b, sorted
def development_outcome(results: Mapping[str, Any], protocol: Mapping[str, Any]) -> dict[str, Any]: ...  # FR-006
def bar_and_verdict(counts: Mapping[str, Any], labels: Mapping[frozenset[str], str],
                    entries: Mapping[str, Mapping[str, Any]], protocol: Mapping[str, Any]) -> dict[str, Any]: ...  # FR-007

# src/wiki_studio/near_copies.py (new, US9)
RELATED_MARKER = "[!related]"
COMPARED_PAGE_TYPES = schema.PROMOTABLE_PAGE_TYPES   # O11, owner 2026-12-04: every content type (7)

@dataclass(frozen=True)
class NearCopyPair:
    pages: tuple[str, str]            # sorted
    shared: int
    union: int
    related_line: str

@dataclass(frozen=True)
class NearCopyCheck:
    state: str                        # "ran" | "off"
    pages_compared: int
    def as_dict(self) -> dict[str, Any]: ...
    def summary(self) -> str: ...     # "near-copy check: ..."

def near_copy_scan(paths: WikiPaths) -> tuple[tuple[NearCopyPair, ...], NearCopyCheck]: ...

# src/wiki_studio/paths.py (US9)
ENV_NEAR_COPY_CHECK = "WIKI_STUDIO_NEAR_COPY_CHECK"
# WikiPaths.near_copy_check: bool = True; for_root and resolve gain near_copy_check: bool | None = None
```

`findings --json`, with the kind:

```json
{"findings_version": 1, "counts": {"...": 0, "near-copy": 1}, "pages_checked": 12,
 "findings": [{"kind": "near-copy", "severity": "warning",
               "pages": ["decisions/a.md", "decisions/b.md"],
               "description": "... add this line to decisions/a.md: > [!related] Not a duplicate of [B](b.md)."}],
 "revision_check": {"...": "..."},
 "near_copy_check": {"state": "ran", "pages_compared": 12}}
```

## Phases (one auto-build phase per `## US<n>:` group of tasks.md)

Every phase's gate is the full gate of the spec's Constraints.

| Phase | Scope | Run | FRs | What | Phase tests | Pause after |
|---|---|---|---|---|---|---|
| US1 | S1 | 1 | FR-001-FR-014 | README, protocol.json, frozen test | `test_near_copy_frozen`, `test_duplicates_frozen`, `test_duplicate_audit_frozen` | **yes**: owner review |
| US2 | S2 | 1 | FR-015-FR-018 | audit.py on synthetic inputs | `test_near_copy_script`, `test_near_copy_frozen` | **yes**: development stage run |
| US3 | S2 | 1 | FR-019-FR-021 | report's development section, test, audit | `test_near_copy_development` | **yes**: trigger 0 (`stop` ends run 1) |
| US4 | S3 | 1 | FR-022-FR-026 | extract.py, sweep.py, sample.py | `test_near_copy_extract`, `test_duplicates_extract` | **yes**: extraction run (trigger 1) |
| US5 | S3 | 1 | FR-027-FR-029 | grouping labels by an isolated session | `test_near_copy_labels` | **yes**: sweep render (trigger 2) |
| US6 | S3 | 1 | FR-030-FR-032 | sweep labels by an isolated session | `test_near_copy_sweep_labels` | **yes**: sample, owner review (trigger 3) |
| US7 | S3 | 1 | FR-033-FR-035 | freeze.json, corpus section, tests | `test_near_copy_corpus`, `test_near_copy_heldout_frozen` | **yes**: held-out run |
| US8 | S4 | 1 | FR-036-FR-039 | report's held-out section, results test, audit | `test_near_copy_results` | **yes**: run 1 ends; evidence PR by hand |
| US9 | S5 | 2 | FR-040-FR-043 | near_copies.py, related line, switch | `test_near_copy_scan`, `test_conflict_callouts`, `test_paths`, `test_package_boundaries` | no |
| US10 | S5 | 2 | FR-044-FR-046 | the kind, `near_copy_check`, surfaces, time bound | `test_near_copy_kind`, `test_findings`, `test_mcp_adapter`, `test_info_contract` | **yes**: trigger 5 |
| US11 | S6 | 2 | FR-047-FR-050 | ADR-0006, docs, CHANGELOG, invariant audit | `test_quickstart`, FR-050's audit | **yes**: run 2 ends; build PR by hand |

## Runs, pauses and script runs (the lessons of cycles 09-12, built in)

1. **Sessions cannot run Python.** No driver phase runs `audit.py`,
   `extract.py`, `sweep.py` or `sample.py` to produce committed data. The
   development stage (pause 2), the extraction (pause 4), the sweep list
   (pause 5), the sample (pause 6) and the held-out run (pause 7) are
   main-session steps, each committed as its own commit. Hashes a phase
   records come from a shell `shasum -a 256`, and the driver's gate is the
   frozen tests' first run. Sessions may run read-only git.
2. **The driver cannot open a PR that closes nothing**: it falls back to
   `plan.md`'s origin issue. Run 1 ends at the milestone after US8 (or after
   US3 with `stop`) and is never resumed; run 2 ends after US11 and is never
   resumed. Each PR is opened by hand after
   `../code-copilot-team/scripts/pre-pr-check.sh --closes none --title
   <title> --body-file <file> --base main`, and `gh pr view <n> --json
   closingIssuesReferences` must list nothing. If the driver opens a PR
   anyway (as PR #156 in cycle 12), the owner closes it unmerged.
3. **`--resume` does not remember `--start-phase`.** Run 1 starts at phase
   1, so every run-1 resume is a plain `--resume`. Run 2 exists only with a
   winner and is a fresh run: run 1's ledger
   (`.cct/auto-build/wiki-studio-near-copy-121/`) is moved aside first, run
   2 starts with `--start-phase 9`, and **every run-2 resume is `--resume
   --start-phase 9`**, never a plain `--resume`, which would rebuild steps
   1-8 on the run-2 branch.
4. **The owner's shell sets `CCT_REVIEW_DIFF_MAX_LINES=4000`**, which
   overrides `review.diff_max_lines`. Every start and resume begins with
   `env -u CCT_REVIEW_DIFF_MAX_LINES CCT_PROJECT_DIR=$PWD`, and
   `automation.json` carries `review.diff_max_lines: 6000`. Size estimate:
   US1 about 600 lines, US2 about 1000, US3 about 300, US4 about 900, US5
   about 2500 (labels), US6 about 1000, US7 about 500, US8 about 400; the
   main-session commits (development results about 600, the corpus about 300
   pages, the sweep list about 1000 pairs, held-out results about 300) are
   reviewed in the PR. Run 2: US9 about 800, US10 about 900, US11 about 300.
5. **The hill chart.** The driver moves only a `hill.json` in the spec
   directory, so this bundle carries
   `specs/wiki-studio-near-copy-121/hill.json`, a copy of the pitch's chart
   with the same scope ids (S1-S6, the `(S<n>)` tokens of the `tasks.md`
   headings), all uphill. The driver moves and commits it each phase. The
   pitch's chart under `specs/pitches/` stays the pitch's record: the build
   session copies the scope statuses into it by hand at each spec amendment
   and at cycle close, so the two never disagree in a merged PR. The chart
   has no cut status: a cut scope stays uphill and the amendment says so.
6. **Wall time lives in the timing files**, checked for keys only; the
   results files are reproduced byte for byte.
7. **A flaw found after a run is post hoc** (FR-011): never a change to the
   protocol, a label or a verdict line. It is computed by its own script,
   `post_hoc.py`, never by a change to `audit.py`, whose bytes both results
   files record. It goes only into `results/post-hoc.json`; the two results
   files are never edited after their run.
8. **Trust nothing the driver reports without a check.** Before trusting
   `landed`, re-run the gate on the branch head and check no phase was
   bypassed without its record; after a run, confirm with `gh pr list` that
   no PR was opened or updated by the driver.

## Owner-run steps

1. **Before run 1**: answer O1-O15; approve this bundle; in the approval PR
   write run 1's `automation.json` and the origin-alignment record
   (`CCT_SPECS_DIR=$PWD/specs ../code-copilot-team/scripts/check-origin-alignment.sh wiki-studio-near-copy-121`).
2. **Pause after US1**: review the README and `protocol.json` (FR-014's
   list); any change by one commit with the frozen test's constants;
   `approved-by:` yourself; resume: `env -u CCT_REVIEW_DIFF_MAX_LINES
   CCT_PROJECT_DIR=$PWD ../code-copilot-team/scripts/auto-build-loop.sh
   wiki-studio-near-copy-121 --resume`.
3. **Pause after US2**: run `python -m eval.near_copy.audit --set
   development` once; commit both results files as written, as their own
   commit; read `stop_rule.outcome` and `selected`; resume with the plain
   `--resume`.
4. **Pause after US3**: with `stop`, do not resume: open the evidence PR by
   hand (FR-038), then the amendment (trigger 0; no run 2). With `go`,
   resume with the plain `--resume`.
5. **Pause after US4**: end of week 1, take trigger 1 if needed
   (`--wiki-studio-only`); run `python -m eval.near_copy.extract` once;
   commit `held-out/corpus/` and `held-out/corpus.json` as written; check
   `git -C ../memkernel status --porcelain` is unchanged; resume with the
   plain `--resume`.
6. **Pause after US5**: middle of week 2, take trigger 2 if the sweep cannot
   start in time (then render nothing); otherwise run `python -m
   eval.near_copy.sweep` once and commit `held-out/sweep.json` as written;
   resume with the plain `--resume`.
7. **Pause after US6**: run `python -m eval.near_copy.sample` once and
   commit `review-sample.json` before any label change; review every true,
   neutral and `companion` label in both files, every cross pair and the 20
   sampled pairs; commit any change with the counts; end of week 2, take
   trigger 3 if needed; resume with the plain `--resume`.
8. **Pause after US7**: run `python -m eval.near_copy.audit --set held-out`
   once; commit both results files as written; resume with the plain
   `--resume`.
9. **Pause after US8**: do not resume run 1. `pre-pr-check.sh --closes
   none`; open the evidence PR by hand; confirm `closingIssuesReferences` is
   empty; send it to external review; add the `reviewed` label after the
   review of its head; merge with a merge commit. Then the amendment:
   FR-039's slot, the triggers that fired, the winner, run 2's
   `automation.json` (only with a winner), re-approval. Copy the driver's
   chart (this bundle's `hill.json`) into the pitch's chart by hand.
10. **Run 2** (only with a winner): move run 1's ledger aside; start fresh
    on a new branch from `main` with `env -u CCT_REVIEW_DIFF_MAX_LINES
    CCT_PROJECT_DIR=$PWD ../code-copilot-team/scripts/auto-build-loop.sh
    wiki-studio-near-copy-121 --start-phase 9`. After US10, check trigger 5
    (the time-bound test and the hill), then resume with `… --resume
    --start-phase 9` or cut. After US11, do not resume: re-run the gate on
    the branch head before trusting `landed`, check no phase was bypassed
    without its record, open the build PR by hand with `pre-pr-check.sh
    --closes none`, confirm it is open with `gh pr view`; review and label.
11. **After the merge**: issue 121's fate is the owner's, by hand. Any
    release only on the owner's explicit word, outside the runs.

## Unattended run

The owner writes the configurations at approval. This plan assumes cycle 12's
shape (profile `pr`, the DeepSeek correctness reviewer gating, max 3 rounds per
phase, two fix sessions per phase, the gate of the spec's Constraints,
`merge.enabled: false`, `merge.method: "merge"`), with:

- **Run 1**: branch `feature/wiki-studio-near-copy-121-evidence` from `main`
  after this bundle's approval merges; `milestone_every: 0`, `max_phases: 8`
  (the `<!-- milestone -->` markers pause after every phase US1-US8);
  `build.max_turns: 120`; `review.diff_max_lines: 6000`; no `pr.closes`;
  started with `env -u CCT_REVIEW_DIFF_MAX_LINES CCT_PROJECT_DIR=$PWD
  ../code-copilot-team/scripts/auto-build-loop.sh wiki-studio-near-copy-121`,
  resumed with the same prefix and a plain `--resume`.
- **Run 2** (written by the amendment, only with a winner): branch
  `feature/wiki-studio-near-copy-121` from `main`; started fresh with
  `--start-phase 9`; `max_phases: 11`; markers pause after US10 and US11;
  every resume `--resume --start-phase 9`; no `pr.closes`;
  `review.diff_max_lines: 6000`.

## Test strategy

- **Protocol pinned** (US1): sha256 of the README and `protocol.json`, the
  development inputs, the candidates and their floors, w, the guard, the
  token pattern, the bar, the testability rules and the stop rule; the
  history audits of US3 and US8.
- **Scorer by construction** (US2): the text rule, tokens, triples, each
  candidate at its exact edge, the guard, neutral pairs apart, the stop and
  selection rules, both testability rules and the bar at their edges,
  refusals, determinism, no writes outside `--out-dir`.
- **Reproduction** (US3, US8): both results files rerun byte for byte; one
  stage line, one selected line and one winner line equal to the files'.
- **Held-out set pinned** (US4-US7): extraction through cycle 10's own
  functions; the sweep list's shape; both label files' structure and
  coverage of the sweep list; corpus and freeze hashes; testability counts
  recomputed.
- **Replay** (US9): the package scan gives S4's flagged pairs, with s, u and
  m, on the frozen held-out pages; the inverted-index count equals a
  pairwise count.
- **Behaviour and neighbours** (US9, US10): both constructors and the switch
  values; the related line round trip; skips; scope; nothing written; the
  time bound; `lint --health --strict`, review state, `approve`, `find` and
  `nightly` unchanged.
- **Shown commands** (US3, US8, US11): every `python -m eval.near_copy.…`
  line parses; changed docs lines get `--help` or a parse.
- **Regression**: coverage at or above 92 percent; existing tests edited only
  where a fixture now yields the new kind or keys.

## Risks

- **No candidate passes the development stage.** Finding 7 caps the stage at
  4 of 5, and two of the five pairs are paraphrases a word-overlap rule is
  likely to miss, so the stage needs 3 of the remaining 3 near-copies with
  few false pairs. Mitigation: none in the rule; trigger 0 ends the bet in
  week 1, before 6-8 hours of labelling, with the evidence published.
- **Too few near-copies, or too many restatements.** About 300 pages may
  hold fewer than 8 `redundant` pairs (cycle 10's 299 held 5), or fewer
  than 2 that are not restatements. Mitigation: both are stated `not
  testable` outcomes; pitch decisions join the base because pitches and
  specs restate decisions.
- **The sweep favours word overlap.** Its ranker is bm25, so sweep-found
  pairs share words and favour any shingle rule. Mitigation: two commits,
  recall reported per pass, unlisted pairs false.
- **A heavy owner review.** True, neutral and `companion` labels across two
  files and two passes may run to dozens. Mitigation: the labelling notes
  group them by question; trigger 3 freezes as reviewed.
- **Requirements extracted as decisions** (fact 14). Mitigation: the rule is
  not tuned; each page records its `section_heading`, the held-out README
  names those sections with their page counts, and the report and the
  documents say the measured pages are what cycle 10's rule takes as
  decisions, with that count.
- **The labeller learns the rule.** The README publishes the candidates.
  Mitigation: the pitch accepts this (the rules are not blinded); labels are
  by content; the labeller never sees flags, results or scores, and the
  history audit checks both labelling commits.
- **Short pages are easily contained.** Mitigation: the guard is frozen;
  pages too short are counted; no length floor is added after a run.
- **The time bound.** Pairwise comparison grows with the square of the
  pages of one type. Mitigation: the inverted index, proven identical by
  the replay; the scorer's synthetic pass is an early sign; trigger 5 cuts
  the kind.
- **The driver opens a PR at the end of a run.** Mitigation: milestones on
  the last phase, never resuming it; any such PR is closed unmerged.
- **A third review round on one PR or phase.** Escalation to the owner, per
  the pitch's circuit breaker.

## Success criteria

1. The evidence PR publishes the protocol, the scorer, the development
   stage, and (with `go`) the held-out set, the binding run of the selected
   candidate and exactly one winner line, whatever they show; it changes only
   FR-038's allowed paths and nothing under `src/`; the history shows the
   order protocol, scorer, development stage, extraction, grouping, sweep
   list, sweep, sample, freeze, run.
2. Every committed results file was produced by the main session at a pause
   and CI reproduces it byte for byte.
3. With a winner, `findings` reports `near-copy` exactly as the frozen winner
   flags pairs, silenced by the related line, within 10 s on 500 pages,
   writing nothing; `WIKI_STUDIO_NEAR_COPY_CHECK=off` turns it off in both
   constructors.
4. No new exit code, frontmatter key, manifest key, page type, capability,
   MCP tool or dependency; `findings_version` 1; gate green at 92 percent;
   no version bump, CHANGELOG version section or tag; issue 121 open.

## Open items for the spec review

Draft defaults; the spec is written on them. None reopens D1-D3, the
protocol clarifications or the review revisions in the pitch.

**The owner's answers (2026-12-04, main session).** O9, O10 and the twelve
others (O1-O8, O12-O15) on their defaults. O11 on the alternative: every
content type is compared (below).

1. **O1 — The phase structure.** Default: run 1 has eight phases, each
   ending at a pause: US1 protocol, US2 scorer, US3 development stage
   recorded, US4 extraction/sweep/sample code, US5 grouping pass, US6 sweep
   pass, US7 freeze, US8 measurement. Run 2 (only with a winner) is US9
   scan and switch, US10 kind, US11 documents. Alternative: S5 in one phase
   (one review fewer, a diff of about 1700 lines).
2. **O2 — What a heading line is.** Default: an ATX heading (at most three
   spaces, one to six `#`, then a space, a tab or the end of the line),
   fenced code not tracked, so a `# comment` line inside a code fence is
   dropped too. Alternative: drop heading lines outside fenced code only,
   with the prose scanner's fence rules (exact for code, more to replicate).
3. **O3 — Two private names in the scorer.** Default: `audit.py` imports
   `wiki_state._TOKEN_RE` and `conflicts._body_lines` read-only, and refuses
   to run if the regex pattern differs from `protocol.json`'s. Alternative:
   restate both in `audit.py` and let the replay test prove the kind agrees.
4. **O4 — Imported modules pinned as development inputs.** Default:
   `development.inputs` pins `eval/duplicate_audit/audit.py` and
   `eval/similar/rank.py` besides cycle 10's corpus and labels, so a change
   to an imported helper stops the run. Alternative: pin cycle 10's files
   only (cycle 12's frozen test pins only its README and protocol, not its
   `audit.py`).
5. **O5 — Where the sweep labels go.** Default: a separate
   `held-out/sweep-labels.json`; `labels.json` keeps cycle 10's format and
   is not touched by the sweep commit. Alternative: one `labels.json` whose
   entries carry a `pass` field (`grouping` or `sweep`), with sweep entries
   allowed outside groups.
6. **O6 — The sweep script and its list.** Default: `eval/near_copy/sweep.py`,
   written in US4 and run once at the pause after US5; one index over the
   whole held-out set (so a sweep pair may cross repositories); `sweep.json`
   lists every distinct unordered pair, sorted, with no rank, plus the
   hashes of `corpus.json` and `labels.json`. Alternative: a `--sweep` mode
   of `extract.py`; or a list of only the pairs the grouping pass did not
   label.
7. **O7 — When the review sample is drawn.** Default: once, after the last
   labelling commit (the sweep pass, or the grouping pass if trigger 2
   dropped the sweep), from within-family pairs labelled false in either label file,
   before any owner change; 16 wiki-studio and 4 memkernel. Alternative:
   draw from the grouping pass alone, right after its commit.
8. **O8 — How "only the selected candidate" is enforced.** Default:
   `freeze.json` pins `results/development.json`; `audit.py --set held-out`
   reads the selected candidate from it and runs only that one. Alternative:
   name the selected candidate in `freeze.json` by hand and pin nothing
   more.
9. **O9 — Marker lines inside measured pages.** The kind skips pairs joined
   by a conflict callout or a related line; the scorer has no such skip.
   Default: the scorer applies no skip; US7's test counts and lists any
   held-out page with a marker line (expected none); the replay test
   expects S4's pairs less any pair such a line joins, named in the test.
   Alternative: the scorer applies the same skip on the title-slug layout.
10. **O10 — Where `near-copy` sits in `FINDING_KINDS`.** Default: right after
    the conflict kinds, as the pitch's S5 says, which moves the two revision
    kinds one place in the listed order (consumers read kinds by name).
    Alternative: last, so no kind moves (cycle 12 O9).
11. **O11 — Which page types the kind compares.** The pitch says "every
    content page type compared". Draft default: cycle 10 D10's five, as
    cycle 12 read the same words: concept, workflow, incident, playbook,
    decision. **Decided (owner, 2026-12-04): every content type**, the
    pitch's words read literally: `schema.PROMOTABLE_PAGE_TYPES`, the seven
    promotable types (the five plus glossary and open-question; never
    index, log or overview), imported rather than restated. Pairs are still
    of the same type. Only the held-out pages are measured: the sections cycle 10's
    rule takes as decisions, some of them requirement items (fact 14). So
    for the other six types the documents (US11) say the kind runs but was
    not measured, and they give the requirement-item count.
12. **O12 — `near_copy_check` and its CLI line.** The pitch says "ran | off,
    pages compared". Default: `{"state": "ran" | "off", "pages_compared":
    <int>}`, counting the pages read that carry at least one triple; the CLI
    prints `near-copy check: ran (<n> pages compared)` or `near-copy check:
    off` after the revision check line; `TOOL_RESULT_KEYS` gains the key;
    `nightly.py` unchanged. Alternative: count every non-superseded page
    read, and add `pages_too_short`.
13. **O13 — The description and the related line's title.** Default: cycle
    12 FR-044's wording and title rule (the second page's title with `[` and
    `]` removed, its file stem when it has none, the link by
    `posixpath.relpath`), with shared and union triple counts in place of
    ranks. Alternative: the second page's path as the link text.
14. **O14 — How the time bound is measured.** Default: one `findings` run
    with the switch on minus one with it off, on the synthetic wiki, on the
    CI runner, at most 10 s (cycle 12 O12). Alternative: time the scan
    function alone.
15. **O15 — The study's layout line.** The pitch's S6 names "CLAUDE.md's
    layout line" and is cut without a pass. Default: the `eval/near_copy/`
    line lands in US1 (as cycle 12 FR-001), and the `near_copies.py` line in
    US11. Alternative: both in US11, so no layout line lands without a pass.
