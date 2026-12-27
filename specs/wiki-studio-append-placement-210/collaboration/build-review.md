---
feature_id: wiki-studio-append-placement-210
date: 2026-12-27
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

The phase implements US2 cleanly: `placement.py` provides pure placement functions, `promoter._apply_edits` collects root appends and places them after the edit loop, `PromoteResult.placements` is threaded through both dry and real runs, the CLI prints placement lines on dry run, and `append-placement` is advertised in `CAPABILITIES`. Tests cover SC-1 (byte-identical no-marker behavior), the US2 scenario through `api.promote` and the CLI, wrapped entries, empty sections, subsections, missing root files, and directory index appends. I found no blocking correctness defects; a few warnings and notes follow.

## Findings

- [warning] f-b6180e2b: If `text` is empty (`parts == []`) and `at` contains key `0`, `_insert` falls through to `_append_at_end(joined, tail)` where `joined == ""`; `_append_at_end` then does `"" + "\n" + block`, producing a leading blank line that today's append would not produce. In practice root `index.md`/`log.md` always exist with frontmatter, so this is latent, but the function's contract ("at the line count, appended") is violated for empty input. (src/wiki_studio/placement.py)
- [warning] f-dfcf702d: `_after_section` iterates `range(last, marker.section_end)` where `last = marker.line - 1`. If `marker.section_end` is exclusive and equals `marker.line` (a marker on the last line of its section with no following lines), the range is empty and `last + 1 == marker.line`, which is correct. But if `section_end` is inclusive in `MarkerAt`, the loop reads one line past the section and could pick up a blank-then-content line from the next section. Verify `MarkerAt.section_end` semantics against `markers.py`; the tests pass, so this is likely fine, but the off-by-one is worth a comment. (src/wiki_studio/placement.py)
- [warning] f-9117fd81: The check normalizes the edit path but compares against the bare filename (`"index.md"`). An edit path like `"./index.md"` normalizes to `"index.md"` and matches (good), but a path like `"wiki/index.md"` or an absolute path would not match and would fall through to `_apply_edit`, which would then append at the end of a non-root file — arguably correct, but the docstring says "any spelling of the path" which overstates it. Also `_wiki_write_target(edit.path, stage_dir)` is called with the un-normalized path; confirm it rejects traversal consistently with `_apply_edit`. (src/wiki_studio/promoter.py)
- [note] f-9788ec1b: `normpath` on a link target like `"../workflows/x.md"` yields `"../workflows/x.md"`, whose first component is `".."`, correctly returning `None`. But a target like `"workflows/../concepts/x.md"` normalizes to `"concepts/x.md"` and resolves to `concept` — reasonable. A target with a leading `./` normalizes away. This looks correct; noting only that `md_links` must already strip fragments and reject absolute URLs, which the tests confirm. (src/wiki_studio/placement.py)
- [note] f-2546f0be: The SC-1 test reimplements today's append logic in the test, which is what task 4 asked for. It is a faithful copy of the append branch, but it will silently drift if `_apply_edit`'s append branch changes later. Consider a comment pinning the commit (`30fd59b` is already cited) and a periodic check that the copy still matches `_apply_edit`. (tests/test_placement.py)
- [note] f-f091fee9: The docstring says a setext heading's text lines are joined by a space, and the test `test_a_setext_heading_and_two_markers_in_one_section` expects `"Pages of the wiki"`. Confirm `MarkerAt.heading` in `markers.py` actually stores the joined text (not the raw underline-inclusive lines); the test passes, so it does, but the coupling between `markers.MarkerAt.heading` format and `Placement.heading` format is implicit. (src/wiki_studio/placement.py)
- [note] f-234c6d26: If a future placement kind is added, it silently prints "at the end of the file". A defensive `else` that raises or prints the raw `where` would surface the omission. (src/wiki_studio/cli.py)
- [note] f-5e292553: The function checks `_indent(lines[j])[0] < item_column` before checking `"-->"`, so a `-->` on a less-indented line closes the comment at that line's index (returning `j`), which means the `-->` line itself is not consumed as part of the comment. CommonMark would close the comment at the `-->` and the line is part of the comment's end. This is a subtle edge; the randomized CommonMark test passes, so the behavior matches `markdown-it` for the generated cases, but the ordering of the two checks is worth a comment. (src/wiki_studio/fact_diff.py)
