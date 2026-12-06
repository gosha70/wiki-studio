---
pitch_id: 121-near-copy-audit
title: "A near-copy audit in findings: flag two same-type pages already in the wiki whose full text shares most of its word triples (shingle Jaccard or containment above a frozen floor), as a model-free warning that never blocks and is silenced per pair by a related line; near-copies only, measured first, with the rule and the bar frozen before any score, on a fresh held-out labelled set"
appetite: 4w
bet_status: shipped
cycle: "13"
circuit_breaker: "A development stage comes first: after S1 is reviewed, the three candidates run once on cycle 10's frozen corpus, and unless one candidate finds at least 3 of its 5 redundant pairs with false pairs not above the pairs it finds (D3), the bet stops before S3 with the result recorded. Core is S1 (the protocol, reviewed by the owner before any score exists), S2 (the scorer and the development stage), S3 (the held-out set: extracted verbatim at pinned commits, labelled in two passes before any candidate output exists for it (no candidate flag, result or score is seen until the labels freeze), reviewed by the owner and frozen) and S4 (the measurement on the held-out set, binding, published whatever it shows as an evidence PR opened by hand). S5 (the near-copy kind and its switch) and S6 (ADR-0006 and the documents) are built only if the candidate selected from the development results clears the bar frozen in S1 on the held-out set. Cut order, first to last, each with its trigger: (0) after the development stage, if it says stop: S3-S6 are cut, the cycle ends early, issue 121 stays open; (1) end of week 1, if S3's extraction has not landed: the held-out base narrows to wiki-studio's own spec and pitch decisions, and memkernel's three directories are dropped; (2) middle of week 2, if the sweep pass has not started: it is dropped, the labels are the grouping pass alone, and the report says so; (3) end of week 2, if the freeze has not landed: the labels freeze as reviewed by then, and with fewer than 8 redundant pairs, or fewer than 2 that are not restatements, the verdict is not testable; (4) start of week 3, if the selected candidate does not clear the bar, the verdict is not testable, or S4 has not run: S5-S6 are cut, the cycle ends early, and issue 121 stays open with four measurements as its evidence; (5) middle of week 4, if S5 is not downhill or the frozen rule misses the 10 s time bound: S5-S6 are cut, and the kind becomes a follow-up bet that starts from the frozen winner. End of week 4: what has merged waits under [Unreleased]. Never, to save time: compute a score on the frozen corpus or the held-out set before S1's protocol is reviewed; run a candidate on the held-out set before its labels are frozen; run any candidate but the selected one on the held-out set, or choose the candidate from held-out results; change w, the text rule, a floor, the guard, the bar or the stop rule after a run, or count a second reading toward the verdict; make the scan faster with a rule that gives different pairs; edit the frozen files of eval/duplicates, eval/similar, eval/patterns or eval/duplicate_audit; let the kind block promote or approve, join lint --health, or change an exit code; put a model on any path from findings, approve or review_state; write from findings; bump findings_version; add a frontmatter key, a manifest key, a page type, an exit code, a runtime dependency or an MCP tool; ship the kind without ADR-0006; quote closing-keyword text anywhere; weaken or skip a test."
shaped_by: "pitch-shaper (Claude Code) for gosha70"
shaped_date: 2026-12-03
---

<!-- Shape-Up pitch. Origin: https://github.com/gosha70/wiki-studio/issues/121 (open). The owner's call on 2026-12-03: try a near-copy audit by word shingles, scoped to the redundant disposition, over (a) a score floor on cycle 12's mutual-rank ranker and (b) closing the issue. The owner's preferred shape for a finding is in the issue body (2026-11-19). Evidence: eval/duplicates/report.md (cycle 10), eval/similar/report.md (cycle 11), eval/duplicate_audit/report.md (cycle 12), specs/retros/cooldown-after-12.md. Template: specs/pitches/121-duplicate-audit/pitch.md. -->

# Pitch: A near-copy audit in findings

## Problem

Issue 121 asks for a way to tell a curator that two pages in a wiki record
the same thing. Cycle 11 shipped the writing-time half: `propose` lists the 5
most similar pages of the same type for each new page. Nothing reports the
pairs already in the wiki. Copies still appear over time: two sessions ingest
overlapping sources, a hint is ignored, a pitch decision is ingested beside
the spec decision that restates it.

Two after-the-fact rules have failed so far. Cycle 10's word overlap of title
and first paragraph found 3 of 8 true pairs (the bar was 6). Cycle 12's
mutual rank flagged too much: mutual top-1 flagged 51 pairs on 299 pages, 4
true and 47 false, and stopped at its development stage. A finding shows on
every run, so a rule that is wrong more often than right teaches curators to
ignore it.

The owner's next attempt is narrower: report only **near-copies**, two pages
whose full text overlaps heavily. Supersessions (a later ruling replacing an
earlier one) are not targeted and not scored as true. The evidence so far:
cycle 10's after-the-fact rule found none of the 3 `supersedes` pairs
(`eval/duplicates/report.md` 28-32); cycle 11's writing-time hint found the
partner in 1 of its 3 `supersedes` tries (`eval/similar/report.md` 54-56); cycle
12's after-the-fact mutual top-3 and top-5 each flagged 1 of the 3, among 164
and 278 false pairs, and mutual top-1 none
(`eval/duplicate_audit/results/development.json`). No after-the-fact rule has
found supersessions at a usable false-alarm rate.

## Findings from the code and the evidence

wiki-studio read at main `2f78a10` on 2026-12-03. No candidate score was
computed by the shaper, with one exception disclosed in finding 7.

1. **`findings` reads only.** It takes no backend, no lock and writes
   nothing (`src/wiki_studio/findings.py` 32, 263-273). A shingle scan needs
   no index, no FTS5 and no search cache: it reads page text and compares
   sets in memory. So the cycle 12 problem of the hint refreshing the on-disk
   cache does not arise.
2. **The silence line has a ready parser.** `conflicts.py` finds marker lines
   (`CONFLICT_MARKER_RE`, 44-45), reads the body after the frontmatter
   (`_body_lines`, 68-77), takes the first `.md` link (`_marker_target`,
   80-86) and resolves it from the page's directory (`_resolve_target`,
   89-102). It reads the default review set and skips superseded pages
   (105-117). A `[!related]` marker fits the same helpers. `docs/adr/` holds
   ADR-0001 to ADR-0005, so the related line takes ADR-0006.
3. **New kinds are additive.** "Kinds may be added within
   `findings_version: 1`" (`docs/knowledge-contract.md` 403-405).
4. **The switch has a ready reader.** `_read_switch` (`src/wiki_studio/paths.py`
   157-168) reads an on/off variable; since cycle 12 both `for_root`
   (347-348) and `resolve` (435) call it, and a bad value raises. A per-wiki
   manifest setting is not an option without a contract change: the manifest
   reader rejects any unknown policy key (`src/wiki_studio/contract.py`
   235-237). So "silence the kind for a wiki" is an environment variable, as
   cycle 12's approved pitch shaped it (`specs/pitches/121-duplicate-audit/pitch.md`
   271-274).
5. **The tokeniser.** `wiki_state._TOKEN_RE` (`src/wiki_studio/wiki_state.py`
   42) gives lowercase alphanumeric tokens with hyphens. `_tokenise` (142-146)
   returns a set and drops stop words, so word order is lost; shingles need
   the token list, so the scan uses the regex directly.
6. **The development corpus, near-copies only.** Cycle 10's frozen labels
   hold 8 true pairs: 5 `redundant`, 3 `supersedes`
   (`eval/duplicates/report.md` 28-32). All 5 `redundant` pairs have both
   pages in one spec directory (report 106-116: three `effective-endpoint`
   plan and spec pairs, `context-limit` plan 07 and 08, `shadow` plan 07 and
   11). So all 5 are restatements under cycle 12's rule (a)
   (`eval/duplicate_audit/README.md` 120-122). Two of the five share few
   words: under title and first paragraph they share 4 of 74 and 8 of 92
   tokens (report 110, 114, 117-121). They are paraphrases, and a word-overlap
   rule is likely to miss them. These pairs have been read by four cycles now;
   they are development data and never decide a pass.
7. **Short pages, and one hand count.** Two of the true pages have an empty
   `## Decision` section; their text is the title alone
   (`eval/duplicates/README.md` 468-494). So the text the scan reads must
   include the title. Every extracted page carries a `## Decision` heading
   (README 291-293), so heading lines are dropped, or every pair would share
   that boilerplate. Page length on the corpus (shaper, counting each page
   alone): median 66 words, one page in ten under 17 words. **Disclosed:**
   while checking the page form, the shaper counted by hand the word triples
   of that empty-body pair's two published titles: they share 3 of 12, so
   every default candidate in D1 misses that pair. No other pair was scored.
   This count set no parameter; it means the development stage can find at
   most 4 of 5, and the reviewer should know it.
8. **What cycle 12 already built.** `eval/duplicate_audit/audit.py` has the
   frozen-input checks (196-255), the label map (`pair_labels`, 326), the
   restatement rule (`is_restatement`, 362), pair scope (374), the bar
   (`bar_conditions`, 470), the verdict (493), the synthetic wiki
   (`synthetic_pages`, 518) and each page's ranked list under the shipped
   hint rule (`page_lists`, 285). `tests/test_duplicate_audit_frozen.py` is
   the protocol-freezing pattern. The new study imports these read-only and
   never edits them.
9. **Held-out sources, checked read-only on 2026-12-03, counted by heading
   only.** wiki-studio at `2f78a10`: 20 spec directories and 12 pitches; 32
   of their `plan.md`, `spec.md` and `pitch.md` files hold an H2 naming a
   decision. No study has scored them; cycle 12 planned them as its held-out
   base but never extracted them (`eval/duplicate_audit/report.md` 72-77).
   memkernel, local `main` at `856aa99` (2026-12-02, equal to
   `origin/main`): the two directories cycle 12 named,
   `memkernel-0-17-supersede-and-canonical-hash` and
   `memkernel-0-18-imported-page-collapse`, plus
   `memkernel-0-19-experience-library`, added after cycle 12's pin
   `5984ee7`. Their H2 decision sections: 0-17 spec 1; 0-18 spec 2; 0-19
   plan 1 and spec 2. code-copilot-team: the only spec directories added
   since cycle 10's pin `fd05256` are the three session-analytics ones cycle
   12 excluded (`specs/pitches/121-duplicate-audit/pitch.md` 94-98), so it
   contributes none.

## Appetite

**4w**, as the owner chose for cycle 12's identical shape (cycle 12 D1). Work
content for an LLM executor is about 16-22.5 hours; the core (S1-S4) is about
11.5-16 hours plus two owner reviews. The wall-clock goes to the gates: the
protocol reviewed before any score, the labels reviewed before any candidate
touches them, the evidence PR reviewed, then the build. The development stage
can end the bet in week 1.

| Scope | Estimate |
|-------|----------|
| S1 The protocol, frozen before any score | 1.5-2h (plus the owner's review) |
| S2 The scorer and the development stage | 2-3h |
| S3 The held-out set: extracted, labelled in two passes, frozen | 6-8h (plus the owner's review) |
| S4 The measurement and the evidence PR | 2-3h |
| S5 The `near-copy` kind and its switch (only with a pass) | 3-4h |
| S6 ADR-0006 and the documents (only with a pass) | 1.5-2.5h |

Planned order: week 1, S1, the owner's review, S2 and the development stage
at a main-session pause, then S3's extraction only with `go`; week 2, the
grouping pass, the sweep pass, the owner's review, the freeze; start of week
3, S4's run at a pause and the evidence PR opened by hand, the spec amendment
records the verdict; weeks 3-4, S5 and S6 with a pass.

Lessons carried from cycles 09-12: auto-build sessions cannot run Python, so
extraction, the sweep list and scoring are main-session steps at pauses; the
evidence PR is opened by hand and names "issue 121"; anything found after a
run goes into a "Post hoc (not binding)" section and never moves the bar.

## Solution shape

Two parts, as in cycles 10 to 12: a measurement under `eval/near_copy/` that
decides (an underscore, so it is a Python package; cycle 12 plan O1,
`specs/wiki-studio-duplicate-audit-121/spec.md` 131-132), then, only with a
pass, a read-only kind that implements the winner exactly.

```
findings (CLI, library, MCP, nightly)
  -> the existing kinds, unchanged
  -> near-copy (S5), unless WIKI_STUDIO_NEAR_COPY_CHECK=off
       pages  = the default review set, superseded pages skipped (as the conflict scan)
       text   = frontmatter title + newline + body after the frontmatter,
                Markdown heading lines dropped
       tokens = wiki_state._TOKEN_RE over the lowercased text, in order
       set    = the distinct word triples (w = 3) of each page, built once
       flag   = {A, B}, same page_type, when shared >= 3 and the winner's
                floor holds (D1)
       skip   = a pair joined by a conflict callout or a related line, either side
       report = one warning per pair: both pages, shared and union triple
                counts, then the exact related line to paste
  -> near_copy_check object: ran | off, pages compared
```

**The candidates (D1), frozen in S1 before any score.** One text rule and
one shingle size, three floors:

| Candidate | Flag when (integers: s shared, u union, m smaller set) |
|---|---|
| `jaccard-0.50` | `2 * s >= u` |
| `jaccard-0.30` | `10 * s >= 3 * u` |
| `containment-0.80` | `5 * s >= 4 * m` |

Every candidate also needs `s >= 3`: one or two shared triples are an
accident, and a two-triple page would otherwise be "contained" in any page
that quotes it. A page with fewer than 3 tokens has no triple and is never
compared; the report counts such pages.

**Selection, frozen from the development stage alone.** Among the candidates
that satisfy D3 on the development set, the selected candidate is the one
that finds the most of the 5 `redundant` pairs; then the one with the fewest
false pairs; then the first in the table above. The development results name
it before any held-out page is extracted. Only the selected candidate is ever
run on the held-out set: the other two are never scored on it, so no
candidate is chosen because it passed there. The held-out result of the
selected candidate alone decides the verdict.

**What the development stage can and cannot show.** w, the text rule, the
three floors and the `s >= 3` guard are development choices, made with some
knowledge of the development data: the cycle 10 report publishes these pairs'
overlaps, and finding 7's hand count is recorded as development leakage, not
hidden. The development stage therefore only selects a candidate and can stop
the bet; its counts are not evidence that the rule generalises. Only the
held-out result can authorise S5-S6.

**Dispositions under a near-copy scope.** True: `redundant`. Neutral,
excluded from both true and false and reported apart: `supersedes` and
`conflicting`. A flagged supersession or conflict is worth a curator's read,
so it should not count as a false alarm; it is out of scope, so it should not
count as a find either. False: `companion`, `distinct-by-precondition`,
`unrelated`, and every unlisted pair.

**The development stage (D3), before any held-out page is extracted.** The
three candidates run once on cycle 10's frozen corpus and labels (read-only),
where n is the 5 `redundant` pairs. The stage says `go` only if at least one
candidate finds at least 3 of the 5 with its false pairs not above the pairs
it finds; otherwise the bet stops. With `go`, it also names the selected
candidate (above). 3 of 5 is what cycle 10's rule already
found on these near-copies (the three `effective-endpoint` pairs, report
90-93), so a new rule must at least match it. "False not above found" alone,
cycle 12's rule, is passed by a candidate that flags nothing. Finding 7
caps the stage at 4 of 5. Its counts never decide a pass.

**The held-out set.** Extracted verbatim by cycle 10's rule through
`eval/duplicates/extract.py`'s own functions, imported read-only, as cycle
12 specified it (`eval/duplicate_audit/README.md` 224-233). Base: every
wiki-studio `specs/<name>/plan.md`, `spec.md` and `specs/pitches/<id>/pitch.md`
at `main` after this pitch merges and before the spec bundle exists (cycle
12's pin rule, README 203-211); and memkernel's three directories of finding
9 at the commit its local `main` points to when S3 runs. Each page records
`source_kind` and `origin_issue`, so the restatement rule can apply. Pins
resolved with read-only git; nothing fetched, nothing written to another
repository.

**Labelling blind to every candidate's output, in two passes.** Blinded
until the labels freeze: every candidate's flags, results and scores; no
candidate runs on a held-out page before the freeze. Not blinded: the
candidate rules themselves, which the owner decided (D1) and which S1
publishes, and the owner, who reviews the labels. The hard part is
choosing which pairs to read without the rule. Random same-type pairs cannot
do it: cycle 10 had 5 near-copies among 44,551 pairs (report 28-32), so a
random sample finds none. So, as the owner suggested:

1. **Grouping pass** (cycle 10's labelling, unchanged): one session reads
   every page of a repository, groups pages that answer the same question,
   gives each in-group pair one of the six dispositions with a one-line
   reason, and lists cross-repository pairs from one summary pass. Committed.
2. **Sweep pass**, after the grouping commit: for every page, the 5 pages of
   its type that the shipped hint rule ranks first (cycle 12's `page_lists`,
   the page removed from the index for its own query). The main session
   renders the list of pairs, without ranks or scores, to
   `held-out/sweep.json`. The labeller reads every listed pair not yet
   labelled and labels it. Committed separately.

The labeller never opens `eval/near_copy/audit.py`, any `results/` directory
under `eval/`, or any report, and runs no script. The sweep ranker is
cycle 11's bm25 rule, not a shingle rule; it does favour word overlap, so the
report gives recall split by the pass that found each true pair. The owner
reviews every true, neutral and `companion` label, every listed cross pair,
and 20 seeded false pairs (16 wiki-studio, 4 memkernel, seed 121, cycle 12's
sample rule). Then the freeze, pinned by a test.

**The bar (D2), on the held-out set only.** All four of cycle 12's
conditions, with true meaning `redundant`: (1) at least 8 `redundant` pairs,
else "not testable"; (2) at least three quarters found, `4 * found >= 3 * n`;
(3) false pairs not above true pairs found; (4) at least 2 found pairs that
are not restatements under cycle 12's rules (a) same spec directory, (b) a
pitch and its own spec bundle, (c) two pitches
(`eval/duplicate_audit/README.md` 116-131).

**Two testability rules, checked on the frozen labels before any score.**
The verdict is "not testable", never a failure, if the frozen held-out labels
hold (a) fewer than 8 `redundant` pairs, or (b) fewer than 2 `redundant`
pairs that are not restatements under rules (a)-(c). Without (b), a scorer
could fail condition 4 on a set where no scorer could meet it. Condition 4
belongs to the held-out test alone: the development set's 5 `redundant` pairs
are all one spec folder's restatements, and condition 4 plays no part in the
development stage. Reported, not binding: counts
per 100 pages, false pairs by disposition, neutral pairs flagged, scope and
restatement splits, recall by labelling pass, pages too short to compare,
the development counts as committed, wall times.

**The time bound.** Cycle 12's, as the owner set it there (cycle 12 D5): with
the switch on, the kind adds at most **10 s** to `findings` on a 500-page
synthetic wiki on the CI runner, the held-out pages cycled to 500
(`synthetic_pages`). The scan may count shared triples through an inverted
index over triples instead of every pair, because it gives the same counts;
the replay test proves the pairs identical. If the frozen rule misses the
bound, the kind is cut (trigger 5), never replaced by a rule nobody measured.

**What a flag means and what a curator does** (unchanged since cycle 10).
"These two pages may record the same thing; read both." Three answers, each
an existing mechanism: merge (keep one, set `superseded_by` on the other;
superseded pages are never compared); mark a disagreement (a conflict
callout, ADR-0004; the pair is then reported by the conflict kinds and this
kind skips it, so no pair is reported twice); or mark them as deliberately
separate with the related line.

**The related line (ADR-0006).** On either page, in the conflict callout's
form, as the issue body proposes:

```markdown
> [!related] Not a duplicate of [Retry policy](../decisions/retry-policy.md).
```

Marker `[!related]`, case-insensitive, optional fold sign; the first `.md`
link on the marker line names the other page, resolved from the page's
directory; fenced code skipped; one side is enough. A related line naming no
content page silences nothing. No frontmatter key, so the schema shared with
memkernel is unchanged. Every finding ends with the exact line to paste into
the first page of the pair (sorted by path), the relative link computed.

**Settled shape, carried from the issue body and cycles 10 and 12.** Severity
`warning`; never blocks promote or approve; `findings` only, never
`lint --health` (issue body; cycle 10 D7); same page type only, every content
page type compared, only decision pages measured and the documents say so; a
scoped run (`pages` given) compares the whole set and keeps findings touching
an in-scope page, as the conflict scan does (`findings.py` 291-297);
`nightly` reports the kind in its findings and drafts nothing for it (its
drafts cover only weak orphans and missing cross-links,
`src/wiki_studio/nightly.py` 47). The switch: `WIKI_STUDIO_NEAR_COPY_CHECK`,
unset or empty is on, else `on` or `off`, read by both constructors through
`_read_switch`, a bad value exits 1 on the CLI and raises in library calls
(cycle 12 D8).

**Relation to cycle 11's hint.** The hint is not a finding: it lives in a
proposal's `plan.json` and on stderr, for new pages, at writing time. This
kind reads pages already in the wiki. A pair can appear in a hint at
`propose` and later as a `near-copy` finding; that is the same pair seen at
two moments, not one finding reported twice. The hint is unchanged.

## Scopes

Build order: S1, S2 (the development stage), S3 only with `go`, S4 (the
evidence PR), the spec amendment, then S5 and S6 only with a pass.

### S1: The protocol, frozen before any score, ~1.5-2h plus the owner's review

`eval/near_copy/README.md` and `protocol.json`: the text rule, w, the three
candidates and the guard, the dispositions (true, neutral, false), the bar,
the development stage, its stop rule and the selection rule (from the
development results alone; only the selected candidate runs on the held-out
set), both testability rules, the held-out sources and pin rule,
extraction and both labelling passes, the review sample, the freeze, the
time bound, the readings that are not binding, the development-data caveat
(the floors and the guard are development choices; the development counts
are not evidence of generalisation) and finding 7's disclosure as development
leakage. A test pins both files by sha256, as
`tests/test_duplicate_audit_frozen.py` does. Its own commit, no scoring code,
reviewed by the owner before anything is scored.

### S2: The scorer and the development stage, ~2-3h

`eval/near_copy/audit.py`: checks every frozen hash first, builds each page's
triple set once, flags pairs per candidate, counts against the labels,
applies the stop rule and the selection rule and writes deterministic
results naming the selected candidate. It imports cycle 12's
helpers read-only (finding 8). Tests on synthetic inputs. The main session
runs the development stage once at a pause and commits the results as
written; the report's development section copies them with exactly one line,
`Development stage: go` or `Development stage: stop`, and with `go` one line
`Selected: <candidate>`. A CI test reproduces
the committed bytes.

### S3: The held-out set, extracted, labelled in two passes, frozen, ~6-8h plus the owner's review

Only with `go`. `eval/near_copy/extract.py` run once at a pause (`corpus/`,
`corpus.json` with pins, sha256, `source_kind`, `origin_issue`); the grouping
pass commit; `held-out/sweep.json` rendered at a pause; the sweep pass
commit; `sample.py` and the seeded review sample; the owner's review; the
freeze (`freeze.json`, stating "not testable" before any candidate runs if
fewer than 8 `redundant` pairs, or fewer than 2 that are not restatements). A test pins every held-out file.

### S4: The measurement and the evidence PR, ~2-3h

The selected candidate alone run once on the held-out set at a pause; `results/` committed as
written and reproduced byte for byte by CI (timing in a file CI checks for
keys only). `report.md`: the held-out table, exactly one winner line
(`Winner: <the selected candidate>` if it clears the bar, else
`Winner: none`), the verdict, the readings that are not binding, the
limits. Evidence PR opened by hand, one commit per step, nothing under
`src/`.

### S5: The `near-copy` kind and its switch, ~3-4h (only with a pass)

`src/wiki_studio/near_copies.py` beside `conflicts.py`: the winner exactly;
the related-line scan sharing `conflicts.py`'s line helpers; `KIND_NEAR_COPY`
after the conflict kinds in `FINDING_KINDS`; the `near_copy_check` object;
`ENV_NEAR_COPY_CHECK` read by both constructors. Tests: replayed on the
frozen held-out pages, the kind gives exactly S4's flagged pairs; superseded
pages, conflict-joined pairs and related-line pairs skipped; a dangling
related line silences nothing; the printed line, pasted in, silences the
finding; scoped run; switch values; the 500-page bound; `lint --health
--strict`, `review_state`, `approve` and `find` unchanged; nothing written;
the no-backend guard and the single-writer scan still pass.

### S6: ADR-0006 and the documents, ~1.5-2.5h (only with a pass)

`docs/adr/0006-related-line.md` (the body line; a `not_duplicate_of:` key
weighed and refused); `schema/citation-rules.md` beside "When sources
disagree"; `docs/knowledge-contract.md` (the kind, `near_copy_check`, the
switch); the README environment table; `docs/patterns.md` (the three answers
to a flag); what was measured, stated plainly (decision pages only,
extracted, not curated; paraphrases likely missed; supersessions not
targeted, but one whose pages overlap enough may be flagged);
`CHANGELOG.md` under `[Unreleased]`; CLAUDE.md's layout line. Every command
a changed page shows gets its cheapest real check.

## Rabbit holes

- **Short pages.** One page in ten has under 17 words (finding 7), so its
  triple set is small, and containment of a small set is easy. *Workaround:*
  the `s >= 3` guard is frozen in S1 with the candidates; the report counts
  pages too short to compare; no length-dependent floor is added after a run.
- **Labelling coverage and bias.** The grouping pass finds the pairs a
  reader notices; the sweep pass adds pairs that share words, which favours
  any word-overlap rule. *Workaround:* two separate commits, recall reported
  per pass, unlisted pairs are false, no label changes after a run; flagged
  pairs nobody listed may be read afterwards only as "Post hoc (not
  binding)".
- **Too few near-copies.** About 300 pages may hold fewer than 8 `redundant`
  pairs; cycle 10's 299 held 5. *Workaround:* the pitch decisions join the
  base because pitches and specs restate decisions, a real way copies arise;
  "not testable" is a stated outcome; no source is added after labelling
  starts.
- **Quadratic cost on large wikis.** Pairwise comparison grows with the
  square of the pages of one type. *Workaround:* the inverted index over
  triples, proven identical by the replay test; the 500-page bound is the
  only promise, and the documents state that cost grows beyond it; no
  prefilter that changes the pairs.

## No-gos

- No embeddings, no model on any path from `findings`, `approve` or
  `review_state`, and no runtime dependency.
- No supersession targeting: `supersedes` pairs are neutral in scoring,
  neither targeted nor credited as true. The kind has no disposition labels
  at runtime, so a supersession whose pages overlap enough can still be
  flagged (cycle 12's mutual rank flagged one), unless the replaced page
  already carries `superseded_by`; the documents say so.
- No write from `findings`; `promoter.py` stays the only wiki writer.
- No automatic merge, supersession, deletion or approval change.
- No `lint`, `lint --health` or `--strict` change; no `findings_version`
  bump.
- No frontmatter key, manifest key, page type, directory, exit code, MCP
  tool or capability; the related line gets ADR-0006.
- No change to memkernel, the hint, `find`, `RankerConfig` or the search
  cache.
- No user-tunable w, floor or guard: a tuned value is not the measured rule.
- No floor chosen from the development corpus: every value is frozen in S1
  before the development stage runs.
- No edit to the frozen files of `eval/duplicates/`, `eval/similar/`,
  `eval/patterns/` or `eval/duplicate_audit/`.
- No release step in the cycle; the owner alone decides releases.
- No closing keyword before an issue reference anywhere; write "issue 121".
  No PR closes issue 121; the owner decides by hand.

## Circuit breaker

Core is S1-S4: the protocol frozen first, the development stage, the
held-out labels frozen before any candidate touches them, and the
measurement published whatever it shows. S5 and S6 are built only with a
pass.

0. **After the development stage, if it says stop:** S3-S6 are cut, the
   result goes out in an evidence PR and the amendment, the cycle ends early,
   and issue 121 stays open.
1. **End of week 1, if S3's extraction has not landed:** the base narrows to
   wiki-studio's spec and pitch decisions (memkernel's three directories
   dropped).
2. **Middle of week 2, if the sweep pass has not started:** it is dropped;
   the labels are the grouping pass alone, and the report says so.
3. **End of week 2, if the freeze has not landed:** labels freeze as
   reviewed; fewer than 8 `redundant` pairs, or fewer than 2 that are not
   restatements, means not testable.
4. **Start of week 3, if the selected candidate does not clear the bar, the
   verdict is not testable,
   or S4 has not run:** S5-S6 are cut, the cycle ends early, issue 121 stays
   open with cycles 10, 11, 12 and this measurement as its evidence.
5. **Middle of week 4, if S5 is not downhill or the frozen rule misses the
   time bound:** S5-S6 are cut; the kind becomes a follow-up bet from the
   frozen winner.

End of week 4: what has merged waits under `[Unreleased]`. "Exhausted"
means four working weeks. A third review round on one PR is an escalation
to the owner: a fix session, a cut from the list above, or a hold. The
never-list is in the frontmatter.

## Open decisions

- D1: The candidates — decided (owner, 2026-12-03, the default): **word triples (w = 3) over the title and
  the body with heading lines dropped, no stop-word drop; `jaccard-0.50`,
  `jaccard-0.30` and `containment-0.80`, each also needing at least 3 shared
  triples; ties to the one listed first** — alternatives: w = 4 or 5 (fewer
  chance matches, but short pages lose most of their triples); Jaccard alone
  (drops the case where one page restates the other plus more); a different
  floor grid — why it matters: it is the rule that ships, frozen before any
  score, and finding 7 already shows one development pair it misses.
- D2: The bar — decided (owner, 2026-12-03, the default): **cycle 12's four conditions with true meaning
  `redundant`**: at least 8, three quarters found, false not above true,
  at least 2 found that are not restatements — alternatives: half found
  (finding 6 shows paraphrased `redundant` pairs exist that no word-overlap
  rule is likely to catch); or drop condition 4 (near-copies often are
  restatements of one feature, so it may be unreachable) — why it matters:
  it decides whether anything ships, and the verdicts compare with cycles 10
  and 12 only if it is unchanged.
- D3: The development stop rule — decided (owner, 2026-12-03, the default): **go only if one candidate finds
  at least 3 of the 5 `redundant` pairs with its false pairs not above the
  pairs it finds** — alternative: cycle 12's rule alone (false not above
  found), which a candidate that flags nothing passes — why it matters: it
  can end the bet in week 1, before 6-8 hours of labelling.

## Bet log

| Date | bet_status | Note |
|------|------------|------|
| 2026-12-03 | shaping | Drafted from issue 121 (open), its body's preferred shape (2026-11-19) and the owner's choice of 2026-12-03 (a near-copy audit by word shingles, near-copies only). Read at main 2f78a10: `findings.py`, `conflicts.py`, `paths.py`, `contract.py`, `wiki_state.py`, `nightly.py`, `docs/knowledge-contract.md`, ADR-0004, `eval/duplicates/` (report, README, corpus and labels structure), `eval/similar/report.md`, `eval/duplicate_audit/` (README, protocol, report, `audit.py`), the cycle 12 pitch, spec and cooldown. memkernel and code-copilot-team read with read-only git. One development pair counted by hand (finding 7); no other score computed. |
| 2026-12-03 | shaping → shaped | 6 scopes, 4w, work content 16-22.5h (core S1-S4 11.5-16h). Core: protocol frozen first, development stage with a stop rule, held-out set labelled in two passes with no candidate output seen before the freeze, measurement as a hand-opened evidence PR. S5-S6 (`near-copy` kind, switch, ADR-0006, documents) only with a pass. D1-D3 open for the owner with defaults (the shaping agent cannot ask). |
| 2026-12-03 | shaped | The owner decided D1-D3 in the main session, each on its default: the three candidates (`jaccard-0.50`, `jaccard-0.30`, `containment-0.80`; w = 3; at least 3 shared triples), cycle 12's four-condition bar with true meaning `redundant`, and the development stop rule (at least 3 of 5 `redundant` pairs, false not above found). No scope, no-go or circuit-breaker text changes. |
| 2026-12-03 | shaped | The owner's protocol clarifications before the pitch PR: (1) selection is frozen from the development results alone (most of the 5 found, then fewest false, then table order) and only the selected candidate runs on the held-out set; (2) a second testability rule: fewer than 2 held-out `redundant` pairs that are not restatements makes the verdict not testable, not a failure; (3) the floors and the guard are recorded as development choices and finding 7 as development leakage; the development counts are not evidence of generalisation. |
| 2026-12-03 | shaped | After the external review of PR 165 at `0efaa46`: supersessions are "not targeted and not scored as true", with each cycle's supersession result stated (cycle 10 none; cycle 11's writing-time hint 1 of 3 tries; cycle 12's mutual top-3 and top-5 1 of 3 among 164 and 278 false pairs); the labelling is blind to every candidate's output (flags, results, scores) until the freeze, not to the candidate rules, which the owner decided and reviews the labels against. |
| 2026-12-03 | shaped | After the re-review at `a7246ae`: the no-go and the documents line no longer promise the kind does not find supersessions; it has no disposition labels at runtime, so an overlapping supersession may be flagged unless the replaced page carries `superseded_by`. |
| 2026-12-03 | bet | Bet for cycle 13. |
| 2026-12-03 | building | Cycle 13 started; hill chart initialized. |
| 2026-12-05 | shipped | Cycle 13 closed. S1 and S2 done: the protocol froze and was signed off before the scorer existed, the development stage ran once and stopped the bet (evidence PR #171, merge c95fe32: jaccard-0.50, jaccard-0.30 and containment-0.80 flagged 0, 1 and 0 pairs on cycle 10's corpus, 1 of 5 `redundant` found, 0 false), and the amendment recorded stop (PR #172, merge 29ab265). S3-S6 cut by trigger 0; no `near-copy` kind, nothing under `src/`. Issue 121 stays open. |
