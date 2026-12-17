<!--
The comment body for gosha70/code-copilot-team#552. Not posted by the build:
the owner posts it after the wiki-studio build PR merges, replacing
{build_pr} with that PR's link and {guide_permalink} with a permalink to
docs/harness-guidance.md, section "The accepted-edit record, version 1", at
the merge commit.
-->

**wiki-studio: skill and tool-guidance pages from accepted edits**

{build_pr} gives the "Skills / tool guidance" component an input:
wiki-studio's accepted-edit record, version 1 ({guide_permalink}). One JSON
object per accepted edit becomes a reviewable proposal for a
`workflows/<slug>.md` page that cites the edited harness file, the task and
the evidence. A human promotes it; nothing is published automatically. The
record is wiki-studio's own and provisional. It is not a proposal for the
epic's harness patch schema.

**Mapping to memkernel's lesson, version 1** (read at memkernel `434a511`),
22 rows: 4 the same, 1 renamed, 2 with the same name and a different shape,
9 only in the record, 6 only in the lesson (not read). The fields that
differ:

- `harness_edit_version` here is `schema_version` in the lesson: the integer `1` here, the string `"1"` there.
- `task_ref`: one citation object here (an issue, PR or URL); free text in the lesson.
- `evidence`: here each entry is a citation object or an opaque reference; in the lesson, a list of opaque strings. An opaque reference here is a lesson evidence string.
- Only in the record: `slug`, `title`, `accepted_on`, `change_summary`, `when_to_use`, `steps`, `verification`, `related`, `harness_file`.
- Only in the lesson, not read: `applicability`, `repo`, `task_type`, `confidence`, `expires_at`, `created_at`.

`component`, `decision`, `evidence_schemas` and `reviewed_by` are the same.
The record takes only `accepted` and the components `skill` and
`tool_guidance`.

**The second reader.** When the epic's patch schema exists, wiki-studio adds
a reader for it, chosen by its version key, onto the same internal value. The
render does not change, and version 1 stays readable.

This asks nothing of any other repository's code.
