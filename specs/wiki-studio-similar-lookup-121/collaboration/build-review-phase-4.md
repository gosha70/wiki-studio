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

The change adds a ninth MCP tool, `similar`, wiring it through config, tools, trace, conformance suite, and docs, with tests covering the happy path, error mapping, the `--disable-tool similar` switch, and trace redaction. The implementation is small and consistent with the existing adapter patterns; I found no blocking correctness or security defects, only a few notes on test robustness and documentation consistency.

## Findings

- [note] f-1bfe04ba: The assertion `result["pages"] == [{"path": CACHE_PAGE, "title": "Cache Policy"}]` is guarded by `fts5_available().available`, but the expected list depends on the fixture's ranking and page set; if the fixture gains another decision page or ranking changes, this test silently becomes a no-op on FTS5-less environments and brittle on FTS5 environments. (tests/test_mcp_adapter.py)
- [note] f-fedd0b00: The "no index.md" subtest unlinks `self.wiki / "index.md"` inside the loop and never restores it; subtests run in dict order so it happens last, but any reordering or added case after it would observe a mutated fixture. (tests/test_mcp_adapter.py)
- [note] f-819b47b6: The same paragraph is duplicated verbatim in `conformance/runs/README.md` and `docs/mcp-adapter.md`; the two copies will drift if one is edited (the README copy already differs in surrounding context). (docs/mcp-adapter.md)
- [note] f-3e568f9a: `similar` returns `api.similar(path, self.config.paths).as_dict()` directly; the docstring promises `error` is set and `pages` empty when the list cannot be computed, which relies on `api.similar` never raising for that case. This matches the tests, but the adapter has no defensive check that the returned dict contains the keys listed in `TOOL_RESULT_KEYS[TOOL_SIMILAR]`. (src/wiki_studio/mcp_adapter/tools.py)
- [note] f-d91a69ba: The changelog states the 2026-10-29 host run "fails case 2 of `check-host-run` at later commits" — accurate, but the phrasing "at later commits" is easy to misread as the run failing now; the README and runs/README explain it more clearly. (CHANGELOG.md)
