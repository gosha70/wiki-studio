<!-- Comment body for issue 75 (wiki-studio-gate-check-75 FR-026). Not
posted by the build: the owner posts it after the build PR merges. Replace
{build_pr} with that PR's URL and {date} with the posting date. Issue 75
stays open. -->

## Status, {date}

1. **wiki-studio now has its own gate-record check.** {build_pr} added
   `api.gate_check(paths, *, baseline_dir=None, receipt_dirs=None)`, a
   library function that checks every landed content page of a wiki against
   its committed receipt, its audit archive and an approved review state at
   its live sha256 (design §3.4). It is read-only, model-free and takes no
   lock; it is not a CLI verb, findings kind or MCP tool. Each landed page is
   classed `approved`, `unreviewed_draft`, `superseded` or a breach, and the
   breach kinds are `no_receipt`, `no_archive`, `no_approval` and `deleted`
   (`deleted` only when a baseline directory is given). The rules are in the
   "Gate check" section of
   [`docs/knowledge-contract.md`](https://github.com/gosha70/wiki-studio/blob/main/docs/knowledge-contract.md);
   `wiki-studio info --json` advertises it as `formats.gate_check: 1` and the
   `gate-check` capability. Before the function was written,
   [`eval/composition/gate-check-mapping.md`](https://github.com/gosha70/wiki-studio/blob/main/eval/composition/gate-check-mapping.md)
   compared §3.4 with memkernel's `memkernel_ops.py gate` clause by clause,
   and the owner reviewed it.
2. **The measured run cannot use it as pinned.** The measured run pins
   wiki-studio 0.10.0 by wheel sha256, and `api.gate_check` is on main, in no
   release. The run can use it only after a wiki-studio release, on the
   owner's word, and a memkernel re-pin, which is memkernel's call.
3. **The close condition is amended for drafts.** Requirement 2 now ends:
   "An unapproved draft that landed through the gate is not a breach; it is
   counted apart as an unreviewed draft. A report may count by a stricter
   rule if it says so." The owner replaces this issue's "When this can close"
   section with the text of
   [`eval/composition/issue-75-when-this-can-close.md`](https://github.com/gosha70/wiki-studio/blob/main/eval/composition/issue-75-when-this-can-close.md).
   The condition still counts a superseded page as a breach, where
   `api.gate_check` counts it apart; the contract section says so.
4. **Issue 75 stays open.** It is closed by hand when memkernel's published
   report meets the amended condition.
