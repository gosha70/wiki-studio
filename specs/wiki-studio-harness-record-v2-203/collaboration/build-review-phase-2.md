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
rounds_completed: 2
attempt_count: 1
bypass: false
---

# Peer Review: wiki-studio-harness-record-v2-203 — Build Phase

**Reviewer**: deepseek
**Scope**: both
**Rounds**: 2
**Verdict**: PASS

## Summary

The Round 2 diff implements US2 (tasks 5–10) and addresses the Round 1 findings: the v1 byte-frozen test, `READ_VERSIONS = (1, 2)`, the v2 reader and render, the two older-edit checks, the quoted title through every reader, and the `formats` row. The builder's resolutions for f-ba4e96b0, f-d8602d3c, f-718292ff and f-73863af2 are verified correct against the code. One Round 1 finding (f-1298404b) was deferred by the builder as spec-mandated; the spec text confirms the fallback is FR-004a's rule, so it is not a defect in this diff, but the false-refusal case it describes remains a real behavioral consequence worth the owner's attention.

## Findings

- [note] f-d9ac16dd: The deferred f-1298404b case is real: when the live page has no `- Accepted on:` line and `last_reviewed` has moved forward (a re-review), a v2 record with `accepted_on` equal to the original acceptance date and `reviewed_on` equal to the new `last_reviewed` is refused with "the live guidance was accepted on <last_reviewed>, after this edit was accepted on <accepted_on>". The builder is right that FR-004a mandates the fallback, so this is not a code defect against the spec; the test `test_the_live_acceptance_date_is_the_evidence_line` pins the refusal. Flagging for the owner: if a re-review of a page without an Accepted-on line should pass, FR-004a's fallback sentence needs to change. (src/wiki_studio/harness_guidance.py)
- [note] f-3ea44b5d: Verified the builder's resolution of f-ba4e96b0: `fact_diff._without_fences` blanks each fenced line with `''` and preserves line count, and `_check_revisit_lines` runs only after `_read_block` accepted the block (rule M refuses every other line separator `splitlines()` knows). The new conflict case with a fenced block before the `Revisit when:` line pins the reported number (`steps: line 6`). No defect. (src/wiki_studio/harness_guidance.py)
- [note] f-46b3fd02: Verified the builder's resolution of f-d8602d3c: `_check_repo_path` is a pure function of the entry, so a second copy of an invalid entry fails rule P again and is reported as a rule-P problem, never as "repeats an earlier entry". Adding the entry to `seen` before the `continue` would raise `TypeError` for an unhashable entry (a dict or list), which rule P currently reports as "must be a string". No defect. (src/wiki_studio/harness_guidance.py)
- [note] f-1a813910: Verified the builder's resolution of f-718292ff: the test now loops over `QUOTED_TITLES + PLAIN_V2_TITLES`, so `Say "hi" first` and `Retry#1` go through `lint._field`, `review.frontmatter_value`, `api._page_title`, `yaml_lite.unquote` and `yaml_lite.parse_frontmatter`. None of them begins or ends with a quote, so no reader strips anything. No defect. (tests/test_harness_guidance.py)
- [note] f-6c2d9d31: Verified the builder's resolution of f-73863af2: the section exists (line 382, from US1), lists versions 1 and 2 as read, says any other version is refused (exit 4), and says `info --json` reports `formats.harness_edit: 2`. Matches `READ_VERSIONS = (VERSION_1, VERSION_2)` and `HARNESS_EDIT_FORMAT_VERSION = 2`. No defect. (docs/harness-guidance.md)
- [note] f-d5eb91b6: The version dispatch is sound: a v2 record gets v2's rules, any other record (including an unread version) gets v1's, so a v3 record with a v2 key is refused as "not a key of version 1" — the test `test_a_version_1_record_refuses_the_version_2_keys` pins this. The `revisit_given` flag is computed before the loop and only set for v2, so a v1 record with a `Revisit when:` line in a block is read as a plain block line (pinned by `test_a_revisit_line_in_a_block_of_a_record_without_the_key_is_read`). No defect. (src/wiki_studio/harness_guidance.py)
- [note] f-92279217: The Evidence-section scan blanks fenced code first, so an example page shown in a `steps` block is not read (pinned by `test_an_example_page_in_a_fence_is_not_the_live_acceptance_date`). The section runs from its first `## Evidence` heading to the next level-1 or level-2 heading, and the `- Accepted on:` line is matched with `fullmatch` on `rstrip()`ed lines. Sound. (src/wiki_studio/harness_guidance.py)
- [note] f-f9ffaea8: A v1 record has no value any v2 branch reads (rule T refuses every title that would be quoted), so it renders as before — pinned by `TestVersion1Frozen` and `test_a_version_2_record_without_its_keys_renders_the_version_1_page`. The `page_date` property falls back to `accepted_on` when `reviewed_on` is None, so a v2 record without `reviewed_on` renders `last_reviewed: <accepted_on>`. Sound. (src/wiki_studio/harness_guidance.py)
- [note] f-642e144a: The v1 byte-frozen test covers minimal, tool_guidance, full, accepted-structure and guide-example records, and asserts the index and log lines and the up-to-date read of a page promoted before v2. Thorough; no gap found. (tests/test_harness_guidance.py)
- [note] f-22fc7f85: The module now imports two private helpers from `fact_diff`, and `TestInvariants.ALLOWED_MODULES` was updated to include `fact_diff`. This is consistent with the existing pattern of importing private helpers from `promoter` and `revisions`, and the invariant test pins the allowed set. No defect. (src/wiki_studio/harness_guidance.py)
