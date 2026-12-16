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

This round adds the US3 documentation (guide, rollback procedure, README) plus tests that execute the guide's shown commands. The documentation is thorough and the tests meaningfully exercise the rollback path, but there are a few correctness and robustness concerns in the test harness and in the guide's claims that warrant attention before sign-off.

## Findings

- [warning] f-f773f9ed: `fill()` performs naive `str.replace` over the whole line for each placeholder; if a fixture value itself contains a placeholder token (e.g. a path containing `<slug>`), or if placeholders overlap (e.g. `<proposal>` vs `<proposal_dir>`), substitution order silently corrupts the command. Also `shlex.quote` is applied to the value but the placeholder may appear inside an already-quoted context in the guide, producing double-quoting. (tests/test_harness_guidance.py)
- [warning] f-b0369430: The assertion `self.assertNotIn("<", " ".join(argv))` will false-fail if any legitimate argument contains `<` (e.g. a shell redirect shown in a command) and does not actually verify that every placeholder in the guide was covered by the `values` dict — an unfilled placeholder that happens to be stripped by `shlex.split` would pass silently. (tests/test_harness_guidance.py)
- [warning] f-dd65b593: The procedure instructs the reader to "compute its sha256 and check that it equals the `post_sha256` of the page's entry in that folder's `receipt.json`" but does not show the command to do so, unlike every other step which shows a runnable command. A reader following the guide literally has no shown way to perform this verification, and the test (`earlier_bytes`) performs it in Python rather than via a shown command, so the guide's own procedure is not fully exercised. (docs/harness-guidance.md)
- [note] f-ac1b5c23: The guide says the first version is rolled back "with the live page's bytes and `status: deprecated` in place of `status: stable`" — but this assumes the live page's frontmatter literally contains `status: stable`. If the record rendered a different status (or the page was hand-edited), the instruction is ambiguous. The test hardcodes `.replace("\nstatus: stable\n", ...)` which would silently no-op if the render changes. (docs/harness-guidance.md)
- [note] f-1e8b3e30: The test builds a custom env with `GIT_CONFIG_NOSYSTEM` and `GIT_CONFIG_GLOBAL=os.devnull` but does not set `GIT_CEILING_DIRECTORIES` or isolate `HOME`; on a machine with a global `diff.external` or `core.pager` configured via system config outside those files, the test could behave differently. It also relies on `revisions.git_environment(None)` semantics that are not obvious from the test. (tests/test_harness_guidance.py)
- [note] f-a7a3a6be: The guide correctly notes the path does not remember a rollback, but does not mention the interaction with `already_proposed`: after a rollback, resubmitting the newer record will find the earlier proposal directory (which now no longer fits the live page) and refuse with exit 6 (stale proposal) rather than proposing fresh — the reader must remove the stale folder first. This is implied by the "stale proposal" section but not cross-referenced here, which could confuse a host implementing the "stop resubmitting" rule. (docs/harness-guidance.md)
- [note] f-32a53c92: The helper runs the CLI in-process against `self.root` via `run_cli(..., cwd=self.root)`. If any verb mutates process-global state (e.g. cwd-dependent path resolution, cached `WikiPaths`), tests could interfere. The `cwd=self.root` mitigates but does not eliminate this; consider asserting `Path.cwd()` is restored or running subprocess for at least one end-to-end case. (tests/test_harness_guidance.py)
