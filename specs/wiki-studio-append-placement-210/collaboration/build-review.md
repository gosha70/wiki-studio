---
feature_id: wiki-studio-append-placement-210
date: 2026-12-26
status: final
phase: build
mode: review
subject_provider: claude
peer_provider: deepseek
peer_profile: deepseek
runner_fingerprint: ae8dc147cf1264834bab35d116b6ab96b06618f438763cde3a90621d78036dba
verdict: PASS
blocking_findings_open: 0
target_ref: feature/wiki-studio-append-placement-210
rounds_completed: 1
attempt_count: 1
bypass: false
---

# Peer Review: wiki-studio-append-placement-210 — Build Phase

**Reviewer**: deepseek
**Scope**: both
**Rounds**: 1
**Verdict**: PASS

## Summary

The diff implements US1 faithfully: `markers.py` is a pure module importing only `fact_diff` and `schema`, `lint_wiki` calls `marker_problems` for every `index.md`/`log.md`, and the tests cover FR-001 forms, FR-002 section rules (with a markdown-it differential test), and FR-003 refusals including the near misses and the stray-backtick case. The `fact_diff._scan_blocks` refactor is careful and the `comments=True` extension is scoped as the spec describes. I found one correctness concern in the marker-problem loop's interaction with `_has_wiki_studio_comment` and one minor robustness note; neither blocks the phase.

## Findings

- [warning] f-b59bd5c4: A line that starts with `<!--` (after lstrip) skips code-span stripping entirely, so a line like `<!-- note --> \`<!-- wiki-studio: typo -->\`` is reported as an unknown marker even though the wiki-studio text sits inside a code span. The test `test_a_line_that_starts_with_a_comment_has_no_code_spans` asserts this behavior, but it is a deliberate divergence from CommonMark (a code span after an HTML comment on the same line is still a code span) and could surprise a user who writes a note comment followed by a quoted marker. It is consistent with the spec's "one-line HTML comment ends a paragraph" rule only if the spec intends the whole line to be comment territory; worth confirming against FR-003's wording. (src/wiki_studio/markers.py)
- [note] f-e778b036: The conditional expression is correct but hard to read; a reader has to parse the ternary precedence to see that `is_index` selects between two membership tests. A small helper or an explicit `if is_index: known = marker in INDEX_MARKERS else: known = marker == LOG_MARKER` would be clearer and less error-prone if the condition is ever extended. (src/wiki_studio/markers.py)
- [note] f-0256ebdd: When a setext heading's paragraph contains a blank line inside a list item (lazy continuation), `paragraph_start` is the first line of the paragraph, but `lines[paragraph_start:i]` may include lines that were blanked by an earlier fence pass in `_without_fences` callers — here `_scan_blocks` runs on the raw body so it is fine, but `markers._read_body` blanks frontmatter and fences *before* calling `_scan_blocks`, so a setext heading whose paragraph spans a blanked fence line would join empty strings. In practice a fence cannot sit inside a setext paragraph, so this is theoretical; noting for awareness. (src/wiki_studio/fact_diff.py)
- [note] f-55dcafd1: The differential test compares heading spans and setext text against markdown-it, which is exactly what task 3 asks for, and the scope exclusions (blockquotes, link reference definitions, HTML blocks other than one-line comments) are named in the docstring as required. Good. (tests/test_markers.py)
- [note] f-e0f46a8c: The added line matches the task's requirement ("its line in `CLAUDE.md`'s layout list") and states the "never imports lint" invariant. Good. (CLAUDE.md)
