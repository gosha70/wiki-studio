# Origin alignment check — wiki-studio-near-copy-121 (spec amendment)

Gate: run 1 ended at the pause after US3 and was not resumed. Its evidence PR
#171 was opened by hand. The external review passed it at `c1fb755`, after the
advisory DeepSeek review was answered: four test checks were added and every
other point was explained on the PR. The PR merged as c95fe32 on 2026-12-05
with a merge commit. Its last commit, `aba0df3`, is a merge of main into the
branch made by "Update branch". It brings in only PR #170's two reviewed lines,
and main equals the reviewed `c1fb755` plus those lines. Its report's stage
line is `Development stage: stop`. This amendment is FR-039's spec PR: it sets
the verdict and records the triggers. There is no run 2, so it writes no new
settings. The earlier record (`origin-alignment-2026-12-04-1822.md`) covers
the approval in #169 and stays as written.

What run 1 established (`eval/near_copy/report.md`):
- The protocol froze in US1 (`16a66c3`) before `audit.py` existed
  (`a27adc9`). Its review-sample sentence was clarified to "either label
  file" before sign-off (`231ce2d`), and FR-009 was clarified on main in PR
  #170. The owner signed off at both pauses in the owner's own name.
- On cycle 10's 299 frozen pages (5 `redundant` pairs), `jaccard-0.50`
  flagged 0, `jaccard-0.30` flagged 1 (1 of 5 found, 0 false) and
  `containment-0.80` flagged 0. No candidate found 3 of 5, so trigger 0
  fired. No held-out page was extracted or labelled.
- `development.json` records the scorer's sha256, which equals `audit.py` as
  merged. The byte-for-byte reproduction holds.

This amendment commit does these things:
- **spec.md**, FR-039: the verdict is `stop`. Trigger 0 fired and triggers
  1-5 never applied. US4-US11 are cut and there is no run 2.
- **plan.md:** departure 16 (the stop, the hill charts, PR #170 and the
  "Update branch" merge).
- **tasks.md:** the note above US4.
- **automation.json:** unchanged (run 1's settings; no run 2).
- **Both hill charts:** S1 and S2 done; S3-S6 cut (left uphill). S4 stays
  uphill because the binding held-out measurement never ran. The pitch's
  chart is a copy of the bundle's.
- **This record.**

Origin: wiki-studio issue #121, as in the earlier record. Issue 121 stays
open with four measurements as its evidence: cycle 10 (title and first
paragraph, 3 of 8), cycle 11 (the writing-time hint, shipped), cycle 12
(mutual rank, stop) and this one (word triples, stop). No PR closes it.

Working claim, updated for the outcome:
> A near-copy audit by word-triple overlap over a page's title and body, at
> the three frozen floors with at least 3 shared triples, finds almost none
> of the known near-copies in cycle 10's frozen corpus. The best candidate
> finds 1 of 5 with no false pair, against the 3 the stop rule needed. No
> `near-copy` kind is built, nothing changes in `findings` or under `src/`,
> and no CHANGELOG entry is written. No model; no release step.

Origin items, mapped: as in the earlier record. The change is S3-S6, cut by
trigger 0.

Mismatches: departure 16 (the outcome), recorded in plan.md.

Verdict: aligned
Confidence: high
