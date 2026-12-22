# Copyright (c) 2026 EGOGE
# SPDX-License-Identifier: Apache-2.0
"""WikiPaths: defaults, the flag > environment > default precedence, the helpers (FR-004) and ``contain`` (FR-012)."""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from wiki_studio.paths import (
    CONTAIN_ABSOLUTE,
    CONTAIN_OUTSIDE,
    CONTAIN_SYMLINK,
    DEFAULT_PROPOSALS_DIR,
    DEFAULT_QUERY_LOG,
    DEFAULT_WIKI_DIR,
    ENV_PROPOSALS_DIR,
    ENV_ROOT,
    ENV_SIMILAR_PAGES,
    ENV_SOURCE_ROOTS,
    ENV_WIKI_DIR,
    ContainmentError,
    WikiPaths,
    contain,
    default_root,
    git_toplevel,
    is_absolute_path,
)


class TestDefaults(unittest.TestCase):
    def test_for_root_reproduces_the_original_layout(self) -> None:
        paths = WikiPaths.for_root(Path("/proj"))
        self.assertEqual(paths.root, Path("/proj"))
        self.assertEqual(paths.wiki_dir, Path("/proj") / DEFAULT_WIKI_DIR)
        self.assertEqual(paths.wiki_dir, Path("/proj/knowledge/wiki"))
        self.assertEqual(paths.proposals_dir, Path("/proj") / DEFAULT_PROPOSALS_DIR)
        self.assertEqual(paths.proposals_dir, Path("/proj/doc_internal/proposals"))
        self.assertEqual(paths.query_log, Path("/proj") / DEFAULT_QUERY_LOG)
        self.assertEqual(paths.query_log, Path("/proj/doc_internal/wiki-query-log.jsonl"))
        self.assertEqual(paths.audit_log, Path("/proj/knowledge/wiki/.audit/ingest-log.md"))
        self.assertEqual(paths.schema_dir, Path("/proj/knowledge/wiki/schema"))
        self.assertEqual(paths.applied_dir, Path("/proj/doc_internal/proposals/.applied"))

    def test_derived_locations_follow_an_overridden_wiki_dir(self) -> None:
        paths = WikiPaths.for_root(Path("/proj"), wiki_dir=Path("/elsewhere/kb"))
        self.assertEqual(paths.audit_log, Path("/elsewhere/kb/.audit/ingest-log.md"))
        self.assertEqual(paths.schema_dir, Path("/elsewhere/kb/schema"))
        # The query log stays under the root: it is project state, not wiki content.
        self.assertEqual(paths.query_log, Path("/proj") / DEFAULT_QUERY_LOG)

    def test_default_root_is_the_git_toplevel_of_cwd(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            (repo / "sub" / "dir").mkdir(parents=True)
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
            self.assertEqual(git_toplevel(repo / "sub" / "dir"), repo.resolve())
            self.assertEqual(default_root(repo / "sub" / "dir"), repo.resolve())
            paths = WikiPaths.resolve(env={}, cwd=repo / "sub" / "dir")
            self.assertEqual(paths.root, repo.resolve())
            self.assertEqual(paths.wiki_dir, repo.resolve() / DEFAULT_WIKI_DIR)

    def test_default_root_falls_back_to_cwd_outside_git(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            plain = Path(tmp) / "plain"
            plain.mkdir()
            self.assertIsNone(git_toplevel(plain))
            self.assertEqual(default_root(plain), plain.resolve())
            self.assertEqual(WikiPaths.resolve(env={}, cwd=plain).root, plain.resolve())


class TestPrecedence(unittest.TestCase):
    def setUp(self) -> None:
        self.cwd = Path("/cwd")

    def test_flags_beat_environment(self) -> None:
        env = {ENV_ROOT: "/env-root", ENV_WIKI_DIR: "/env-wiki", ENV_PROPOSALS_DIR: "/env-proposals"}
        paths = WikiPaths.resolve(
            root="/flag-root", wiki_dir="/flag-wiki", proposals_dir="/flag-proposals", env=env, cwd=self.cwd
        )
        self.assertEqual(paths.root, Path("/flag-root"))
        self.assertEqual(paths.wiki_dir, Path("/flag-wiki"))
        self.assertEqual(paths.proposals_dir, Path("/flag-proposals"))

    def test_environment_beats_defaults(self) -> None:
        env = {ENV_ROOT: "/env-root", ENV_WIKI_DIR: "/env-wiki", ENV_PROPOSALS_DIR: "/env-proposals"}
        paths = WikiPaths.resolve(env=env, cwd=self.cwd)
        self.assertEqual(paths.root, Path("/env-root"))
        self.assertEqual(paths.wiki_dir, Path("/env-wiki"))
        self.assertEqual(paths.proposals_dir, Path("/env-proposals"))
        self.assertEqual(paths.query_log, Path("/env-root") / DEFAULT_QUERY_LOG)
        self.assertEqual(paths.audit_log, Path("/env-wiki/.audit/ingest-log.md"))

    def test_each_location_resolves_independently(self) -> None:
        # Only the wiki is overridden: root and proposals keep their defaults.
        paths = WikiPaths.resolve(root="/r", env={ENV_WIKI_DIR: "/w"}, cwd=self.cwd)
        self.assertEqual(paths.root, Path("/r"))
        self.assertEqual(paths.wiki_dir, Path("/w"))
        self.assertEqual(paths.proposals_dir, Path("/r") / DEFAULT_PROPOSALS_DIR)

    def test_relative_explicit_values_are_taken_from_cwd(self) -> None:
        paths = WikiPaths.resolve(root="proj", wiki_dir="kb", env={ENV_PROPOSALS_DIR: "out"}, cwd=self.cwd)
        self.assertEqual(paths.root, Path("/cwd/proj"))
        self.assertEqual(paths.wiki_dir, Path("/cwd/kb"))
        self.assertEqual(paths.proposals_dir, Path("/cwd/out"))

    def test_empty_environment_values_are_ignored(self) -> None:
        paths = WikiPaths.resolve(root="/r", env={ENV_WIKI_DIR: "", ENV_PROPOSALS_DIR: ""}, cwd=self.cwd)
        self.assertEqual(paths.wiki_dir, Path("/r") / DEFAULT_WIKI_DIR)
        self.assertEqual(paths.proposals_dir, Path("/r") / DEFAULT_PROPOSALS_DIR)


class TestHelpers(unittest.TestCase):
    def test_with_wiki_dir_keeps_root_and_proposals(self) -> None:
        paths = WikiPaths.for_root(Path("/proj"))
        staged = paths.with_wiki_dir(Path("/tmp/stage"))
        self.assertEqual(staged.root, Path("/proj"))
        self.assertEqual(staged.proposals_dir, paths.proposals_dir)
        self.assertEqual(staged.query_log, paths.query_log)
        self.assertEqual(staged.wiki_dir, Path("/tmp/stage"))
        self.assertEqual(staged.audit_log, Path("/tmp/stage/.audit/ingest-log.md"))
        self.assertEqual(staged.schema_dir, Path("/tmp/stage/schema"))

    def test_wiki_label_is_root_relative_when_inside_the_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inside = WikiPaths.for_root(root)
            self.assertEqual(inside.wiki_label, DEFAULT_WIKI_DIR)
            self.assertEqual(inside.relative_to_root(root / "a" / "b.md"), "a/b.md")
            with tempfile.TemporaryDirectory() as other:
                outside = WikiPaths.for_root(root, wiki_dir=Path(other) / "kb")
                self.assertEqual(outside.wiki_label, "kb")

    def test_for_root_makes_relative_inputs_absolute(self) -> None:
        paths = WikiPaths.for_root(Path("rel"), wiki_dir=Path("kb"))
        self.assertTrue(paths.root.is_absolute())
        self.assertTrue(paths.wiki_dir.is_absolute())
        self.assertEqual(paths.root, Path.cwd() / "rel")

    def test_within_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = WikiPaths.for_root(root)
            self.assertTrue(paths.within_root(root / "x" / "y.md"))
            self.assertFalse(paths.within_root(Path("/")))


class TestSourceRoots(unittest.TestCase):
    """``--source-root`` / ``WIKI_STUDIO_SOURCE_ROOTS`` → ``WikiPaths.source_roots`` (FR-012); default empty."""

    def test_default_is_empty(self) -> None:
        self.assertEqual(WikiPaths.for_root(Path("/proj")).source_roots, ())
        self.assertEqual(WikiPaths.resolve(root="/r", env={}, cwd=Path("/cwd")).source_roots, ())

    def test_flag_values_are_made_absolute_and_kept_in_order(self) -> None:
        paths = WikiPaths.resolve(
            root="/r", source_roots=["/a", "rel"], env={ENV_SOURCE_ROOTS: "/env"}, cwd=Path("/cwd")
        )
        self.assertEqual(paths.source_roots, (Path("/a"), Path("/cwd/rel")))
        self.assertEqual(WikiPaths.for_root("/proj", source_roots=["x"]).source_roots, (Path.cwd() / "x",))

    def test_environment_list_is_split_on_the_path_separator(self) -> None:
        env = {ENV_SOURCE_ROOTS: os.pathsep.join(["/one", "", "two"])}
        paths = WikiPaths.resolve(root="/r", env=env, cwd=Path("/cwd"))
        self.assertEqual(paths.source_roots, (Path("/one"), Path("/cwd/two")))

    def test_with_wiki_dir_keeps_the_source_roots(self) -> None:
        paths = WikiPaths.for_root("/proj", source_roots=["/a"]).with_wiki_dir(Path("/stage"))
        self.assertEqual(paths.source_roots, (Path("/a"),))


class TestForRootSimilarPagesSwitch(unittest.TestCase):
    """``for_root`` reads ``WIKI_STUDIO_SIMILAR_PAGES`` as ``resolve`` does when no value is passed (FR-036, FR-038)."""

    def test_the_values_from_os_environ(self) -> None:
        cases = {None: True, "": True, "off": False, "OFF": False, " on ": True}
        for value, expected in cases.items():
            env = dict(os.environ)
            env.pop(ENV_SIMILAR_PAGES, None)
            if value is not None:
                env[ENV_SIMILAR_PAGES] = value
            with self.subTest(value=value), mock.patch.dict(os.environ, env, clear=True):
                self.assertIs(WikiPaths.for_root(Path("/proj")).similar_pages, expected)

    def test_an_invalid_value_raises_naming_the_variable(self) -> None:
        for value in ("bogus", "   "):  # a value of only spaces is not empty: it raises too
            with self.subTest(value=value):
                with mock.patch.dict(os.environ, {ENV_SIMILAR_PAGES: value}), self.assertRaises(ValueError) as caught:
                    WikiPaths.for_root(Path("/proj"))
                self.assertIn(ENV_SIMILAR_PAGES, str(caught.exception))
                self.assertIn(repr(value), str(caught.exception))

    def test_an_explicit_value_wins_and_the_variable_is_not_read(self) -> None:
        with mock.patch.dict(os.environ, {ENV_SIMILAR_PAGES: "bogus"}):
            self.assertIs(WikiPaths.for_root(Path("/proj"), similar_pages=True).similar_pages, True)
            self.assertIs(WikiPaths.for_root(Path("/proj"), similar_pages=False).similar_pages, False)

    def test_the_env_mapping_is_used_instead_of_os_environ(self) -> None:
        with mock.patch.dict(os.environ, {ENV_SIMILAR_PAGES: "bogus"}):
            self.assertIs(WikiPaths.for_root(Path("/proj"), env={ENV_SIMILAR_PAGES: "off"}).similar_pages, False)
            self.assertIs(WikiPaths.for_root(Path("/proj"), env={}).similar_pages, True)
        with mock.patch.dict(os.environ, {ENV_SIMILAR_PAGES: "off"}), self.assertRaises(ValueError):
            WikiPaths.for_root(Path("/proj"), env={ENV_SIMILAR_PAGES: "maybe"})

    def test_with_wiki_dir_carries_the_field(self) -> None:
        paths = WikiPaths.for_root(Path("/proj"), env={ENV_SIMILAR_PAGES: "off"}).with_wiki_dir(Path("/stage"))
        self.assertIs(paths.similar_pages, False)


class TestContain(unittest.TestCase):
    """``contain``: resolve both sides, refuse absolute candidates, symlinks on the way and escapes (FR-012)."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="wiki_studio-contain-")
        base = Path(self._tmp.name)
        self.boundary = base / "wiki"
        (self.boundary / "concepts").mkdir(parents=True)
        (self.boundary / "concepts" / "a.md").write_text("a\n", encoding="utf-8")
        self.outside = base / "outside"
        self.outside.mkdir()
        (self.outside / "secret.md").write_text("s\n", encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_paths_inside_the_boundary_pass_and_the_real_path_is_returned(self) -> None:
        real = contain("concepts/a.md", self.boundary)
        self.assertEqual(real, (self.boundary / "concepts" / "a.md").resolve())
        self.assertEqual(contain("concepts/../concepts/a.md", self.boundary), real)
        self.assertEqual(contain(".", self.boundary), self.boundary.resolve())
        # Existence is not required: a page about to be created passes on its path alone.
        self.assertEqual(contain("concepts/new.md", self.boundary), self.boundary.resolve() / "concepts" / "new.md")

    def test_escapes_and_absolute_candidates_are_refused(self) -> None:
        for candidate in ("../outside/secret.md", "..", "concepts/../../outside/secret.md"):
            with self.subTest(candidate=candidate), self.assertRaises(ContainmentError) as ctx:
                contain(candidate, self.boundary)
            self.assertEqual(ctx.exception.reason, CONTAIN_OUTSIDE)
        for candidate in (str(self.boundary / "concepts" / "a.md"), "/etc/passwd", "C:/x.md", "\\\\host\\share\\x"):
            with self.subTest(candidate=candidate), self.assertRaises(ContainmentError) as ctx:
                contain(candidate, self.boundary)
            self.assertEqual(ctx.exception.reason, CONTAIN_ABSOLUTE)
            self.assertTrue(is_absolute_path(candidate))

    def test_symlinked_file_and_directory_are_refused_even_when_the_target_is_inside(self) -> None:
        (self.boundary / "concepts" / "alias.md").symlink_to(self.boundary / "concepts" / "a.md")
        (self.boundary / "decisions").symlink_to(self.outside, target_is_directory=True)
        for candidate in ("concepts/alias.md", "decisions/secret.md", "decisions"):
            with self.subTest(candidate=candidate), self.assertRaises(ContainmentError) as ctx:
                contain(candidate, self.boundary)
            self.assertEqual(ctx.exception.reason, CONTAIN_SYMLINK)

    def test_a_symlink_a_later_parent_step_cancels_is_still_refused(self) -> None:
        (self.boundary / "link").symlink_to(self.outside, target_is_directory=True)
        with self.assertRaises(ContainmentError) as ctx:
            contain("link/../concepts/a.md", self.boundary)
        self.assertEqual(ctx.exception.reason, CONTAIN_SYMLINK)

    def test_base_may_differ_from_the_boundary(self) -> None:
        # A link resolved from a wiki outside the root that lands inside the root passes;
        # the same link from a base inside the boundary that leaves it does not.
        (self.outside / "kb").mkdir()
        real = contain("../../wiki/concepts/a.md", self.boundary, base=self.outside / "kb")
        self.assertEqual(real, (self.boundary / "concepts" / "a.md").resolve())
        with self.assertRaises(ContainmentError):
            contain("../../outside/secret.md", self.boundary, base=self.boundary / "concepts")

    def test_a_symlink_above_the_boundary_is_not_a_traversal(self) -> None:
        alias = Path(self._tmp.name) / "alias"
        alias.symlink_to(self.boundary, target_is_directory=True)
        self.assertEqual(contain("concepts/a.md", alias), (self.boundary / "concepts" / "a.md").resolve())


if __name__ == "__main__":
    unittest.main()
