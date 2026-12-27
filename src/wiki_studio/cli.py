# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
# wiki-studio.cli — verb-dispatching CLI entrypoint for the wiki pipeline.
#
# A thin argument parser over wiki_studio.api: each verb resolves one WikiPaths
# (from --root / --wiki-dir / --proposals-dir, the WIKI_STUDIO_* variables, or the
# defaults), calls the matching library function and prints its result.
# Exceptions become exit codes in exactly one place, ``_report``.
#
# Invoked as ``wiki_studio <verb> ...`` (console script) or ``python -m wiki_studio``.
#
# Exit codes (stable across v1; exit code 7 added in Phase 0):
#   0 — successful run; proposal file written (accept or reject), or
#       structural lint clean, etc.
#   2 — backend not found (no resolver match, or named CLI not on PATH).
#   3 — backend invocation failed (non-zero exit, timeout, OS error).
#   4 — contract violation (backend response failed shape or semantic
#       cross-consistency validation).
#   5 — source file missing or unreadable.
#   6 — output directory write failure.
#   7 — source path outside the repo (use --allow-out-of-repo to override).
#   8 — verb not yet implemented (Phase N stub).

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
import warnings
from dataclasses import replace
from pathlib import Path

from . import __version__, api, discovery, nightly
from .audit_flush import describe_flush
from .backends import ENV_BACKEND, ENV_BACKEND_DEPRECATED
from .contract import MANIFEST_PRESENT
from .discovery import DEFAULT_MAX_CONTEXT_BYTES, DEFAULT_RANKER, ENV_RANKER, RANKER_FTS5, RANKERS, resolve_ranker
from .errors import (
    BackendInvocationError,
    ContractViolationError,
    DriftWarning,
    IngestError,
    OutputWriteError,
    PathOutsideRootError,
    PromoteApplyError,
    PromoteValidationError,
)
from .fact_diff import FACT_ERROR_UNREADABLE
from .ingestor_multi import SIMILAR_PAGES_ERROR_KEY, SIMILAR_PAGES_KEY
from .paths import (
    AUDIT_DIR_NAME,
    DEFAULT_LOCK_TIMEOUT,
    DEFAULT_PROPOSALS_DIR,
    DEFAULT_WIKI_DIR,
    ENV_ACTOR,
    ENV_LOCK_TIMEOUT,
    ENV_PROPOSALS_DIR,
    ENV_ROOT,
    ENV_SEARCH_CACHE,
    ENV_SIMILAR_PAGES,
    ENV_SOURCE_ROOTS,
    ENV_WIKI_DIR,
    MANIFEST_NAME,
    WikiPaths,
)
from .placement import WHERE_AFTER_LOG_MARKER, WHERE_UNDER, Placement
from .wikilock import lock_path_for

# Exit codes new in Phase 0.
EXIT_PATH_OUT_OF_REPO = PathOutsideRootError.exit_code
EXIT_NOT_IMPLEMENTED = 8

_BACKEND_HELP_SUFFIX = f"Defaults to {ENV_BACKEND} env var ({ENV_BACKEND_DEPRECATED} is deprecated), then auto-detect."

_ALLOW_UNGUARDED_HELP = (
    "Apply update edits that carry no base_sha256 (proposals written before 0.6.0, drafts without a "
    ".base.json manifest). Compatibility mode with incomplete conflict protection: a stale draft can "
    "overwrite a newer page, and the paths are recorded as unguarded_paths in the receipt. Without it "
    "such an update exits 9; the safe remedy is to regenerate the proposal from a fresh `wiki-studio read`."
)
_BY_HELP = (
    "Who is acting, recorded as {record} with source flag. Without it the name comes from "
    f"{ENV_ACTOR} (source env), else none is recorded (source none); the OS user is never used. "
    "Attribution, not authentication: the host supplies authority."
)

# Message prefixes that distinguish the error classes on stderr (the exit
# code itself comes from the exception).
_ERROR_PREFIXES: tuple[tuple[type[IngestError], str], ...] = (
    (BackendInvocationError, "backend invocation failed: "),
    (ContractViolationError, "contract violation: "),
    (PromoteValidationError, "promote validation failed:\n"),
    (PromoteApplyError, "promote apply failed:\n"),
)


def _add_path_options(parser: argparse.ArgumentParser, *, suppress_defaults: bool) -> None:
    """The three global location options, the allowed source roots and the wiki-lock timeout.

    They live on the top-level parser and, with suppressed defaults, on every
    verb parser, so a value given after the verb is not clobbered by a
    missing one before it.
    """
    default = argparse.SUPPRESS if suppress_defaults else None
    parser.add_argument(
        "--source-root",
        type=Path,
        action="append",
        default=default,
        metavar="PATH",
        help="A directory outside the root whose files pages may reference with local links (images, data, "
        "source files); repeatable. A local link target must otherwise resolve inside the root. "
        "A source root is also a repository findings searches for cited commits, after the root's own "
        "(docs/knowledge-contract.md, Findings). "
        f"Default: {ENV_SOURCE_ROOTS} ({os.pathsep!r}-separated), else none.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=default,
        help=f"Project root. Default: {ENV_ROOT}, else the git toplevel of the current directory, "
        "else the current directory.",
    )
    parser.add_argument(
        "--wiki-dir",
        type=Path,
        default=default,
        help=f"Wiki directory. Default: {ENV_WIKI_DIR}, else <root>/{DEFAULT_WIKI_DIR}.",
    )
    parser.add_argument(
        "--proposals-dir",
        type=Path,
        default=default,
        help=f"Proposals directory. Default: {ENV_PROPOSALS_DIR}, else <root>/{DEFAULT_PROPOSALS_DIR}.",
    )
    parser.add_argument(
        "--lock-timeout",
        type=float,
        default=default,
        metavar="SECONDS",
        help="Seconds to wait for the wiki lock that serialises wiki-studio writers on this machine "
        "(promote, propose, the ingest-log append, audit-flush); on expiry exit 10 with reason lock_timeout. "
        f"Default: {ENV_LOCK_TIMEOUT}, else {DEFAULT_LOCK_TIMEOUT:g}.",
    )
    parser.add_argument(
        "--search-cache",
        type=Path,
        default=default,
        metavar="PATH",
        help="The fts5 ranker's rebuildable search cache; must lie outside the wiki. Deleting it is a safe reset. "
        f"Default: {ENV_SEARCH_CACHE}, else a file beside the wiki's lock file (see `info`).",
    )


def _add_discovery_flags(parser: argparse.ArgumentParser) -> None:
    """``--ranker`` and ``--max-bytes``, shared by ``find`` and ``query`` (0.8.0, FR-009)."""
    parser.add_argument(
        "--ranker",
        metavar="{" + ",".join(RANKERS) + "}",
        default=None,
        help=f"How pages are ranked: fts5 (bm25 over title, headings and body) or index-first (word overlap). "
        f"Overrides {ENV_RANKER}; default {DEFAULT_RANKER}. Without FTS5 in this Python's SQLite, fts5 falls back "
        "to index-first with a notice on stderr.",
    )
    parser.add_argument(
        "--max-bytes",
        type=int,
        default=DEFAULT_MAX_CONTEXT_BYTES,
        metavar="N",
        help=f"Byte budget for index.md plus the selected pages (default {DEFAULT_MAX_CONTEXT_BYTES}); a page "
        "that does not fit is skipped and the next one tried.",
    )


def _fallback_notice(verb: str, reason: str | None) -> None:
    """The one stderr notice when ``fts5`` was asked for and this Python's SQLite has no FTS5 (FR-009)."""
    print(f"{verb}: FTS5 is not available in this Python's SQLite ({reason}); using index-first", file=sys.stderr)


def _build_arg_parser() -> argparse.ArgumentParser:
    """Build the verb-dispatching parser. ``--help`` text is the public CLI surface."""
    parser = argparse.ArgumentParser(
        prog="wiki-studio",
        description=(
            "Karpathy-pattern LLM Wiki maintainer. Verbs: "
            "init|ingest|propose|promote|approve|read|query|find|similar|lint|findings|nightly|audit-flush|info. "
            "``wiki-studio <verb> --help`` for per-verb help."
        ),
        epilog=(
            "Exit codes (stable across v1): "
            "0 success; 2 backend not found; 3 backend invocation failed; "
            "4 contract violation; 5 source missing; 6 output write failure; "
            "7 source out of repo, or a page path outside the wiki; 8 verb not yet implemented (Phase N stub); "
            "9 promote validation failed, including a revision precondition (stale or unguarded update, "
            "create of an existing page), and approve refused (nothing written); "
            "10 promote apply failed (with a reason: lock_timeout, "
            "uncertain_outcome, wiki_mismatch, wiki_identity_unavailable, payload_changed); "
            "11 audit-flush error (not a git work tree; append-only invariant "
            "violated; working log malformed; git commit failed)."
        ),
    )
    parser.add_argument("--version", action="version", version=__version__)
    _add_path_options(parser, suppress_defaults=False)
    common = argparse.ArgumentParser(add_help=False)
    _add_path_options(common, suppress_defaults=True)
    sub = parser.add_subparsers(dest="verb", required=True, metavar="<verb>")

    # ── ingest ─────────────────────────────────────────────────
    p_ingest = sub.add_parser(
        "ingest",
        parents=[common],
        help="Run the ingest gate against a source file and write a proposal. "
        "Multi-page by default (a patch-set directory); "
        "--legacy-single-source runs the v1 single-page generator.",
    )
    p_ingest.add_argument(
        "source",
        type=Path,
        help="Path to the source file to ingest.",
    )
    p_ingest.add_argument(
        "--legacy-single-source",
        action="store_true",
        help="Run the v1 single-source proposal generator instead of the default multi-page ingest.",
    )
    p_ingest.add_argument(
        "--backend",
        default=None,
        help=f"Backend name. One of: claude, codex, pi, cursor, test. {_BACKEND_HELP_SUFFIX}",
    )
    p_ingest.add_argument(
        "--dry-run",
        action="store_true",
        help="Dry run. With --legacy-single-source: passes task=gate-only "
        "to the backend so it skips drafting the body (the rendered "
        "proposal has no body either way). Multi-page (default): the "
        "backend still drafts the pages and the patch-set is written; "
        "the audit record is marked as a dry run (no proposal hash).",
    )
    p_ingest.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help=f"Override the output directory. Default: the proposals directory (<root>/{DEFAULT_PROPOSALS_DIR}/).",
    )
    p_ingest.add_argument(
        "--debug-unsafe-output",
        action="store_true",
        help="Disable stderr redaction in error messages. Default: "
        "redacted (sha256 fingerprint only). Use only for local "
        "debugging — backend stderr can echo source content.",
    )
    p_ingest.add_argument(
        "--allow-out-of-repo",
        action="store_true",
        help="Allow source paths outside the repository tree. Default: "
        "refuse (exit 7). Use only when ingesting external artifacts "
        "deliberately.",
    )
    p_ingest.add_argument(
        "--check",
        action="store_true",
        help="Gate-only pre-flight: run the ingest gate and exit with "
        "code 0 (accept) or non-zero (reject) with ZERO filesystem "
        "side effects — no proposal directory, no audit line, no "
        "snapshot. Mutually exclusive with --dry-run.",
    )

    # ── promote ────────────────────────────────────────────────
    p_promote = sub.add_parser(
        "promote",
        parents=[common],
        help="Apply a proposal patch-set to the wiki directory: validated, serialised against other "
        "wiki-studio writers on this machine by the wiki lock, rolled back on failure; not crash-safe "
        "across files. The ONLY code path that writes to the canonical wiki content tree, excluding .audit/. "
        "A receipt.json beside the proposal records the outcome; promoting the directory again finishes an "
        "interrupted archive step and never re-applies an edit.",
    )
    p_promote.add_argument(
        "proposal_dir",
        type=Path,
        help=f"Path to a <proposals-dir>/<date>-<slug>/ directory (default {DEFAULT_PROPOSALS_DIR}) "
        "produced by `wiki-studio ingest`.",
    )
    p_promote.add_argument(
        "--dry-run",
        action="store_true",
        help="Take the wiki lock, stage the wiki with the edits, check the revision preconditions against "
        "the live wiki, release the lock, then validate the staged copy. Writes no wiki content, no "
        "receipt and no proposal change. It prints the files it would write, then where each entry "
        "appended to the root index.md and each log block appended to the root log.md would go. The result "
        "is point-in-time evidence: a real promote checks again. Exits 0 on a clean stage.",
    )
    p_promote.add_argument(
        "--allow-out-of-repo",
        action="store_true",
        help="Allow proposal directories outside the repository tree. "
        "Default: refuse (exit 7). The proposal dir's content is "
        "applied to the wiki directory, so accepting paths from "
        "outside the repo is an avoidable security surface.",
    )
    p_promote.add_argument("--allow-unguarded-updates", action="store_true", help=_ALLOW_UNGUARDED_HELP)
    p_promote.add_argument("--by", metavar="NAME", default=None, help=_BY_HELP.format(record="the receipt's actor"))

    # ── approve ────────────────────────────────────────────────
    p_approve = sub.add_parser(
        "approve",
        parents=[common],
        help="Record that each page's live revision is approved under the wiki's policy: one immutable record "
        "per decision under <wiki>/.audit/approvals/, written under the wiki lock. The whole batch is checked "
        "first and refused (exit 9, nothing written) for a draft, a page carrying superseded_by, a structural-lint "
        "violation, a --revision that is not the live one, or a missing approver when the policy requires one. "
        "A page already approved at its live bytes is reported as existing. Needs a manifest (run init first). "
        "Frontmatter never makes a page approved.",
    )
    p_approve.add_argument(
        "pages", nargs="+", metavar="page", help="Wiki-relative page path(s): concepts/<slug>.md, ..."
    )
    p_approve.add_argument(
        "--revision",
        metavar="SHA",
        default=None,
        help="The sha256 of the revision you reviewed (from `wiki-studio read --json`); the approval is refused "
        "when the live page differs. Only with exactly one page (exit 4 otherwise).",
    )
    p_approve.add_argument("--by", metavar="NAME", default=None, help=_BY_HELP.format(record="the record's approver"))

    # ── query ──────────────────────────────────────────────────
    p_query = sub.add_parser(
        "query",
        parents=[common],
        help="Answer a question by reading the wiki, index-first.",
    )
    p_query.add_argument(
        "question",
        help="The question to answer against the wiki.",
    )
    p_query.add_argument(
        "--file-back",
        action="store_true",
        help="In addition to printing the answer, run a multi-page "
        "ingest over a synthetic source built from the question + "
        "answer, producing a patch-set under the proposals directory. "
        "The curator reviews and runs `wiki-studio promote` to land it.",
    )
    p_query.add_argument(
        "--backend",
        default=None,
        help=f"Backend name (claude / codex / pi / cursor / test). {_BACKEND_HELP_SUFFIX}",
    )
    p_query.add_argument(
        "--max-pages",
        type=int,
        default=None,
        help="Max number of wiki pages to load into the query prompt, 1..5. Default 5 (DEFAULT_MAX_QUERY_PAGES).",
    )
    p_query.add_argument(
        "--debug-unsafe-output",
        action="store_true",
        help="Disable stderr redaction in error messages (see ingest).",
    )
    p_query.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="When --file-back: override the proposals directory.",
    )
    _add_discovery_flags(p_query)

    # ── lint ───────────────────────────────────────────────────
    p_lint = sub.add_parser(
        "lint",
        parents=[common],
        help="Run wiki linters. Default: structural (frontmatter, page "
        "types, slugs, placement, links, reachability). --health adds "
        "the knowledge-health pass (contradictions, stale claims, "
        "weak orphans, missing cross-links). --prose adds the prose "
        "pass (sentence length, semicolons, filler, section length, "
        "glossary term lock).",
    )
    p_lint.add_argument(
        "--health",
        action="store_true",
        help="Run knowledge-health checks on top of the structural "
        "linter. Default mode is advisory (exit 0 with stderr "
        "warnings); --strict flips to non-zero exit on findings.",
    )
    p_lint.add_argument(
        "--prose",
        action="store_true",
        help="Run the prose checks (plain technical English and the "
        "glossary term lock) on top of the structural linter. Default "
        "mode is advisory (exit 0 with stderr warnings); --strict "
        "flips to non-zero exit on findings.",
    )
    p_lint.add_argument(
        "--strict",
        action="store_true",
        help="Make advisory findings fatal (non-zero exit): "
        "audit-format violations (always run) and, with "
        "--health or --prose, any knowledge-health or prose finding.",
    )
    p_lint.add_argument(
        "--paths",
        nargs="*",
        default=None,
        help="With --health or --prose: scope to specific wiki-relative paths.",
    )
    p_lint.add_argument(
        "--backend",
        default=None,
        help="With --health: backend for the LLM-dependent "
        "contradiction check. When omitted, contradictions are "
        "skipped (the other three checks run without a backend).",
    )

    # ── findings ───────────────────────────────────────────────
    findings_help = (
        "Report what needs a curator's attention without calling a model: counts by kind, then each finding. "
        "Kinds: stale-claim, weak-orphan, missing-cross-link, avoid-format (the health checks without a backend), "
        "unapproved, approval-stale, approval-policy-changed (review state), superseded-still-indexed, "
        "no-page-id, and the conflict kinds open-conflict (two pages each carry a callout naming the other), "
        "conflict-one-sided (a callout names a page that carries none back) and conflict-dangling "
        "(a callout names no wiki page, or one that cannot be its other page), source-not-at-revision "
        "(a cited path absent at its sha: in the matched repository, a sha: no repository has, or a malformed "
        "sha:; the root's repository is searched first, then the source roots) and source-revision-changed "
        "(a cited file changed since its sha: on a line naming one of the page's identifiers or file:line "
        "references, or under a heading the page names; any change beyond whitespace for a page naming none; "
        "the description quotes the page's 'Revisit when:' line; review state and approvals are unchanged). "
        "A revision check line after the "
        "counts (revision_check in --json) says whether that check ran, which repositories it used and how many "
        "sources it could not check. Read-only, git included; takes no lock; "
        "exits 0 on a completed run whatever it finds (lint --health --strict is the CI gate)."
    )
    p_findings = sub.add_parser(
        "findings",
        parents=[common],
        help="Report what needs a curator's attention without calling a model.",
        description=findings_help,
    )
    p_findings.add_argument(
        "--json",
        action="store_true",
        help="Print findings_version, counts, pages_checked, findings and revision_check as one JSON object.",
    )
    p_findings.add_argument(
        "--paths", nargs="+", default=None, metavar="PAGE", help="Scope every kind to these wiki-relative pages."
    )

    # ── nightly ────────────────────────────────────────────────
    nightly_help = (
        "Run the curation pass and write one report: structural lint with the audit-format pass, then the "
        "model-free findings, then the proposal directories still pending. It never promotes or approves a "
        "proposal and writes nothing in the wiki directory. With --backend it drafts proposals for a "
        "missing-cross-link and for a weak orphan not linked from index.md, adding links only, and writes "
        "them through api.propose. Exit codes: 0 a completed run, whatever it found or drafted; 1 structural "
        "lint failed (the report is still written), the --report path lies inside the wiki, --max-proposals "
        "is negative, or the proposals directory lies inside the wiki with drafting on (nothing runs); 2 the "
        "--backend name is unknown or its CLI is not on PATH, before lint runs; 3 a draft's backend call "
        "failed; 4 a draft's response was invalid, out of bounds or refused by validation, or governed "
        "schema drift skipped drafting; 6 the report could not be written, or a proposal write failed; 10 "
        "the wiki lock timed out while writing a proposal. When several outcomes occur in one run the code "
        "is decided once, at the end: an unwritable report exits 6 whatever else failed; then a lock "
        "timeout 10; then a failed proposal write 6; then a structural lint failure 1; then the first draft "
        "failure's 3 or 4."
    )
    p_nightly = sub.add_parser(
        "nightly",
        parents=[common],
        help="Run the curation pass and write one report; never promotes, approves or writes in the wiki.",
        description=nightly_help,
    )
    p_nightly.add_argument(
        "--report",
        type=Path,
        default=None,
        metavar="PATH",
        help="Write the markdown report to PATH (atomically; missing parents are created) instead of stdout. "
        "PATH must lie outside the wiki directory, directly or through a symbolic link; a refused path exits 1 "
        "before anything runs.",
    )
    p_nightly.add_argument(
        "--json",
        action="store_true",
        help="Print the result as one JSON object instead of the markdown report on stdout; with --report the "
        "file is written first and the JSON is printed after it.",
    )
    p_nightly.add_argument(
        "--backend",
        metavar="NAME",
        default=None,
        help="Backend for drafting, used only when given explicitly: WIKI_STUDIO_BACKEND and PATH auto-detect "
        "are not consulted, so a run without --backend drafts nothing. One of: claude, codex, pi, cursor, test.",
    )
    p_nightly.add_argument(
        "--max-proposals",
        type=int,
        default=nightly.DEFAULT_MAX_PROPOSALS,
        metavar="N",
        help=f"At most this many proposals created in the run (default {nightly.DEFAULT_MAX_PROPOSALS}); "
        f"backend calls are bounded at {nightly.ATTEMPTS_PER_PROPOSAL} x N. 0 turns drafting off.",
    )
    p_nightly.add_argument(
        "--by",
        metavar="NAME",
        default=None,
        help=_BY_HELP.format(record="plan.json's proposer"),
    )

    # ── audit-flush ────────────────────────────────────────────
    p_audit_flush = sub.add_parser(
        "audit-flush",
        parents=[common],
        help="Commit any pending (uncommitted) lines in "
        "<wiki-dir>/.audit/ingest-log.md. The ONLY pipeline "
        "command that runs git commit; never auto-invoked.",
    )
    p_audit_flush.add_argument(
        "--dry-run",
        action="store_true",
        help="Report the pending line count and blob SHA without committing. "
        "Exits 0 after the divergence + malformed gates.",
    )

    # ── info ───────────────────────────────────────────────────
    p_info = sub.add_parser(
        "info",
        parents=[common],
        help="Print the resolved layout (root, wiki dir, proposals dir, logs, schema copy) and where each "
        "location came from: flag, WIKI_STUDIO_* variable or default; then the knowledge contract: package "
        "version, schema contract and fingerprints (drift), format versions, capabilities and the root "
        "manifest. Read-only; exits 0 (4 for a malformed or newer manifest).",
    )
    p_info.add_argument("--json", action="store_true", help="Print the same facts as one JSON object.")

    # ── init ───────────────────────────────────────────────────
    p_init = sub.add_parser(
        "init",
        parents=[common],
        help="Create the wiki directory with a minimal index.md and log.md when they are absent "
        "(promote needs both) and the root manifest .wiki-studio.json (wiki_id, schema contract, schema "
        "fingerprint, policy). Never overwrites; a wiki without a manifest gains one and nothing else changes; "
        "running it twice is a no-op. Exits 0.",
    )
    p_init.add_argument("--title", default=api.DEFAULT_WIKI_TITLE, help="Title for a new index.md and log.md.")
    p_init.add_argument(
        "--update-schema",
        action="store_true",
        help="Acknowledge changed project schema overrides (<wiki>/schema/ingest-rules.md, page-types.md, "
        "citation-rules.md): rewrite only the manifest's schema_fingerprint, atomically under the wiki lock.",
    )

    # ── propose ────────────────────────────────────────────────
    propose_help = (
        "Write a patch-set from files you wrote yourself, no model involved: --from DIR is laid out "
        "like the wiki (concepts/<slug>.md, decisions/<slug>.md, ...); DIR/index.md and DIR/log.md hold "
        "the lines to append, one per line. Validated like ingest output; --promote applies it at once. "
        "The first line of output is the proposal directory. Each new page's most similar existing pages "
        f"of its type are printed to stderr as 'similar:' lines, a hint only ({ENV_SIMILAR_PAGES}=off turns "
        "them off). --harness-edit FILE instead proposes the workflows/<slug>.md guidance page of one accepted "
        "harness edit (the record of docs/harness-guidance.md, version 1 or 2): it never promotes or approves, "
        "calls no model, and refuses --promote, --name and --rationale (exit 4); the state (proposed, "
        "already_proposed, up_to_date) goes to stderr as 'harness-edit: <state> <page>'."
    )
    p_propose = sub.add_parser("propose", parents=[common], help=propose_help, description=propose_help)
    propose_input = p_propose.add_mutually_exclusive_group(required=True)
    propose_input.add_argument("--from", dest="source_dir", type=Path, help="Directory of files.")
    propose_input.add_argument(
        "--harness-edit",
        dest="harness_edit",
        metavar="FILE",
        type=Path,
        help="An accepted harness-edit record (JSON, version 1 or 2): propose its workflow guidance page.",
    )
    p_propose.add_argument("--name", help="Proposal directory name (default: <date>-<time>-<from-dir-name>, unique).")
    p_propose.add_argument("--rationale", default=None, help="Why, recorded in plan.json and the audit archive.")
    p_propose.add_argument("--promote", action="store_true", help="Promote the patch-set right after writing it.")
    p_propose.add_argument(
        "--allow-out-of-repo",
        action="store_true",
        help="With --promote: allow the proposal directory to be outside the repository tree (a "
        "--proposals-dir elsewhere). Default: refuse (exit 7), as promote does.",
    )
    p_propose.add_argument(
        "--allow-unguarded-updates", action="store_true", help="With --promote: " + _ALLOW_UNGUARDED_HELP
    )
    p_propose.add_argument(
        "--by",
        metavar="NAME",
        default=None,
        help=_BY_HELP.format(record="plan.json's proposer (and, with --promote, the receipt's actor)"),
    )

    # ── read ───────────────────────────────────────────────────
    p_read = sub.add_parser(
        "read",
        parents=[common],
        help="Print one wiki page, read exactly once. Before replacing a page: read it, draft from that text, "
        "and record the sha256 that --json prints as the edit's base_sha256 (api.propose) or in the "
        "draft's .base.json (propose --from); promote then applies the replacement only while the live "
        "page still has that hash. Reads nothing outside the wiki (exit 7); a page that is not UTF-8 exits 4.",
    )
    p_read.add_argument("path", help="Wiki-relative page path: index.md, concepts/<slug>.md, ...")
    p_read.add_argument(
        "--json",
        action="store_true",
        help='Print {"path", "sha256", "content"} as one JSON object; content is the decoded text.',
    )

    # ── find ───────────────────────────────────────────────────
    p_find = sub.add_parser(
        "find",
        parents=[common],
        help="Print the pages query would load for a question (index.md first, then eligible index-linked "
        "pages ranked by --ranker within --max-bytes), without calling a model and without writing the query log.",
    )
    p_find.add_argument("question", help="The question, in plain words.")
    p_find.add_argument(
        "--max-pages", type=int, default=api.DEFAULT_MAX_QUERY_PAGES, help="At most this many pages (1..5)."
    )
    p_find.add_argument("--json", action="store_true", help="Print the result as one JSON object.")
    _add_discovery_flags(p_find)

    # ── similar ────────────────────────────────────────────────
    similar_help = (
        f"List up to {discovery.SIMILAR_PAGES_K} index-linked, non-superseded pages of the page's own page type "
        "most like it, best first, ranked as propose's 'similar:' lines are. A hint on request, never a check: "
        "unrelated pages are listed beside any real match. Reads only, calls no model and writes only the search "
        f"cache; {ENV_SIMILAR_PAGES} does not apply. A list that could not be computed is reported on stderr and "
        "exits 0."
    )
    p_similar = sub.add_parser("similar", parents=[common], help=similar_help, description=similar_help)
    p_similar.add_argument("page", help="Wiki-relative page path, as index.md links it.")
    p_similar.add_argument(
        "--json", action="store_true", help="Print path, page_type, pages, error and warnings as one JSON object."
    )

    return parser


def _paths_from_args(args: argparse.Namespace) -> WikiPaths:
    """Resolve the layout once per run: flags, then WIKI_STUDIO_* variables, then defaults."""
    return WikiPaths.resolve(
        root=getattr(args, "root", None),
        wiki_dir=getattr(args, "wiki_dir", None),
        proposals_dir=getattr(args, "proposals_dir", None),
        lock_timeout=getattr(args, "lock_timeout", None),
        source_roots=getattr(args, "source_root", None),
        search_cache=getattr(args, "search_cache", None),
    )


# ── Verb implementations (print only; the work is in wiki_studio.api) ──


def _print_fact_warnings(patch_dir: Path | None) -> None:
    """Print each edit's ``fact_warnings`` (or ``fact_check_error``) from ``<patch_dir>/plan.json`` to stderr.

    Advisory: never an exit code.
    """
    plan_path = patch_dir / "plan.json" if patch_dir is not None else None
    if plan_path is None or not plan_path.is_file():
        return
    for edit in json.loads(plan_path.read_text(encoding="utf-8")).get("edits", []):
        error = edit.get("fact_check_error")
        if error:
            # An unreadable live page means nothing was compared; any other error
            # (malformed sources) is partial and already says what was skipped.
            shown = f"not compared ({error})" if error.startswith(FACT_ERROR_UNREADABLE) else error
            print(f"fact-check: {edit['path']}: {shown}", file=sys.stderr)
        items = edit.get("fact_warnings") or []
        if items:
            print(f"fact-check: {edit['path']}: {len(items)} item(s) removed", file=sys.stderr)
            for item in items:
                print(f"  - {item}", file=sys.stderr)


def _print_similar_pages(patch_dir: Path) -> None:
    """Print each create's ``similar_pages`` (or ``similar_pages_error``) from ``<patch_dir>/plan.json`` to stderr.

    One ``similar: <edit path>: <listed path>  <title>`` line per listed page, one
    ``similar: <edit path>: not computed (<error>)`` line when the list was not
    computed, nothing for an empty list. Advisory: never an exit code (FR-023), so
    an unreadable ``plan.json`` prints nothing.
    """
    try:
        plan = json.loads((patch_dir / "plan.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    for edit in plan.get("edits", []):
        error = edit.get(SIMILAR_PAGES_ERROR_KEY)
        if error:
            print(f"similar: {edit['path']}: not computed ({error})", file=sys.stderr)
            continue
        for page in edit.get(SIMILAR_PAGES_KEY) or []:
            print(f"similar: {edit['path']}: {page['path']}  {page['title']}", file=sys.stderr)


def _do_ingest(args: argparse.Namespace) -> int:
    """Multi-page ingest by default; --legacy-single-source runs the v1 generator."""
    result = api.ingest(
        args.source,
        _paths_from_args(args),
        backend=args.backend,
        legacy_single_source=args.legacy_single_source,
        dry_run=args.dry_run,
        check=args.check,
        output_dir=args.output_dir,
        allow_out_of_repo=args.allow_out_of_repo,
        redact_output=not args.debug_unsafe_output,
    )
    if result.check:
        # Gate ran, zero side effects. Exit code reflects the disposition.
        return 0 if result.disposition == "accept" else 1
    if result.patch is not None and not result.patch.edits:
        # Multi-page gate rejected the source; surface the rationale.
        print(f"{result.written}  (gate rejected, 0 edits)")
        print(f"  rationale: {result.rationale}", file=sys.stderr)
        return 0
    print(str(result.written))
    _print_fact_warnings(result.written)
    return 0


def _split_applied(result: api.PromoteResult) -> tuple[list[str], list[str]]:
    """The written paths as (the patch-set's pages, this proposal's audit-archive files), each in written order."""
    audit_prefix = f"{AUDIT_DIR_NAME}/"
    pages = [p for p in result.applied_paths if not p.startswith(audit_prefix)]
    audit = [p for p in result.applied_paths if p.startswith(audit_prefix)]
    return pages, audit


def _print_audit_files(audit: list[str], paths: WikiPaths) -> None:
    """Name the audit-archive files a promote wrote, apart from the edits it applied."""
    if not audit:
        return
    print(f"audit archive: {len(audit)} file(s)")
    for p in audit:
        print(f"  + {paths.wiki_label}/{p}")


def _archived_note(result: api.PromoteResult) -> str:
    """Where the proposal directory went, or how to finish when the archive step did not complete."""
    if result.archived_dir:
        return f"archived to {result.archived_dir}."
    return (
        "not archived (the archive step failed after the commit; the receipt records the outcome). "
        "Run promote on the same directory again to finish archiving; nothing is applied twice."
    )


def _print_promote_warnings(result: api.PromoteResult) -> None:
    """Findings that did not stop the promotion (unguarded updates), on stderr."""
    for warning in result.warnings:
        print(f"warning: {warning}", file=sys.stderr)


def _placed_where(placement: Placement) -> str:
    """Where a dry run says an index entry or log block goes (ADR 0006)."""
    if placement.where == WHERE_UNDER:
        return f'under "{placement.heading}"'
    if placement.where == WHERE_AFTER_LOG_MARKER:
        return "after the log marker"
    return "at the end of the file"


def _do_promote(args: argparse.Namespace) -> int:
    """Phase 2: patch-set application under the wiki lock — the only writer to the wiki directory."""
    paths = _paths_from_args(args)
    result = api.promote(
        args.proposal_dir,
        paths,
        dry_run=args.dry_run,
        allow_out_of_repo=args.allow_out_of_repo,
        entry_point=api.PROMOTE_ENTRY_POINT_CLI,
        allow_unguarded_updates=args.allow_unguarded_updates,
        by=args.by,
    )
    _print_promote_warnings(result)
    if result.dry_run:
        # A dry run's list has one entry per edit; the real run's has one per file written. Count files in both.
        staged = list(dict.fromkeys(result.applied_paths))
        print(
            f"dry-run: staged snapshot validated; would apply {len(staged)} edit(s); wiki tree "
            "unchanged (point-in-time evidence: a real promote checks again)."
        )
        for p in staged:
            print(f"  + {p}")
        for placement in result.placements:
            print(f"  placed {placement.path} {_placed_where(placement)}: {placement.first_line}")
        return 0
    if not result.applied_paths:
        print(f"no-op: {args.proposal_dir.name} already applied (no changes to write).")
        return 0
    pages, audit = _split_applied(result)
    print(f"applied {len(pages)} edit(s) from {args.proposal_dir.name}; {_archived_note(result)}")
    for p in pages:
        print(f"  + {paths.wiki_label}/{p}")
    _print_audit_files(audit, paths)
    _print_approved(result, paths)
    return 0


def _print_approved(result: api.PromoteResult, paths: WikiPaths) -> None:
    """The pages auto-approval approved (``auto_approve_on_promote``)."""
    for p in result.approved_paths:
        print(f"  approved {paths.wiki_label}/{p}")


def _do_approve(args: argparse.Namespace) -> int:
    """One approval record per page under the wiki lock; written by promoter.py only."""
    if args.revision is not None and len(args.pages) != 1:
        raise ContractViolationError(
            f"--revision names the reviewed revision of exactly one page, but {len(args.pages)} pages were given; "
            "approve them one at a time with --revision, or without it"
        )
    paths = _paths_from_args(args)
    expected = {args.pages[0]: args.revision} if args.revision is not None else None
    result = api.approve(args.pages, paths, by=args.by, expected=expected)
    for warning in result.warnings:
        print(f"warning: {warning}", file=sys.stderr)
    for record in result.published:
        print(f"approved: {paths.wiki_label}/{record}")
    for record in result.existing:
        print(f"already approved: {paths.wiki_label}/{record}")
    return 0


def _do_read(args: argparse.Namespace) -> int:
    """One page, read once: its text, or with --json the text and the sha256 of the bytes read."""
    result = api.read_page(args.path, _paths_from_args(args))
    if args.json:
        print(json.dumps({"path": result.path, "sha256": result.sha256, "content": result.text}, indent=2))
        return 0
    sys.stdout.write(result.text)
    return 0


def _do_query(args: argparse.Namespace) -> int:
    """Phase 3: index-first query against the wiki."""
    ranker, _source = resolve_ranker(args.ranker)
    if ranker == RANKER_FTS5:
        probe = discovery.fts5_available()
        if not probe.available:
            _fallback_notice("query", probe.reason)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", discovery.DiscoveryWarning)
        result = api.query(
            args.question,
            _paths_from_args(args),
            backend=args.backend,
            file_back=args.file_back,
            max_pages=args.max_pages,
            output_dir=args.output_dir,
            redact_output=not args.debug_unsafe_output,
            max_bytes=args.max_bytes,
            ranker=ranker,
        )
    for warning in caught:
        if issubclass(warning.category, discovery.DiscoveryWarning):
            print(f"warning: {warning.message}", file=sys.stderr)
        else:
            warnings.showwarning(warning.message, warning.category, warning.filename, warning.lineno)
    answer = result.answer
    if answer.answer:
        print(answer.answer)
    else:
        print("(no answer — wiki does not contain enough information)")

    print("\n--- citations ---", file=sys.stderr)
    for c in answer.citations:
        print(f"  - {c.page}: {c.fragment}", file=sys.stderr)
    print(f"--- pages loaded: {len(answer.pages_loaded)} ---", file=sys.stderr)
    for p in answer.pages_loaded:
        print(f"  + {p}", file=sys.stderr)

    if args.file_back:
        if result.file_back_dir is None:
            print("(--file-back: empty patch-set; nothing to file back)", file=sys.stderr)
        else:
            print(f"--- file-back patch-set: {result.file_back_dir}", file=sys.stderr)
            _print_fact_warnings(result.file_back_dir)
    return 0


def _do_lint(args: argparse.Namespace) -> int:
    """Structural lint, the audit-format pass and, with --health / --prose, the knowledge-health and prose checks."""
    result = api.lint(
        _paths_from_args(args),
        health=args.health,
        strict=args.strict,
        only=args.paths,
        backend=args.backend,
        prose=args.prose,
    )
    for violation in result.violations:
        print(f"  ✗ {violation}", file=sys.stderr)
    print(f"\nlinted {result.pages_checked} pages, {len(result.violations)} violations")

    if result.audit_errors:
        print(f"\naudit-format: {len(result.audit_errors)} violation(s)", file=sys.stderr)
        for e in result.audit_errors:
            print(f"  [audit] {e}", file=sys.stderr)
    else:
        print("\naudit-format: clean.")

    health = result.health
    if health is not None:
        if not health.findings:
            print(f"\nknowledge-health: clean ({health.pages_checked} pages checked, 0 findings).")
        else:
            # Findings go to stderr so the structural linter's stdout stays canonical.
            print(
                f"\nknowledge-health: {len(health.findings)} finding(s) across {health.pages_checked} pages",
                file=sys.stderr,
            )
            for f in health.findings:
                print(f"  [{f.kind} / {f.severity}] {', '.join(f.pages)}: {f.description}", file=sys.stderr)

    prose = result.prose
    if prose is not None:
        if not prose.findings:
            print(f"\nprose: clean ({prose.pages_checked} pages checked, 0 findings).")
        else:
            print(f"\nprose: {len(prose.findings)} finding(s) across {prose.pages_checked} pages", file=sys.stderr)
            for finding in prose.findings:
                print(f"  {finding.path}:{finding.line} [{finding.check}] {finding.message}", file=sys.stderr)

    return 0 if result.passed else 1


def _do_findings(args: argparse.Namespace) -> int:
    """Model-free curation report: counts by kind, then each finding; exit 0 on a completed run."""
    result = api.findings(_paths_from_args(args), pages=args.paths)
    if args.json:
        print(json.dumps(result.as_dict(), indent=2))
        return 0
    counts = ", ".join(f"{kind} {n}" for kind, n in result.counts.items() if n)
    print(f"findings: {len(result.findings)} across {result.pages_checked} pages" + (f" ({counts})" if counts else ""))
    print(result.revision_check.summary())
    for finding in result.findings:
        print(f"  [{finding.kind} / {finding.severity}] {', '.join(finding.pages)}: {finding.description}")
    return 0


def _do_nightly(args: argparse.Namespace) -> int:
    """The pass: the markdown report to stdout or --report, the JSON form with --json (FR-005, FR-013)."""
    paths = _paths_from_args(args)
    # A report path inside the wiki is refused before anything runs (exit 1 by _report).
    report = nightly.check_report_path(args.report, paths) if args.report is not None else None
    result = api.nightly(paths, backend=args.backend, max_proposals=args.max_proposals, by=args.by)
    exit_code = result.exit_code
    report_failed = False
    if report is not None:
        try:
            nightly.write_report(result.render_markdown(), report)
        except OSError as exc:
            # FR-010 (1): an unwritable report is 6 whatever else the run found.
            print(f"error: could not write the report to {report}: {exc}", file=sys.stderr)
            exit_code = OutputWriteError.exit_code
            result = replace(result, exit_code=exit_code)
            report_failed = True
    elif not args.json:
        sys.stdout.write(result.render_markdown())
    if args.json:
        # After the file write, so the JSON's exit_code is final (FR-005).
        print(json.dumps(result.as_dict(), indent=2))
    if exit_code != 0 and not report_failed:
        # FR-010: every non-zero exit prints one error line naming the cause.
        reason = result.exit_reason()
        if reason is not None:
            print(f"error: {reason}", file=sys.stderr)
    return exit_code


def _do_audit_flush(args: argparse.Namespace) -> int:
    """Commit pending ingest-log lines (or dry-run report them)."""
    result = api.audit_flush(_paths_from_args(args), dry_run=args.dry_run)
    report = describe_flush(result)
    if report:
        print(report)
    return 0


_SOURCE_FLAG = "flag"
_SOURCE_DEFAULT = "default"
_SCHEMA_PACKAGED = "packaged"
_SCHEMA_PROJECT = "project"


def _location_source(flag_value: object, env_name: str) -> str:
    """Where a resolved location came from, in the precedence order ``WikiPaths.resolve`` uses."""
    if flag_value:
        return _SOURCE_FLAG
    if os.environ.get(env_name):
        return f"env {env_name}"
    return _SOURCE_DEFAULT


def _do_info(args: argparse.Namespace) -> int:
    """Print the resolved layout and the source of each location; writes nothing."""
    paths = _paths_from_args(args)
    root_source = _location_source(getattr(args, "root", None), ENV_ROOT)
    wiki_source = _location_source(getattr(args, "wiki_dir", None), ENV_WIKI_DIR)
    proposals_source = _location_source(getattr(args, "proposals_dir", None), ENV_PROPOSALS_DIR)
    # Any overridden location makes the layout custom: a moved root moves everything under it.
    sources = (root_source, wiki_source, proposals_source)
    layout = "default" if all(s == _SOURCE_DEFAULT for s in sources) else "custom"
    schema = _SCHEMA_PROJECT if paths.schema_dir.is_dir() else _SCHEMA_PACKAGED
    wiki_exists = paths.wiki_dir.is_dir()
    proposals_exist = paths.proposals_dir.is_dir()
    info = {
        "layout": layout,
        "root": str(paths.root),
        "root_source": root_source,
        "wiki_dir": str(paths.wiki_dir),
        "wiki_dir_source": wiki_source,
        "wiki_dir_exists": wiki_exists,
        "wiki_label": paths.wiki_label,
        "proposals_dir": str(paths.proposals_dir),
        "proposals_dir_source": proposals_source,
        "proposals_dir_exists": proposals_exist,
        "query_log": str(paths.query_log),
        "audit_log": str(paths.audit_log),
        "schema": schema,
        "schema_dir": str(paths.schema_dir),
        "lock_file": str(lock_path_for(paths.wiki_dir)),
        "lock_timeout": paths.lock_timeout,
        "source_roots": [str(p) for p in paths.source_roots],
    }
    # The 0.7.0 contract keys follow the 0.6.0 layout keys, which keep their names and meaning.
    contract = api.info(paths)
    info.update(contract.as_dict())
    for warning in contract.warnings:
        print(f"warning: {warning}", file=sys.stderr)
    if args.json:
        print(json.dumps(info, indent=2))
        return 0

    def state(exists: bool) -> str:
        return "exists" if exists else "missing"

    print(f"layout: {layout}")
    print(f"root: {paths.root}  ({root_source})")
    print(f"wiki-dir: {paths.wiki_dir}  ({wiki_source}; label '{paths.wiki_label}'; {state(wiki_exists)})")
    print(f"proposals-dir: {paths.proposals_dir}  ({proposals_source}; {state(proposals_exist)})")
    print(f"query-log: {paths.query_log}")
    print(f"audit-log: {paths.audit_log}")
    print(f"schema: {schema}" + (f" copy at {paths.schema_dir}" if schema == _SCHEMA_PROJECT else ""))
    print(f"lock-file: {lock_path_for(paths.wiki_dir)}  (timeout {paths.lock_timeout:g}s)")
    roots = ", ".join(str(p) for p in paths.source_roots)
    roots_note = "link targets, and repositories searched for cited commits: docs/knowledge-contract.md"
    print(f"source-roots: {roots}  ({roots_note})" if roots else "source-roots: (none; links stay inside the root)")
    print(f"package-version: {contract.package_version}")
    sc = contract.schema_contract
    print(f"schema-contract: {sc.schema_id} version {sc.version} ({sc.source} rules)")
    print(f"schema-fingerprint: {sc.fingerprint}")
    print(f"declared-fingerprint: {sc.declared_fingerprint or '(none)'}  (drift: {'yes' if sc.drift else 'no'})")
    print("formats: " + ", ".join(f"{name} {version}" for name, version in contract.formats.items()))
    print("capabilities: " + ", ".join(contract.capabilities))
    found = contract.discovery
    if found is not None:
        fts5 = "yes" if found.fts5 else f"no ({found.fts5_reason})"
        print(f"discovery: fts5 {fts5}; SQLite {found.sqlite_version}")
        print(f"default-ranker: {found.default_ranker}  ({found.default_ranker_source})")
        print(f"ranker-config-hash: {found.ranker_config_hash}")
        cache = found.cache
        if cache is not None:
            note = f"; {cache['reason']}" if cache.get("reason") else ""
            print(f"search-cache: {cache['path']}  ({cache['state']}{note})")
    manifest = contract.manifest
    if manifest.state == MANIFEST_PRESENT:
        policy = ", ".join(f"{key}={str(value).lower()}" for key, value in (manifest.policy or {}).items())
        print(f"manifest: present, mode {manifest.mode}, manifest_version {manifest.manifest_version}")
        print(f"wiki-id: {manifest.wiki_id}")
        print(f"policy: {policy}")
    else:
        print(f"manifest: missing, mode {manifest.mode}; {manifest.instruction}")
    return 0


def _do_init(args: argparse.Namespace) -> int:
    """Create the scaffold the other verbs need; report what was created."""
    paths = _paths_from_args(args)
    result = api.init(paths, title=args.title, update_schema=args.update_schema)
    if result.created:
        print(f"initialised {paths.wiki_dir}: created {', '.join(result.created)}")
    else:
        print(f"already initialised: {paths.wiki_dir} has index.md and log.md")
    print(f"manifest: {result.manifest} ({paths.wiki_dir / MANIFEST_NAME})")
    return 0


def _default_proposal_name(source_dir: Path, proposals_dir: Path | None = None) -> str:
    """``<date>-<HHMMSS>-<dir-name>``, sanitised; ``-2``, ``-3``, ... if that directory already exists."""
    now = datetime.datetime.now()
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", source_dir.resolve().name).strip(".-") or "agent"
    base = f"{now.date().isoformat()}-{now.strftime('%H%M%S')}-{stem}"
    if proposals_dir is None:
        return base
    name, suffix = base, 2
    while (proposals_dir / name).exists() or (proposals_dir / ".applied" / name).exists():
        name, suffix = f"{base}-{suffix}", suffix + 1
    return name


def _do_propose_harness_edit(args: argparse.Namespace) -> int:
    """The guidance page of one accepted harness edit, proposed only (never promoted or approved)."""
    refused = [
        flag
        for flag, given in (
            ("--promote", args.promote),
            ("--name", args.name is not None),
            ("--rationale", args.rationale is not None),
        )
        if given
    ]
    if refused:
        raise ContractViolationError(
            f"--harness-edit does not take {', '.join(refused)}: the path only proposes, under a name and "
            "with a rationale taken from the record; promote the proposal yourself after reviewing it"
        )
    paths = _paths_from_args(args)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DriftWarning)
        warnings.simplefilter("always", discovery.DiscoveryWarning)
        result = api.propose_guidance(args.harness_edit, paths, by=args.by)
    for warning in caught:
        if issubclass(warning.category, DriftWarning | discovery.DiscoveryWarning):
            print(f"warning: {warning.message}", file=sys.stderr)
    if result.proposal_dir is not None:
        print(str(result.proposal_dir))
        print(f"  {result.action} {result.page}")
        _print_fact_warnings(result.proposal_dir)
    print(f"harness-edit: {result.state} {result.page}", file=sys.stderr)
    return 0


def _do_propose(args: argparse.Namespace) -> int:
    """Patch-set from agent-written files (no backend); optionally promote it."""
    if args.harness_edit is not None:
        return _do_propose_harness_edit(args)
    paths = _paths_from_args(args)
    rationale = args.rationale if args.rationale is not None else ""
    edits = api.edits_from_dir(args.source_dir, paths, rationale=rationale)
    name = args.name or _default_proposal_name(args.source_dir, paths.proposals_dir)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DriftWarning)
        warnings.simplefilter("always", discovery.DiscoveryWarning)
        # Agent-written creates get a fresh page_id in the preview, so the commit carries the same bytes (FR-014).
        written = api.propose(
            edits,
            paths,
            name=name,
            source=str(args.source_dir),
            rationale=rationale,
            backend="cli",
            by=args.by,
            assign_page_ids=True,
        )
    drift = [str(w.message) for w in caught if issubclass(w.category, DriftWarning)]
    for message in drift:
        print(f"warning: {message}", file=sys.stderr)
    # The similar-pages hint's search-cache warnings (it ranked in memory instead), printed as find prints them.
    for warning in caught:
        if issubclass(warning.category, discovery.DiscoveryWarning):
            print(f"warning: {warning.message}", file=sys.stderr)
    print(str(written))
    for edit in edits:
        print(f"  {edit.action} {edit.path}")
    # Before the optional promote, so the curator sees what an update drops before it lands.
    _print_fact_warnings(written)
    _print_similar_pages(written)
    if not args.promote:
        return 0
    result = api.promote(
        written,
        paths,
        allow_out_of_repo=args.allow_out_of_repo,
        entry_point=api.PROMOTE_ENTRY_POINT_CLI,
        allow_unguarded_updates=args.allow_unguarded_updates,
        by=args.by,
    )
    # The drift warning was printed once already, by propose.
    _print_promote_warnings(replace(result, warnings=[w for w in result.warnings if w not in drift]))
    print(f"applied {len(_split_applied(result)[0])} edit(s); {_archived_note(result)}")
    _print_approved(result, paths)
    return 0


def _do_find(args: argparse.Namespace) -> int:
    """Model-free page selection: what query would read."""
    paths = _paths_from_args(args)
    ranker, _source = resolve_ranker(args.ranker)
    result = api.find(args.question, paths, max_pages=args.max_pages, max_bytes=args.max_bytes, ranker=ranker)
    if result.fallback_reason is not None:
        _fallback_notice("find", result.fallback_reason)
    for warning in result.warnings:
        print(f"warning: {warning}", file=sys.stderr)
    if args.json:
        print(json.dumps(result.as_dict(paths), indent=2))
        return 0
    print(f"ranker: {result.ranker}  ({result.bytes_loaded} of {result.max_bytes} bytes loaded)")
    print(f"{paths.relative_to_root(result.index)}  (always read first)")
    for page in result.pages:
        print(f"{paths.relative_to_root(page.file)}  {page.title}  ({page.bytes} bytes)")
    if not result.pages:
        print("no index-linked page shares a word with the question; read the index.")
    for omitted in result.omitted:
        print(f"omitted (over the byte budget): {omitted.path}  ({omitted.bytes} bytes)")
    for ineligible in result.ineligible:
        print(f"ineligible: {ineligible.path}  ({ineligible.reason})")
    return 0


SIMILAR_NONE_LINE = "no other index-linked, non-superseded page of this page type matched."


def _do_similar(args: argparse.Namespace) -> int:
    """The pages most like one existing page, a hint on request; a list not computed is a notice, not an error."""
    result = api.similar(args.page, _paths_from_args(args))
    for warning in result.warnings:
        print(f"warning: {warning}", file=sys.stderr)
    if result.error is not None:
        print(f"similar: {result.path}: not computed ({result.error})", file=sys.stderr)
    if args.json:
        print(json.dumps(result.as_dict(), indent=2))
        return 0
    if result.error is not None:
        return 0
    for rank, page in enumerate(result.pages, start=1):
        print(f"{rank}. {page.path}  {page.title}")
    if not result.pages:
        print(SIMILAR_NONE_LINE)
    return 0


_VERBS = (
    "ingest",
    "promote",
    "approve",
    "query",
    "lint",
    "findings",
    "nightly",
    "audit-flush",
    "info",
    "init",
    "propose",
    "find",
    "read",
    "similar",
)

# Global options that take a value; their value is not a positional for the legacy shim.
_GLOBAL_VALUE_OPTIONS = ("--root", "--wiki-dir", "--proposals-dir", "--source-root", "--lock-timeout", "--search-cache")


def _inject_legacy_v1_prefix(argv: list[str]) -> list[str]:
    """Backwards-compat shim for direct ``python3 -m wiki_studio <source>`` callers.

    Phase 0 introduced verb dispatch. Pre-Phase-0 callers (and the e2e
    test suite) invoke ``python3 -m wiki_studio <source> [--backend ...]``
    without any verb. Detect that shape — first non-flag arg is not a
    known verb — and inject ``ingest --legacy-single-source`` so the v1
    behavior is preserved at the Python entrypoint as well as at the
    ``wiki_studio`` console script.
    """
    if not argv:
        return argv
    # Top-level help/version: pass straight through so the parser shows
    # the verb-dispatching parser's epilog (with stable exit codes).
    if "-h" in argv or "--help" in argv or "--version" in argv:
        return argv
    # Walk past leading flags (and the values of the global location
    # options, which may precede the verb) to find the first positional arg.
    first_positional: str | None = None
    skip_next = False
    for token in argv:
        if skip_next:
            skip_next = False
            continue
        if token in _GLOBAL_VALUE_OPTIONS:
            skip_next = True
            continue
        if token.startswith("-"):
            continue
        first_positional = token
        break
    if first_positional in _VERBS:
        return argv
    # No verb in argv → legacy v1 invocation. Inject the prefix.
    return ["ingest", "--legacy-single-source", *argv]


def _report(exc: Exception) -> int:
    """The one place where exceptions become stderr messages and exit codes."""
    if isinstance(exc, IngestError):
        prefix = next((p for cls, p in _ERROR_PREFIXES if isinstance(exc, cls)), "")
        reason = getattr(exc, "reason", None)
        if reason:
            # "promote apply failed:\n" -> "promote apply failed [reason=lock_timeout]:\n"
            head, sep, tail = prefix.partition(":")
            prefix = f"{head} [reason={reason}]{sep}{tail}"
        print(f"error: {prefix}{exc}", file=sys.stderr)
        return exc.exit_code
    # ValueError: a flag combination the verb rejects (e.g. --check with --dry-run).
    print(f"error: {exc}", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    """Entry point. Returns the exit code; never raises (errors are mapped)."""
    if argv is None:
        argv = sys.argv[1:]
    argv = _inject_legacy_v1_prefix(list(argv))

    parser = _build_arg_parser()
    args = parser.parse_args(argv)

    dispatch = {
        "ingest": _do_ingest,
        "promote": _do_promote,
        "approve": _do_approve,
        "query": _do_query,
        "lint": _do_lint,
        "findings": _do_findings,
        "nightly": _do_nightly,
        "audit-flush": _do_audit_flush,
        "info": _do_info,
        "init": _do_init,
        "propose": _do_propose,
        "find": _do_find,
        "read": _do_read,
        "similar": _do_similar,
    }
    handler = dispatch.get(args.verb)
    if handler is None:
        parser.error(f"unknown verb: {args.verb}")
    try:
        return handler(args)
    except (IngestError, ValueError) as exc:
        return _report(exc)


if __name__ == "__main__":
    sys.exit(main())
