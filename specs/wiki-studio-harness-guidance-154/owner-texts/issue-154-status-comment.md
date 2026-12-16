<!--
The comment body for issue 154. Not posted by the build: the owner posts it
after the build PR merges, replacing {build_pr} with that PR's link and
{date} with the posting date (YYYY-MM-DD).

Written at the end of phase 5 of the run. The criteria below are issue 154's
as the bet pitch (Problem) and the origin-alignment record quote them; this
phase could not read the issue itself. Before posting, check the list against
the issue's own text (FR-030).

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

| Criterion | Status | Evidence |
|---|---|---|
| Receive an accepted harness edit and its evidence | met | the record (guide, "Fields": at least one citable evidence entry, up to 32 entries); `test_record_field_rules`, `test_record_files`, `test_the_example_record_of_the_guide_is_accepted` |
| Generate or update the matching skill or tool-guidance page | met | `test_a_skill_record_becomes_a_create_with_its_index_and_log_lines`, `test_a_tool_guidance_record_is_proposed_the_same_way`, `test_a_second_record_is_a_guarded_update_with_fact_warnings`; refusals for pages it must not overwrite: `test_existing_page_refusals`, `test_older_record_refused` |
| Lint it | met | lint runs before the proposal exists, and `promote` runs it again under its lock; `test_a_missing_related_page_is_refused_by_lint`, `test_a_slug_another_page_type_uses_is_refused_by_lint`, `test_the_staging_directory_is_removed_after_success_and_failure` |
| Open a reviewable change with links to the evidence | met, as a wiki-studio proposal | the proposal holds the full page, which cites the harness file, the task and each evidence entry in `sources` and `## Evidence`; an update's diff is one `git diff --no-index` command (guide, "From record to approved page"); `test_the_guide_diff_command_shows_an_update` |
| Publish and version it on approval | met, through the existing `promote` and `approve` | `test_a_governed_wiki_approves_the_promoted_page` (the page is `approved` in `review_state` and `gate_check`); each `promote` records a receipt and the applied proposal |
| Keep what a rollback needs | met | guide, "Versions and rollback"; `test_a_rollback_restores_the_earlier_bytes_with_a_new_receipt`, `test_a_rollback_against_a_changed_page_is_refused`, `test_a_deprecated_first_version_refuses_a_new_record` |
| Human review before publish is the default | met | the path writes only a proposal; `test_propose_guidance_promotes_only_as_a_dry_run_and_never_approves`, `test_the_default_policy_publishes_only_at_promote_and_records_no_approval`, `test_no_backend_is_resolved` |
| Out of scope: auto-publish, a new ingest or query path | held | no promote from the path (as above); the ingest, query and find modules are unchanged |
