# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
"""``docs/cookbook.html`` names only what the package has, and shows no install line CI does not resolve.

The page is one self-contained HTML file, so the ``quickstart-memkernel`` job's helper, which reads markdown code
fences, cannot read its install lines. Each one must therefore also stand, as written, in a page that job resolves.
The tables of tools, findings kinds, page types, exit codes, verbs and backends are compared with the package's own
lists.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from wiki_studio import backends, cli, findings
from wiki_studio.mcp_adapter.config import TOOL_NAMES
from wiki_studio.schema import PAGE_TYPES

REPO = Path(__file__).resolve().parent.parent
PAGE = (REPO / "docs" / "cookbook.html").read_text(encoding="utf-8")
# The pages whose install lines the quickstart-memkernel job resolves (.github/workflows/ci.yml).
RESOLVED_PAGES = ("README.md", "docs/quickstart.md", "docs/mcp-adapter.md", "docs/quickstart-memkernel.md")
# An install line ends at the closing quote or tag of its block, or at the "\n" escape before the next command.
_INSTALL_RE = re.compile(r"pip install ((?:(?!\\n)[^\"<`\n])+)")
FINDINGS_KINDS = {value for name, value in vars(findings).items() if name.startswith("KIND_")}
EXIT_CODES = set(range(12))
VERBS = set(next(a for a in cli._build_arg_parser()._actions if a.dest == "verb").choices)
BACKEND_NAMES = {*backends._REGISTRY, *backends._COPILOT_NAMES}


def _const(name: str) -> str:
    """The source text of one ``const NAME = [...];`` block of the page's script."""
    match = re.search(rf"^const {name} = (.*?)\];\n", PAGE, re.MULTILINE | re.DOTALL)
    assert match, f"the page has no const {name}"
    return match.group(1)


class TestCookbookPage(unittest.TestCase):
    def test_every_install_line_stands_in_a_page_ci_resolves(self) -> None:
        resolved = "\n".join((REPO / page).read_text(encoding="utf-8") for page in RESOLVED_PAGES)
        lines = {match.strip() for match in _INSTALL_RE.findall(PAGE)}
        self.assertTrue(lines, "the page shows no pip install line")
        for line in sorted(lines):
            with self.subTest(line=line):
                self.assertIn(f"pip install {line}", resolved)

    def test_the_tool_table_is_the_adapter_surface(self) -> None:
        self.assertEqual(set(re.findall(r"^  \['([a-z_]+)',", _const("TOOLS"), re.MULTILINE)), set(TOOL_NAMES))

    def test_the_kind_table_is_the_findings_kinds(self) -> None:
        self.assertEqual(set(re.findall(r"^  \['([a-z-]+)',", _const("KINDS"), re.MULTILINE)), FINDINGS_KINDS)

    def test_the_type_table_is_the_page_types(self) -> None:
        self.assertEqual(set(re.findall(r"\['([a-z-]+)', '", _const("TYPES"))), set(PAGE_TYPES))

    def test_the_exit_table_has_every_code(self) -> None:
        self.assertEqual({int(code) for code in re.findall(r"\[(\d+), '", _const("EXITS"))}, EXIT_CODES)

    def test_the_verb_table_is_the_cli_verbs(self) -> None:
        self.assertEqual(set(re.findall(r"\['([a-z-]+)', '", _const("VERBS"))), VERBS)

    def test_the_backend_table_is_the_backends(self) -> None:
        self.assertEqual(set(re.findall(r"\['([a-z]+)', '", _const("BACKENDS"))), BACKEND_NAMES)

    def test_the_page_is_self_contained(self) -> None:
        self.assertNotRegex(PAGE, r"<(?:script|link|img)[^>]+(?:src|href)=")
