<!--
The comment body for issue 121. Not posted by the build: the owner posts it
before the build PR merges, replacing {build_pr} with that PR's link and
{date} with the posting date (YYYY-MM-DD).
-->

## Similar pages on request, {date}

This issue asked whether wiki-studio can tell a curator that two pages already
in the wiki record the same thing. Four cycles measured it. No automatic alert
was good enough to ship. A lookup the curator asks for is the answer instead,
and {build_pr} adds it.

### What was measured

| Cycle | What was tried | Result | Outcome |
|---|---|---|---|
| 10 | flag pairs whose titles and summaries share enough words | 3 of 8 true pairs found, 6 needed | not built ([report](https://github.com/gosha70/wiki-studio/blob/main/eval/duplicates/report.md)) |
| 11 | when a page is proposed, list the 5 existing pages of its type most like it | the partner page is in the list in 11 of 13 tries, 10 needed | built, as the `propose` hint ([report](https://github.com/gosha70/wiki-studio/blob/main/eval/similar/report.md)) |
| 12 | flag pairs where each page ranks high in the other's list | at best 6 of 8 true pairs found, with 278 false pairs | stopped at the development stage ([report](https://github.com/gosha70/wiki-studio/blob/main/eval/duplicate_audit/report.md)) |
| 13 | flag near-copies by shared runs of three words | at best 1 of 5 near-copies found, 3 needed | stopped at the development stage ([report](https://github.com/gosha70/wiki-studio/blob/main/eval/near_copy/report.md)) |

### Limits

- All four used one corpus: 299 decision pages extracted from the specs of two
  repositories, not curated wiki pages. Other page types are not measured on it.
- The 8 true pairs are development data, read by every cycle. There is no
  held-out set, so 11 of 13 is weak evidence.
- The list is noisy: most of the pages in it are unrelated to the query page.
- A ruling that replaces an earlier one is often missed. The list held the
  earlier page in 1 of 3 such tries, and both misses were rulings that only
  move where something lives.

### The lookup

For one existing page, it lists up to 5 other pages of the same page type most
like it, best first, with the same ranking as the `propose` hint. The page
itself, superseded pages and pages not linked from `index.md` are left out. It
was not measured separately: the figures above are the hint's. It can be
reached three ways:

- **Command line**: `wiki-studio similar <page> [--json]`
- **Library**: `api.similar(page, paths)`
- **MCP**: a ninth tool, `similar`, which takes only `path`;
  `--disable-tool similar` restores the earlier eight

`wiki-studio info` advertises it as the `similar-lookup` capability.

It is a hint on request, not an alert. Nothing is flagged, counted or written
into the wiki, and no model is called. `findings`, `nightly` and `lint` are
unchanged. An automatic alert would need new evidence and its own pitch.

The `propose` hint and the lookup are both unreleased: they are listed under
`[Unreleased]` in the CHANGELOG.
