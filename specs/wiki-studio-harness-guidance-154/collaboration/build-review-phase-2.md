---
feature_id: wiki-studio-harness-guidance-154
date: 2026-12-16
status: final
phase: build
mode: review
subject_provider: claude
peer_provider: deepseek
peer_profile: deepseek
runner_fingerprint: ae8dc147cf1264834bab35d116b6ab96b06618f438763cde3a90621d78036dba
verdict: PASS
blocking_findings_open: 0
target_ref: feature/wiki-studio-harness-guidance-154
rounds_completed: 1
attempt_count: 1
bypass: false
---

# Peer Review: wiki-studio-harness-guidance-154 — Build Phase

**Reviewer**: deepseek
**Scope**: both
**Rounds**: 1
**Verdict**: PASS

## Summary

The change adds `api.propose_guidance` and the `harness_guidance` module implementing US2: reading an accepted-edit record, rendering a deterministic `workflows/<slug>.md` page, planning create/update edits, linting in a private staging directory, and proposing under `paths.proposals_dir`. The implementation is careful and well-tested, but I found a few correctness issues around the staging/lint path, the `up_to_date` short-circuit ordering, and the `existing_proposal` reuse logic that warrant attention before merge.

## Findings

- [warning] f-cb9fed59: The staging lint calls `promote(staged, staging_paths, dry_run=True, allow_out_of_repo=True)` on a `staging_paths` whose `proposals_dir` is a fresh temp dir, but `promote` resolves the wiki root from `paths` — the staged proposal's `plan.json` references `workflows/<slug>.md` and `index.md`/`log.md` against the *real* wiki, so lint runs against the live wiki state, not an isolated copy. If the live wiki has a conflicting page (e.g. duplicate slug from another page type), the dry-run lint may pass or fail based on live state rather than the staged proposal's own consistency, and the "lint before the proposal exists" guarantee is weaker than the docstring claims. Verify that `promote(dry_run=True)` does not mutate the live wiki and that lint is genuinely evaluated against the staged edits; if it reads live pages, document that or copy the relevant live pages into staging. (src/wiki_studio/api.py)
- [warning] f-a984191e: `existing_proposal` is consulted before the `plan.up_to_date` short-circuit. If a proposal directory of the same name exists but is stale (e.g. the page was later promoted by a different record and the live page now equals the render), the function raises `OutputWriteError` (exit 6) instead of returning `up_to_date`. The docstring says `up_to_date` means "no proposal of that name exists and the rendered page equals the live bytes", so this is consistent with the doc, but it means a stale leftover directory blocks the idempotent re-run path. Consider whether a stale directory whose target is now up-to-date should be reported as `up_to_date` (or at least not as a hard error), since the record's effect is already live. (src/wiki_studio/api.py)
- [warning] f-c6c32df7: `_stale_reason` returns `""` (reusable) for a `create` entry when `live is None`, but does not verify that the existing proposal's rendered content still matches what `plan` would produce for this record. If the record's canonical JSON changed (e.g. a field was edited but the slug and 12-hex prefix collided — unlikely but possible with a short prefix), `existing_proposal` would report `already_proposed` with the *old* proposal's content. The 12-hex prefix makes collision improbable, but the reuse check should ideally confirm the proposal's `source` matches `harness-edit:<sha256>` or that the preview equals `plan.content`. (src/wiki_studio/harness_guidance.py)
- [note] f-cc9cc2aa: Duplicate detection computes `_canonical(entry)` on the raw dict/str before citation normalization, so `{"issue": 12}` and `{"issue": "12"}` are treated as distinct even though both normalize to `Citation("issue", "12", None)`. This is a minor inconsistency: two evidence entries that render identically would both be accepted. Consider keying the dedup set on the normalized `Citation`/reference value instead. (src/wiki_studio/harness_guidance.py)
- [note] f-7bb0d07f: `page` is computed from `slug` only when `_SLUG_RE.fullmatch(slug)` passes, but `_read_related` receives `page` and compares `entry == page`. If the slug is invalid, `page` is None and the self-reference check is skipped — acceptable since the record is already refused, but the ordering means a record with both an invalid slug and a self-referencing `related` entry reports only the slug problem. This is fine for error collection but worth noting the self-reference check is silently skipped in that case. (src/wiki_studio/harness_guidance.py)
- [note] f-3d4f4e92: The test patches `tempfile.tempdir` but `propose_guidance` calls `tempfile.mkdtemp(prefix=STAGING_PREFIX)` which respects `tempfile.tempdir` only if set before the call — the patch context does set it, so this works, but the test relies on `tempfile.tempdir` being read at call time. This is fragile across Python versions; consider patching `tempfile.mkdtemp` directly or asserting on the returned staging path instead. (tests/test_harness_guidance.py)
- [note] f-410978d3: When a fence line is indented less than the fence, `_rule_m` records `RULE_M_B` and sets `fence = None`, then continues processing subsequent lines as outside-fence. This means a block like `- Run:\n  ```\n  code\n## Evidence\n...` reports the indent violation but then also reports the `## Evidence` as a heading violation — which is the intended defense-in-depth, but the error list may be noisy. Acceptable, but consider whether the first violation should short-circuit the block. (src/wiki_studio/harness_guidance.py)
