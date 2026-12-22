---
feature_id: wiki-studio-gate-check-75
date: 2026-12-07
status: final
phase: build
mode: review
subject_provider: claude
peer_provider: deepseek
peer_profile: deepseek
runner_fingerprint: ae8dc147cf1264834bab35d116b6ab96b06618f438763cde3a90621d78036dba
verdict: PASS
blocking_findings_open: 0
target_ref: feature/wiki-studio-gate-check-75
rounds_completed: 1
attempt_count: 1
bypass: false
---

# Peer Review: wiki-studio-gate-check-75 — Build Phase

**Reviewer**: deepseek
**Scope**: both
**Rounds**: 1
**Verdict**: PASS

## Summary

This is a documentation-only change: a new 241-line mapping document (`eval/composition/gate-check-mapping.md`) plus a hill-chart status flip for S1. The mapping is unusually rigorous — every claim is anchored to a file:line at a pinned commit, the memkernel checkout is hashed before and after, and the page-set check is done by reading the tree listing rather than running code. I found no correctness defects in the document's own claims that I could verify from the diff; the findings below are about verifiability, a few internal-consistency risks, and the fact that the hill flip is premature relative to the S1 name ("reviewed before code").

## Findings

- [note] f-86274da0: The document pins the run base to `65ce600` but the phase commit is `06fe5d1`; the mapping is committed on top of the base it describes, which is fine, but a reader cannot tell from the document alone whether the mapping was written against `65ce600` or `06fe5d1`. The "unchanged between f5f69ea and HEAD" claim uses `HEAD`, which at write time may have been `65ce600` or `06fe5d1`. (eval/composition/gate-check-mapping.md)
- [note] f-c5067e03: The document reports that `git diff --stat <pin> origin/main -- <path>` was refused because the session's git permission check read the commit argument as a path, and substitutes `log <pin>..<origin/main>` plus `rev-parse <pin>:<path> <origin/main>:<path>`. The substitute is sound for "is the blob identical", but it does not prove the file was not deleted and re-added with identical content, nor that no other file in `memkernel_ops.py`'s import graph changed. The claim "nothing here is left uncovered" is slightly stronger than the evidence. (eval/composition/gate-check-mapping.md)
- [note] f-29aed49f: The checkout fingerprint is `git status --porcelain  (eval/composition/gate-check-mapping.md)
- [note] f-aaae952b: The page-set equality claim (24 = 24, no differing pages) is the load-bearing evidence for "on the governed fixture wikis the two sets are equal" in the "Landed pages" row. It is asserted from a hand-read `ls-tree` listing. That is defensible for 13 wikis with 2 files each, but it is the one claim in the document that a reader cannot cheaply re-verify without redoing the same manual read. (eval/composition/gate-check-mapping.md)
- [note] f-865fb59b: The third disagreement case ("two different invalid-UTF-8 byte strings that decode alike") is described as "both `no_archive`; plan, departure 4". This is a real edge but it is stated without the concrete byte pair, so a reader cannot confirm the claim without reconstructing it. Given the document's otherwise-excellent anchoring, this is the weakest-evidenced row. (eval/composition/gate-check-mapping.md)
- [note] f-817b8136: The row notes that memkernel's `landed` follows `sorted(wiki.rglob(...))` (pathlib order) which "can differ from the function's plain string sort when one directory name is a prefix of another". This is correct but the consequence is not stated: the function's `landed` list will not be byte-identical to memkernel's on such fixtures, so any downstream comparison of the two results must compare as sets. The "Breach order and multiplicity" row says "compare them as sets" for `breaches` but not for `landed`/`approved`/`unreviewed_drafts`. (eval/composition/gate-check-mapping.md)
- [note] f-f3cd9676: The claim "it cannot land through the gate, because `status` is a required key (`schema/__init__.py` 115) and promote is lint-gated, so it is `no_receipt` in both" depends on the page having no receipt. A page without `status` that *does* have a receipt (e.g. written by an older promoter, or by hand alongside a forged receipt) would be `unreviewed_draft` for memkernel and `no_approval` for the function — a fourth disagreement case not listed. The document's "three cases" enumeration is therefore incomplete under adversarial input. (eval/composition/gate-check-mapping.md)
- [note] f-2ca553c0: S1 is named "The mapping, reviewed before code". The mapping is written, but the owner's review (the "reviewed" half of the name) has not happened — this PR is the review request. Flipping S1 to `downhill` before the review lands is a small process inconsistency; the hill chart will show S1 as done before the review that gates it. (specs/wiki-studio-gate-check-75/hill.json)
- [note] f-98616a6d: The section maps four memkernel tests to FR-018 case 14 and declares two "not applicable". The two not-applicable cases are correctly reasoned, but the section does not say what *replaces* them in wiki-studio's own test suite — i.e. whether FR-018 case 14 has a test that exercises the `__all__` export (case 5's analogue) and the no-CLI property (case 6's analogue). If those are untested, the mapping is complete but the test plan has a gap. (eval/composition/gate-check-mapping.md)
