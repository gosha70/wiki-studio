<!--
The comment body for issue 154. Not posted by the build: the owner posts it
after the build PR merges, replacing {build_pr} with that PR's link and
{date} with the posting date (YYYY-MM-DD).

Written at the end of phase 5 of the run, which could not read the issue
and rated the pitch's paraphrase of its Proposal steps. On 2026-12-16 the
main session read issue 154 itself (`gh issue view 154`) and replaced the
table with one row per checkbox of the issue's "Acceptance criteria", in the
issue's own words; the evidence is the same (FR-030).

The "CLI and info" paragraph below was rewritten by the main session on
2026-12-16 after US4 was rebuilt (f9eb249): the first run's phase 4 had
applied cut 2 without its trigger, and the owner did not take the cut.
-->


## Status, {date}

{build_pr} merged. It added:

- **The accepted-edit record, version 1**: a JSON object that whatever
  accepts a harness edit writes, with each field's type, limits and refusal
  rule, the unsafe-text, existing-page and older-record rules, and the exit
  code of each refusal (4, 5, 6, 7 or 9; no new code). The owner reviewed it
  before any code was written. It is in `docs/harness-guidance.md`, "The
  accepted-edit record, version 1".
- **The function** `api.propose_guidance(record, paths, *, by=None)`. It
  reads one record, renders it without a model into a `workflows/<slug>.md`
  page (the existing `workflow` page type), lints it in a private staging
  directory, and writes one proposal: a create, or an update guarded by the
  live page's sha256. It never promotes, never approves and calls no model.
- **The guide**: the flow from record to approved page, what review means
  here, how to read an update's diff, drift, stale proposals, interrupted
  promotions, and the rollback procedure on existing verbs.
- **The command-line option** `propose --harness-edit FILE` and the `info`
  advertisement (below).
- One README paragraph and a CHANGELOG `[Unreleased]` entry. Nothing was
  released.

**CLI and info.** `wiki-studio propose --harness-edit FILE` makes the same
call from the command line and refuses `--promote`, `--name` and
`--rationale` (exit 4); giving it with `--from` is a usage error. `info`
advertises the `harness_edit: 1` format and the `harness-guidance`
capability.

**The record format.** The record is wiki-studio's version 1 until the
Harness² epic's patch schema exists. It is provisional until a real accepted
edit has used it. When the patch schema exists, it gets its own reader onto
the same internal value, and version 1 stays readable.

### Acceptance criteria

| Criterion (issue 154) | Status | Evidence |
|---|---|---|
| Accepted harness edits can produce a proposed wiki diff. | met | an accepted record becomes one wiki-studio proposal: a create, or an update guarded by the live page's sha256. The proposal holds full pages, not a diff file; an update's diff is the one documented command `git diff --no-index <live page> <proposal>/preview/<page path>` (guide, "From record to approved page"), and a create is read whole. `test_a_skill_record_becomes_a_create_with_its_index_and_log_lines`, `test_a_tool_guidance_record_is_proposed_the_same_way`, `test_a_second_record_is_a_guarded_update_with_fact_warnings`, `test_the_guide_diff_command_shows_an_update` |
| Generated pages follow existing wiki-studio structure and lint rules. | met | the existing `workflow` page type, no new page type or key; lint runs before the proposal exists, and `promote` runs it again under its lock. `test_a_missing_related_page_is_refused_by_lint`, `test_a_slug_another_page_type_uses_is_refused_by_lint`, `test_the_staging_directory_is_removed_after_success_and_failure`, `test_unsafe_text_refused` |
| Each proposed page links to the originating task/evidence. | met | the page cites the harness file, the task and each evidence entry in `sources` and `## Evidence`; a record needs at least one citable evidence entry (guide, "Fields"). `test_record_field_rules`, `test_the_example_record_of_the_guide_is_accepted` |
| Human review is required before publish by default. | met | the path writes only a proposal; a human promotes it. `test_propose_guidance_promotes_only_as_a_dry_run_and_never_approves`, `test_the_default_policy_publishes_only_at_promote_and_records_no_approval`, `test_no_backend_is_resolved` |
| Published pages are versioned and rollbackable. | met | each `promote` records a receipt and archives the applied proposal; guide, "Versions and rollback". `test_a_rollback_restores_the_earlier_bytes_with_a_new_receipt`, `test_a_rollback_against_a_changed_page_is_refused`, `test_a_deprecated_first_version_refuses_a_new_record` |
| Tests cover generation, lint failure, approval, and rollback. | met | generation and lint failure as in rows 1 and 2; approval: `test_a_governed_wiki_approves_the_promoted_page` (the page is `approved` in `review_state` and `gate_check`); rollback as in row 5 |
| Documentation added. | met | `docs/harness-guidance.md` (the record, the flow, review, rollback, the CLI form); a README paragraph; a CHANGELOG `[Unreleased]` entry |

Out of scope, held: no auto-publishing (the path never promotes or approves, as in row 4), and the existing ingest, query and find paths are unchanged.
