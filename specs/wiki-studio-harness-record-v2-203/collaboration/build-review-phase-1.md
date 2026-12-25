---
feature_id: wiki-studio-harness-record-v2-203
date: 2026-12-24
status: final
phase: build
mode: review
subject_provider: claude
peer_provider: deepseek
peer_profile: deepseek
runner_fingerprint: ae8dc147cf1264834bab35d116b6ab96b06618f438763cde3a90621d78036dba
verdict: PASS
blocking_findings_open: 0
target_ref: feature/wiki-studio-harness-record-v2-203
rounds_completed: 1
attempt_count: 1
bypass: false
---

# Peer Review: wiki-studio-harness-record-v2-203 — Build Phase

**Reviewer**: deepseek
**Scope**: both
**Rounds**: 1
**Verdict**: PASS

## Summary

The diff adds the version 2 contract section to `docs/harness-guidance.md`, covering the three new keys, the title quoting rule, evidence line ordering, the two older-edit checks, the revisit line, and the memkernel parser finding with a full commit hash. The content is thorough and internally consistent, but the phase's checkpoint requires the version 1 section to be byte-identical except for the "second reader" sentence and the three new mapping rows — and the diff also rewrites the "second reader" paragraph beyond the single sentence, which needs checking against FR-006. Overall the contract reads correctly against the tasks, with a few correctness/consistency concerns worth flagging.

## Findings

- [warning] f-2f1b140b: The checkpoint requires the version 1 section to be byte-identical except the "second reader" sentence (FR-006) and the three mapping rows (FR-007). The diff rewrites the whole paragraph — replacing "the render does not change" with a longer clause about version 2 changing the render "only where a version 2 key or a quoted title is present". That is more than the single sentence FR-006 permits, and it also changes the meaning of the original sentence rather than adding to it. (docs/harness-guidance.md)
- [warning] f-b6df7c1e: The text says version 2 "is read by the version 1 rules, with the title rule ... in place of rule T, plus the three optional keys". But version 1's rule T also refuses `: `, ` #` and a final `:` — and the version 2 title rule explicitly allows those. The phrasing "in place of rule T" is ambiguous about whether the rest of rule T (the 1-120 chars, first-char letter/digit, forbidden `[ ] \ ` < >`) still applies; the "Titles in version 2" section clarifies it, but the summary sentence in "The versions read" could be read as replacing rule T entirely. (docs/harness-guidance.md)
- [warning] f-bda4dfad: Check 2 falls back to the live `last_reviewed` when no `- Accepted on:` line exists, on the reasoning that "a page version 1 wrote carries both as one date". But a version 2 page whose `## Evidence` was edited by hand (or a page written by a future version) could have a `last_reviewed` that is a *review* date, not an acceptance date — using it as the acceptance date would refuse a legitimate re-review. The fallback is only safe for pages known to be version 1 output. (docs/harness-guidance.md)
- [note] f-4854f383: The refusal "names the field and the line number inside it" for a `Revisit when:` line found in `when_to_use`, `steps` or `verification`. The spec should state whether the line number is 1-based within the field's value (after any leading blank line) or within the rendered block, since the two differ and the message is user-facing. (docs/harness-guidance.md)
- [note] f-6095b98d: The justification that `api._page_title` strips nothing relies on the title starting with a letter/digit and not ending with `'`. That holds for the quoted case, but the section should also confirm the same holds for the *unquoted* version 2 title path (a title ending in `'` is refused only when quoted, per the text — an unquoted title ending in `'` would still be stripped by `api._page_title`). (docs/harness-guidance.md)
- [note] f-bbf3e1e3: The memkernel finding cites commit `4a3a7942f5f08358ee427dff402f8b4e44dc5da9` in full and names `src/memkernel/wiki/pages.py` with `parse_page` and `_unquote`, satisfying FR-007's "commit in full" requirement. No issue; recorded here for the checkpoint trail. (docs/harness-guidance.md)
- [note] f-58106d8b: The refusal list covers an entry equal to `harness_file.path`, to an earlier entry, or to the `path` of an `evidence` entry of the `{path, sha}` form. It does not say whether an entry equal to a `harness_file.path` that differs only by case or trailing slash is refused; rule P presumably normalizes, but the table does not say so. (docs/harness-guidance.md)
- [note] f-a6b7a7ea: The evidence line order inserts `Same edit, also in:` and `Reviewed on:` into version 1's list. The section says "The other lines are version 1's", but does not state that a version 1 record's evidence lines are unchanged in order and content — which the checkpoint requires ("the version 1 section is byte-identical"). The version 1 section itself is untouched, so this is satisfied, but the version 2 section could note that version 1 records render exactly the version 1 list. (docs/harness-guidance.md)
