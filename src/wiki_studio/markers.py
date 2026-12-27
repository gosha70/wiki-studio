# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
"""The layout markers of a wiki's root ``index.md`` and ``log.md`` (ADR 0006).

A marker is a one-line HTML comment that says where ``promote`` puts appended
lines: ``<!-- wiki-studio: index section for <type> -->`` under a heading of
``index.md``, and ``<!-- wiki-studio: log newest first -->`` in ``log.md``.
These are pure functions over text: they read markers and report bad ones, and
write nothing. ``lint`` imports this module, so it never imports ``lint``.

Lines are the ones ``str.splitlines`` gives, as in ``lint`` and ``fact_diff``;
every line number here is 1-based and counts the frontmatter.
"""

from __future__ import annotations

import posixpath
import re
from typing import NamedTuple

from .fact_diff import Heading, _scan_blocks
from .schema import PAGE_TYPE_DIRS, ROOT_DIR

INDEX_NAME = "index.md"
LOG_NAME = "log.md"

LOG_MARKER = "<!-- wiki-studio: log newest first -->"
# Marker text -> page type, for every type that has a directory of its own.
INDEX_MARKERS: dict[str, str] = {
    f"<!-- wiki-studio: index section for {page_type} -->": page_type
    for page_type, directory in PAGE_TYPE_DIRS.items()
    if directory != ROOT_DIR
}

_FRONTMATTER_MARK = "---"
_COMMENT_START = "<!--"
# A wiki-studio comment, near misses included (``<!--wiki-studio:``, ``<!-- Wiki-Studio :``).
_WIKI_STUDIO_COMMENT_RE = re.compile(r"<!--\s*wiki-studio\s*:", re.IGNORECASE)
# A code span within one line: a run of backticks, not escaped, closed by the next run of the same length.
_LINE_CODE_SPAN_RE = re.compile(r"(?<![`\\])(`+)(?!`).*?(?<!`)\1(?!`)")


class MarkerAt(NamedTuple):
    """An index marker: its line, its heading's text, and the last line of the section it names."""

    line: int
    heading: str
    section_end: int


class _Body(NamedTuple):
    """A file's lines, with the frontmatter and fenced code blanked, and the headings of its body."""

    lines: list[str]
    headings: list[Heading]


def _read_body(text: str) -> _Body:
    lines = text.splitlines()
    if lines and lines[0].strip() == _FRONTMATTER_MARK:
        for i, line in enumerate(lines[1:], start=1):
            if line.strip() == _FRONTMATTER_MARK:
                lines[: i + 1] = [""] * (i + 1)
                break
    fences, found = _scan_blocks("\n".join(lines), comments=True)
    for start, end in fences:
        lines[start:end] = [""] * (end - start)
    return _Body(lines, found)


def headings(text: str) -> list[Heading]:
    """The ATX and setext headings of a file's body, outside fenced code, in order (FR-002).

    Their ``start`` and ``end`` are 0-based line indexes into the whole file.
    Headings are read as CommonMark reads them, except that blockquotes, link
    reference definitions and HTML blocks other than one-line comments are
    taken for paragraph text.
    """
    return _read_body(text).headings


def _heading_above(found: list[Heading], index: int) -> int | None:
    """The position in ``found`` of the nearest heading above line ``index`` (0-based), or None."""
    above = [position for position, heading in enumerate(found) if heading.end <= index]
    return above[-1] if above else None


def index_markers(text: str) -> dict[str, MarkerAt]:
    """Page type to marker for the valid markers of a root ``index.md`` (FR-001, FR-002).

    A marker with no heading above it names no section and is left out, and
    the first of two markers for one type counts; ``lint`` refuses both.
    """
    lines, found = _read_body(text)
    markers: dict[str, MarkerAt] = {}
    for index, line in enumerate(lines):
        page_type = INDEX_MARKERS.get(line.strip())
        position = _heading_above(found, index)
        if page_type is None or position is None or page_type in markers:
            continue
        following = found[position + 1 : position + 2]
        section_end = following[0].start if following else len(lines)
        markers[page_type] = MarkerAt(index + 1, found[position].text, section_end)
    return markers


def log_marker(text: str) -> int | None:
    """The line number of a root ``log.md``'s marker, or None; the first counts (FR-001)."""
    for number, line in enumerate(_read_body(text).lines, start=1):
        if line.strip() == LOG_MARKER:
            return number
    return None


def _has_wiki_studio_comment(line: str) -> bool:
    """Whether the line holds a wiki-studio comment outside its own code spans (FR-003)."""
    if not line.lstrip().startswith(_COMMENT_START):
        line = _LINE_CODE_SPAN_RE.sub("`", line)
    return _WIKI_STUDIO_COMMENT_RE.search(line) is not None


def marker_problems(rel: str, text: str, *, root_file: bool) -> list[str]:
    """FR-003's refusals for one file named ``index.md`` or ``log.md``, in line order (empty when it is fine).

    ``rel`` is the wiki-relative path the messages name; ``root_file`` says
    whether it is the root ``index.md`` or ``log.md``, the only two files
    whose markers are read.
    """
    lines, found = _read_body(text)
    is_index = posixpath.basename(rel) == INDEX_NAME
    problems: list[str] = []
    first_at: dict[str, int] = {}
    for number, line in enumerate(lines, start=1):
        if not _has_wiki_studio_comment(line):
            continue
        marker = line.strip()
        if marker not in INDEX_MARKERS if is_index else marker != LOG_MARKER:
            problems.append(f"{rel}:{number}: unknown wiki-studio marker '{marker}'")
            continue
        if not root_file:
            problems.append(f"{rel}:{number}: wiki-studio marker outside the root {INDEX_NAME} and {LOG_NAME}")
            continue
        if is_index and _heading_above(found, number - 1) is None:
            problems.append(f"{rel}:{number}: index marker for '{INDEX_MARKERS[marker]}' has no heading above it")
        first = first_at.setdefault(marker, number)
        if first != number:
            kind = f"index marker for '{INDEX_MARKERS[marker]}'" if is_index else "log marker"
            problems.append(f"{rel}:{number}: second {kind} (first at line {first})")
    return problems
