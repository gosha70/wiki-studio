---
feature_id: wiki-studio-harness-guidance-154
date: 2026-12-15
status: final
phase: build
mode: review
subject_provider: claude
peer_provider: deepseek
peer_profile: deepseek
runner_fingerprint: ae8dc147cf1264834bab35d116b6ab96b06618f438763cde3a90621d78036dba
verdict: PASS
blocking_findings_open: 0
target_ref: feature/wiki-studio-harness-guidance-154
rounds_completed: 1
attempt_count: 1
bypass: false
---

# Peer Review: wiki-studio-harness-guidance-154 — Build Phase

**Reviewer**: deepseek
**Scope**: both
**Rounds**: 1
**Verdict**: PASS

## Summary

This commit adds a single documentation file (`docs/harness-guidance.md`) that specifies the accepted-edit record contract for the harness-guidance feature, plus a hill-chart status update. No executable code is introduced, so correctness review focuses on the internal consistency, precision, and implementability of the contract as written. The document is unusually thorough and self-consistent; findings are limited to a few ambiguities and one potential spec-vs-implementation gap that could cause divergent behavior.

## Findings

- [warning] f-a63f4a4c: The spec says N is "a JSON integer from 1 to 999999999 (not a boolean)", but does not state whether a JSON number like `1.0` or `1e2` (which parse to float in most JSON decoders) is refused. The mapping section notes "a value of a type no field takes, such as a tuple, a float or `None`, is refused", which implies floats are refused, but the citation rule itself does not restate this, leaving a reader to infer it from a later paragraph. (docs/harness-guidance.md)
- [warning] f-f82b3980: The rule says "The authority (the text between `//` and the next `/`, `?`, `#` or the end) holds no `@`" and then "The authority is a host with an optional port." It does not state what happens to an empty authority followed by a path (e.g. `https:///path`) beyond listing `https:///missing-host` as refused — the refusal is asserted but the rule that produces it (host must be 1-253 chars of labels) is only implied. A reader implementing from the rule text alone could accept `https:///x` if they check `@` and port but not host non-emptiness. (docs/harness-guidance.md)
- [warning] f-a02a8f53: Rule (b) refuses "a non-blank line indented less than k" while a fence opened at indent k is open, "its closing line included". But the closing line of a fence opened at indent k is by CommonMark allowed to be indented up to 3 spaces regardless of k (a closing fence may be indented 0-3 spaces). If k > 3 (e.g. a fence indented 4 spaces under a list item), the closing line at indent 0-3 would be refused by (b) even though CommonMark closes the fence there. This may be intentional (conservative refusal), but the text does not say so, and the "Allowed" bullet says "a fence indented under a numbered step (`1. Run:` then a fence at three spaces whose lines are indented three spaces too)" — implying k=3 is the supported case. Clarify whether k>3 fences are refused outright or whether (b) is deliberately stricter than CommonMark. (docs/harness-guidance.md)
- [note] f-995afc6b: The justification counts "8 fixed lines before its closing marker (the opening marker, `page_type`, `slug`, `title`, `status`, `last_reviewed`, `sources:` and `page_id`)" — that is 8 lines including the opening `---`, then "2 lines for the harness file, at most 2 for the task and 2 per citation. With 16 citations it closes by line 45". 8 + 2 + 2 + 32 = 44, plus the closing `---` = 45. The arithmetic is correct, but the phrase "closes by line 45" should be checked against the linter's actual rule ("closes by line 50") — 45 ≤ 50 holds. No change needed; noting for the record that the count is internally consistent. (docs/harness-guidance.md)
- [note] f-0013900e: The spec says "two records accepted on one day are applied in the order they arrive, and the reviewer's diff and the update's `base_sha256` guard them." This is a reasonable design, but it means the outcome of applying two same-day records depends on arrival order, which is not a function of the records alone. The spec acknowledges this ("Pending proposals are not consulted") and explains the guard. This is a deliberate trade-off, not a defect, but worth flagging that the contract is order-dependent for same-day records. (docs/harness-guidance.md)
- [note] f-338e7d91: The mapping table marks `task_ref` as "same name, different shape (a citation object here; free text in the lesson)". This is accurate but the "Verdict" column says "same name, different shape" which is not one of the verdict vocabulary used elsewhere ("renamed", "same", "not in the lesson"). Minor inconsistency in the verdict vocabulary. (docs/harness-guidance.md)
- [note] f-8f997b9c: The spec correctly notes that 500,000 random blocks are a sample, not a proof, and that "the tests that place each refused block into a page and parse it are what guard the rule." This is good practice. However, the spec does not name where those tests live or what they assert (e.g. "parse with a CommonMark parser and assert the page has exactly five H2 headings"). Since this is a contract document, naming the test file or the assertion would help implementers. (docs/harness-guidance.md)
- [note] f-917e02b4: The spec says "A value of a type no field takes, such as a tuple, a float or `None`, is refused (exit 4)." This is clear for the mapping path, but the JSON path already refuses floats/None by JSON type rules. The mapping path is presumably for programmatic callers. The spec does not say whether a mapping with a non-string key (e.g. `{1: "x"}`) is refused or coerced; JSON keys are always strings, so this only affects the mapping path. (docs/harness-guidance.md)
- [note] f-d0c16a28: The spec refuses `@` in the authority to prevent publishing credentials. This is correct and well-motivated. One edge case: a URL like `https://host/path@foo` has `@` in the path, not the authority, and is allowed — which is correct, since the `@` is not userinfo. The rule as written ("The authority ... holds no `@`") correctly scopes the check to the authority. No change needed; confirming the scoping is correct. (docs/harness-guidance.md)
