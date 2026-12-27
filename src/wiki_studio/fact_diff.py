# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
# wiki-studio.fact_diff — facts an `update` edit removes from a live page.
#
# A rewrite for plain prose may drop a fact by accident. removed_facts()
# extracts three kinds of fact from the old and the new page, compares them
# as sets over the whole page and returns what the new page lost:
#   (a) citations: frontmatter `sources[].path` values, `path: <x>` and
#       `<file>:<line>` references in the body;
#   (b) inline backticked identifiers;
#   (c) numbers with a unit from schema.FACT_UNITS.
# Whole-page sets make a moved citation or a reflowed paragraph a no-op.
# The check is a heuristic over those three kinds of token: it does not
# detect a change of meaning, a reworded claim or a dropped sentence that
# carries no citation, identifier or quantity.
# The result is advisory: write_patch_set_dir records it in plan.json and
# the CLI prints it; promote never reads it.

from __future__ import annotations

import re
from typing import NamedTuple

from . import yaml_lite
from .errors import ContractViolationError
from .prose_lint import closes_fence, open_fence
from .schema import FACT_UNITS

# A backtick span; it may wrap onto the next line but never across a blank line.
_BACKTICK_RE = re.compile(r"`((?:[^`\n]|\n(?![ \t]*\n))+)`")
# `<file>:<line>` or `<file>:<line>-<line>`: a path segment with an extension, then a line number.
_PATH_LINE_RE = re.compile(r"(?<![\w./-])((?:[\w.-]+/)*[\w.-]+\.\w+):(\d+(?:-\d+)?)\b")
# `path: <x>` written in the body (for example a citation moved out of the frontmatter).
_BODY_PATH_RE = re.compile(r"(?<![\w-])path:[ \t]*([^\s`)\],]+)")
_UNIT_ALT = "|".join(re.escape(u) for u in sorted(FACT_UNITS, key=len, reverse=True))
# A minus sign is part of the number ("-5 ms"); a range ("5-10 ms") is not, because
# the lookbehind refuses a sign glued to a word character. The integer part may be
# empty when a fraction follows (".5 s").
_NUMBER_RE = re.compile(
    rf"(?<![\w.,])(-?)(\d{{1,3}}(?:,\d{{3}})+|\d+|(?=\.\d))(\.\d+)?[ \t]*\n?[ \t]*({_UNIT_ALT})(?![A-Za-z0-9])",
    re.IGNORECASE,
)


# Prefix of the ``fact_check_error`` the plan writer records when the live page
# could not be read at all; the CLI prints such an error as "not compared".
FACT_ERROR_UNREADABLE = "live page not readable"


def _split_frontmatter(text: str) -> tuple[list[str], str, str | None]:
    """Frontmatter ``sources[].path`` values, the body, and why the sources could not be read, if they could not.

    No frontmatter gives ``([], text, None)``. A ``sources`` key that is not a
    list of mappings is reported rather than silently yielding no paths, so a
    dropped citation on such a page is never hidden behind a clean comparison.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return [], text, None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            body = "\n".join(lines[i + 1 :])
            try:
                sources = yaml_lite.parse_frontmatter(text).get("sources")
            except ContractViolationError as exc:
                return [], body, f"frontmatter could not be parsed ({exc})"
            if sources is None:
                return [], body, None
            if not isinstance(sources, list) or not all(isinstance(entry, dict) for entry in sources):
                return [], body, "frontmatter `sources` is not a list of mappings"
            paths = [str(entry["path"]).strip() for entry in sources if entry.get("path")]
            return paths, body, None
    return [], text, None


# A list item's marker (CommonMark): a bullet, or up to nine digits and ``.`` or ``)``, then whitespace or the line end.
_LIST_MARKER_RE = re.compile(r"([-*+]|(\d{1,9})[.)])(?=[ \t]|$)")
# A thematic break (``***``, ``- - -``): not a list item, though it starts like one.
_THEMATIC_BREAK_RE = re.compile(r"([-*_])[ \t]*(?:\1[ \t]*){2,}$")
_ATX_HEADING_START_RE = re.compile(r"#{1,6}(?:[ \t]|$)")
# A setext heading's underline: under paragraph text it makes a heading of the text.
_SETEXT_UNDERLINE_RE = re.compile(r"(?:-+|=+)[ \t]*$")
# Columns of indent at which a line is indented code, not a fence or a list item (CommonMark).
_CODE_INDENT = 4
_TAB_STOP = 4


def _indent(line: str) -> tuple[int, int]:
    """The line's indent in columns (a tab runs to the next multiple of four) and its first other character's index."""
    column = 0
    for index, char in enumerate(line):
        if char == " ":
            column += 1
        elif char == "\t":
            column += _TAB_STOP - column % _TAB_STOP
        else:
            return column, index
    return column, len(line)


def _list_item(rest: str, indent: int) -> tuple[int, str | None, bool] | None:
    """The list item a line opens: its content column, its first line's text, and whether it is empty.

    None when the line opens no item; ``rest`` is the line after its indent.
    The text is what follows the marker and its whitespace, to be read as a
    line at the content column. It is None for an empty item (content one
    column on) and when five or more columns follow the marker (content one
    column on, the rest of the line indented code).
    """
    match = _LIST_MARKER_RE.match(rest)
    if match is None or _THEMATIC_BREAK_RE.match(rest):
        return None
    marker_end = indent + match.end()
    after = rest[match.end() :]
    if not after.strip():
        return marker_end + 1, None, True
    gap = _indent(" " * marker_end + after)[0] - marker_end
    if gap > _CODE_INDENT:
        return marker_end + 1, None, False
    return marker_end + gap, after.lstrip(" \t"), False


def _ends_paragraph(rest: str, indent: int, items: list[int]) -> bool:
    """Whether a line ends the open paragraph of the innermost item, as markdown-it decides.

    A fence, a thematic break or a heading ends it; so does a list item, but
    one in the paragraph's own item must be non-empty and, if numbered, start
    at 1, and a lazy line four or more columns past the enclosing list's
    column does not open one. A line deeper than three columns into the item
    continues the paragraph.
    """
    column = items[-1] if items else 0
    if indent - column >= _CODE_INDENT:
        return False
    if open_fence(rest) is not None or _THEMATIC_BREAK_RE.match(rest) or _ATX_HEADING_START_RE.match(rest):
        return True
    match = _LIST_MARKER_RE.match(rest)
    if match is None:
        return False
    if indent >= column:
        return bool(rest[match.end() :].strip()) and (match.group(2) is None or int(match.group(2)) == 1)
    outer = items[-2] if len(items) > 1 else 0
    return not (items and indent - outer >= _CODE_INDENT)


class Heading(NamedTuple):
    """One heading: its lines ``start`` to ``end`` (0-based, end excluded, underline included) and its text.

    The text is an ATX heading's line as written, or a setext heading's text
    lines joined by a space, without the underline.
    """

    start: int
    end: int
    text: str


def _comment_end(lines: list[str], start: int, item_column: int | None) -> int:
    """The index after the HTML comment that opens at line ``start``, as CommonMark reads it.

    It runs to the first line holding ``-->``, the opening line included, or
    to the end of its list item (the first line indented less than
    ``item_column``) or of the body. Nothing inside it is read as a block.
    """
    for j in range(start, len(lines)):
        if j > start and item_column is not None and _indent(lines[j])[0] < item_column:
            return j
        if "-->" in lines[j]:
            return j + 1
    return len(lines)


def _without_fences(body: str) -> str:
    """The body with fenced code blocks blanked out (line count kept), as :func:`_scan_blocks` reads them."""
    out = body.splitlines()
    for start, end in _scan_blocks(body)[0]:
        out[start:end] = [""] * (end - start)
    return "\n".join(out)


def _scan_blocks(body: str, *, comments: bool = False) -> tuple[list[tuple[int, int]], list[Heading]]:
    """The line ranges of the body's fenced code blocks, and its headings outside them, as CommonMark reads them.

    A fence opens when its indent, less the content column of the list item
    it sits in, is at most three columns, so a fence under list item 10 is
    code while a line of backticks indented further is indented code, which
    is not blanked (issue 215). It closes at a matching run within three
    columns of the same item, or ends with the item: at the first later
    non-blank line indented less than the item's content. Unclosed at the
    margin, it runs to the end of the page. List items, paragraphs (lazy
    lines included) and headings are followed as markdown-it reads them, so
    the list items stay open where it keeps them open; the rest of a marker
    line is read as the item's first line, so a fence, heading or nested
    item can start there (issue 218). Not read: blockquotes and HTML blocks,
    except that with ``comments`` an HTML comment, one line or several, is
    read as CommonMark reads it (issue 210): it ends a paragraph, and
    nothing inside it is a heading, a fence or paragraph text.
    """
    lines = body.splitlines()
    fences: list[tuple[int, int]] = []
    headings: list[Heading] = []
    items: list[int] = []  # content columns of the open list items, innermost last
    in_paragraph = False
    paragraph_start = 0
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            in_paragraph = False
            i += 1
            continue
        indent, start = _indent(line)
        rest = line[start:]
        comment = comments and rest.startswith("<!--")
        if in_paragraph:
            depth = indent - (items[-1] if items else 0)
            if _SETEXT_UNDERLINE_RE.match(rest) and 0 <= depth < _CODE_INDENT:
                in_paragraph = False  # the paragraph becomes a setext heading
                text = " ".join(part.strip() for part in lines[paragraph_start:i])
                headings.append(Heading(paragraph_start, i + 1, text))
                i += 1
                continue
            if not (comment and depth < _CODE_INDENT) and not _ends_paragraph(rest, indent, items):
                i += 1  # paragraph text, lazy continuation lines included: the items stay open
                continue
            in_paragraph = False
        while items and indent < items[-1]:
            items.pop()
        base = items[-1] if items else 0
        if indent - base >= _CODE_INDENT:
            i += 1  # indented code
            continue
        fence = open_fence(rest)
        if fence is not None:
            close = len(lines)
            for j in range(i + 1, len(lines)):
                if not lines[j].strip():
                    continue
                inner, inner_start = _indent(lines[j])
                if inner < base:
                    close = j  # the list item ends, and the fence with it
                    break
                if inner - base < _CODE_INDENT and closes_fence(lines[j][inner_start:], fence):
                    close = j + 1
                    break
            fences.append((i, close))
            i = close
            continue
        if comment:
            i = _comment_end(lines, i, base if items else None)
            continue
        item = _list_item(rest, indent)
        if item is not None:
            column, first, empty = item
            if not (empty and i + 1 < len(lines) and not lines[i + 1].strip()):
                items.append(column)  # an empty item followed by a blank line ends there
            if first is not None:
                lines[i] = " " * column + first  # read the rest of the marker line as the item's first line
                continue
        elif _ATX_HEADING_START_RE.match(rest):
            headings.append(Heading(i, i + 1, rest.strip()))
        elif not _THEMATIC_BREAK_RE.match(rest):
            in_paragraph = True
            paragraph_start = i
        i += 1
    return fences, headings


def _normalize_identifier(raw: str) -> str:
    ident = " ".join(raw.split())
    return ident[:-2] if ident.endswith("()") else ident


def _normalize_number(sign: str, integer: str, fraction: str | None, unit: str) -> str:
    unit = unit.lower()
    number = sign + (integer.replace(",", "") or "0") + (fraction or "")
    return f"{number}{unit}" if unit == "%" else f"{number} {unit}"


def _facts_checked(text: str) -> tuple[list[str], str | None]:
    """Every fact on the page, normalized, in first-seen order, without duplicates, and any sources problem.

    All three kinds are taken from the fence-free text: a ``path:line``
    reference or a ``path:`` line inside a fenced block is a code sample, not
    a citation, exactly as a backticked word or a number there is not a fact.
    """
    source_paths, body, error = _split_frontmatter(text)
    prose = _without_fences(body)
    found: list[str] = list(source_paths)
    found += [m.group(1) for m in _BODY_PATH_RE.finditer(prose)]
    found += [f"{m.group(1)}:{m.group(2)}" for m in _PATH_LINE_RE.finditer(prose)]
    found += [_normalize_identifier(m.group(1)) for m in _BACKTICK_RE.finditer(prose)]
    found += [_normalize_number(*m.groups()) for m in _NUMBER_RE.finditer(prose)]
    return list(dict.fromkeys(f for f in found if f)), error


def removed_facts_checked(old: str, new: str) -> tuple[list[str], str | None]:
    """:func:`removed_facts` plus the reason, if any, that a page's ``sources`` could not be compared.

    When either page's frontmatter ``sources`` is malformed, the body facts
    are still compared and the second value names the page and the problem;
    the plan writer records it as ``fact_check_error`` beside any warnings.
    """
    new_facts, new_error = _facts_checked(new)
    old_facts, old_error = _facts_checked(old)
    kept = set(new_facts)
    kept |= {fact.rsplit(":", 1)[0] for fact in kept if _PATH_LINE_RE.fullmatch(fact)}
    removed = [fact for fact in old_facts if fact not in kept]
    problems = [f"live page: {old_error}" if old_error else "", f"new content: {new_error}" if new_error else ""]
    problem = "; ".join(x for x in problems if x)
    return removed, (f"sources not compared ({problem})" if problem else None)


def removed_facts(old: str, new: str) -> list[str]:
    """Facts in ``old`` that ``new`` no longer has, in the order ``old`` has them.

    A path-only citation counts as kept when the new page still cites that
    path with a line number. A number and its unit may be separated by
    spaces or by one line break with only whitespace around it (a wrapped
    line); sentence punctuation after the number, or a blank line, ends the
    number and no unit is joined to it. This is a heuristic and that rule is
    its contract.
    """
    return removed_facts_checked(old, new)[0]
