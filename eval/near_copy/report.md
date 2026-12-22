# The near-copy study: report (issue 121)

This report gives the measurements that `README.md` in this directory defines
and that `protocol.json` freezes. The text rule, w, the three candidates and
the guard, the dispositions, the bar, both testability rules and the
development stage's stop and selection rules were committed, reviewed by the
owner and pinned by sha256 (`tests/test_near_copy_frozen.py`) before the
scorer existed. Every figure here is copied from `results/development.json`
and `results/development-timing.json` as recorded.

## How to rerun both sets

```
python -m eval.near_copy.audit --set development
python -m eval.near_copy.audit --set held-out
```

Each run first checks the set's frozen inputs and refuses, exiting 1 and
writing nothing, on any difference. The development set is cycle 10's frozen
corpus and labels (`eval/duplicates/`). The held-out set runs only once
`held-out/freeze.json` exists and `results/development.json` says `go` and
names a selected candidate; neither holds, so the second command refuses.
The scorer runs no git, calls no model, opens no network connection, uses no
FTS5 and reads nothing outside the repository, so CI reruns it:
`tests/test_near_copy_development.py` writes its output to a temporary
directory (`python -m eval.near_copy.audit --set development --out-dir DIR`)
and checks that `development.json` equals the committed file byte for byte.
That is a reproduction of the committed bytes, not a new reading.
`development-timing.json` is checked for its keys only, since a rerun's wall
time never matches.

## The development stage

At the pause after the scorer, the main session ran the development stage
once and committed `results/development.json` and
`results/development-timing.json` as written, as their own commit. The set
holds 299 decision pages, 0 of them too short to compare (fewer than 3
tokens). The frozen labels hold 5 `redundant` pairs (n), and 3 `supersedes`
and 0 `conflicting` pairs, which are neutral: never counted as found or as
false. The pass over the set took 0.17943 wall seconds, as recorded (not
binding).

Each candidate, as recorded, in the protocol's order. "Found" counts the
flagged `redundant` pairs; "False" the flagged `companion`,
`distinct-by-precondition` and `unrelated` pairs, an unlisted pair counting as
`unrelated`.

| Candidate | Flagged | Found | False | Neutral flagged | False `companion` | False `distinct-by-precondition` | False `unrelated` | Flagged per 100 pages | Found per 100 pages | False per 100 pages | Neutral per 100 pages | Too short |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `jaccard-0.50` | 0 | 0 of 5 | 0 | 0 | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0 |
| `jaccard-0.30` | 1 | 1 of 5 | 0 | 0 | 0 | 0 | 0 | 0.33 | 0.33 | 0.00 | 0.00 | 0 |
| `containment-0.80` | 0 | 0 of 5 | 0 | 0 | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0 |

The one flagged pair, as recorded (the two corpus pages, the shared, union
and smaller triple counts, the label, the pair scope and the restatement
rule):

```
code-copilot-team/routing/cct-routing-effective-endpoint-plan-02.md code-copilot-team/routing/cct-routing-effective-endpoint-spec-02.md 46/127/67 redundant one-feature a
```

It is a restatement under rule (a), one spec directory. No candidate found a
pair that is not a restatement.

The stop rule per candidate (trigger 0): the stage says `go` only if at least
one candidate finds at least 3 of the 5 `redundant` pairs with its false pairs
not above the pairs it finds.

| Candidate | Found | False | Found at least 3 | False not above found | Meets the stop rule |
|---|---|---|---|---|---|
| `jaccard-0.50` | 0 | 0 | no | yes | no |
| `jaccard-0.30` | 1 | 0 | no | yes | no |
| `containment-0.80` | 0 | 0 | no | yes | no |

No candidate finds 3 of the 5, so no candidate is selected and the stage
line, as recorded, is:

Development stage: stop

These counts never decide a pass and are not evidence that the rule
generalises. The candidates are not run on this corpus again for any reading.

**The caveat.** w, the text rule, the three floors and the guard are
development choices, made with some knowledge of the development data (the
cycle 10 report publishes these pairs' overlaps); cycle 10's 5 `redundant`
pairs have been read by four cycles and are all one spec directory's
restatements; the development counts are not evidence that the rule
generalises; the held-out set is the only binding evidence.

**The leakage.** Finding 7's disclosure, recorded as development leakage:
while shaping, the shaper counted by hand the word triples of the empty-body
pair's two published titles (`cct-routing-effective-endpoint-plan-01` and
`cct-routing-effective-endpoint-spec-01`); they share 3 of 12, so every
candidate misses that pair and the development stage can find at most 4 of
5; the count set no parameter.

## The held-out stage

The held-out stage has not run: no held-out page has been extracted, no
label written and no candidate run on a held-out set. With the stage line at
`stop`, the bet stops here (trigger 0): no held-out set is built, the
`near-copy` kind is not built, and issue 121 stays open.
