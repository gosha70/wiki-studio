# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
"""wiki_studio.harness_guidance — an accepted harness edit as a ``workflow`` guidance page (issue 154).

The accepted-edit record, versions 1 and 2 (``docs/harness-guidance.md``), is
wiki-studio's input until the harness epic's patch schema exists. This module
holds the pieces of ``api.propose_guidance`` that need no wiki write:

- :func:`read_record` reads and checks a record (a file path or a mapping)
  and returns a :class:`HarnessEdit`, or raises one ``ContractViolationError``
  listing every problem;
- :func:`render_page` renders the page, model-free and deterministic;
- :func:`plan_guidance` checks a live page at the page path and builds the
  ``create`` (with its index and log lines) or the guarded ``update`` (with
  its log line);
- :func:`existing_proposal` decides what an existing proposal directory of
  the same name means.

It calls no model, writes nothing, and never promotes or approves: the
staging, the lint before the proposal and the proposal itself are
``api.propose_guidance``'s, through the existing verbs. It reads only the
record file and a proposal's ``plan.json``.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from .contract import HARNESS_EDIT_FORMAT_VERSION
from .errors import ContractViolationError, OutputWriteError, PathOutsideRootError, SourceMissingError
from .fact_diff import _split_frontmatter, _without_fences
from .promoter import INDEX_NAME, LOG_NAME, PLAN_FILE_NAME, RECEIPT_FILE_NAME, _is_safe_relative_path
from .proposal import PageEdit, _frontmatter_keys, is_page_id, new_page_id
from .review import frontmatter_page_id, frontmatter_value, superseded_by
from .revisions import _FENCE_OPEN_RE, REVISIT_PREFIX, SHA_MAX_LENGTH, SHA_MIN_LENGTH, SOURCES_KEY, revisit_when
from .schema import PAGE_ID_KEY, PAGE_TYPE_DIRS, PAGE_TYPES, REQUIRED_KEYS

if TYPE_CHECKING:
    from .paths import WikiPaths
    from .proposal import PageAction

# ── the record ────────────────────────────────────────────────

VERSION_KEY = "harness_edit_version"
VERSION_1 = 1
VERSION_2 = HARNESS_EDIT_FORMAT_VERSION
READ_VERSIONS: tuple[int, ...] = (VERSION_1, VERSION_2)
COMPONENTS: tuple[str, ...] = ("skill", "tool_guidance")
DECISION_ACCEPTED = "accepted"
GUIDANCE_PAGE_TYPE = "workflow"
GUIDANCE_DIR = PAGE_TYPE_DIRS[GUIDANCE_PAGE_TYPE]
PAGE_SUFFIX = ".md"
REFUSED_PREFIX = "harness-edit record refused:"

# The record's keys, in the order of the field table.
KEY_COMPONENT = "component"
KEY_DECISION = "decision"
KEY_SLUG = "slug"
KEY_TITLE = "title"
KEY_ACCEPTED_ON = "accepted_on"
KEY_CHANGE_SUMMARY = "change_summary"
KEY_WHEN_TO_USE = "when_to_use"
KEY_STEPS = "steps"
KEY_VERIFICATION = "verification"
KEY_RELATED = "related"
KEY_HARNESS_FILE = "harness_file"
KEY_TASK_REF = "task_ref"
KEY_EVIDENCE = "evidence"
KEY_EVIDENCE_SCHEMAS = "evidence_schemas"
KEY_REVIEWED_BY = "reviewed_by"
REQUIRED_RECORD_KEYS: tuple[str, ...] = (
    VERSION_KEY,
    KEY_COMPONENT,
    KEY_DECISION,
    KEY_SLUG,
    KEY_TITLE,
    KEY_ACCEPTED_ON,
    KEY_CHANGE_SUMMARY,
    KEY_WHEN_TO_USE,
    KEY_STEPS,
    KEY_VERIFICATION,
    KEY_HARNESS_FILE,
    KEY_TASK_REF,
    KEY_EVIDENCE,
)
OPTIONAL_RECORD_KEYS: tuple[str, ...] = (KEY_RELATED, KEY_EVIDENCE_SCHEMAS, KEY_REVIEWED_BY)
BLOCK_KEYS: tuple[str, ...] = (KEY_WHEN_TO_USE, KEY_STEPS, KEY_VERIFICATION)
# Version 2's keys, all optional; a version 1 record refuses them as keys it does not have.
KEY_HARNESS_COPIES = "harness_copies"
KEY_REVIEWED_ON = "reviewed_on"
KEY_REVISIT_WHEN = "revisit_when"

# The citation forms (rule C).
CITATION_ISSUE = "issue"
CITATION_PR = "pr"
CITATION_URL = "url"
CITATION_PATH = "path"
CITATION_RETRIEVED = "retrieved"
CITATION_SHA = "sha"
CITATION_FORMS: tuple[frozenset[str], ...] = (
    frozenset({CITATION_ISSUE}),
    frozenset({CITATION_PR}),
    frozenset({CITATION_URL, CITATION_RETRIEVED}),
    frozenset({CITATION_PATH, CITATION_SHA}),
)
TASK_FORMS: tuple[frozenset[str], ...] = CITATION_FORMS[:3]
URL_SCHEMES: tuple[str, ...] = ("https://", "http://")

# The limits of the field table.
MAX_RECORD_BYTES = 262144
MAX_SLUG_LENGTH = 64
MAX_TITLE_LENGTH = 120
MAX_SUMMARY_LENGTH = 1000
MAX_BLOCK_LENGTH = 16384
MAX_RELATED = 20
MAX_RELATED_LENGTH = 200
MAX_PATH_LENGTH = 512
MAX_EVIDENCE = 32
MAX_EVIDENCE_CITATIONS = 16
MAX_EVIDENCE_SCHEMAS = 16
MAX_SCHEMA_TEXT_LENGTH = 100
MAX_REFERENCE_LENGTH = 200
MAX_REVIEWED_BY_LENGTH = 200
MAX_URL_LENGTH = 2048
MAX_CITATION_NUMBER = 999999999
MAX_HOST_LENGTH = 253
MAX_LABEL_LENGTH = 63
MAX_PORT = 65535
MAX_HARNESS_COPIES = 16
MAX_REVISIT_LENGTH = 500
# An offending value is shown through repr() and cut to this many characters.
MAX_VALUE_SHOWN = 80
VALUE_CUT_MARK = "..."

_SLUG_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_RESERVED_SLUG = "index"
_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_RELATED_RE = re.compile(r"[A-Za-z0-9._/-]+")
_REPO_PATH_RE = re.compile(r"[A-Za-z0-9._@+/-]+")
_SHA_RE = re.compile(f"[0-9a-f]{{{SHA_MIN_LENGTH},{SHA_MAX_LENGTH}}}")
_REPO_NUMBER_RE = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+#[1-9][0-9]{0,8}")
_REFERENCE_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/#@+=~%-]*")
_LABEL_RE = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?")
_PORT_RE = re.compile(r"[0-9]{1,5}")
_URL_FIRST_CHAR = "!"
_URL_LAST_CHAR = "~"
_URL_REFUSED_CHARS = frozenset("`<>\"'")
_AUTHORITY_ENDS = ("/", "?", "#")

# Rule S and rule M: the Unicode categories refused (rule M allows ``\n`` and ``\t`` of Cc).
_REFUSED_CATEGORIES = frozenset({"Cc", "Cf", "Cs", "Zl", "Zp"})
_BLOCK_ALLOWED_CONTROLS = frozenset("\n\t")
# Rule T.
_TITLE_REFUSED_CHARS = frozenset("[]\\`<>")
_TITLE_REFUSED_TEXT: tuple[str, ...] = (": ", " #")
_TITLE_FIRST_CATEGORIES = ("L", "N")
_TITLE_REFUSED_LAST = ":"
# Version 2: a title with that text or that last character is written double-quoted, and refuses these.
_TITLE_QUOTE = '"'
_TITLE_QUOTED_REFUSED_LAST = "'"

# Rule M, outside fences.
_ATX_H1_H2_RE = re.compile(r"^ {0,3}#{1,2}(?:[ \t]|$)")
_UNDERLINE_RE = re.compile(r"^ {0,3}(?:=+|-+)[ \t]*$")
_HTML_TO_END_MARKER_RE = re.compile(r"^ {0,3}<(?:!|\?|(?i:script|pre|style|textarea)(?:[ \t>]|$))")
_HTML_TAG_RE = re.compile(r"^ {0,3}</?[A-Za-z][A-Za-z0-9-]*(?:[ \t/>]|$)")
_BARE_H1_H2_RE = re.compile(r"#{1,2}(?:[ \t]|$)")
_BARE_UNDERLINE_RE = re.compile(r"(?:=+|-+)[ \t]*$")
_CONTAINER_MARKER_RE = re.compile(r">[ \t]?|(?:[-+*]|[0-9]{1,9}[.)])(?:[ \t]+|$)")
_LIST_MARKER_RE = re.compile(r"(?:[-+*]|[0-9]{1,9}[.)])[ \t]+")
_FENCE_RUN_RE = re.compile(r"`{3,}|~{3,}")
_FENCE_CLOSE_RE = re.compile(r"^ {0,3}(`+|~+)[ \t]*$")
_BACKTICK = "`"
_TAB = "\t"
_TAB_WIDTH = 4
_BLANK_CHARS = " \t"

RULE_M_HEADING = "rule M: a heading of level 1 or 2"
RULE_M_UNDERLINE = "rule M: a line of only '=' or only '-' (a setext underline or a front matter marker)"
RULE_M_HTML_BLOCK = "rule M: the start of an HTML block that runs to its own end marker"
RULE_M_UNCLOSED = "rule M: a fence still open at the end of the block"
RULE_M_A = "rule M (a): a backtick fence line with another backtick after its opening run"
RULE_M_B = "rule M (b): a line inside a fence indented less than the fence"
RULE_M_C = "rule M (c): a fence opened directly on a list marker"
RULE_M_D = "rule M (d): a line that starts an HTML tag"
RULE_M_E = "rule M (e): a heading of level 1 or 2, or a line of only '=' or only '-', behind indentation or a marker"

# ── the page ──────────────────────────────────────────────────

STATE_PROPOSED = "proposed"
STATE_ALREADY_PROPOSED = "already_proposed"
STATE_UP_TO_DATE = "up_to_date"
ACTION_CREATE: PageAction = "create"
ACTION_UPDATE: PageAction = "update"
ACTION_APPEND_INDEX: PageAction = "append-index"
ACTION_APPEND_LOG: PageAction = "append-log"
PROPOSAL_PREFIX = "harness-"
NAME_HASH_LENGTH = 12
# The prefix of the private staging directory api.propose_guidance lints in.
STAGING_PREFIX = "wiki-studio-guidance-"
# ``plan.json``'s ``source`` for a guidance proposal: this prefix and the record's sha256.
SOURCE_PREFIX = "harness-edit:"
RELATED_NONE_LINE = "- None."
FRONTMATTER_MARKER = "---"
# The linter's rule: the frontmatter closes by this line.
FRONTMATTER_CLOSE_LIMIT = 50
_FRONTMATTER_CLOSE_RE = re.compile(r"^---\s*$")
PAGE_TYPE_KEY = REQUIRED_KEYS[0]
STATUS_KEY = "status"
LAST_REVIEWED_KEY = "last_reviewed"
STATUS_STABLE = "stable"
STATUS_DEPRECATED = "deprecated"
RENDERED_KEYS: frozenset[str] = frozenset({*REQUIRED_KEYS, SOURCES_KEY, PAGE_ID_KEY})
WHEN_HEADING, STEPS_HEADING, VERIFICATION_HEADING, RELATED_HEADING = PAGE_TYPES[GUIDANCE_PAGE_TYPE].required_sections
EVIDENCE_HEADING = "Evidence"
CHANGE_LABEL = "Change:"
COMPONENT_LABEL = "Component:"
ACCEPTED_LABEL = "Accepted on:"
TASK_LABEL = "Task:"
EVIDENCE_LABEL = "Evidence:"
EVIDENCE_SCHEMA_LABEL = "Evidence schema:"
REVIEWED_BY_LABEL = "Reviewed by (the record's claim, not an approval):"
COPY_LABEL = "Same edit, also in:"
REVIEWED_ON_LABEL = "Reviewed on:"
EVIDENCE_HEADING_LINE = f"## {EVIDENCE_HEADING}"
_ACCEPTED_LINE_RE = re.compile(rf"- {re.escape(ACCEPTED_LABEL)} ([0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}})")
LOG_REASON = "accepted harness edit"
CREATE_RATIONALE = "The guidance page of an accepted harness edit."
UPDATE_RATIONALE = "The guidance page replaced by a later accepted harness edit."
INDEX_RATIONALE = "Index the new guidance page."
LOG_RATIONALE = "Log the accepted harness edit."
FACT_WARNINGS_KEY = "fact_warnings"
PLAN_EDITS_KEY = "edits"
PLAN_BASE_KEY = "base_sha256"

REMEDY_KEYS = "remove the key or the marker with an ordinary `propose --from` update, or use another slug"
REMEDY_ORDER = "check the edit against the current page and, if it still applies, accept it again with a new date"
REMEDY_ORDER_REVIEWED = f"{REMEDY_ORDER}, or give the date of that check as `{KEY_REVIEWED_ON}`"
REMEDY_DATE = (
    "add or correct the page's last_reviewed date (YYYY-MM-DD) with an ordinary `propose --from` update, "
    "then send the record again"
)


# ── values ────────────────────────────────────────────────────


@dataclass(frozen=True)
class Citation:
    """One citation of the schema's three source kinds: ``issue``, ``pr``, ``url`` (with ``retrieved``) or ``path``."""

    kind: str
    value: str
    detail: str | None

    def sources_lines(self) -> list[str]:
        """The page's ``sources:`` lines for this citation."""
        if self.kind == CITATION_URL:
            return [f"  - {CITATION_URL}: {self.value}", f"    {CITATION_RETRIEVED}: {self.detail}"]
        if self.kind == CITATION_PATH:
            return [f"  - {CITATION_PATH}: {self.value}", f"    {CITATION_SHA}: {self.detail}"]
        return [f"  - {self.kind}: {self.value}"]

    def evidence_text(self) -> str:
        """The text inside the ``## Evidence`` code span."""
        if self.kind == CITATION_URL:
            return f"{CITATION_URL}: {self.value} ({CITATION_RETRIEVED} {self.detail})"
        if self.kind == CITATION_PATH:
            return f"{CITATION_PATH}: {self.value} at {self.detail}"
        return f"{self.kind}: {self.value}"


@dataclass(frozen=True)
class HarnessEdit:
    """One accepted harness edit as read from a record; the blocks are trimmed, ``sha256`` is of the canonical JSON."""

    version: int
    component: str
    slug: str
    title: str
    accepted_on: str
    change_summary: str
    when_to_use: str
    steps: str
    verification: str
    related: tuple[str, ...]
    harness_file: Citation
    task_ref: Citation
    evidence: tuple[Citation | str, ...]
    evidence_schemas: tuple[tuple[str, str], ...]
    reviewed_by: str | None
    sha256: str
    harness_copies: tuple[str, ...] = ()
    reviewed_on: str | None = None
    revisit_when: str | None = None

    @property
    def page_date(self) -> str:
        """The page's ``last_reviewed``: ``reviewed_on`` when given (version 2), else ``accepted_on``."""
        return self.reviewed_on if self.reviewed_on is not None else self.accepted_on

    @property
    def page_path(self) -> str:
        """``workflows/<slug>.md``."""
        return page_path_for(self.slug)

    @property
    def proposal_name(self) -> str:
        """``harness-<slug>-<the first 12 hex of sha256>``."""
        return f"{PROPOSAL_PREFIX}{self.slug}-{self.sha256[:NAME_HASH_LENGTH]}"


@dataclass(frozen=True)
class LivePage:
    """The page at the page path as ``api.read_page`` read it once."""

    text: str
    sha256: str


@dataclass(frozen=True)
class GuidancePlan:
    """The edits for one record against the live wiki; ``up_to_date`` when an update would change no byte."""

    page: str
    action: str
    content: str
    edits: tuple[PageEdit, ...]
    up_to_date: bool


@dataclass(frozen=True)
class GuidanceResult:
    """What ``api.propose_guidance`` did: ``proposed``, ``already_proposed`` or ``up_to_date``.

    ``proposal_dir`` and ``action`` (``create`` or ``update``) are None for
    ``up_to_date``; ``fact_warnings`` come from the proposal's ``plan.json``
    entry for the page.
    """

    state: str
    proposal_dir: Path | None
    page: str
    action: str | None
    fact_warnings: tuple[str, ...]


def page_path_for(slug: str) -> str:
    """The guidance page path of ``slug``."""
    return f"{GUIDANCE_DIR}/{slug}{PAGE_SUFFIX}"


# ── reading a record ──────────────────────────────────────────


def _shown(value: object) -> str:
    text = repr(value)
    if len(text) <= MAX_VALUE_SHOWN:
        return text
    cut = MAX_VALUE_SHOWN - len(VALUE_CUT_MARK)
    return text[:cut] + VALUE_CUT_MARK


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_date(value: object) -> bool:
    if not isinstance(value, str) or not _DATE_RE.fullmatch(value):
        return False
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _length_problem(value: str, low: int, high: int) -> str | None:
    if low <= len(value) <= high:
        return None
    return f"must be {low}-{high} characters, got {len(value)}"


def _rule_s(value: str) -> str | None:
    """Rule S: one line, no control, format, surrogate or separator character, no outer whitespace."""
    for index, char in enumerate(value):
        if unicodedata.category(char) in _REFUSED_CATEGORIES:
            return f"rule S: character {char!r} (category {unicodedata.category(char)}) at position {index + 1}"
    if value != value.strip():
        return "rule S: leading or trailing whitespace"
    return None


def _title_needs_quotes(title: str) -> bool:
    """Version 2: a title with ``: `` or `` #``, or ending in ``:``, is written as a double-quoted scalar."""
    return any(text in title for text in _TITLE_REFUSED_TEXT) or title.endswith(_TITLE_REFUSED_LAST)


def _rule_t(value: str, version: int = VERSION_1) -> str | None:
    """Rule T, on top of rule S: what a plain YAML scalar, the H1 and the index link text all read the same.

    Version 2 allows ``: ``, `` #`` and a final ``:``, and then quotes the
    title, so such a title may hold no ``"`` and may not end with ``'``.
    """
    if not unicodedata.category(value[0]).startswith(_TITLE_FIRST_CATEGORIES):
        return f"rule T: the first character {value[0]!r} is not a letter or a digit"
    refused = sorted({char for char in value if char in _TITLE_REFUSED_CHARS})
    if refused:
        return f"rule T: the characters {', '.join(map(repr, refused))} are refused"
    if version == VERSION_2:
        if not _title_needs_quotes(value):
            return None
        quoted = "a title written quoted (it has ': ' or ' #', or ends with ':')"
        if _TITLE_QUOTE in value:
            return f"rule T: {quoted} may not contain {_TITLE_QUOTE!r}"
        if value.endswith(_TITLE_QUOTED_REFUSED_LAST):
            return f"rule T: {quoted} may not end with {_TITLE_QUOTED_REFUSED_LAST!r}"
        return None
    for text in _TITLE_REFUSED_TEXT:
        if text in value:
            return f"rule T: {text!r} is refused"
    if value.endswith(_TITLE_REFUSED_LAST):
        return f"rule T: the last character is {_TITLE_REFUSED_LAST!r}"
    return None


def _indent_width(line: str) -> int:
    """The columns of the line's leading spaces and tabs (a tab moves to the next multiple of four)."""
    width = 0
    for char in line:
        if char == " ":
            width += 1
        elif char == _TAB:
            width += _TAB_WIDTH - width % _TAB_WIDTH
        else:
            break
    return width


def _container_heading(line: str) -> bool:
    """Rule (e): a level 1 or 2 heading or a ``=``/``-`` line at any indent, also behind quote and list markers."""
    rest = line.lstrip(_BLANK_CHARS)
    while True:
        if _BARE_H1_H2_RE.match(rest) or _BARE_UNDERLINE_RE.match(rest):
            return True
        marker = _CONTAINER_MARKER_RE.match(rest)
        if marker is None:
            return False
        rest = rest[marker.end() :].lstrip(_BLANK_CHARS)


def _fence_on_list_marker(line: str) -> bool:
    """Rule (c): a fence opened directly on one list marker or more."""
    rest = line.lstrip(_BLANK_CHARS)
    markers = 0
    while (marker := _LIST_MARKER_RE.match(rest)) is not None:
        rest = rest[marker.end() :]
        markers += 1
    return markers > 0 and _FENCE_RUN_RE.match(rest) is not None


def _outside_fence_problem(line: str) -> str | None:
    if _ATX_H1_H2_RE.match(line):
        return RULE_M_HEADING
    if _UNDERLINE_RE.match(line):
        return RULE_M_UNDERLINE
    if _HTML_TO_END_MARKER_RE.match(line):
        return RULE_M_HTML_BLOCK
    if _HTML_TAG_RE.match(line):
        return RULE_M_D
    if _fence_on_list_marker(line):
        return RULE_M_C
    if _container_heading(line):
        return RULE_M_E
    return None


def _trim_block(value: str) -> tuple[str, int]:
    """The block without its leading and trailing blank lines, and the number of leading lines removed."""
    lines = value.split("\n")
    start = 0
    while start < len(lines) and not lines[start].strip():
        start += 1
    end = len(lines)
    while end > start and not lines[end - 1].strip():
        end -= 1
    return "\n".join(lines[start:end]), start


def _rule_m(value: str) -> tuple[str, list[str]]:
    """Rule M: the trimmed block and its problems, each ``line <n>: <rule>`` with n counted in the field as given."""
    problems: list[str] = []
    for number, line in enumerate(value.split("\n"), start=1):
        for char in line:
            if char not in _BLOCK_ALLOWED_CONTROLS and unicodedata.category(char) in _REFUSED_CATEGORIES:
                problems.append(
                    f"line {number}: rule M: character {char!r} (category {unicodedata.category(char)}) is refused"
                )
                break
    block, offset = _trim_block(value)
    fence: tuple[str, int, int, int] | None = None  # (character, run length, indent, line number)
    for index, line in enumerate(block.split("\n") if block else []):
        number = offset + index + 1
        if fence is not None:
            char, run, indent, _opened = fence
            if not line.strip(_BLANK_CHARS):
                continue
            if _indent_width(line) < indent:
                problems.append(f"line {number}: {RULE_M_B}")
                fence = None
                continue
            close = _FENCE_CLOSE_RE.match(line)
            if close is not None and close.group(1)[0] == char and len(close.group(1)) >= run:
                fence = None
            continue
        opening = _FENCE_OPEN_RE.match(line)
        if opening is not None:
            run_text = opening.group(1)
            if run_text[0] == _BACKTICK and _BACKTICK in line[opening.end() :]:
                problems.append(f"line {number}: {RULE_M_A}")
                continue
            fence = (run_text[0], len(run_text), _indent_width(line), number)
            continue
        problem = _outside_fence_problem(line)
        if problem is not None:
            problems.append(f"line {number}: {problem}")
    if fence is not None:
        problems.append(f"line {fence[3]}: {RULE_M_UNCLOSED}")
    return block, problems


class _Problems:
    """The problems of one record, in record order."""

    def __init__(self) -> None:
        self.items: list[str] = []

    def add(self, field: str, rule: str) -> None:
        self.items.append(f"{field}: {rule}")


def _check_url(value: object) -> str | None:
    if not isinstance(value, str):
        return f"must be a string, got {_shown(value)}"
    length = _length_problem(value, 1, MAX_URL_LENGTH)
    if length is not None:
        return length
    scheme = next((s for s in URL_SCHEMES if value.startswith(s)), None)
    if scheme is None:
        return f"rule C: must start with {' or '.join(URL_SCHEMES)}, got {_shown(value)}"
    bad = sorted({c for c in value if not _URL_FIRST_CHAR <= c <= _URL_LAST_CHAR or c in _URL_REFUSED_CHARS})
    if bad:
        return f"rule C: the characters {', '.join(map(repr, bad))} are refused in a URL"
    rest = value[len(scheme) :]
    end = min((i for i in (rest.find(c) for c in _AUTHORITY_ENDS) if i >= 0), default=len(rest))
    authority = rest[:end]
    if "@" in authority:
        return "rule C: user information ('@') in the URL's authority would publish a credential"
    host, colon, port = authority.partition(":")
    if colon and (not _PORT_RE.fullmatch(port) or not 1 <= int(port) <= MAX_PORT):
        return f"rule C: the port {port!r} is not 1-5 digits from 1 to {MAX_PORT}"
    if not host or len(host) > MAX_HOST_LENGTH:
        return f"rule C: the host must be 1-{MAX_HOST_LENGTH} characters, got {len(host)}"
    for label in host.split("."):
        if len(label) > MAX_LABEL_LENGTH or not _LABEL_RE.fullmatch(label):
            return (
                f"rule C: the host label {label!r} is not 1-{MAX_LABEL_LENGTH} characters of A-Za-z0-9- (no outer '-')"
            )
    return None


def _check_number(value: object) -> str | None:
    if _is_int(value):
        if 1 <= value <= MAX_CITATION_NUMBER:  # type: ignore[operator]
            return None
        return f"rule C: the number must be 1-{MAX_CITATION_NUMBER}, got {value!r}"
    if isinstance(value, str) and _REPO_NUMBER_RE.fullmatch(value):
        return None
    return f"rule C: must be an integer or 'owner/repo#n', got {_shown(value)}"


def _check_repo_path(value: object) -> str | None:
    """Rule P."""
    if not isinstance(value, str):
        return f"rule P: must be a string, got {_shown(value)}"
    length = _length_problem(value, 1, MAX_PATH_LENGTH)
    if length is not None:
        return f"rule P: {length}"
    if not _REPO_PATH_RE.fullmatch(value) or not _is_safe_relative_path(value):
        return f"rule P: not a safe relative path of A-Za-z0-9._@+/- characters, got {_shown(value)}"
    return None


def _check_sha(value: object) -> str | None:
    if isinstance(value, str) and _SHA_RE.fullmatch(value):
        return None
    return f"must be {SHA_MIN_LENGTH}-{SHA_MAX_LENGTH} lowercase hex characters, got {_shown(value)}"


def _check_date(value: object) -> str | None:
    if _is_date(value):
        return None
    return f"must be a YYYY-MM-DD calendar date, got {_shown(value)}"


def _read_path_citation(field: str, value: object, problems: _Problems) -> Citation | None:
    """``{"path": P, "sha": S}``, the form of ``harness_file``."""
    path_problem = _check_repo_path(value.get(CITATION_PATH)) if isinstance(value, dict) else None
    sha_problem = _check_sha(value.get(CITATION_SHA)) if isinstance(value, dict) else None
    if path_problem is not None:
        problems.add(f"{field}.{CITATION_PATH}", path_problem)
    if sha_problem is not None:
        problems.add(f"{field}.{CITATION_SHA}", sha_problem)
    if path_problem is not None or sha_problem is not None or not isinstance(value, dict):
        return None
    return Citation(CITATION_PATH, value[CITATION_PATH], value[CITATION_SHA])


def _read_citation(
    field: str, value: object, problems: _Problems, forms: tuple[frozenset[str], ...] = CITATION_FORMS
) -> Citation | None:
    """Rule C: exactly the keys of one of ``forms``; every problem is added and None returned."""
    if not isinstance(value, dict):
        problems.add(field, f"rule C: must be a citation object, got {_shown(value)}")
        return None
    keys = frozenset(value)
    if keys not in forms:
        allowed = " or ".join("{" + ", ".join(sorted(form)) + "}" for form in forms)
        problems.add(field, f"rule C: must have exactly the keys {allowed}, got {sorted(map(str, keys))}")
        return None
    if keys == {CITATION_PATH, CITATION_SHA}:
        return _read_path_citation(field, value, problems)
    if keys == {CITATION_URL, CITATION_RETRIEVED}:
        url_problem = _check_url(value[CITATION_URL])
        date_problem = _check_date(value[CITATION_RETRIEVED])
        if url_problem is not None:
            problems.add(f"{field}.{CITATION_URL}", url_problem)
        if date_problem is not None:
            problems.add(f"{field}.{CITATION_RETRIEVED}", date_problem)
        if url_problem is not None or date_problem is not None:
            return None
        return Citation(CITATION_URL, value[CITATION_URL], value[CITATION_RETRIEVED])
    (kind,) = keys
    number_problem = _check_number(value[kind])
    if number_problem is not None:
        problems.add(f"{field}.{kind}", number_problem)
        return None
    return Citation(kind, str(value[kind]), None)


def _check_reference(value: object, max_length: int = MAX_REFERENCE_LENGTH) -> str | None:
    """Rule R: an opaque reference, never resolved."""
    if not isinstance(value, str):
        return f"rule R: must be a string, got {_shown(value)}"
    if len(value) > max_length or not _REFERENCE_RE.fullmatch(value):
        return f"rule R: must be 1-{max_length} characters matching {_REFERENCE_RE.pattern}, got {_shown(value)}"
    return None


def _read_text(
    field: str, value: object, problems: _Problems, max_length: int, *, title: bool = False, version: int = VERSION_1
) -> str | None:
    """A single-line text field: rule S, and rule T of ``version`` for the title."""
    if not isinstance(value, str):
        problems.add(field, f"must be a string, got {_shown(value)}")
        return None
    problem = _length_problem(value, 1, max_length) or _rule_s(value) or (_rule_t(value, version) if title else None)
    if problem is not None:
        problems.add(field, problem)
        return None
    return value


def _read_block(field: str, value: object, problems: _Problems) -> str | None:
    if not isinstance(value, str):
        problems.add(field, f"must be a string, got {_shown(value)}")
        return None
    block, block_problems = _rule_m(value)
    if not block:
        problems.add(field, "empty after trimming")
        return None
    length = _length_problem(block, 1, MAX_BLOCK_LENGTH)
    if length is not None:
        block_problems.insert(0, f"after trimming {length}")
    for problem in block_problems:
        problems.add(field, problem)
    return None if block_problems else block


def _read_related(value: object, page: str | None, problems: _Problems) -> tuple[str, ...] | None:
    if not isinstance(value, list):
        problems.add(KEY_RELATED, f"must be an array of strings, got {_shown(value)}")
        return None
    if len(value) > MAX_RELATED:
        problems.add(KEY_RELATED, f"at most {MAX_RELATED} entries, got {len(value)}")
    before = len(problems.items)
    seen: set[str] = set()
    for index, entry in enumerate(value):
        field = f"{KEY_RELATED}[{index}]"
        if not isinstance(entry, str):
            problems.add(field, f"must be a string, got {_shown(entry)}")
            continue
        if len(entry) > MAX_RELATED_LENGTH or not _RELATED_RE.fullmatch(entry):
            problems.add(field, f"must be 1-{MAX_RELATED_LENGTH} characters of A-Za-z0-9._/-, got {_shown(entry)}")
        elif not entry.endswith(PAGE_SUFFIX):
            problems.add(field, f"must end in {PAGE_SUFFIX}, got {_shown(entry)}")
        elif not _is_safe_relative_path(entry) or any(part.startswith(".") for part in entry.split("/")):
            problems.add(field, f"not a safe relative path without a dot-prefixed component: {_shown(entry)}")
        elif entry == page:
            problems.add(field, f"names the page itself: {_shown(entry)}")
        elif entry in seen:
            problems.add(field, f"repeats an earlier entry: {_shown(entry)}")
        seen.add(entry)
    if len(problems.items) > before or len(value) > MAX_RELATED:
        return None
    return tuple(value)


def _read_evidence(value: object, problems: _Problems) -> tuple[Citation | str, ...] | None:
    if not isinstance(value, list):
        problems.add(KEY_EVIDENCE, f"must be an array, got {_shown(value)}")
        return None
    before = len(problems.items)
    if not 1 <= len(value) <= MAX_EVIDENCE:
        problems.add(KEY_EVIDENCE, f"must have 1-{MAX_EVIDENCE} entries, got {len(value)}")
    citations = sum(1 for entry in value if isinstance(entry, dict))
    if value and citations == 0:
        problems.add(KEY_EVIDENCE, "must hold at least one citation object (rule C)")
    if citations > MAX_EVIDENCE_CITATIONS:
        problems.add(KEY_EVIDENCE, f"at most {MAX_EVIDENCE_CITATIONS} citations, got {citations}")
    entries: list[Citation | str] = []
    seen: set[str] = set()
    for index, entry in enumerate(value):
        field = f"{KEY_EVIDENCE}[{index}]"
        if isinstance(entry, dict):
            citation = _read_citation(field, entry, problems)
            if citation is not None:
                entries.append(citation)
        else:
            problem = _check_reference(entry)
            if problem is not None:
                problems.add(field, f"neither a citation object nor an opaque reference: {problem}")
            else:
                entries.append(entry)
        key = _canonical(entry) if _canonical_ok(entry) else repr(entry)
        if key in seen:
            problems.add(field, f"repeats an earlier entry: {_shown(entry)}")
        seen.add(key)
    if len(problems.items) > before:
        return None
    return tuple(entries)


def _read_schemas(value: object, problems: _Problems) -> tuple[tuple[str, str], ...] | None:
    if not isinstance(value, dict):
        problems.add(KEY_EVIDENCE_SCHEMAS, f"must be an object of strings to strings, got {_shown(value)}")
        return None
    before = len(problems.items)
    if len(value) > MAX_EVIDENCE_SCHEMAS:
        problems.add(KEY_EVIDENCE_SCHEMAS, f"at most {MAX_EVIDENCE_SCHEMAS} pairs, got {len(value)}")
    for name, version in value.items():
        field = f"{KEY_EVIDENCE_SCHEMAS}[{_shown(name)}]"
        problem = _check_reference(name, MAX_SCHEMA_TEXT_LENGTH) or _check_reference(version, MAX_SCHEMA_TEXT_LENGTH)
        if problem is not None:
            problems.add(field, problem)
    if len(problems.items) > before:
        return None
    return tuple(sorted(value.items()))


def _checked_evidence_paths(data: dict[Any, Any]) -> frozenset[str]:
    """The ``path`` of every ``{path, sha}`` entry of the record's ``evidence``: sources ``findings`` checks."""
    evidence = data.get(KEY_EVIDENCE)
    if not isinstance(evidence, list):
        return frozenset()
    return frozenset(
        entry[CITATION_PATH]
        for entry in evidence
        if isinstance(entry, dict)
        and frozenset(entry) == {CITATION_PATH, CITATION_SHA}
        and isinstance(entry[CITATION_PATH], str)
    )


def _read_copies(value: object, data: dict[Any, Any], problems: _Problems) -> tuple[str, ...] | None:
    """Version 2's ``harness_copies``: 1-16 paths (rule P), none ``harness_file.path``, a repeat or a checked source."""
    if not isinstance(value, list):
        problems.add(KEY_HARNESS_COPIES, f"must be an array of strings, got {_shown(value)}")
        return None
    before = len(problems.items)
    if not 1 <= len(value) <= MAX_HARNESS_COPIES:
        problems.add(KEY_HARNESS_COPIES, f"must have 1-{MAX_HARNESS_COPIES} entries, got {len(value)}")
    harness_file = data.get(KEY_HARNESS_FILE)
    harness_path = harness_file.get(CITATION_PATH) if isinstance(harness_file, dict) else None
    checked = _checked_evidence_paths(data)
    seen: set[str] = set()
    for index, entry in enumerate(value):
        field = f"{KEY_HARNESS_COPIES}[{index}]"
        problem = _check_repo_path(entry)
        if problem is not None:
            problems.add(field, problem)
            continue
        if entry == harness_path:
            problems.add(field, f"is {KEY_HARNESS_FILE}.{CITATION_PATH}; a copy is another file: {_shown(entry)}")
        elif entry in seen:
            problems.add(field, f"repeats an earlier entry: {_shown(entry)}")
        elif entry in checked:
            problems.add(
                field,
                f"is the path of a {{{CITATION_PATH}, {CITATION_SHA}}} {KEY_EVIDENCE} entry, which findings checks "
                f"as a source; a copy is not one: {_shown(entry)}",
            )
        seen.add(entry)
    if len(problems.items) > before:
        return None
    return tuple(value)


def _read_reviewed_on(value: object, data: dict[Any, Any], problems: _Problems) -> str | None:
    """Version 2's ``reviewed_on``: a calendar date not earlier than ``accepted_on``."""
    problem = _check_date(value)
    accepted_on = data.get(KEY_ACCEPTED_ON)
    if (
        problem is None
        and isinstance(value, str)
        and isinstance(accepted_on, str)
        and _is_date(accepted_on)
        and value < accepted_on
    ):
        problem = f"must not be earlier than {KEY_ACCEPTED_ON} ({accepted_on}), got {_shown(value)}"
    if problem is not None:
        problems.add(KEY_REVIEWED_ON, problem)
        return None
    return value if isinstance(value, str) else None


def _check_revisit_lines(field: str, value: str, problems: _Problems) -> None:
    """FR-005: with ``revisit_when`` given, a block line ``findings`` would read first as the page's revisit line."""
    block, offset = _trim_block(value)
    for index, line in enumerate(_without_fences(block).split("\n")):
        if revisit_when(line) is not None:
            problems.add(
                field,
                f"line {offset + index + 1}: a {REVISIT_PREFIX!r} line, while {KEY_REVISIT_WHEN} is given "
                "(findings reads only the first such line on the page, and this one comes before the rendered one)",
            )


def _canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _canonical_ok(value: object) -> bool:
    try:
        _canonical(value)
    except (TypeError, ValueError):
        return False
    return True


def _check_fields(data: dict[Any, Any]) -> tuple[_Problems, dict[str, Any]]:
    """Every field rule over ``data``, in record order; returns the problems and the values read."""
    problems = _Problems()
    read: dict[str, Any] = {}
    slug = data.get(KEY_SLUG)
    page = page_path_for(slug) if isinstance(slug, str) and _SLUG_RE.fullmatch(slug) else None
    # A version 2 record gets version 2's rules; any other record, an unread version included, version 1's.
    version = data.get(VERSION_KEY)
    version_2 = _is_int(version) and version == VERSION_2
    rules = VERSION_2 if version_2 else VERSION_1
    revisit_given = version_2 and KEY_REVISIT_WHEN in data
    for key, value in data.items():
        if key == VERSION_KEY:
            if not _is_int(value):
                problems.add(key, f"must be an integer, got {_shown(value)}")
            elif value not in READ_VERSIONS:
                versions = ", ".join(map(str, READ_VERSIONS))
                problems.add(key, f"not a version this package reads: {value!r} (it reads {versions})")
            else:
                read[key] = value
        elif key == KEY_COMPONENT:
            if value in COMPONENTS and isinstance(value, str):
                read[key] = value
            else:
                problems.add(key, f"must be one of {', '.join(COMPONENTS)}, got {_shown(value)}")
        elif key == KEY_DECISION:
            if value == DECISION_ACCEPTED and isinstance(value, str):
                read[key] = value
            else:
                problems.add(key, f"must be {DECISION_ACCEPTED!r}, got {_shown(value)}")
        elif key == KEY_SLUG:
            if not isinstance(value, str) or len(value) > MAX_SLUG_LENGTH or not _SLUG_RE.fullmatch(value):
                problems.add(
                    key, f"must be 1-{MAX_SLUG_LENGTH} characters matching {_SLUG_RE.pattern}, got {_shown(value)}"
                )
            elif value == _RESERVED_SLUG:
                problems.add(key, f"{_RESERVED_SLUG!r} is refused: the linter wants slug {GUIDANCE_DIR!r} at that path")
            else:
                read[key] = value
        elif key == KEY_TITLE:
            read[key] = _read_text(key, value, problems, MAX_TITLE_LENGTH, title=True, version=rules)
        elif key == KEY_ACCEPTED_ON:
            problem = _check_date(value)
            if problem is None:
                read[key] = value
            else:
                problems.add(key, problem)
        elif key == KEY_CHANGE_SUMMARY:
            read[key] = _read_text(key, value, problems, MAX_SUMMARY_LENGTH)
        elif key == KEY_REVIEWED_BY:
            read[key] = _read_text(key, value, problems, MAX_REVIEWED_BY_LENGTH)
        elif key in BLOCK_KEYS:
            read[key] = _read_block(key, value, problems)
            if read[key] is not None and revisit_given:
                _check_revisit_lines(key, value, problems)
        elif key == KEY_RELATED:
            read[key] = _read_related(value, page, problems)
        elif key == KEY_HARNESS_FILE:
            read[key] = _read_citation(key, value, problems, (frozenset({CITATION_PATH, CITATION_SHA}),))
        elif key == KEY_TASK_REF:
            read[key] = _read_citation(key, value, problems, TASK_FORMS)
        elif key == KEY_EVIDENCE:
            read[key] = _read_evidence(value, problems)
        elif key == KEY_EVIDENCE_SCHEMAS:
            read[key] = _read_schemas(value, problems)
        elif version_2 and key == KEY_HARNESS_COPIES:
            read[key] = _read_copies(value, data, problems)
        elif version_2 and key == KEY_REVIEWED_ON:
            read[key] = _read_reviewed_on(value, data, problems)
        elif version_2 and key == KEY_REVISIT_WHEN:
            read[key] = _read_text(key, value, problems, MAX_REVISIT_LENGTH)
        else:
            problems.add(_shown(key) if not isinstance(key, str) else key, f"not a key of version {rules}")
    for key in REQUIRED_RECORD_KEYS:
        if key not in data:
            problems.add(key, "missing (a required key)")
    return problems, read


def _parse_record_file(record: str | os.PathLike[str], paths: WikiPaths) -> dict[str, Any]:
    """FR-003's file cases: 7 outside the root, 5 missing or unreadable, 4 for bytes that are not one JSON object."""
    path = Path(record)
    if not paths.within_root(path):
        raise PathOutsideRootError(
            f"harness-edit record is outside the repository tree: {path}\n  Repo root: {paths.root}"
        )
    if not path.is_file():
        raise SourceMissingError(f"harness-edit record not found or not a regular file: {path}")
    try:
        with path.open("rb") as handle:
            data = handle.read(MAX_RECORD_BYTES + 1)
    except OSError as exc:
        raise SourceMissingError(f"harness-edit record not readable: {path}: {exc}") from exc
    if len(data) > MAX_RECORD_BYTES:
        raise ContractViolationError(f"{REFUSED_PREFIX}\n  {path}: larger than {MAX_RECORD_BYTES} bytes")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ContractViolationError(f"{REFUSED_PREFIX}\n  {path}: not UTF-8: {exc}") from exc
    try:
        parsed = json.loads(text, parse_constant=_refuse_constant, object_pairs_hook=_unique_keys)
    except (ValueError, RecursionError) as exc:
        raise ContractViolationError(f"{REFUSED_PREFIX}\n  {path}: not JSON: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ContractViolationError(f"{REFUSED_PREFIX}\n  {path}: not a JSON object at the top")
    return parsed


def _refuse_constant(name: str) -> Any:
    raise ValueError(f"{name} is not JSON")


def _unique_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"the key {key!r} is repeated in one object")
        result[key] = value
    return result


def read_record(record: str | os.PathLike[str] | Mapping[str, Any], paths: WikiPaths) -> HarnessEdit:
    """Read and check one accepted-edit record, version 1 or 2 (a file path or a mapping).

    A path is taken as given (relative to the current directory):
    ``PathOutsideRootError`` (exit 7) outside the root, ``SourceMissingError``
    (exit 5) when missing, not a regular file or unreadable,
    ``ContractViolationError`` (exit 4) when larger than 262144 bytes, not
    UTF-8, not JSON (``NaN``, ``Infinity`` and a repeated key included) or not
    a JSON object. Every field rule is then checked and every problem
    collected, in record order, into one ``ContractViolationError`` whose
    message starts ``harness-edit record refused:``.
    """
    data = dict(record) if isinstance(record, Mapping) else _parse_record_file(record, paths)
    problems, read = _check_fields(data)
    if problems.items:
        raise ContractViolationError(REFUSED_PREFIX + "".join(f"\n  {item}" for item in problems.items))
    return HarnessEdit(
        version=read[VERSION_KEY],
        component=read[KEY_COMPONENT],
        slug=read[KEY_SLUG],
        title=read[KEY_TITLE],
        accepted_on=read[KEY_ACCEPTED_ON],
        change_summary=read[KEY_CHANGE_SUMMARY],
        when_to_use=read[KEY_WHEN_TO_USE],
        steps=read[KEY_STEPS],
        verification=read[KEY_VERIFICATION],
        related=read.get(KEY_RELATED) or (),
        harness_file=read[KEY_HARNESS_FILE],
        task_ref=read[KEY_TASK_REF],
        evidence=read[KEY_EVIDENCE],
        evidence_schemas=read.get(KEY_EVIDENCE_SCHEMAS) or (),
        reviewed_by=read.get(KEY_REVIEWED_BY),
        sha256=hashlib.sha256(_canonical(data).encode("utf-8")).hexdigest(),
        harness_copies=read.get(KEY_HARNESS_COPIES) or (),
        reviewed_on=read.get(KEY_REVIEWED_ON),
        revisit_when=read.get(KEY_REVISIT_WHEN),
    )


# ── the render ────────────────────────────────────────────────


def _evidence_lines(edit: HarnessEdit) -> list[str]:
    lines = [f"- {CHANGE_LABEL} {edit.change_summary}", f"- {COMPONENT_LABEL} {edit.component}"]
    lines.extend(f"- {COPY_LABEL} `{path}`" for path in edit.harness_copies)
    lines.append(f"- {ACCEPTED_LABEL} {edit.accepted_on}")
    if edit.reviewed_on is not None:
        lines.append(f"- {REVIEWED_ON_LABEL} {edit.reviewed_on}")
    lines.append(f"- {TASK_LABEL} `{edit.task_ref.evidence_text()}`")
    for entry in edit.evidence:
        text = entry.evidence_text() if isinstance(entry, Citation) else entry
        lines.append(f"- {EVIDENCE_LABEL} `{text}`")
    lines.extend(f"- {EVIDENCE_SCHEMA_LABEL} `{name}` {version}" for name, version in edit.evidence_schemas)
    if edit.reviewed_by is not None:
        lines.append(f"- {REVIEWED_BY_LABEL} {edit.reviewed_by}")
    return lines


def render_page(edit: HarnessEdit, page_id: str) -> str:
    """The guidance page of ``edit``: model-free, deterministic, ``\\n`` line endings, one final newline.

    A version 1 record has no value any version 2 branch reads (rule T
    refuses every title that would be quoted), so it renders as before.
    """
    title = f"{_TITLE_QUOTE}{edit.title}{_TITLE_QUOTE}" if _title_needs_quotes(edit.title) else edit.title
    verification = edit.verification
    if edit.revisit_when is not None:
        verification = f"{verification}\n\n{REVISIT_PREFIX} {edit.revisit_when}"
    lines = [
        FRONTMATTER_MARKER,
        f"{PAGE_TYPE_KEY}: {GUIDANCE_PAGE_TYPE}",
        f"slug: {edit.slug}",
        f"title: {title}",
        f"{STATUS_KEY}: {STATUS_STABLE}",
        f"{LAST_REVIEWED_KEY}: {edit.page_date}",
        f"{SOURCES_KEY}:",
        *edit.harness_file.sources_lines(),
        *edit.task_ref.sources_lines(),
    ]
    for entry in edit.evidence:
        if isinstance(entry, Citation):
            lines.extend(entry.sources_lines())
    lines.extend([f"{PAGE_ID_KEY}: {page_id}", FRONTMATTER_MARKER, "", f"# {edit.title}"])
    for heading, block in (
        (WHEN_HEADING, edit.when_to_use),
        (STEPS_HEADING, edit.steps),
        (VERIFICATION_HEADING, verification),
    ):
        lines.extend(["", f"## {heading}", "", block])
    lines.extend(["", f"## {RELATED_HEADING}", ""])
    lines.extend([f"- [{path}](../{path})" for path in edit.related] or [RELATED_NONE_LINE])
    lines.extend(["", f"## {EVIDENCE_HEADING}", ""])
    lines.extend(_evidence_lines(edit))
    return "\n".join(lines) + "\n"


# ── the edits ─────────────────────────────────────────────────


def _frontmatter_splits(text: str) -> bool:
    """True when the frontmatter splits as the linter splits it (line 1 ``---``, closed by line 50)."""
    lines = text.splitlines()
    if not lines or lines[0] != FRONTMATTER_MARKER:
        return False
    return any(_FRONTMATTER_CLOSE_RE.match(line) for line in lines[1:FRONTMATTER_CLOSE_LIMIT])


def _update_refusals(edit: HarnessEdit, text: str) -> tuple[list[str], list[str]]:
    """The reasons an update of the live page is refused (FR-005, FR-006) and the remedies they need."""
    if not _frontmatter_splits(text):
        reason = f"its frontmatter cannot be split (line 1 '---', closed by line {FRONTMATTER_CLOSE_LIMIT})"
        return [reason], [REMEDY_KEYS]
    reasons: list[str] = []
    page_type = frontmatter_value(text, PAGE_TYPE_KEY)
    if page_type != GUIDANCE_PAGE_TYPE:
        reasons.append(f"its page_type is {page_type!r}, not {GUIDANCE_PAGE_TYPE!r}")
    replaced_by = superseded_by(text)
    if replaced_by is not None:
        reasons.append(f"it carries superseded_by ({replaced_by!r}): new guidance belongs on the page that replaced it")
    if frontmatter_value(text, STATUS_KEY) == STATUS_DEPRECATED:
        reasons.append(f"its status is {STATUS_DEPRECATED!r}: bringing the page back is a human's step")
    foreign = [key for key in _frontmatter_keys(text) if key not in RENDERED_KEYS]
    if foreign:
        reasons.append(f"it carries keys the render does not produce: {', '.join(foreign)}")
    page_id = frontmatter_page_id(text)
    if page_id is not None and not is_page_id(page_id):
        reasons.append(f"its page_id {page_id!r} is malformed")
    remedies = [REMEDY_KEYS] if reasons else []
    live_date = frontmatter_value(text, LAST_REVIEWED_KEY)
    if live_date is None:
        reasons.append(f"it has no {LAST_REVIEWED_KEY} key, so the order of this edit cannot be known")
        remedies.append(REMEDY_DATE)
    elif not _is_date(live_date):
        reasons.append(f"its {LAST_REVIEWED_KEY} {live_date!r} is not a YYYY-MM-DD date, so the order cannot be known")
        remedies.append(REMEDY_DATE)
    elif edit.version != VERSION_1:
        reasons_v2, remedies_v2 = _older_edit_refusals(edit, text, live_date)
        reasons.extend(reasons_v2)
        remedies.extend(remedies_v2)
    elif edit.accepted_on < live_date:
        reasons.append(_reviewed_after_accepted(live_date, edit.accepted_on))
        remedies.append(REMEDY_ORDER)
    return reasons, list(dict.fromkeys(remedies))


def _reviewed_after_accepted(live_date: str, accepted_on: str) -> str:
    """Version 1's message of the "Older records" rule."""
    return f"the page was last reviewed on {live_date}, after this edit was accepted on {accepted_on}"


def _older_edit_refusals(edit: HarnessEdit, text: str, live_date: str) -> tuple[list[str], list[str]]:
    """Version 2's two checks (FR-004a): the page date against ``last_reviewed``, ``accepted_on`` against the live one.

    When both fail, version 1's remedy alone is given: a new acceptance date
    answers both, while a ``reviewed_on`` cannot answer the second.
    """
    reasons: list[str] = []
    page_date_older = edit.page_date < live_date
    if page_date_older:
        if edit.reviewed_on is None:
            reasons.append(_reviewed_after_accepted(live_date, edit.accepted_on))
        else:
            reasons.append(f"the page was last reviewed on {live_date}, after this record's page date {edit.page_date}")
    live_accepted = _live_accepted_on(text) or live_date
    if edit.accepted_on < live_accepted:
        reasons.append(
            f"the live guidance was accepted on {live_accepted}, after this edit was accepted on {edit.accepted_on}"
        )
        return reasons, [REMEDY_ORDER]
    return reasons, [REMEDY_ORDER_REVIEWED] if page_date_older else []


def _live_accepted_on(text: str) -> str | None:
    """The first ``- Accepted on: YYYY-MM-DD`` line of the page's ``## Evidence`` section, outside fenced code.

    The section runs from its first ``## Evidence`` heading to the next
    heading of level 1 or 2; fenced code is blanked first, so an example
    page shown in a ``steps`` block is not read. None when there is no such
    line (the caller then takes ``last_reviewed``).
    """
    in_evidence = False
    for line in _without_fences(_split_frontmatter(text)[1]).split("\n"):
        if _ATX_H1_H2_RE.match(line):
            if in_evidence:
                return None
            in_evidence = line.strip() == EVIDENCE_HEADING_LINE
            continue
        match = _ACCEPTED_LINE_RE.fullmatch(line.rstrip()) if in_evidence else None
        if match is not None and _is_date(match.group(1)):
            return match.group(1)
    return None


def _log_line(edit: HarnessEdit, action: str) -> str:
    """The ``log.md`` line of the schema's log form; the summary is left out, so no link lands in the log."""
    return f"- {edit.accepted_on} — {action} {edit.slug} ({GUIDANCE_PAGE_TYPE}): {LOG_REASON} ({edit.component})"


def plan_guidance(edit: HarnessEdit, live: LivePage | None) -> GuidancePlan:
    """The ``create`` (with its index and log lines) or the guarded ``update`` (with its log line) for ``edit``.

    ``live`` is the page at the page path as ``api.read_page`` read it, or
    None when there is none. An update is refused (``ContractViolationError``,
    exit 4) for the reasons of the record's "Existing pages" and "Older
    records" rules, naming the page, each reason and the remedy. A valid live
    ``page_id`` is kept; a page without one gets a fresh one.
    """
    page = edit.page_path
    if live is None:
        content = render_page(edit, new_page_id())
        edits: tuple[PageEdit, ...] = (
            PageEdit(page, ACTION_CREATE, content, CREATE_RATIONALE),
            PageEdit(INDEX_NAME, ACTION_APPEND_INDEX, f"- [{edit.title}]({page})", INDEX_RATIONALE),
            PageEdit(LOG_NAME, ACTION_APPEND_LOG, _log_line(edit, ACTION_CREATE), LOG_RATIONALE),
        )
        return GuidancePlan(page, ACTION_CREATE, content, edits, up_to_date=False)
    reasons, remedies = _update_refusals(edit, live.text)
    if reasons:
        listed = "".join(f"\n  - {reason}" for reason in reasons)
        raise ContractViolationError(
            f"harness-edit update of {page} refused:{listed}\n  Remedy: {'; or '.join(remedies)}. Nothing was written."
        )
    live_id = frontmatter_page_id(live.text)
    content = render_page(edit, live_id if live_id is not None else new_page_id())
    edits = (
        PageEdit(page, ACTION_UPDATE, content, UPDATE_RATIONALE, base_sha256=live.sha256),
        PageEdit(LOG_NAME, ACTION_APPEND_LOG, _log_line(edit, ACTION_UPDATE), LOG_RATIONALE),
    )
    up_to_date = hashlib.sha256(content.encode("utf-8")).hexdigest() == live.sha256
    return GuidancePlan(page, ACTION_UPDATE, content, edits, up_to_date=up_to_date)


# ── an existing proposal of the same name ─────────────────────


def _page_entries(proposal_dir: Path, page: str) -> tuple[list[dict[str, Any]] | None, str]:
    """The ``create``/``update`` entries of ``plan.json`` for ``page``, or None and why they cannot be read."""
    plan_file = proposal_dir / PLAN_FILE_NAME
    if plan_file.is_symlink() or not plan_file.is_file():
        return None, f"its {PLAN_FILE_NAME} is missing or is not a regular file"
    try:
        data = json.loads(plan_file.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError, RecursionError) as exc:
        return None, f"its {PLAN_FILE_NAME} cannot be read as JSON: {exc}"
    edits = data.get(PLAN_EDITS_KEY) if isinstance(data, dict) else None
    if not isinstance(edits, list):
        return None, f"its {PLAN_FILE_NAME} holds no list of edits"
    entries = [
        entry
        for entry in edits
        if isinstance(entry, dict)
        and isinstance(entry.get("path"), str)
        and os.path.normpath(entry["path"]) == page
        and entry.get("action") in (ACTION_CREATE, ACTION_UPDATE)
    ]
    return entries, ""


def _fact_warnings(entry: dict[str, Any]) -> tuple[str, ...]:
    listed = entry.get(FACT_WARNINGS_KEY)
    if not isinstance(listed, list):
        return ()
    return tuple(item for item in listed if isinstance(item, str))


def proposal_fact_warnings(proposal_dir: Path, page: str) -> tuple[str, ...]:
    """The ``fact_warnings`` of ``page``'s entry in the proposal's ``plan.json`` (empty when there are none)."""
    entries, _problem = _page_entries(proposal_dir, page)
    return _fact_warnings(entries[0]) if entries else ()


def existing_proposal(proposal_dir: Path, plan: GuidancePlan, live: LivePage | None) -> GuidanceResult:
    """What ``<proposals_dir>/<name>`` means for this record: ``already_proposed``, or ``OutputWriteError`` (exit 6).

    A ``receipt.json`` in it (in any state) is an interrupted promotion: the
    page may be live while its committed receipt and archive are not, so
    the refusal says to run ``promote`` on the directory again. Without one,
    the directory is reusable when its ``plan.json`` holds exactly one
    ``create`` or ``update`` for the page, and that edit is a ``create``
    while the page is absent or an ``update`` whose ``base_sha256`` is the
    live sha256; otherwise it is stale. Nothing is written or removed.
    """
    if proposal_dir.is_symlink() or not proposal_dir.is_dir():
        problem = "it is not a directory"
    elif os.path.lexists(proposal_dir / RECEIPT_FILE_NAME):
        raise OutputWriteError(
            f"{proposal_dir} holds {RECEIPT_FILE_NAME}: a promotion of this record was interrupted, and the page is "
            f"not reported up to date until it finishes. Run `promote {proposal_dir}` again: it resolves the receipt "
            "and applies nothing twice. Nothing was written."
        )
    else:
        entries, problem = _page_entries(proposal_dir, plan.page)
        if entries is not None:
            problem = _stale_reason(entries, plan.page, live)
            if not problem:
                entry = entries[0]
                return GuidanceResult(
                    STATE_ALREADY_PROPOSED, proposal_dir, plan.page, entry["action"], _fact_warnings(entry)
                )
    raise OutputWriteError(
        f"stale proposal {proposal_dir}: {problem}. Check it for a curator's edits, then remove it and run again. "
        "Nothing was written."
    )


def _stale_reason(entries: list[dict[str, Any]], page: str, live: LivePage | None) -> str:
    """Why the entries for ``page`` no longer fit the live wiki ("" when they do)."""
    if len(entries) != 1:
        return f"its {PLAN_FILE_NAME} holds {len(entries)} create or update edits for {page}, not one"
    entry = entries[0]
    if entry["action"] == ACTION_CREATE:
        return "" if live is None else f"it creates {page}, which exists now"
    if live is None:
        return f"it updates {page}, which does not exist now"
    if entry.get(PLAN_BASE_KEY) != live.sha256:
        return f"its update of {page} was drafted from another revision than the live page"
    return ""
