# Origin alignment check — wiki-studio-harness-guidance-154

Gate: the bet pitch `specs/pitches/154-harness-guidance-pages/pitch.md` was
shaped on 2026-12-12. The owner decided D1-D6 in the main session on
2026-12-13, each on its default. Three external-review rounds (FAIL at
`ca6e2bd`, `1e82d9a` and `3420665`, then PASS at `36f2994`) were fixed before
the pitch merged in PR #182. On the owner's direct "yes", it was bet for
cycle 15 and the cycle was started in PR #183.

The spec bundle was reviewed on PR #184:
- **The first review**, of the uncommitted draft on `5443206`, asked for two
  fixes: rule M's fence and HTML cases, which it found with markdown-it, and
  the older-record message and remedy. It also suggested three optional ones:
  URL user info, the URL table row, and the guide's note on replaced pages and
  stale index text. All five were applied. The owner accepted O1-O19 directly
  on 2026-12-14, and the revised files passed. They were committed as
  `48c142f`.
- **The second review**, of `48c142f`, failed it on three points, each
  confirmed before the fix:
  - headings of level 1 or 2 behind a quote or list marker. They became rule
    (e), and 500,000 random blocks through markdown-it-py then gave no broken
    page;
  - an interrupted promotion hidden behind `up_to_date`. The proposal
    directory is now inspected first, and a `receipt.json` is refused with
    exit 6;
  - URLs without a valid host.

  The owner accepted the changed O6 and O20's default directly on 2026-12-15.
  The fixes were committed as `724bbef`, and the first reviewer passed them.
  The PR merged as `3964948`.
- The owner approved the bundle directly on 2026-12-15 with all five phases,
  so cut 1 is not taken before the run.

Origin: wiki-studio issue #154, written by the owner on 2026-11-27 and still
open. It asks for a workflow that does all of the following:
- receives an accepted harness edit and its evidence;
- generates or updates the matching skill or tool-guidance page and lints it;
- opens a reviewable change with links to the evidence;
- publishes and versions the page on approval, and keeps what a rollback
  needs.

Human review before publish is the default. Auto-publish and a new ingest or
query path are out of scope. The owner's comment of the same day ties it to
the Harness² epic gosha70/code-copilot-team#552, where wiki-studio is the
"Skills / tool guidance" component and the shared harness patch schema does
not exist yet.

Working claim:
> wiki-studio defines a provisional, unreleased accepted-edit record, version
> 1. It is a JSON object with every field's type, limit and refusal rule
> stated, along with the unsafe-text, existing-page and older-record rules,
> and the owner reviews it before any code. A model-free, standard-library
> `api.propose_guidance(record, paths, *, by=None)` reads one record and
> renders it deterministically into the existing `workflow` page type. It
> lints the result in a private staging directory and writes one proposal
> with the evidence linked. It never promotes or approves. Publishing,
> versioning and rollback run through the existing `promote` and `approve`
> gate, documented as a procedure with tests. `propose --harness-edit FILE`
> is the CLI form, refused with `--promote`, and `info` advertises the
> format. CHANGELOG `[Unreleased]` records it.
>
> The work adds no page type, frontmatter key, schema version, exit code,
> MCP tool, delete action, runtime dependency or release. It writes nothing
> outside `promoter.py`'s wiki writes and nothing in another repository. It
> does not design the epic's patch schema. Issue 154 is named for closure by
> the build PR only when every criterion is met.

Origin items, mapped:
- The record and its contract, reviewed before code (pitch S1, D1): US1,
  FR-001 to FR-008. The four review questions are answered as follows:
  fields in FR-002 and FR-003, unsafe text in FR-004, existing pages in
  FR-005, and older records in FR-006.
- The render, the edits, the proposal and the function (S2, D2, D3, D5):
  US2, FR-009 to FR-017.
- The tests: generation, lint failure, approval and rollback (S4): FR-018 in
  US2, and FR-022 in US3.
- The guide, the rollback procedure, the README and CHANGELOG (S5, D4):
  US3, FR-019 to FR-021; the CHANGELOG entry is FR-017, in US2.
- The CLI option, the `info` advertisement, the layout line and the
  invariant audit (S3, D5): US4, FR-023 to FR-027.
- The owner texts (S6), the run's end, the build PR by hand, no release,
  and the cut order and triggers: US5, FR-028 to FR-031.

Mismatches: none beyond the nine departures recorded in plan.md and the
owner's 2026-12-15 choices above, which are the changed O6 and O20's default.

Verdict: aligned
Confidence: high
