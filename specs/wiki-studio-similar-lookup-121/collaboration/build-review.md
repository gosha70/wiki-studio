---
feature_id: wiki-studio-similar-lookup-121
date: 2026-12-19
status: final
phase: build
mode: review
subject_provider: claude
peer_provider: deepseek
peer_profile: deepseek
runner_fingerprint: ae8dc147cf1264834bab35d116b6ab96b06618f438763cde3a90621d78036dba
verdict: PASS
blocking_findings_open: 0
target_ref: feature/wiki-studio-similar-lookup-121
rounds_completed: 1
attempt_count: 1
bypass: false
---

# Peer Review: wiki-studio-similar-lookup-121 — Build Phase

**Reviewer**: deepseek
**Scope**: both
**Rounds**: 1
**Verdict**: PASS

## Summary

The change adds `api.similar(page, paths)` — a read-only, model-free lookup that returns up to 5 index-linked, non-superseded pages of the same page type ranked like the propose hint, plus a `SimilarResult` dataclass and a substantial test suite. The implementation is small and mostly delegates to `discovery.similar_pages`, with careful error mapping and refusal tests. I found one correctness concern around the ordering of the `read_page` call versus the `index.md` check and its interaction with the documented error contract, plus a few minor notes.

## Findings

- [warning] f-ba159c1c: The docstring states `SourceMissingError` is raised "when there is no such page or the wiki has no usable `index.md`", and the test `test_lookup_refusals` asserts "the page is checked before index.md". That ordering is intentional, but the docstring's phrasing ("or the wiki has no usable index.md") reads as if both conditions are checked independently and could mislead a caller into expecting the index check to fire first when both are missing. More importantly, `_read_index` is called and its result discarded except for truthiness — if `_read_index` raises on an unreadable/symlinked index (as the test `test_an_unusable_index_is_refused_as_find_refuses_it` implies), the error surfaces from `_read_index` rather than being normalized here, which is fine only because `find` behaves identically. Confirm that `_read_index`'s exception type/exit code is guaranteed to match `find`'s for all unusable-index cases (empty, non-UTF-8, symlink), since the test only checks parity with `find` on this fixture. (src/wiki_studio/api.py)
- [note] f-007f337f: `_read_index` is a private helper (leading underscore) imported across module boundaries into `api.py`. This couples `api` to `discovery`'s internal API; a refactor of `_read_index`'s signature or return shape silently breaks `similar`. Consider exposing a small public helper (e.g. `require_index(paths)`) or reusing whatever `find` uses to validate the index so the two paths cannot drift. (src/wiki_studio/api.py)
- [note] f-3d49eab0: The docstring says `pages` "has the shape of `plan.json`'s `edits[].similar_pages`". The test `test_copy_hint_lists_the_page_first_on_this_fixture` compares `hint[0]` to `{"path": BACKOFF, "title": "Retry backoff"}`, confirming the shape matches today. If `plan.json`'s `similar_pages` entries ever gain a field (e.g. `page_type` or `score`), `as_dict()` will silently diverge from the documented parity. A shared serializer or a test asserting key-set equality against the propose hint's entry keys would lock this down. (src/wiki_studio/api.py)
- [note] f-45585bbe: The test asserts no lock is taken by patching `WikiLock` in `api`, but `similar` never references `WikiLock` at all — the patch would pass trivially even if a future refactor moved locking into `discovery.similar_pages`. Patching `wiki_studio.wikilock.WikiLock` (the class itself) would catch lock acquisition regardless of import site. (tests/test_similar_lookup.py)
- [note] f-12072ed5: The changelog says the lookup "writes only the search cache, as `find` does" and that `WIKI_STUDIO_SIMILAR_PAGES` does not apply. Both are covered by tests, but the changelog does not mention the `error` field on `SimilarResult` (the "not computed" path for missing FTS5 or ranking errors), which is a caller-visible part of the contract. A one-line mention would help consumers who only read the changelog. (CHANGELOG.md)
