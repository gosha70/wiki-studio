---
spec_mode: full
feature_id: wiki-studio-harness-record-v2-203
risk_category: feature
justification: "A new version of a published input format that other repositories write (code-copilot-team's Harness² pilot plans to), a change to what info advertises, and a rule that every existing version 1 record must keep rendering the same bytes."
status: approved
date: 2026-12-24
collaboration_mode: single
origin:
  issue: 203
  urls:
    - https://github.com/gosha70/wiki-studio/issues/203
    - https://github.com/gosha70/wiki-studio/issues/203#issuecomment-8043740492
    - https://github.com/gosha70/code-copilot-team/pull/614
    - https://github.com/gosha70/code-copilot-team/pull/635
    - https://github.com/gosha70/code-copilot-team/issues/552
  origin_claim: |
    Issue 203 (opened 2026-12-23) tracks the open end of docs/harness-guidance.md's
    sentence that the accepted-edit record, version 1, "ships from 0.11.0, but it
    may still change, in a new record version, until a real accepted edit has used
    it". It is done when a real accepted harness edit has gone through
    api.propose_guidance or propose --harness-edit, was reviewed and promoted, and
    what it showed about the format is written down; then either the provisional
    wording is removed, or the record gets a new version with the changes that use
    called for. On 2026-12-24 the record was tried on code-copilot-team PR 614's
    skill edit; the findings are the comment linked above, and the page was opened
    for review as code-copilot-team PR 635. The owner then chose (2026-12-24): a
    small version 2 with the fixes (titles with ': ' allowed and quoted, an optional
    list of the same edit's other copies, an optional revisit_when), version 1
    still working, then "provisional" dropped; a full spec written directly, with
    no pitch; the index and log placement filed apart as issue 210. The builder
    found before writing this spec that a "Revisit when:" line inside the
    verification block already reaches findings in version 1; the owner kept the
    revisit_when field anyway (decision O4, 2026-12-24). The page date was raised
    by the reviewer on 2026-12-24 and kept by the owner (decision O2); the owner
    then chose to keep version 1's protection against an older edit as well
    (decision O5).
---

# Plan: the accepted-edit record, version 2 (issue 203)

## Facts (at `e6490a6`)

- `src/wiki_studio/contract.py:93` `HARNESS_EDIT_FORMAT_VERSION = 1`; `:103`
  puts it in `info`'s `formats` as `harness_edit`.
- `src/wiki_studio/harness_guidance.py:53` `READ_VERSIONS` holds that one
  version; the version check is in `_check_fields` (from `:747`), and an
  unknown key is "not a key of version 1".
- `harness_guidance.py:154-157`: rule T refuses `[ ] \ \` < >`, the texts
  `": "` and `" #"` (`_TITLE_REFUSED_TEXT`, `:155`) and a final `:`;
  `_rule_t` is at `:378`.
- `harness_guidance.py:910` `render_page`: `title: {edit.title}` at `:916`,
  `last_reviewed: {edit.accepted_on}` at `:918`; the `## Evidence` lines come
  from `_evidence_lines` (`:894`).
- `harness_guidance.py:979`: an update is refused when `accepted_on` is
  earlier than the live `last_reviewed`.
- `harness_guidance.py:1020` (`plan_guidance`): `up_to_date` is the
  rendered page's sha256 equal to the live page's.
- `src/wiki_studio/yaml_lite.py:132`: a double-quoted scalar has its quotes
  stripped and nothing unescaped. Checked on 2026-12-24: a page with
  `title: "Auto-build: one #2 test"` passes `propose`, `promote` and `lint`,
  and `find` shows `Auto-build: one #2 test`. A single-quoted title with an
  apostrophe shows `''` in `find` (the reviewer's probe), so FR-002 uses
  double quotes and refuses an inner `"`.
- `src/wiki_studio/revisions.py:390` `revisit_when`: the first body line
  outside fenced code that starts with `Revisit when:`, after an optional list
  marker. Checked on 2026-12-24: a v1 record whose `verification` ends with
  such a line renders a page `revisit_when` finds.

## Approach

One module changes (`harness_guidance.py`), plus `contract.py`'s constant,
the guide, the contract page's `formats` row and the CHANGELOG. The reader
learns a second version that is the first plus three optional keys and a
looser title rule; the render branches only where a v2 value is present, so
a v1 record cannot reach a changed line. FR-008's byte test is written
first, in US2, against the render at the run base.

## Interfaces

- `contract.HARNESS_EDIT_FORMAT_VERSION = 2`; `READ_VERSIONS = (1, 2)`.
- `HarnessEdit` gains `harness_copies: tuple[str, ...] = ()` and
  `reviewed_on: str | None = None`; `version` already exists.
- `HarnessEdit` also gains `revisit_when: str | None = None`.
- FR-004a reads the live acceptance date from the live page's
  `- Accepted on:` line (`ACCEPTED_LABEL`, `harness_guidance.py:215`).
- New constants: `KEY_HARNESS_COPIES`, `KEY_REVIEWED_ON`, `KEY_REVISIT_WHEN`,
  `MAX_HARNESS_COPIES = 16`, `MAX_REVISIT_LENGTH = 500`, the two Evidence
  labels; the `Revisit when:` prefix is `revisions.REVISIT_PREFIX`.
- `api.propose_guidance` and `propose --harness-edit` keep their signatures.

## Decisions (the owner's answers, 2026-12-24)

- **O1. Are the copies checked sources?** Decided: no (the default). They are listed in
  `## Evidence` only, so `findings` checks `harness_file` alone and a later
  skill edit gives one warning, not one per copy. The other choice lists each
  copy in `sources:` with the record's sha, so a copy that drifts on its own
  is flagged too (five warnings per later edit on PR 635's page).
- **O2. Which date does the "older records" rule use?** Decided: the page
  date (`reviewed_on` when given, else `accepted_on`). The other choice keeps
  `accepted_on`, so a re-review of the same edit cannot update a page whose
  `last_reviewed` a curator moved forward.
- **O3. What does `info` advertise?** Decided: `formats.harness_edit: 2`, the
  highest version read, as every other entry of `formats` names the version
  written. The other choice keeps 1 and adds a `harness_edit_versions` list,
  which is a new key in `info`.
- **O4. A `revisit_when` field?** Decided: add the field (not the default).
  The default was to document the `Revisit when:` line inside `verification`,
  which already works. FR-005 adds an optional single-line key rendered as the
  last line of `## Verification`, and refuses a record that also has such a
  line in any of its three blocks.
- **O5. Is an older edit still refused?** Decided (after the review of the
  draft): yes. An update is refused when the page date is earlier than the
  live `last_reviewed`, and also when `accepted_on` is earlier than the live
  page's acceptance date (FR-004a). Without the second check, an edit
  accepted earlier but marked reviewed today would replace newer guidance.

## Risks

- **A v1 page changes bytes.** Then every existing guidance page reads as out
  of date and a rerun proposes an update. FR-008's test holds the bytes.
- **memkernel's importer and quoted titles.** The reviewer ran memkernel's
  page parser on 2026-12-24 at v0.6.0, v0.9.0 and main `4a3a794`: it strips
  the double quotes. Task 4 records that check at a commit with read-only git.
- **PR 635 is not merged when US3 runs.** FR-013 then names it as opened for
  review, not as landed.

## Test strategy

Unit tests in `tests/test_harness_guidance.py`: the v1 byte hashes (FR-008),
each new accept and refuse case (FR-009, FR-004a), a full v2 render through
`api.propose_guidance`, `api.promote`, `lint`, `find`, `similar`, `read` and
`findings` on a scratch wiki, with the title checked through `find`,
`similar` and the four frontmatter readers FR-010 names, not through `read`
(FR-010), and the version 2 example (FR-014). The version 1 older-record
tests (`tests/test_harness_guidance.py:606`, `:625`) pass unedited.
`tests/test_info_contract.py:71` pins `harness_edit` to 1 and changes to 2
(FR-011). Every other existing test passes unedited, the version 1 example
test included.

## Runs

One build branch from main after this bundle's approval merges; one phase
per `## US<n>:` group; US1 ends with a milestone pause for the owner's review
of the contract. Not released by this work.
