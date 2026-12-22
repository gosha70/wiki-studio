---
pitch_id: 121-duplicate-audit
title: "A duplicate audit in findings: for pages already in the wiki, flag two same-type pages that rank each other at the top of the shipped similar-pages ranker, as a model-free warning that never blocks and is silenced per pair by a related line; measured first, with the rule and the bar frozen before any score, on a fresh held-out labelled set"
appetite: 4w
bet_status: shipped
cycle: "12"
circuit_breaker: "A development stage comes first (D7): after S1 is reviewed, the three candidates run once on cycle 10's frozen corpus, and unless at least one candidate's false pairs there do not outnumber its true pairs, the bet stops before S2 with the result recorded. Core is S1 (the protocol: candidates, index rule, bar, held-out extraction and labelling rules, written down and reviewed by the owner before any score exists), S2 (the held-out set: extracted verbatim at pinned commits, labelled by a session with no candidate code, reviewed by the owner and frozen) and S3 (the measurement on the held-out set, binding, and on cycle 10's frozen corpus, reported only, published whatever it shows as an evidence PR opened by hand). S4 (the possible-duplicate kind) and S5 (ADR-0006 and the documents) are built only if a candidate clears the bar frozen in S1. S6 (both off switches read by WikiPaths.for_root) is independent of the verdict and is cut first. Cut order, first to last, each with its trigger: (1) whenever S3 or S4 is late, S6 is cut and the gap returns to the carryover list; (2) end of week 1, if S2's extraction has not landed: the held-out base narrows to wiki-studio's own spec and pitch decisions, and memkernel's two later spec directories are dropped; (3) end of week 2, if S2's freeze has not landed: the labels freeze as reviewed by then, and with fewer than 8 true pairs the verdict is not testable; (4) start of week 3, if no candidate clears the bar, the verdict is not testable, or S3 has not run: S4-S5 are cut, the cycle ends early, and issue 121 stays open with three measurements as its evidence; (5) middle of week 4, if S4 is not downhill or the frozen rule misses the time bound frozen in S1: S4-S5 are cut, and the kind becomes a follow-up bet that starts from the frozen winner. End of week 4: what has merged waits under [Unreleased]. Never, to save time: compute a score on the frozen corpus or the held-out set before S1's protocol is reviewed; run a candidate on the held-out set before its labels are frozen; change a candidate, k, the index rule or the bar after the run, or count a second reading toward the verdict; make the scan faster with a rule that was not measured; edit eval/duplicates', eval/similar's or eval/patterns' frozen files; let the kind block promote or approve, join lint --health, or change an exit code; put a model on any path from findings, approve or review_state; write from findings (the on-disk search cache included); bump findings_version; add a frontmatter key, a page type, an exit code, a runtime dependency or an MCP tool; ship the kind without ADR-0006; quote closing-keyword text anywhere; weaken or skip a test."
shaped_by: "pitch-shaper (Claude Code) for gosha70"
shaped_date: 2026-11-26
---

<!-- Shape-Up pitch. Origin: https://github.com/gosha70/wiki-studio/issues/121 (open). The owner's call on 2026-11-26: the issue stays open for an after-the-fact audit, a model-free findings kind that tells a curator two pages already in the wiki may record the same thing. The owner's preferred shape for a finding is in the issue body (2026-11-19). Evidence: eval/duplicates/report.md (cycle 10, winner none), eval/similar/report.md and results/ranks.json (cycle 11, pass), specs/retros/cooldown-after-11.md. Templates: specs/pitches/121-near-duplicate-finding/pitch.md and specs/pitches/121-similar-pages-at-propose/pitch.md. -->

# Pitch: A duplicate audit in findings

## Problem

Issue 121 asks for a way to tell a curator that two pages record the same
thing. Cycle 11 shipped half of it: when a page is proposed, `propose` lists
the 5 most similar existing pages of the same type, so the writer can stop
before making a copy. That hint sees only new pages, at writing time, and
only if someone reads it. Duplicates still appear over time: two sessions
ingest overlapping sources, a hint is ignored, a page is rewritten until it
says what another page says. Nothing reports the pairs already in the wiki.

The owner kept the issue open for that: a model-free `findings` kind that
reports, for pages already in the wiki, that two of them may record the same
thing. A finding is reported on every run and has to be right more often
than wrong, or curators learn to ignore it. Cycle 10 tried word overlap of
title and first paragraph and found 3 of 8 true pairs (bar 6). The ranker
the hint uses did better at writing time, but nobody knows how many false
pairs it would flag across a whole wiki.

## Findings from the code and the evidence

wiki-studio read at main `587c6fb` on 2026-11-26. No score was computed by
the shaper; the figures below are arithmetic on ranks already published.

1. **`findings` writes nothing.** Its docstring and the contract say it takes
   no lock, no backend and writes nothing. The hint ranks through `select`,
   which refreshes the on-disk search cache. So the audit cannot reuse
   `similar_pages` as it is: it ranks in an in-memory index
   (`search_index.build_in_memory`, `SearchIndex.rank`), as
   `eval/similar/rank.py` did, with the hint's query rule (`similar_query`:
   title, a space, the body after the frontmatter), `DEFAULT_RANKER_CONFIG`
   and the same-type filter.
2. **Calling the hint once per page would read the wiki once per page.**
   `similar_pages` calls `select`, which reads every eligible page. An audit
   of N pages would read N x N pages. One index built once, queried once per
   page, avoids that.
3. **Cycle 11 measured with the query page absent from the index**
   (`rank.py` 369: each try builds a fresh index without the query page).
   bm25 depends on the whole index, so ranks taken with the page present
   would differ slightly from the published ones. FTS5 can delete a row,
   rank, and insert it back, which gives "query page absent" from one index.
4. **The silence line has a ready parser.** `conflicts.py` scans
   `> [!conflict]` marker lines line by line (at most three spaces, the `>`,
   the marker, fenced code skipped) and resolves the first `.md` link from
   the page's directory (`_body_lines`, `_marker_target`, `_resolve_target`).
   A `[!related]` marker fits the same helpers. ADR-0001 to ADR-0005 exist,
   so the related line takes ADR-0006.
5. **Kinds and objects may be added within `findings_version: 1`.**
   `docs/knowledge-contract.md` says so, and `revision_check` is the
   precedent for an object that says whether a check could run.
6. **The cycle 11 off switch does not reach library callers.**
   `WIKI_STUDIO_SIMILAR_PAGES` is read only by `WikiPaths.resolve` (CLI, MCP
   server); `WikiPaths.for_root`, which `docs/consumers.md` shows and
   memkernel's export uses, defaults to on and ignores the variable. The
   cycle 11 cooldown measured it: 100 of 100 new pages still got a list with
   the variable `off`; a 100-page proposal on a 500-page wiki took 4.9 s
   instead of 0.03 s. A duplicate switch built the same way would have the
   same gap.
7. **What the published ranks already say about recall.** On cycle 10's 8
   frozen true pairs, cycle 11's ranks (each page as the query, same type,
   query page absent) are: the 4 near-copy pairs (`effective-endpoint` x 3,
   `context-limit`) at rank 1 both ways; the `shadow-plan` pair at 4 and 3;
   the memkernel `supersedes` pair at 3; the pi project-config pair at 6;
   the user-home pair at 35. The two `supersedes` pairs whose partner was in
   reach were tried one way only. So a rule "each page has the other in its
   top k" finds, on these pairs: **k = 1: 4 of 8; k = 3: 4 or 5 of 8; k = 5:
   5 or 6 of 8** (the "or" is the memkernel pair's unknown reverse rank).
   False pairs were first called unknown; the external review of PR #151
   showed they can be predicted (finding 10). These 8 pairs have now been read by three
   cycles, so they are development data, and any further score on them
   while shaping would weaken the evidence (the cycle 11 lesson).
8. **Held-out sources, counted by heading only.** Not used by any study so
   far: wiki-studio's own spec decisions (18 spec directories, about 124
   items by a rough heading count) and its pitches' `## Decisions` sections
   (11 pitches; count in S2); the specs added since cycle 10's pins in
   memkernel (2 directories, about 20 items) and code-copilot-team (3
   directories, about 7 items). The external review of PR #151 counted with
   cycle 10's extraction rule (counting only, no comparison): 109 items from
   wiki-studio's specs and 162 from its pitches, so about 300 pages with the
   other two repositories, more than half of them pitch decisions. The three
   new code-copilot-team directories (`analysis-recorded-mode`,
   `archive-floor-row-mode`, `export-privacy-floor`) are session-analytics
   work, a family cycle 10 excluded; their names miss the name rule, so they
   are excluded by name. Rejected: code-copilot-team's
   `knowledge/wiki` (19 typed pages, 18 of them the issue 54 background, so
   not independent, cycle 10 finding 7) and the families cycle 10 excluded
   (the issue 54 fixture was drawn from them and ranked in cycle 11).
9. **Cost.** Cycle 11's binding pass took 0.099 s for 13 tries on 299
   pages, about 7.6 ms per try, each try building its own 298-page index. A
   500-page wiki means 500 queries per `findings` run, which hosts run at
   session start and the MCP `findings` tool serves.

10. **Mutual rank without a floor flags about half of any wiki** (the
    external review of PR #151, on 292 neutral pages: Python standard-library
    docstrings with identical ones removed; no frozen or held-out page read).
    Every page has a nearest neighbour, and about half the time that
    neighbour's nearest is the page itself. Mutual top-1 flagged 79 pairs
    (54 percent of pages in a flagged pair), top-3 243 (84 percent), top-5
    400 (92 percent). Cycle 10's 299 pages held 8 true pairs, so every k is
    very likely to fail the bar's false-pair condition. Docstrings are not
    spec decisions, but that does not account for 79 pairs. This is why the
    measurement now starts with a development stage (D7).
11. **Groups cap recall.** Three pages saying the same thing make 3 true
    pairs, but mutual top-1 can flag at most 1 of them; five make 10 and it
    can flag at most 2. Pitch decisions repeat across pitches, so groups are
    likely in the held-out set.
12. **"Remove, rank, insert back" gives the same ranks as a fresh index**
    (the review confirmed it on 42 of 42 sampled pages), but `SearchIndex`
    has no remove or insert method today.

## Appetite

**4w** (D1). Work content for an LLM executor is about 15-21 hours; the core
(S1-S3) is about 9-12.5 hours plus two owner reviews. The time goes to the
held-out set and the review gates: protocol reviewed before any score,
labels reviewed before any candidate touches them, the measurement reviewed
as an evidence PR, then the build. A 2w bet without a held-out set would
measure only false pairs on data already read three times (D1's
alternative).

| Scope | Estimate |
|-------|----------|
| S1 The protocol, frozen before any score | 1.5-2h (plus the owner's review) |
| S2 The held-out set, extracted, labelled, frozen | 5-7h (plus the owner's review) |
| S3 The measurement and the evidence PR | 2.5-3.5h |
| S4 The `possible-duplicate` kind (only with a pass) | 4-5h |
| S5 ADR-0006 and the documents (only with a pass) | 1.5-2.5h |
| S6 Both off switches read by `for_root` (independent, cut first) | 0.5-1h |

Planned order: week 1, S1 in the spec bundle, the owner's review, then the
development stage (D7, about an hour at a main-session pause), which can end
the bet here; only if it passes, S2's extraction; week 2, labelling, the owner's review, the freeze; start of week
3, S3's run at a main-session pause and the evidence PR opened by hand, the
spec amendment records the verdict; weeks 3-4, S4 and S5 with a pass. S6 can
land in any week.

Lessons carried from cycles 09-11: auto-build sessions cannot run Python, so
extraction and scoring are main-session steps at pauses; the evidence PR is
opened by hand and names "issue 121"; anything found after the run goes into
a "Post hoc (not binding)" section and never moves the bar.

## Solution shape

Two parts, as in cycles 10 and 11: a measurement under a new
`eval/duplicate-audit/` directory that decides, then, only with a pass, a
read-only kind that implements the winner exactly.

```
findings (CLI, library, MCP, nightly)
  -> the existing kinds, unchanged
  -> possible-duplicate (S4), unless the switch is off or FTS5 is missing
       pages  = index-linked, not superseded content pages (as find and the hint)
       index  = one in-memory FTS5 index over them (never the on-disk cache)
       ranks  = for each page A: query = similar_query(A), A removed from the
                index for its own query, keep same-type pages in rank order
       flag   = {A, B} when B is in A's top k and A is in B's top k  (k frozen in S1, D3)
       skip   = a pair joined by a conflict callout or a related line, either side
       report = one warning per pair, ending with the exact related line
  -> duplicate_check object: ran | off | FTS5 missing (with the reason), pages compared
```

**The candidates (D3), fixed in S1 before any score.** One rule, mutual
rank, at three values of k: **k = 1, 3, 5** (5 is the hint's list length).
Mutual rank needs no score floor, so nothing depends on bm25 scores, which
are not comparable across queries. Among candidates that pass the bar, the
fewest false pairs per true pair wins; a tie goes to the smaller k.

**The development stage (D7), before any held-out page is extracted.** The
three candidates run once on cycle 10's frozen corpus and labels (read-only),
under the same index rule as the held-out run (title-slug paths, one index
with the query page removed for its own query, same page type only, the
query rule and `DEFAULT_RANKER_CONFIG`), and
under a stop rule frozen in S1: the held-out stage goes ahead only if at
least one candidate's false pairs on the frozen corpus do not outnumber its
true pairs there (the bar's own false-pair condition). Otherwise the bet
stops: the result is recorded, no held-out set is built, S4-S5 are cut, and
issue 121 stays open with the evidence. The frozen corpus's recall is
already roughly known (finding 7); this stage measures what is not known,
the false pairs, and spares 5-7 hours of labelling when the rule cannot
survive them. Its counts never decide a pass: only the held-out set does.

**The held-out set (D2).** Extracted verbatim by cycle 10's extraction rule
(H2 sections containing "decision", three item forms, the body built in its
four steps), imported read-only from `eval/duplicates/extract.py` where its
functions allow, else reimplemented and tested to reproduce the frozen
corpus pages byte for byte. Base: wiki-studio's spec and pitch decisions at
a pinned commit, plus the two spec directories memkernel added since cycle
10's pin, at a pinned commit (code-copilot-team's three new directories are
session-analytics work and excluded, finding 8, so it contributes none); each page pinned by sha256; pages
indexed under title-slug paths, as in cycle 11. Labelled as in cycle 10 (D3
of that pitch): one session with no candidate code groups pages by the
question they answer and gives each pair one of six dispositions
(`redundant`, `conflicting`, `supersedes` true; `companion`,
`distinct-by-precondition`, `unrelated` false); cross-family pairs are
`unrelated` unless the labeller lists them from one summary pass; the owner
reviews every true and `companion` label and 20 seeded false pairs.

**The bar (D4), on the held-out set only.** The labels hold at least 8 true
pairs, else "not testable"; the winner finds at least three quarters of
them, rounded up; its false pairs do not outnumber its true ones. Cycle 10's
bar, so the verdicts compare. **Recall is counted per true pair**, as in
cycle 10; with groups (finding 11) the report also gives, not binding, how
many groups have at least one flagged pair. **A fourth condition (the
owner, 2026-11-27):** at least **2** found true pairs are not restatements,
so a pass cannot rest on near-copies alone (cycle 11 added a `supersedes`
condition for the same reason). A pair is a **restatement**, decided
mechanically from the two pages' source documents in `corpus.json` and
frozen in S1, when: (a) both pages come from the same spec directory (as
cycle 10's three found plan-and-spec pairs did); (b) one comes from a pitch
and the other from a spec bundle whose `plan.md` `origin.issue` equals the
issue number the pitch id starts with (a pitch restating its own spec); or
(c) both come from pitch files (a decision repeated across pitches counts as
a restatement). Reported, not binding: every count per 100
pages, split by pair scope (pitch and spec of one feature, within a
repository, across repositories), restatements and not, and the
development stage's committed counts on cycle 10's frozen corpus, copied as
recorded (the candidates are not run on that corpus a second time).

**The time bound (D5).** Frozen in S1: on a 500-page synthetic wiki the
kind adds at most **10 s** to `findings` on the CI runner (the owner, D5).
The synthetic wiki is the held-out pages cycled to 500, so page sizes follow
real decision pages; the review measured 3.4-3.9 ms per page on pages of
about 110 words, roughly 2 s for 500, and cost grows with page length. S3 times the
winner on both sets; S4 tests the bound. If the frozen rule misses it, the
kind is cut (trigger 5), never replaced by a faster rule nobody measured.

**What a flag means and what a curator does** (cycle 10's shape, unchanged).
"These two pages may record the same thing; read both." Three answers, each
an existing mechanism: merge (keep one, set `superseded_by` on the other;
superseded pages are never compared); mark a disagreement (conflict callouts,
ADR-0004; the pair is then `open-conflict` and this kind skips it, so no pair
is reported twice); or mark them as deliberately separate with the related
line.

**The related line (ADR-0006).** On either page, in the conflict callout's
form:

```markdown
> [!related] Not a duplicate of [Retry policy](../decisions/retry-policy.md).
```

Marker `[!related]`, case-insensitive, optional fold sign; the first `.md`
link on the marker line names the other page, resolved from the page's
directory; fenced code skipped; one side is enough. A related line naming no
content page silences nothing and is not reported. No frontmatter key, so
the schema shared with memkernel is unchanged and its bridge carries the
body as written. Every finding names both pages and both ranks, then ends
with the exact line to paste into the first page of the pair (sorted by
path), the relative link already computed.

**Settled shape, carried from the owner's decisions in cycle 10.** Severity
`warning`; never blocks promote or approve; `findings` only, never
`lint --health` (cycle 10 D7); same page type only, every content page type
compared, with only decision pages measured and the documents saying so
(cycle 10 D6, D10); a scoped run (`--paths`) reads the whole eligible set
and keeps findings touching an in-scope page, as the conflict scan does;
`nightly` lists the kind and drafts nothing. The switch:
`WIKI_STUDIO_DUPLICATE_CHECK` (unset or empty is on, else `on` or `off`, any
other value exits 1, as `WIKI_STUDIO_SIMILAR_PAGES`), read into `WikiPaths`;
off means the kind counts zero and `duplicate_check` says off.

## Scopes

Build order: S1, S2, S3 (the evidence PR), the spec amendment, then S4 and
S5 only with a pass. S6 at any point.

### S1: The protocol, frozen before any score, ~1.5-2h plus the owner's review

`eval/duplicate-audit/README.md` and `protocol.json`: the three candidates,
the index rule (one index, query page removed for its own query), the query
rule, the same-type filter, the held-out sources and pins, the extraction
and labelling rules, the bar (how recall is counted with groups), the
development stage's stop rule, the time bound with its synthetic wiki, the
readings that are not binding, the development-data caveat. Its own commit,
no scoring code, reviewed by the owner before anything is scored on either
set. Then, at a main-session pause, the development stage (D7): the
candidates on cycle 10's frozen corpus, counts committed as written; the
stop rule decides whether S2 starts.

### S2: The held-out set, extracted, labelled, frozen, ~5-7h plus the owner's review

`extract.py` run once by hand at a pause; `corpus/`, `corpus.json` with
pins and sha256. Then the labelling commit (`labels.json`, no candidate
code in the tree), the seeded review sample, the owner's review, the freeze
pinned by a test. With fewer than 8 true pairs the verdict is "not
testable", stated before any candidate runs.

### S3: The measurement and the evidence PR, ~2.5-3.5h

`audit.py` uses shipped pieces (`similar_query`, `build_document`,
`build_in_memory`, `SearchIndex.rank`, `DEFAULT_RANKER_CONFIG`) plus its own
remove-and-insert helper on the in-memory index's SQLite connection (finding
12; no change under `src/` in the evidence PR), and checks every frozen hash
first. S4 adds the same as additive `SearchIndex` methods, and its replay
test proves the kind gives the same pairs. Run once by hand; `results/` committed as written,
rerun by a CI test byte for byte (timing in a separate file CI does not
compare). `report.md`: the held-out table and verdict (a winner, none, or
not testable), the frozen-corpus counts (not binding), the limits. Evidence
PR opened by hand, one commit per step, nothing under `src/`.

### S4: The `possible-duplicate` kind, ~4-5h (only with a pass)

The winner exactly, in a new module beside `conflicts.py`; the related-line
scan sharing `conflicts.py`'s line helpers; `KIND_POSSIBLE_DUPLICATE` after
the conflict kinds; the `duplicate_check` object; the switch. Tests: the
kind replayed on the held-out set gives exactly S3's flagged pairs;
superseded pages, conflict-joined pairs and related-line pairs skipped; a
dangling related line silences nothing; the printed line, pasted in,
silences the finding; scoped run; switch; FTS5 missing; the 500-page bound;
`lint --health --strict`, `review_state`, `approve` and `find` unchanged;
nothing written (no search cache, no wiki file); the no-backend guard and
the single-writer scan still pass.

### S5: ADR-0006 and the documents, ~1.5-2.5h (only with a pass)

`docs/adr/0006-related-line.md` (the body line, the `not_duplicate_of:` key
weighed and refused); `schema/citation-rules.md` beside "When sources
disagree"; `docs/knowledge-contract.md` (the kind's row, `duplicate_check`,
the switch); the README environment table; `docs/patterns.md` (the three
answers to a flag); what was measured, stated plainly (decision pages only,
extracted, not curated); `CHANGELOG.md` under `[Unreleased]`; CLAUDE.md's
layout line. Every command a changed page shows gets its cheapest real
check.

### S6: Both off switches read by `for_root`, ~0.5-1h (independent, cut first)

`WikiPaths.for_root` reads `WIKI_STUDIO_SIMILAR_PAGES` (and, with S4,
`WIKI_STUDIO_DUPLICATE_CHECK`) when the caller passes no value, with the
same validation as `resolve`; an explicit argument still wins. **A bad value
raises in library calls too** (the owner, D8, 2026-11-26), as on the CLI.
This changes what `for_root` is: today it reads no environment variable, and
afterwards a mistyped switch fails every library call that builds paths this
way, including memkernel's lint, info and findings calls, not only propose.
The README, CHANGELOG and `docs/consumers.md` say so. Tests for
both constructors; README and CHANGELOG lines. Without a pass it covers the
similar-pages switch alone (D6).

## Rabbit holes

- **Choosing k from the published ranks.** Finding 7 already shows recall
  on the development pairs. *Workaround:* all three values of k are frozen
  in S1; the binding run is on the held-out set; nothing changes after it.
- **The held-out set holds too few true pairs.** About 300 pages may
  hold fewer than 8 duplicates (cycle 10 needed 299 for 8). *Workaround:*
  the pitch decisions join the base because pitch and spec restate
  decisions, a real way duplicates arise; "not testable" is a stated
  outcome; no source is added after labelling starts.
- **Measuring one index rule and shipping another** (finding 3).
  *Workaround:* S1 fixes "query page removed from the index for its own
  query", implemented the same way in `audit.py` and in the kind (delete,
  rank, insert back), and S4's replay test compares them.
- **Extraction on new formats.** wiki-studio's specs and pitches may hold
  item forms cycle 10's rule extracts badly. *Workaround:* the rule is not
  tuned; an item extracted badly is kept as written, labelled by content and
  listed in the README.
- **A faster scan.** Token prefilters, caching ranks between runs,
  candidate pruning. *Workaround:* none in this bet unless it gives
  identical pairs, proven by the replay test; otherwise trigger 5.

## No-gos

- No model on any path from `findings`, `approve` or `review_state`.
- No write from `findings`: no search cache, no wiki file; `promoter.py`
  stays the only wiki writer.
- No automatic merge, supersession, deletion or approval change.
- No `lint`, `lint --health` or `--strict` change; no `findings_version`
  bump (the kind and `duplicate_check` are additive).
- No frontmatter key, page type, directory, exit code, MCP tool, capability
  or runtime dependency; the related line gets ADR-0006.
- No change to `find`'s ranking, `RankerConfig`, the search cache format or
  the hint.
- No user-tunable k or threshold: a tuned value is not the measured rule.
- No grouping of near-duplicates into clusters and no curator-cost study
  (future questions, the owner and reviewer said).
- No edit to `eval/duplicates/`, `eval/similar/` or `eval/patterns/` frozen
  files; no score on frozen pages before S1's protocol is reviewed.
- No release step in the cycle; the owner alone decides releases.
- No closing keyword before an issue reference anywhere; write "issue 121".
  No PR closes issue 121; the owner decides by hand.

## Circuit breaker

Core is S1-S3: the protocol frozen first, the held-out labels frozen before
any candidate touches them, and the measurement published whatever it shows.
S4 and S5 are built only with a pass. S6 is independent and cut first.

0. **After the development stage (D7), if every candidate's false pairs on
   the frozen corpus outnumber its true pairs:** S2-S5 are cut, the result
   is recorded in an evidence PR and the amendment, the cycle ends early,
   and issue 121 stays open. S6 may still land.
1. **Whenever S3 or S4 is late:** S6 is cut; the switch gap returns to the
   carryover list.
2. **End of week 1, if S2's extraction has not landed:** the base narrows
   to wiki-studio's spec and pitch decisions (memkernel's two directories
   dropped).
3. **End of week 2, if S2's freeze has not landed:** labels freeze as
   reviewed; fewer than 8 true pairs means not testable.
4. **Start of week 3, if no candidate passes, the verdict is not testable,
   or S3 has not run:** S4-S5 are cut, the cycle ends early, issue 121 stays
   open with cycles 10, 11 and this measurement as its evidence.
5. **Middle of week 4, if S4 is not downhill or the frozen rule misses the
   time bound:** S4-S5 are cut; the kind becomes a follow-up bet from the
   frozen winner.

End of week 4: what has merged waits under `[Unreleased]`. "Exhausted"
means four working weeks. A third review round on one PR is an escalation
to the owner: a fix session, a cut from the list above, or a hold. The
never-list is in the frontmatter.

## Owner decisions (2026-11-26)

Asked by the build session and decided by the owner on 2026-11-26: **D1,
D2, D3, D4 and D6 take their defaults; D5 takes the alternative of 10 s**
(the bound is at most 10 s added to `findings` on a 500-page synthetic
wiki, the kind cut if the frozen rule misses it). After the external review
of PR #151, the owner added **D7** and **D8** (below). The alternatives stay
recorded for the review.

- D7: The development stage — decided: **count the candidates' false pairs
  on cycle 10's frozen corpus first**, under a stop rule frozen in S1, and
  build the held-out set only if at least one candidate's false pairs there
  do not outnumber its true pairs — alternatives: add candidates with a
  similarity floor (an unmeasured threshold); or accept the likely fail
  after the full held-out set — why it matters: mutual rank flags about half
  of any wiki (finding 10), so the full bet would likely end "no candidate"
  after 5-7 hours of labelling.
- D8: A bad switch value in library calls — decided: **raises, as on the
  CLI** — alternative: a warning, with the feature left on — why it matters:
  after S6 a typo fails every `for_root` caller, memkernel included.

- D1: Appetite and data — default: **4w, with a fresh held-out labelled
  set that gives the verdict**; cycle 10's frozen corpus is development
  data, reported only — alternative: 2w, frozen corpus only, the verdict on
  pairs three cycles have read (recall is already roughly known, finding 7;
  only false pairs would be new) — why it matters: without a held-out set a
  pass is weak evidence, and it doubles the appetite.
- D2: Held-out source — default: **wiki-studio's own spec and pitch
  decisions at a pinned commit, plus the specs memkernel and
  code-copilot-team added since cycle 10's pins** (about 150 spec items plus
  the pitch decisions; after the review of PR #151 the three code-copilot-team
  directories are excluded as session-analytics work, so the set is
  wiki-studio's decisions plus memkernel's two directories, about 300 pages) — alternatives: wiki-studio's specs only (cleaner,
  likely too few true pairs); curated pages from code-copilot-team's
  `knowledge/wiki` (19 pages, not independent) — why it matters: it sets
  whether 8 true pairs are reachable and how close the pages are to a real
  wiki.
- D3: The candidates — default: **mutual top-k at k = 1, 3, 5**, fewest
  false per true wins, tie to the smaller k — alternatives: add a
  self-normalised score floor (the partner's bm25 as a share of the page's
  own), which needs a threshold nobody has measured; or the cycle 10
  Jaccard as a cheap prefilter, which caps recall at what it found (3 of 8)
  — why it matters: it is the rule that ships, frozen before any score.
- D4: The bar — default: **cycle 10's bar on the held-out set**: at least 8
  true pairs, three quarters found, false not outnumbering true —
  alternative: half found, same false limit (an audit can trade recall for
  fewer false alarms; on the development pairs k = 1 reaches 4 of 8, so
  three quarters makes a pass unlikely for small k) — why it matters: it
  decides whether anything ships; set knowing finding 7.
- D5: The time bound — default: **at most 5 s added to `findings` on a
  500-page synthetic wiki**, the kind cut if the frozen rule misses it —
  alternatives: 10 s; or no bound, the cost documented — why it matters:
  hosts run `findings` at session start and over MCP, and the kind is on by
  default.
- D6: The `for_root` switch gap — default: **fixed in this bet for both
  switches (S6)**, independent of the verdict, cut first — alternative: a
  separate cooldown fix; the new switch then follows `resolve` only and the
  README states the limit for both — why it matters: a second switch built
  the cycle 11 way repeats a known gap for library callers, memkernel's
  export included.

## Bet log

| Date | bet_status | Note |
|------|------------|------|
| 2026-11-26 | shaping | Drafted from issue 121 (open; the owner's call on 2026-11-26: it stays open for an after-the-fact audit) and its body's preferred shape (2026-11-19), `eval/duplicates/report.md`, `eval/similar/report.md` and `results/`, `specs/retros/cooldown-after-11.md`. wiki-studio read at main 587c6fb: `findings.py`, `conflicts.py`, `discovery.py` (`similar_pages`), `search_index.py`, `paths.py`, ADR-0004, `docs/knowledge-contract.md`, `eval/similar/rank.py`. No score computed by the shaper; held-out sources counted by heading only. |
| 2026-11-26 | shaping → shaped | 6 scopes, 4w, work content 15-21h (core S1-S3 9-12.5h). Core: protocol frozen first, held-out set labelled and frozen, measurement as a hand-opened evidence PR. S4-S5 (`possible-duplicate`, ADR-0006, documents) only with a pass; S6 (`for_root` reads both switches) independent, cut first. D1-D6 open for the owner with defaults (the shaping agent cannot ask). |
| 2026-11-26 | shaped (owner decisions) | The owner took D1 4w with a fresh held-out labelled set that alone decides; D2 wiki-studio's own spec and pitch decisions plus the specs memkernel and code-copilot-team added since cycle 10's pins; D3 mutual top-k at k = 1, 3, 5; D4 cycle 10's bar on the held-out set; D5 **10 s** (the alternative, not the 5 s default); D6 the `for_root` switch gap fixed in this bet for both switches (S6, cut first). bet_status unchanged. |
| 2026-11-26 | shaped (revised after review) | External review of PR #151 at 4b2709b. (1) Mutual rank without a floor flags about half of any wiki (finding 10, measured by the reviewer on 292 neutral pages); the owner chose D7, a development stage on cycle 10's frozen corpus under a stop rule frozen in S1, before any held-out page is extracted (trigger 0). (2) Groups cap recall: recall counted per true pair, groups reported (finding 11). (3) The held-out set is about 300 pages, more than half pitch decisions; a fourth bar condition is proposed for the review (a found pair outside pitch-and-spec restatements). (4) The three new code-copilot-team directories are session-analytics work and excluded. (5) Remove-and-insert needs new code: `audit.py`'s own helper, then additive `SearchIndex` methods in S4 (finding 12). (6) The time bound's synthetic wiki is the held-out pages cycled to 500. (7) S6: the owner chose D8, a bad switch value raises in library calls too, documented. bet_status unchanged. |
| 2026-11-27 | shaped (second review) | External review of PR #151 at d924e2a. The owner adopted the fourth bar condition in a stronger form: at least 2 found true pairs that are not restatements, defined mechanically (same spec directory; a pitch and the spec bundle with the same origin issue; or two pitch files). code-copilot-team removed as a held-out source wherever it was still named (it contributes nothing after the exclusion). The development stage uses the held-out run's index rule, and S3 reports its committed counts instead of running the candidates on cycle 10's corpus again. bet_status unchanged. |
| 2026-11-27 | bet | Bet for cycle 12. |
| 2026-11-27 | building | Cycle 12 started; hill chart initialized. |
| 2026-11-29 | shipped | Cycle 12 closed. S1, S3 and S6 done: the protocol froze first, the development stage ran and stopped the bet (evidence PR #157, merge 5cbc7bf: mutual top-1/3/5 flagged 47/164/278 false pairs against 4/5/6 true on cycle 10's corpus), the amendment recorded stop (PR #158), and the off-switch fix shipped in PR #159 (merge 08d6314: `WikiPaths.for_root` reads `WIKI_STUDIO_SIMILAR_PAGES`, a bad value raises). S2, S4 and S5 were cut by trigger 0 and not built. Issue 121 stays open. The owner recorded the bet as shipped. No release. |
