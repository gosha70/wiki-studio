# The near-copy study (issue 121)

Issue 121 asks for a way to tell a curator that two pages record the same
thing. The near-duplicate study in `eval/duplicates/` measured word overlap of
title and first paragraph and found 3 of 8 true pairs against a bar of 6, so
nothing was built. The similar-pages study in `eval/similar/` measured, and
cycle 11 shipped, a hint at writing time: `propose` lists the 5 most similar
existing pages of the same type. The duplicate-audit study in
`eval/duplicate_audit/` measured mutual rank after the fact and stopped at its
development stage, flagging far more false pairs than true ones. Nothing
reports pairs already in the wiki.

This directory measures a narrower after-the-fact rule: flag only
**near-copies**, two pages of the same type whose full text shares most of its
word triples (shingle Jaccard or containment above a frozen floor).
Supersessions are not targeted and not scored as true. The bet pitch
`specs/pitches/121-near-copy-audit/pitch.md` shapes it, and
`specs/wiki-studio-near-copy-121/` specifies it.

- **wiki-studio commit this protocol was written on**: the run-1 branch base,
  `7b5228bafc62c14cd8930fb7593719f9f9a26b0e` (`main` after the spec's
  approval).
- **What is measured**: the three candidates' flagged pairs, `redundant`
  pairs found and false pairs on cycle 10's frozen corpus and labels (the
  development stage, which can stop the study, selects one candidate and never
  decides a pass); then the selected candidate's counts on the held-out set
  (binding).
- **What is not measured**: a precision or recall estimate (recall is a count
  out of n); page types other than `decision` (every page of both sets is a
  decision page); curated pages (the pages are extracted spec and pitch
  decisions); supersessions (neutral, below); curator behaviour.
- `eval/duplicates/`, `eval/similar/`, `eval/patterns/` and
  `eval/duplicate_audit/` are read and never edited.
- No result depends on a model. Nothing here calls one.
- The scorer (`audit.py`), the held-out set (`held-out/`) and the report
  (`report.md`) come after the owner reviews this protocol. This README holds
  the protocol only and is frozen with `protocol.json` by
  `tests/test_near_copy_frozen.py`. Held-out counts and labelling notes go
  into `held-out/README.md`, results into `report.md`.

## The development inputs (read-only, pinned)

Every input is checked against its sha256 before anything is scored; a
difference stops the run with nothing written.

| Input | sha256 |
|---|---|
| `eval/duplicates/corpus.json` | `fc0f710ab994dd4a57a9bb23e700bd61b2ffde58f66a54bb30353c6cc5bbc4de` |
| every page under `eval/duplicates/corpus/` | its `corpus.json` entry's `sha256` |
| `eval/duplicates/labels.json` | `e1c34ca9533aedb39482d628fd8704752035fba3ca34f132d730f8a555082287` |
| `eval/duplicate_audit/audit.py` | `6e38b25af63ce3d4f08de1bdb5db40ece62c1d3397f71b737bb708739523d8c5` |
| `eval/similar/rank.py` | `4fcf98f8b231e3b0a605fc0690529e976a98ae10cb5e51715909b8976844cc80` |

The first and third values are the ones `tests/test_duplicates_frozen.py`
pins; they were re-checked with a shell sha256 tool when this protocol was
written and are unchanged. The last two were computed the same way. The study
imports helpers from both modules, so a change to either stops the run.

## The text rule and the triple set

The same rule on both sets, and in the kind if one is built.

**Text.** The frontmatter `title` (`review.frontmatter_value(text, "title")`,
the empty string when absent), one newline, then the body after the
frontmatter with every Markdown heading line dropped. The body is the lines
after the closing `---` when the first line is `---`, as
`conflicts._body_lines` reads them; all lines when there is no frontmatter.

**A heading line** is an ATX heading: at most three spaces, one to six `#`,
then a space, a tab or the end of the line. Fenced code is not tracked, so a
`# comment` line inside a code fence is dropped too. A line indented four
spaces or more is kept.

**Tokens.** `wiki_state._TOKEN_RE.findall` over the lowercased text, in order,
with no stop-word drop. The pattern is `[a-z0-9][a-z0-9-]*`. There is one
token list per page, so a triple may span the title and the body, or two
lines. The scorer refuses to run if `_TOKEN_RE.pattern` differs from the
pattern `protocol.json` records.

**The set.** The distinct word triples (w = 3) of that list, each a tuple of
three consecutive tokens, built once per page.

**Too short.** A page with fewer than 3 tokens has no triple, is never
compared and is counted as too short.

## The candidates and the flag

With s the shared triples of two pages, u the union (`|A| + |B| - s`) and m
the smaller set, three candidates in this order:

| Candidate | Measure | Floor | Flag when (integers) |
|---|---|---|---|
| `jaccard-0.50` | Jaccard | 1/2 | `2 * s >= u` |
| `jaccard-0.30` | Jaccard | 3/10 | `10 * s >= 3 * u` |
| `containment-0.80` | containment | 4/5 | `5 * s >= 4 * m` |

Each is read as `floor_denominator * s >= floor_numerator * (u or m)`.

**The guard.** Every candidate also needs `s >= 3`: one or two shared triples
are an accident, and a two-triple page would otherwise be contained in any
page that quotes it.

**Same type.** The unordered pair {A, B} is compared only when both pages
carry the same frontmatter `page_type` (`review.frontmatter_value`) and both
have at least one triple. Each flagged pair carries s, u and m.

No other candidate, w, floor or guard.

## Dispositions, restatements and pair scope

**Labels.** A pair's label is its disposition in the set's labels (for the
held-out set, `labels.json` `pairs` and `cross_pairs` and
`sweep-labels.json` `pairs`), else `unrelated`.

| Disposition | Counts as |
|---|---|
| `redundant` | true |
| `supersedes`, `conflicting` | neutral: excluded from both true and false, reported apart |
| `companion`, `distinct-by-precondition`, `unrelated` | false |
| every unlisted pair | false |

A flagged supersession or conflict is worth a curator's read, so it is not a
false alarm; it is out of a near-copy's scope, so it is not a find either.
**n** is the number of `redundant` pairs in the labels. The **pairs found**
are the flagged `redundant` pairs; the **false pairs** are the flagged false
pairs.

**A restatement** is cycle 12's rule, imported and not restated here:
`eval.duplicate_audit.audit.is_restatement` over the two pages' `corpus.json`
entries, reading `repository`, `spec_path`, `source_kind` and `origin_issue`.
It names the first rule a pair meets: (a) the same spec directory; (b) a pitch
and a spec bundle of the same repository whose integer `origin_issue` equals
the pitch id's leading number; (c) two pitches. Every other pair is not a
restatement. The full wording is in `eval/duplicate_audit/README.md`
("Labels, restatements and pair scope").

**Pair scope** (reported, not binding): `eval.duplicate_audit.audit.pair_scope`
(`one-feature`, `within-repository`, `cross-repository`).

Cycle 10's corpus holds no pitch and no `source_kind` or `origin_issue`
fields, so only (a) can apply there.

## The development stage, its stop rule and the selection rule

Before any held-out page is extracted, the three candidates run once on cycle
10's frozen corpus and labels (the development inputs above) under the text
rule and the flag above, where n is its 5 `redundant` pairs.

**The stop rule** (trigger 0): the stage says `go` only if at least one
candidate finds at least 3 of the 5 with its false pairs not above the pairs
it finds (`found >= 3` and `false <= found`); otherwise it says `stop` and the
bet stops. A candidate that flags nothing never says `go`.

**Selection** (with `go`): among the candidates that meet the stop rule, the
one that finds the most of the 5; then the one with the fewest false pairs;
then the first in the candidates' order above.

**The lines.** The development stage line of `report.md` is exactly one line,
one of:

```
Development stage: go
Development stage: stop
```

With `go`, exactly one more line names the selected candidate:

```
Selected: <candidate>
```

**What the stage is.** It only selects a candidate and can stop the bet. Its
counts are not evidence that the rule generalises and never decide a pass.
They are reported as committed; the candidates are not run on that corpus
again for any reading (a CI test may only reproduce the committed bytes).
Only the selected candidate ever runs on the held-out set.

## The bar, the testability rules, the verdict and the winner line

On the held-out set only, for the selected candidate alone.

**Testability**, checked on the frozen labels before any score: the verdict is
`not testable`, never a failure, if the labels hold

- (a) fewer than **8** `redundant` pairs, or
- (b) fewer than **2** `redundant` pairs that are not restatements.

Without (b), a scorer could fail condition 4 below on a set where no scorer
could meet it.

**The bar.** The selected candidate passes when all four hold:

1. n >= 8.
2. It finds at least three quarters of the `redundant` pairs, counted per
   pair: `4 * found >= 3 * n`.
3. Its false pairs are not above the pairs it finds: `false <= found`.
4. At least **2** of its pairs found are not restatements.

**The verdict** is `winner` when it passes; `no candidate clears the bar` when
the set is testable and it does not pass; `not testable` when either
testability rule fails.

**The winner line** of `report.md` is exactly one line, one of:

```
Winner: jaccard-0.50
Winner: jaccard-0.30
Winner: containment-0.80
Winner: none
```

A candidate's line appears only when it is the selected candidate and passes;
`Winner: none` goes with the other two verdicts. Nothing else counts toward
the verdict.

## The held-out set

### Sources and pins

| Repository | Pin | Commit date | Default checkout |
|---|---|---|---|
| wiki-studio | `7aed012c8ad3f3f34243c14dec47fe4a62e46689` | 2026-12-03 | this repository |
| memkernel | its local `main` when the extraction runs | recorded then | `../memkernel` |

- **wiki-studio**: every `specs/<name>/plan.md` and `specs/<name>/spec.md`
  (plan before spec) and every `specs/pitches/<id>/pitch.md` at the pin, with
  no exclusion. The pin is `main` after the pitch merged and before this
  bundle existed on `main`. It was checked in this phase with read-only git,
  `git rev-parse --verify 7aed012c8ad3f3f34243c14dec47fe4a62e46689^{commit}`,
  and its commit date read with `git log -1 --format=%cs`. The merge of this
  bundle, its approval, or anything after it is never the pin.
- **memkernel**: the pin is not resolved in this protocol. `extract.py`
  resolves it when the extraction runs, with read-only
  `git -C ../memkernel rev-parse --verify main^{commit}`, and records the full
  hash and its commit date in `corpus.json`. Only the directories
  `memkernel-0-17-supersede-and-canonical-hash`,
  `memkernel-0-18-imported-page-collapse` and
  `memkernel-0-19-experience-library`, `plan.md` before `spec.md`, which must
  exist at that commit (checked with `ls-tree`).
- **code-copilot-team** contributes nothing (pitch, finding 9).

Nothing is fetched, and nothing is written to either repository.

### The extraction rule

Cycle 10's rule, unchanged and not tuned (`specs/wiki-studio-duplicates-121/spec.md`
FR-004 to FR-007), applied through `eval/duplicates/extract.py`'s own
functions, imported read-only, as cycle 12 specified it
(`eval/duplicate_audit/README.md`, "The extraction rule"). An item extracted
badly is kept as written and listed in `held-out/README.md`. An item left out
still takes its ordinal.

Cycle 10's rule takes as decisions the items of every H2 section whose heading
contains "decision" in any case. So memkernel 0-19's `spec.md` section
"Requirements (draft; each names the decision it depends on)" is extracted as
decision pages; each page records its `section_heading`, and
`held-out/README.md` names those sections with their page counts.

### Slugs, pages and `corpus.json`

Cycle 12's, as `eval/duplicate_audit/README.md` ("Slugs, pages and
`corpus.json`") states them:

- **Page slugs**: `ws-<spec name>-<plan|spec>-<nn>` and
  `ws-pitch-<pitch id>-<nn>` for wiki-studio, `mk-<spec name>-<plan|spec>-<nn>`
  for memkernel; `nn` is the item's 1-based ordinal in its file, two digits.
- **Pages** at `held-out/corpus/<repository>/<slug>.md`; an entry's `page` is
  that path relative to `held-out/corpus/`.
- **`held-out/corpus.json`** records both pins and commit dates, the options
  (`wiki_studio_only`), and each page's `page`, `repository`, `spec_path`,
  `line_start`, `line_end`, `form`, `title`, `sha256`, `source_kind` (`spec`
  or `pitch`), `origin_issue` and `section_heading` (the text of the H2 line
  the item sits under, without `## `), and the items under `left_out` by id
  only. Pages are listed sorted by `page`.
- **`origin_issue`**: for a spec page, the integer on the `issue:` line inside
  the `origin:` block of its bundle's `plan.md` frontmatter at the pin, else
  null; for a pitch page, null.
- **Families**: one per repository, `wiki-studio` and `memkernel`.
- **Narrowing** (trigger 1, end of week 1 without the extraction): run with
  `--wiki-studio-only`; memkernel is dropped and `wiki_studio_only` is
  recorded as true.

### Blinding and isolation

**Blinded until the freeze**: every candidate's flags, results and scores. No
candidate runs on a held-out page before `held-out/freeze.json` exists. **Not
blinded**: the candidate rules, published above, and the owner, who reviews
the labels.

**The labeller** never opens `eval/near_copy/audit.py`, any `results/`
directory under `eval/`, or any `report.md`, runs no script, and computes no
token set, overlap, rank or score. Labels are by content only.

### The grouping pass

Cycle 10's labelling, unchanged (`specs/wiki-studio-duplicates-121/spec.md`
FR-013 to FR-016), per family:

- The labeller reads every page of the family, groups pages that answer the
  same question, and gives each in-group pair one disposition of the six with
  a one-line reason that names the question.
- A within-family pair outside every group is unlabelled, so `unrelated`.
- One summary pass over all families (one line per group, one line per page
  in no group) lists the cross-repository pairs, each read before it is
  labelled. An unlisted cross pair is `unrelated`.
- A pitch decision and the spec decision it restates are labelled by content
  like any pair.

Its labels go into `held-out/labels.json`, committed as their own commit.

### The sweep pass

After the grouping commit. For every held-out page, the first 5 pages of its
type in its list under the shipped hint rule:
`eval.duplicate_audit.audit.page_lists` over the whole held-out set, each page
removed from the index for its own query. The main session renders the
distinct unordered pairs, sorted, without ranks or scores, to
`held-out/sweep.json` (with `sweep.py`), as its own commit. The labeller
reads every listed pair not yet labelled and labels it, with one of the six
dispositions and a one-line reason, in `held-out/sweep-labels.json`,
committed separately. `labels.json` is not changed by the sweep pass. No label
is changed by the labeller after its commit.

The sweep ranker is cycle 11's bm25 rule, not a shingle rule; it favours word
overlap, so the report gives recall split by the pass that labelled each
`redundant` pair.

### The review sample

20 pairs drawn by `eval/near_copy/sample.py` with seed 121 from the
within-family pairs labelled false in either label file (`labels.json` or
`sweep-labels.json`): a fixed 16 from
`wiki-studio` and 4 from `memkernel`. A family with fewer false pairs than its
share gives all it has and the rest come from the other family. Within each
family the draw is `random.Random(121).sample(sorted(population), k)`. It is
drawn once, from the last labelling commit's labels (the sweep pass, or the
grouping pass when the sweep is dropped), before any owner change, and never
re-drawn.

### The owner's review and the freeze

**The owner** reviews every true, neutral and `companion` label in both
files, every listed cross pair and the 20 sampled pairs; changes land as
commits before the freeze.

**The freeze.** `held-out/freeze.json` states the counts of both testability
rules and, when either fails, that the verdict is `not testable`, before any
candidate runs on the set; the measurement still runs and is published. No
source is added after labelling starts.

**Trigger 2** (middle of week 2, the sweep pass not started): the sweep pass
is dropped, the labels are the grouping pass alone, and the report says so.
**Trigger 3** (end of week 2, the freeze not landed): the labels freeze as
reviewed by then.

## The time bound

With the switch on, the kind adds at most **10 s** to `findings` on the CI
runner on a 500-page synthetic wiki.

**The synthetic wiki.** The frozen held-out pages cycled to 500 by
`eval.duplicate_audit.audit.synthetic_pages`: page i is held-out page
`i mod N` in `corpus.json` order (N the number of held-out pages); copy
`c = i div N` sits at the page's title-slug path, with `-c<c>` appended to the
stem for `c >= 1`. An `index.md` links all 500 in that order; a `log.md` is
present.

**Measured** as the wall time of one `findings` run with the switch on minus
one with it off, on that wiki. The scorer records its own pass time on this
wiki as an early sign; the kind's test checks the bound. The scan may count
shared triples through an inverted index over triples instead of every pair,
because it gives the same counts; the replay test proves the pairs identical.
If the frozen rule misses the bound, the kind is cut (trigger 5), never
replaced by a rule nobody measured.

## Reported, never binding

Reported beside the verdict and never part of it:

1. Counts per 100 pages (two decimals).
2. False pairs by disposition.
3. Neutral pairs flagged, by disposition.
4. Flagged pairs by pair scope, and by restatement or not.
5. Recall split by the labelling pass that labelled each `redundant` pair.
6. The pages too short to compare.
7. The development counts, copied as committed.
8. The wall times.

**The development-data caveat.** w, the text rule, the three floors and the
guard are development choices, made with some knowledge of the development
data: the cycle 10 report publishes these pairs' overlaps. Cycle 10's 5
`redundant` pairs have been read by four cycles and are all one spec
directory's restatements. The development counts are not evidence that the
rule generalises. The held-out set is the only binding evidence.

**Finding 7's disclosure, recorded as development leakage.** While shaping,
the shaper counted by hand the word triples of the empty-body pair's two
published titles (`cct-routing-effective-endpoint-plan-01` and
`cct-routing-effective-endpoint-spec-01`). They share 3 of 12, so every
candidate misses that pair, and the development stage can find at most 4 of
5. The count set no parameter.

**Post hoc.** Anything found after a run goes only into
`results/post-hoc.json` and a "Post hoc (not binding)" section of the report.
`results/development.json` and `results/held-out.json` are never edited after
their run. A post-hoc reading is computed by its own script,
`eval/near_copy/post_hoc.py`, with its rule in one constant: it imports
`audit.py` read-only, writes `results/post-hoc.json` marked
`"binding": false` and has its own test. `audit.py` is never changed for it,
so the reproduction tests keep proving the scorer's bytes. It never changes w,
the text rule, a floor, the guard, the bar, the stop or selection rule, a
label or a verdict line, and no second reading counts.
