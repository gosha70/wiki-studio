# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
"""Where ``promote`` puts the lines appended to the root ``index.md`` and ``log.md`` (ADR 0006).

The lines of every append to one root file are placed at once: index lines
are split into entries, and each entry goes after the last non-blank line of
the section its page type's marker names, or to the end of the file; log
lines go in as one block directly after the log marker, or to the end. A file
with no marker gets exactly the bytes the append of 0.11.0 gave it.

These are pure functions over text: they compute the new file and where each
entry went, and write nothing (``promoter`` writes the staged copy).
"""

from __future__ import annotations

import posixpath
import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from .lint import md_links
from .markers import INDEX_NAME, LOG_NAME, MarkerAt, index_markers, log_marker
from .schema import PAGE_TYPE_DIRS, ROOT_DIR

if TYPE_CHECKING:
    from collections.abc import Iterable

# ``Placement.where``: under a marker's heading, after the log marker, or at the end of the file.
WHERE_UNDER = "under"
WHERE_AFTER_LOG_MARKER = "after-log-marker"
WHERE_END_OF_FILE = "end-of-file"

_NEWLINE = "\n"
# A list item's first line: optional leading blanks, a bullet or 1-9 digits and ``.`` or ``)``, then a blank or the end.
_LIST_ITEM_RE = re.compile(r"[ \t]*(?:[-*+]|[0-9]{1,9}[.)])(?:[ \t]|$)")
# An ATX heading's opening (CommonMark): at most three spaces, one to six ``#``, then whitespace or the line end.
_ATX_HEADING_RE = re.compile(r" {0,3}#{1,6}(?:[ \t]|$)")
# The directory of each page type that has one of its own, mapped back to the type.
_DIR_TYPES: dict[str, str] = {
    directory: page_type for page_type, directory in PAGE_TYPE_DIRS.items() if directory != ROOT_DIR
}


@dataclass(frozen=True)
class Placement:
    """Where one index entry or one log block was placed by a promote (FR-009).

    ``path`` is ``index.md`` or ``log.md`` (the root files); ``where`` is
    ``under``, ``after-log-marker`` or ``end-of-file``; ``heading`` is the
    heading's text for ``under`` (an ATX heading's line as written, a setext
    heading's text lines joined by a space) and None otherwise; ``first_line``
    is the entry's or block's first line and ``line_count`` its number of
    lines.
    """

    path: str
    where: str
    heading: str | None
    first_line: str
    line_count: int


class Entry(NamedTuple):
    """One index entry: a line that starts a list item (or the first line) and the lines after it that do not."""

    lines: tuple[str, ...]


def edit_lines(contents: Iterable[str]) -> list[str]:
    """The lines the appends of ``contents`` add, in order, each edit ending with a newline as it does today."""
    lines: list[str] = []
    for content in contents:
        block = content if content.endswith(_NEWLINE) else content + _NEWLINE
        lines.extend(block[: -len(_NEWLINE)].split(_NEWLINE))
    return lines


def split_entries(lines: Iterable[str]) -> list[Entry]:
    """Split index lines into entries at each list marker; no line is dropped (FR-004)."""
    entries: list[list[str]] = []
    for line in lines:
        if not entries or _LIST_ITEM_RE.match(line):
            entries.append([line])
        else:
            entries[-1].append(line)
    return [Entry(tuple(entry)) for entry in entries]


def entry_type(entry: Entry) -> str | None:
    """The page type of the entry's first local link, from the link's first directory, or None (FR-005)."""
    targets = md_links(_NEWLINE.join(entry.lines))
    if not targets:
        return None
    directory, separator, _ = posixpath.normpath(targets[0]).partition("/")
    return _DIR_TYPES.get(directory) if separator else None


def _block(lines: Iterable[str]) -> str:
    return "".join(line + _NEWLINE for line in lines)


def _append_at_end(text: str, lines: list[str]) -> str:
    """Today's append: a newline after the text if it has none, then the lines."""
    prefix = text if text.endswith(_NEWLINE) else text + _NEWLINE
    return prefix + _block(lines)


def _needs_blank_after(line: str) -> bool:
    """Whether inserted lines need a blank line before ``line``, which would otherwise join the last of them.

    A non-blank line that starts neither a list item nor an ATX heading would
    read as part of the inserted entry (a setext heading's text would lose
    its heading), so one blank line separates them.
    """
    return bool(line.strip()) and not (_LIST_ITEM_RE.match(line) or _ATX_HEADING_RE.match(line))


def _insert(text: str, at: dict[int, list[str]]) -> str:
    """``text`` with ``at[n]``'s lines inserted before its line ``n`` (0-based); at the line count, appended.

    One blank line follows the inserted lines when line ``n`` would
    otherwise join them (:func:`_needs_blank_after`).
    """
    parts = text.splitlines(keepends=True)
    pieces: list[str] = []
    for number, part in enumerate(parts):
        if number in at:
            pieces.append(_block(at[number]))
            if _needs_blank_after(part):
                pieces.append(_NEWLINE)
        pieces.append(part)
    joined = "".join(pieces)
    tail = at.get(len(parts))
    return _append_at_end(joined, tail) if tail else joined


def _after_section(lines: list[str], marker: MarkerAt) -> int:
    """The line (0-based) after the last non-blank line of the marker's section; the marker is one of its lines."""
    last = marker.line - 1
    for number in range(last, marker.section_end):
        if lines[number].strip():
            last = number
    return last + 1


def place_index(text: str, lines: list[str]) -> tuple[str, list[Placement]]:
    """The root ``index.md`` with ``lines`` placed, and one placement per entry in entry order (FR-004, FR-005).

    An entry whose type has a marker goes after the last non-blank line of
    that marker's section, entries for one place in their order; every other
    entry goes to the end of the file, as today.
    """
    if not lines:
        return text, []
    markers = index_markers(text)
    file_lines = text.splitlines()
    under: dict[int, list[str]] = {}
    at_end: list[str] = []
    placements: list[Placement] = []
    for entry in split_entries(lines):
        page_type = entry_type(entry)
        marker = markers.get(page_type) if page_type is not None else None
        if marker is None:
            at_end.extend(entry.lines)
            placements.append(Placement(INDEX_NAME, WHERE_END_OF_FILE, None, entry.lines[0], len(entry.lines)))
            continue
        under.setdefault(_after_section(file_lines, marker), []).extend(entry.lines)
        placements.append(Placement(INDEX_NAME, WHERE_UNDER, marker.heading, entry.lines[0], len(entry.lines)))
    placed = _insert(text, under) if under else text
    if at_end:
        placed = _append_at_end(placed, at_end)
    return placed, placements


def place_log(text: str, lines: list[str]) -> tuple[str, list[Placement]]:
    """The root ``log.md`` with ``lines`` as one block after the log marker, or at the end (FR-006)."""
    if not lines:
        return text, []
    number = log_marker(text)
    if number is None:
        return _append_at_end(text, lines), [Placement(LOG_NAME, WHERE_END_OF_FILE, None, lines[0], len(lines))]
    placement = Placement(LOG_NAME, WHERE_AFTER_LOG_MARKER, None, lines[0], len(lines))
    return _insert(text, {number: lines}), [placement]
