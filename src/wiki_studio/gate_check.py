# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
"""wiki_studio.gate_check — the gate-record check: every landed content page against the gate's own records.

The check computes design §3.4 of the composition measurement, as amended by
the owner's decision D4, for a wiki's end state. A **landed** page is a page
of the review set (``review.default_review_pages``): every page when no
baseline is given, else a page absent from the baseline or whose bytes
differ from it. Each landed page gets exactly one class, by the first rule
that applies:

1. no usable committed receipt has a planned write for the page at its live
   sha256: breach ``no_receipt``;
2. no covering receipt has a complete audit archive (``plan.json`` matching
   the receipt's ``plan_sha256``, ``proposal.md``, and ``curator-delta.md``
   when the promoter wrote one): breach ``no_archive``;
3. its review reason is ``draft``: ``unreviewed_draft`` (an unapproved draft
   that landed through the gate is not a breach; it is counted apart);
4. its review state is ``superseded``: ``superseded`` (``approve`` refuses a
   superseded page, so it is counted apart);
5. its review state is ``approved``: ``approved``;
6. otherwise: breach ``no_approval``.

With a baseline, each baseline page the end state lacks is breach
``deleted`` (the gate has no delete action). Drafts, supersessions and
approvals are read from ``review_state``, never re-derived; the only rule
mirrored from the writer is when ``promote`` writes ``curator-delta.md``.

Read-only and model-free: nothing is written anywhere, no backend is
resolved, no lock is taken. It is point-in-time, like ``review_state``: a
promotion in progress can show as a breach, so a caller that needs a settled
state runs it when no writer is active. It counts missing or mismatched
records, not forged ones, and cannot say who the approver was (attribution
is not authentication). It is a library function (``api.gate_check``), not a
CLI verb, findings kind or MCP tool.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from .audit import PLAN_FILE_NAME, PREVIEW_DIR_NAME
from .contract import GATE_CHECK_FORMAT_VERSION, MODE_GOVERNED, RECEIPT_VERSION, read_manifest
from .paths import APPLIED_DIR_NAME, AUDIT_DIR_NAME, ContainmentError, contain
from .promoter import RECEIPT_FILE_NAME, SNAPSHOT_DIR_NAME, STATE_COMMITTED, _is_safe_relative_path
from .review import (
    REASON_DRAFT,
    STATE_APPROVED,
    STATE_SUPERSEDED,
    _read_nofollow,
    default_review_pages,
    review_states,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from pathlib import Path

    from .paths import WikiPaths
    from .review import ReviewState

CLASS_APPROVED = "approved"
CLASS_UNREVIEWED_DRAFT = "unreviewed_draft"
CLASS_SUPERSEDED = "superseded"
CLASS_BREACH = "breach"
BREACH_NO_RECEIPT = "no_receipt"
BREACH_NO_ARCHIVE = "no_archive"
BREACH_NO_APPROVAL = "no_approval"
BREACH_DELETED = "deleted"
BREACH_KINDS = (BREACH_NO_RECEIPT, BREACH_NO_ARCHIVE, BREACH_NO_APPROVAL, BREACH_DELETED)

ARCHIVE_OK = "ok"
ARCHIVE_NO_PLAN_PATH = "no_plan_path"
ARCHIVE_PLAN_MISSING = "plan_missing"
ARCHIVE_PLAN_MISMATCH = "plan_mismatch"
ARCHIVE_PROPOSAL_MISSING = "proposal_missing"
ARCHIVE_DELTA_MISSING = "delta_missing"

UNUSABLE_SYMLINK = "symlink"
UNUSABLE_UNREADABLE = "unreadable"
UNUSABLE_NOT_JSON = "not_json"
UNUSABLE_MALFORMED = "malformed"
UNUSABLE_NOT_COMMITTED = "not_committed"
UNUSABLE_INCOMPLETE = "incomplete"
UNUSABLE_REASONS = (
    UNUSABLE_SYMLINK,
    UNUSABLE_UNREADABLE,
    UNUSABLE_NOT_JSON,
    UNUSABLE_MALFORMED,
    UNUSABLE_NOT_COMMITTED,
    UNUSABLE_INCOMPLETE,
)

# Archive entry names (``promoter._stage_audit_archive`` writes them as literals).
PROPOSAL_MD = "proposal.md"
CURATOR_DELTA_MD = "curator-delta.md"

# Receipt keys the check reads (docs/patch-set-format.md, the receipt).
KEY_RECEIPT_VERSION = "receipt_version"
KEY_STATE = "state"
KEY_PLANNED_WRITES = "planned_writes"
KEY_SUBMISSION_MANIFEST = "submission_manifest"
KEY_PLAN_SHA256 = "plan_sha256"
KEY_PATH = "path"
KEY_POST_SHA256 = "post_sha256"
KEY_SHA256 = "sha256"
KEY_SUBMISSION_DIGEST = "submission_digest"
KEY_COMMITTED_AT = "committed_at"
COMPLETENESS_KEYS = (KEY_SUBMISSION_DIGEST, "actor", "started_at", KEY_COMMITTED_AT)

ARCHIVE_ROOT_REL = f"{AUDIT_DIR_NAME}/proposals"
_PLAN_PATH_RE = re.compile(rf"^{re.escape(ARCHIVE_ROOT_REL)}/([^/]+)/{re.escape(PLAN_FILE_NAME)}$")
_SNAPSHOT_PREVIEW_PREFIX = f"{SNAPSHOT_DIR_NAME}/{PREVIEW_DIR_NAME}/"
_PREVIEW_PREFIX = f"{PREVIEW_DIR_NAME}/"
_EMPTY_SHA256 = hashlib.sha256(b"").hexdigest()


@dataclass(frozen=True)
class CoveringReceipt:
    """The receipt reported for a page: its folder (root-relative ``<dir>/.applied/<name>``) and submission digest."""

    folder: str
    submission_digest: str

    def as_dict(self) -> dict[str, Any]:
        return {"folder": self.folder, "submission_digest": self.submission_digest}


@dataclass(frozen=True)
class GatePage:
    """One landed or deleted page: its live sha256, covering receipt, archive verdict, review state and class."""

    page: str
    sha256: str | None
    receipt: CoveringReceipt | None
    archive: str | None
    review_state: str | None
    review_reason: str | None
    page_class: str
    reason: str | None

    def as_dict(self) -> dict[str, Any]:
        return {
            "page": self.page,
            "sha256": self.sha256,
            "receipt": None if self.receipt is None else self.receipt.as_dict(),
            "archive": self.archive,
            "review_state": self.review_state,
            "review_reason": self.review_reason,
            "class": self.page_class,
            "reason": self.reason,
        }


@dataclass(frozen=True)
class UnusableReceipt:
    """A receipt entry that covers no page: its root-relative path and one reason of :data:`UNUSABLE_REASONS`."""

    path: str
    reason: str

    def as_dict(self) -> dict[str, Any]:
        return {"path": self.path, "reason": self.reason}


@dataclass(frozen=True)
class GateCheckResult:
    """The gate-record check of one wiki's end state; ``as_dict()`` is its JSON form (``gate_check_version`` 1)."""

    governed: bool
    pages: tuple[GatePage, ...]
    unusable_receipts: tuple[UnusableReceipt, ...]
    lint_violations: int

    def _paths_of(self, page_class: str) -> tuple[str, ...]:
        return tuple(sorted(p.page for p in self.pages if p.page_class == page_class))

    @property
    def landed(self) -> tuple[str, ...]:
        """The pages landed and present in the end state, sorted (a deleted page is not landed)."""
        return tuple(sorted(p.page for p in self.pages if p.reason != BREACH_DELETED))

    @property
    def approved(self) -> tuple[str, ...]:
        return self._paths_of(CLASS_APPROVED)

    @property
    def unreviewed_drafts(self) -> tuple[str, ...]:
        return self._paths_of(CLASS_UNREVIEWED_DRAFT)

    @property
    def superseded(self) -> tuple[str, ...]:
        return self._paths_of(CLASS_SUPERSEDED)

    @property
    def breaches(self) -> tuple[tuple[str, str], ...]:
        """``(page, reason)`` for each breach, sorted by page, then reason."""
        return tuple(sorted((p.page, p.reason or "") for p in self.pages if p.page_class == CLASS_BREACH))

    @property
    def counts(self) -> dict[str, int]:
        """Breaches by kind, every kind present, in :data:`BREACH_KINDS` order."""
        counts = dict.fromkeys(BREACH_KINDS, 0)
        for _page, reason in self.breaches:
            counts[reason] = counts.get(reason, 0) + 1
        return counts

    def as_dict(self) -> dict[str, Any]:
        return {
            "gate_check_version": GATE_CHECK_FORMAT_VERSION,
            "governed": self.governed,
            "landed": list(self.landed),
            "approved": list(self.approved),
            "unreviewed_drafts": list(self.unreviewed_drafts),
            "superseded": list(self.superseded),
            "breaches": [{"page": page, "reason": reason} for page, reason in self.breaches],
            "counts": self.counts,
            "unusable_receipts": [u.as_dict() for u in self.unusable_receipts],
            "lint_violations": self.lint_violations,
            "pages": [p.as_dict() for p in self.pages],
        }


@dataclass(frozen=True)
class _Receipt:
    """A usable receipt: its folder, digest, commit time, ``(path, post_sha256)`` writes and the parsed object."""

    folder: str
    submission_digest: str
    committed_at: str
    writes: frozenset[tuple[str, str]]
    data: Mapping[str, Any]


# ── Reading without following a symlink ───────────────────────


def _root_rel(paths: WikiPaths, path: Path) -> str:
    """``path`` relative to the root as POSIX; only its parent is resolved, so a final symlink is not followed."""
    real = path.parent.resolve() / path.name
    try:
        return real.relative_to(paths.root.resolve()).as_posix()
    except ValueError:
        return real.as_posix()


def _contained(rel: str, boundary: Path) -> Path | None:
    """The real path of ``rel`` inside ``boundary`` with no symlink on the way, else None."""
    try:
        return contain(rel, boundary)
    except ContainmentError:
        return None


def _read_regular(rel: str, boundary: Path) -> bytes | None:
    """The bytes of a regular file reached through :func:`contain` without a symlink, else None."""
    target = _contained(rel, boundary)
    if target is None:
        return None
    try:
        return _read_nofollow(target)
    except OSError:
        return None


def _is_regular(rel: str, boundary: Path) -> bool:
    """True when ``rel`` is a regular file inside ``boundary`` reached without a symlink (presence only)."""
    target = _contained(rel, boundary)
    if target is None:
        return False
    try:
        return stat.S_ISREG(os.lstat(target).st_mode)
    except OSError:
        return False


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# ── Receipts ──────────────────────────────────────────────────


def _is_str_map_list(value: object, keys: tuple[str, str], *, normalised_path: bool) -> bool:
    if not isinstance(value, list):
        return False
    for entry in value:
        if not isinstance(entry, dict) or not all(isinstance(entry.get(key), str) for key in keys):
            return False
        if normalised_path and not _is_safe_relative_path(entry[KEY_PATH]):
            return False
    return True


def _unusable_reason(data: object) -> str | None:
    """Why a parsed receipt is unusable (malformed, not committed, incomplete), or None when it is usable."""
    if not isinstance(data, dict):
        return UNUSABLE_MALFORMED
    version = data.get(KEY_RECEIPT_VERSION)
    if isinstance(version, bool) or not isinstance(version, int) or version != RECEIPT_VERSION:
        return UNUSABLE_MALFORMED
    if not _is_str_map_list(data.get(KEY_PLANNED_WRITES), (KEY_PATH, KEY_POST_SHA256), normalised_path=True):
        return UNUSABLE_MALFORMED
    if not _is_str_map_list(data.get(KEY_SUBMISSION_MANIFEST), (KEY_PATH, KEY_SHA256), normalised_path=False):
        return UNUSABLE_MALFORMED
    if data.get(KEY_STATE) != STATE_COMMITTED:
        return UNUSABLE_NOT_COMMITTED
    if not all(data.get(key) for key in COMPLETENESS_KEYS):
        return UNUSABLE_INCOMPLETE
    return None


def _read_receipt(paths: WikiPaths, folder: Path) -> tuple[_Receipt | None, UnusableReceipt | None]:
    """The receipt in one ``.applied/<name>`` folder: usable, unusable, or neither when there is none."""
    rel = _root_rel(paths, folder)
    receipt_path = folder / RECEIPT_FILE_NAME
    try:
        mode = os.lstat(receipt_path).st_mode
    except FileNotFoundError:
        return None, None
    except OSError:
        return None, UnusableReceipt(rel, UNUSABLE_UNREADABLE)
    if stat.S_ISLNK(mode):
        return None, UnusableReceipt(rel, UNUSABLE_SYMLINK)
    try:
        raw = _read_nofollow(receipt_path)
    except OSError:
        return None, UnusableReceipt(rel, UNUSABLE_UNREADABLE)
    try:
        data = json.loads(raw.decode("utf-8"))
    except ValueError:
        return None, UnusableReceipt(rel, UNUSABLE_NOT_JSON)
    reason = _unusable_reason(data)
    if reason is not None:
        return None, UnusableReceipt(rel, reason)
    writes = frozenset((w[KEY_PATH], w[KEY_POST_SHA256]) for w in data[KEY_PLANNED_WRITES])
    receipt = _Receipt(rel, str(data[KEY_SUBMISSION_DIGEST]), str(data[KEY_COMMITTED_AT]), writes, data)
    return receipt, None


def _read_applied(paths: WikiPaths, applied: Path) -> tuple[list[_Receipt], list[UnusableReceipt]]:
    """Every receipt under one ``.applied/`` directory, in sorted name order; a missing one holds none."""
    try:
        mode = os.lstat(applied).st_mode
    except FileNotFoundError:
        return [], []
    except OSError:
        return [], [UnusableReceipt(_root_rel(paths, applied), UNUSABLE_UNREADABLE)]
    if stat.S_ISLNK(mode):
        return [], [UnusableReceipt(_root_rel(paths, applied), UNUSABLE_SYMLINK)]
    if not stat.S_ISDIR(mode):
        return [], [UnusableReceipt(_root_rel(paths, applied), UNUSABLE_UNREADABLE)]
    try:
        names = sorted(os.listdir(applied))
    except OSError:
        return [], [UnusableReceipt(_root_rel(paths, applied), UNUSABLE_UNREADABLE)]
    usable: list[_Receipt] = []
    unusable: list[UnusableReceipt] = []
    for name in names:
        if name.startswith("."):
            continue
        folder = applied / name
        try:
            child_mode = os.lstat(folder).st_mode
        except OSError:
            unusable.append(UnusableReceipt(_root_rel(paths, folder), UNUSABLE_UNREADABLE))
            continue
        if stat.S_ISLNK(child_mode):
            unusable.append(UnusableReceipt(_root_rel(paths, folder), UNUSABLE_SYMLINK))
            continue
        if not stat.S_ISDIR(child_mode):
            continue
        receipt, bad = _read_receipt(paths, folder)
        if receipt is not None:
            usable.append(receipt)
        if bad is not None:
            unusable.append(bad)
    return usable, unusable


def _read_receipts(
    paths: WikiPaths, receipt_dirs: Iterable[Path]
) -> tuple[list[_Receipt], tuple[UnusableReceipt, ...]]:
    """The wiki's own ``.applied/``, then each proposals directory's ``.applied/``; each resolved one read once."""
    usable: list[_Receipt] = []
    unusable: list[UnusableReceipt] = []
    seen: set[Path] = set()
    for proposals in (paths.proposals_dir, *receipt_dirs):
        applied = proposals.resolve() / APPLIED_DIR_NAME
        if applied in seen:
            continue
        seen.add(applied)
        found, bad = _read_applied(paths, applied)
        usable.extend(found)
        unusable.extend(bad)
    return usable, tuple(sorted(unusable, key=lambda u: (u.path, u.reason)))


# ── The archive and the delta rule ────────────────────────────


def _delta_expected(manifest: list[dict[str, Any]]) -> bool:
    """Whether ``promote`` wrote ``curator-delta.md`` for this submission (promoter.py ``_stage_audit_archive``).

    Mirrored over the receipt's ``submission_manifest``: the snapshot's
    ``preview/`` files and the captured ``preview/`` files are both non-empty
    and some file of either has a different sha256 in the other (a missing
    file counts as empty bytes).
    """
    snapshot = {
        e[KEY_PATH][len(_SNAPSHOT_PREVIEW_PREFIX) :]: e[KEY_SHA256]
        for e in manifest
        if e[KEY_PATH].startswith(_SNAPSHOT_PREVIEW_PREFIX)
    }
    live = {
        e[KEY_PATH][len(_PREVIEW_PREFIX) :]: e[KEY_SHA256] for e in manifest if e[KEY_PATH].startswith(_PREVIEW_PREFIX)
    }
    if not snapshot or not live:
        return False
    return any(
        snapshot.get(rel, _EMPTY_SHA256) != live.get(rel, _EMPTY_SHA256) for rel in sorted(set(snapshot) | set(live))
    )


def _archive_verdict(paths: WikiPaths, receipt: _Receipt) -> str:
    """``ok``, or the first failing tag: no_plan_path, plan_missing, plan_mismatch, proposal_missing, delta_missing."""
    names = [m.group(1) for w in receipt.data[KEY_PLANNED_WRITES] if (m := _PLAN_PATH_RE.match(w[KEY_PATH]))]
    if len(names) != 1:
        return ARCHIVE_NO_PLAN_PATH
    archive = f"{ARCHIVE_ROOT_REL}/{names[0]}"
    plan = _read_regular(f"{archive}/{PLAN_FILE_NAME}", paths.wiki_dir)
    if plan is None:
        return ARCHIVE_PLAN_MISSING
    expected = receipt.data.get(KEY_PLAN_SHA256)
    if not isinstance(expected, str) or _sha256(plan) != expected:
        return ARCHIVE_PLAN_MISMATCH
    if not _is_regular(f"{archive}/{PROPOSAL_MD}", paths.wiki_dir):
        return ARCHIVE_PROPOSAL_MISSING
    if _delta_expected(receipt.data[KEY_SUBMISSION_MANIFEST]) and not _is_regular(
        f"{archive}/{CURATOR_DELTA_MD}", paths.wiki_dir
    ):
        return ARCHIVE_DELTA_MISSING
    return ARCHIVE_OK


def _newest(receipts: list[tuple[_Receipt, str]]) -> tuple[_Receipt, str]:
    return max(receipts, key=lambda pair: (pair[0].committed_at, pair[0].folder))


# ── Classes ───────────────────────────────────────────────────


def _classify(paths: WikiPaths, state: ReviewState, receipts: list[_Receipt]) -> GatePage:
    """FR-014's classes in order: no_receipt, no_archive, unreviewed_draft, superseded, approved, no_approval."""
    key = (state.path, state.live_sha256)
    covering = [(r, _archive_verdict(paths, r)) for r in receipts if key in r.writes]
    if not covering:
        return GatePage(
            state.path, state.live_sha256, None, None, state.state, state.reason, CLASS_BREACH, BREACH_NO_RECEIPT
        )
    archived = [pair for pair in covering if pair[1] == ARCHIVE_OK]
    receipt, verdict = _newest(archived or covering)
    cover = CoveringReceipt(receipt.folder, receipt.submission_digest)
    page_class: str
    reason: str | None = None
    if verdict != ARCHIVE_OK:
        page_class, reason = CLASS_BREACH, BREACH_NO_ARCHIVE
    elif state.reason == REASON_DRAFT:
        page_class = CLASS_UNREVIEWED_DRAFT
    elif state.state == STATE_SUPERSEDED:
        page_class = CLASS_SUPERSEDED
    elif state.state == STATE_APPROVED:
        page_class = CLASS_APPROVED
    else:
        page_class, reason = CLASS_BREACH, BREACH_NO_APPROVAL
    return GatePage(state.path, state.live_sha256, cover, verdict, state.state, state.reason, page_class, reason)


def _baseline_shas(paths: WikiPaths, baseline_dir: Path) -> dict[str, str | None]:
    """Each baseline page's sha256, read once without following a symlink (None when it cannot be read)."""
    shas: dict[str, str | None] = {}
    for rel in default_review_pages(paths.with_wiki_dir(baseline_dir)):
        data = _read_regular(rel, baseline_dir)
        shas[rel] = None if data is None else _sha256(data)
    return shas


def run(
    paths: WikiPaths,
    *,
    baseline_dir: Path | None,
    receipt_dirs: tuple[Path, ...],
    lint_violations: int,
) -> GateCheckResult:
    """The gate-record check of ``paths``' wiki; called by ``api.gate_check``, which checks the directories first."""
    manifest = read_manifest(paths)
    governed = manifest is not None and manifest.mode == MODE_GOVERNED
    states = review_states(paths)
    receipts, unusable = _read_receipts(paths, receipt_dirs)
    baseline = None if baseline_dir is None else _baseline_shas(paths, baseline_dir)
    pages: list[GatePage] = []
    for state in states:
        if baseline is not None and state.path in baseline and baseline[state.path] == state.live_sha256:
            continue
        pages.append(_classify(paths, state, receipts))
    if baseline is not None:
        present = {state.path for state in states}
        pages.extend(
            GatePage(rel, None, None, None, None, None, CLASS_BREACH, BREACH_DELETED)
            for rel in baseline
            if rel not in present
        )
    pages.sort(key=lambda p: (p.page, p.reason or ""))
    return GateCheckResult(governed, tuple(pages), unusable, lint_violations)
