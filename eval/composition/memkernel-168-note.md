<!-- Comment body for gosha70/memkernel#168 (wiki-studio-gate-check-75
FR-027). Not posted by the build: the owner posts it after the build PR
merges. Replace {build_pr} with that PR's URL and {mapping_permalink} with
the permalink of eval/composition/gate-check-mapping.md at the merge commit.
The owner's comment of 2026-12-07 on this issue already gives the link to
wiki-studio's work, so this note does not repeat that link or what that
comment says (plan.md, "Main-session fill-ins"). -->

wiki-studio's gate-record check has merged in {build_pr}.

**The mapping** ({mapping_permalink}) compares design §3.4 with
`memkernel_ops.py gate` at `5b354b8` in 18 clauses: 6 the same (receipt
coverage, the archive folder from `planned_writes`, `plan_sha256`,
`proposal.md`, approval at the live sha256, lint), 8 different, and 4 the
same in part and different in part. The clauses that differ, wholly or in
part:

- Landed pages: same landed rule, but the page set is wiki-studio's review set; equal on the twelve `lc-correct` fixture wikis (24 pages each way).
- Receipt directories: also reads the `.applied/` of each `receipt_dirs` entry (for the bridge's `.memkernel/wiki-proposals`); without it, the same one directory.
- Completeness keys: same for the page; an uncommitted or incomplete receipt is listed as unusable, not skipped silently.
- `receipt_version`: must be 1.
- Unusable receipts: each is listed as `{path, reason}` and the check goes on; `gate()` fails as a whole.
- Containment: never follows a symlink, refuses non-normalised receipt paths and skips dot-named `.applied` entries.
- The delta rule: mirrors `promoter.py`'s own rule over `preview/`, which differs from `gate()`'s in three edge cases the mapping lists.
- Drafts: read from `review_state`'s reason `draft`; a draft that is also superseded is `superseded`, and a draft on a wiki without a manifest is `no_approval`.
- Superseded pages: a covered, archived superseded page is counted apart, not as `no_approval`.
- Deleted baseline pages: same meaning; reported only when a baseline directory is given.
- Breach order: same one reason per page and same chain; the list is sorted by page, then reason, so compare the lists as sets.
- The result: the same five names and JSON types; it adds `gate_check_version`, `governed`, `superseded`, `counts`, `unusable_receipts` and `pages`, and has no `uid` or `error`.

**The draft rule as merged.** Requirement 2 of the close condition now ends:
"An unapproved draft that landed through the gate is not a breach; it is
counted apart as an unreviewed draft. A report may count by a stricter rule
if it says so."

**Availability.** `api.gate_check` is on wiki-studio's main and in no
release, so the run pinned to wiki-studio 0.10.0 cannot call it. This asks
nothing of memkernel's code; whether to adopt it is memkernel's call.
