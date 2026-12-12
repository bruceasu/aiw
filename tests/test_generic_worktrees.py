"""Exercise the Git plugin in isolated local repositories without FD metadata."""

import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


PLUGIN = Path(__file__).resolve().parents[1] / "src/plugins/aiw-git"
COMMANDS = ("save-wt", "delete-wt", "merge-wt", "sync-to-wt")
BRANCH = "feature/login"


class GenericWorktreeTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(prefix="aiw-git-wt-")
        self.addCleanup(temp.cleanup)
        home = Path(temp.name).resolve()
        self.root = home / "repo"
        self.root.mkdir()
        self.linked = home / "login work"
        plugin = home / "plugins/aiw-git"
        plugin.mkdir(parents=True)
        self.entry = plugin / "aiw-git.py"
        for name in ("aiw-git.py", "_worktree_ops.py", "git-new-wt.py", "git-wt.py",
                     *(f"git-{name}.py" for name in COMMANDS)):
            shutil.copyfile(PLUGIN / name, plugin / name)
        hooks = home / "hooks"
        hooks.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(HOME=str(home), USERPROFILE=str(home), PYTHONUTF8="1",
                        PYTHONDONTWRITEBYTECODE="1", GIT_CONFIG_NOSYSTEM="1",
                        GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_COUNT="1",
                        GIT_CONFIG_KEY_0="core.hooksPath", GIT_CONFIG_VALUE_0=str(hooks),
                        GIT_TERMINAL_PROMPT="0", GIT_ALLOW_PROTOCOL="file")
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Local test")
        self.git("config", "user.email", "worktree@example.invalid")
        (self.root / ".gitignore").write_text(".wt/\nfeature/\n*.log\n", encoding="utf-8")
        for name in ("shared.txt", "staged.txt", "old.txt"):
            (self.root / name).write_text("base\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-m", "base")

    def execute(self, *args, cwd=None, fails=False):
        result = subprocess.run(args, cwd=cwd or self.root, env=self.env, capture_output=True,
                                encoding="utf-8", errors="replace", timeout=30)
        self.assertEqual(result.returncode != 0, fails, f"{args}\n{result.stdout}\n{result.stderr}")
        self.assertNotIn("Traceback", result.stderr)
        return result.stderr if fails else result.stdout.rstrip()

    def git(self, *args, cwd=None):
        return self.execute("git", *args, cwd=cwd)

    def cli(self, *args, **kwargs):
        return self.execute(sys.executable, "-B", self.entry, *args, **kwargs)

    def test_dispatch_and_refuse_unsafe_targets(self):
        overview = self.cli("--help")
        for name in COMMANDS:
            self.assertIn(name, overview)
            self.assertIn(f"aiw git {name} <target>", self.cli(name, "--help"))
        self.assertIn("[branch]", self.cli("help", "sync-to-wt"))
        self.assertIn("primary", self.cli("delete-wt", "main", fails=True))
        self.assertIn("no registered", self.cli("merge-wt", "unknown", fails=True))
        self.cli("new-wt", BRANCH, self.linked)
        (self.root / "feature").mkdir()
        self.cli("new-wt", "other", BRANCH)
        self.assertIn("ambiguous", self.cli("delete-wt", BRANCH, fails=True))
        self.assertTrue(self.linked.exists())
        self.assertTrue((self.root / BRANCH).exists())
        self.git("worktree", "add", "-b", "feature/FD-999", "../managed")
        self.assertIn("aiw git wt", self.cli("delete-wt", "../managed", fails=True))
        self.assertIn("FD-999", self.git("worktree", "list"))

    def test_directory_alias_conflicting_with_branch_is_ambiguous(self):
        ops = runpy.run_path(str(PLUGIN / "_worktree_ops.py"))
        tree = ops["Worktree"]
        other = self.root.parent / "other"
        trees = [tree(self.root, "main", "one", False), tree(self.linked, BRANCH, "two", False),
                 tree(other, "other", "three", False)]
        original = Path.resolve

        def resolve_alias(path, *args, **kwargs):
            # Model a symlink or junction without requiring Windows link privileges.
            if path == Path(BRANCH):
                return other
            return original(path, *args, **kwargs)

        with patch.object(Path, "resolve", resolve_alias):
            with self.assertRaisesRegex(ops["WorktreeError"], "ambiguous"):
                ops["resolve_target"](trees, BRANCH)

    def test_index_flags_cannot_hide_local_files_from_cleanup_or_sync(self):
        self.cli("new-wt", BRANCH, self.linked)
        shared = self.linked / "shared.txt"
        for flag in ("assume-unchanged", "skip-worktree"):
            with self.subTest(flag=flag):
                self.git("update-index", f"--{flag}", "shared.txt", cwd=self.linked)
                shared.write_text("local only\n", encoding="utf-8")
                flags = self.git("ls-files", "-v", cwd=self.linked)
                for name in ("delete-wt", "merge-wt", "sync-to-wt"):
                    self.assertIn("cannot verify local contents", self.cli(name, BRANCH, fails=True))
                self.assertEqual(self.git("ls-files", "-v", cwd=self.linked), flags)
                self.assertEqual(shared.read_text(), "local only\n")
                self.git("update-index", f"--no-{flag}", "shared.txt", cwd=self.linked)
                shared.write_text("base\n", encoding="utf-8")

    def test_hidden_primary_edit_blocks_overlapping_delivery(self):
        self.cli("new-wt", BRANCH, self.linked)
        (self.linked / "shared.txt").write_text("incoming\n", encoding="utf-8")
        self.cli("save-wt", BRANCH, "change shared file")
        self.git("update-index", "--assume-unchanged", "shared.txt")
        (self.root / "shared.txt").write_text("hidden edit\n", encoding="utf-8")
        before = self.git("rev-parse", "HEAD")
        self.assertIn("overlaps", self.cli("merge-wt", BRANCH, fails=True))
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertEqual(self.git("ls-files", "-v", "shared.txt"), "h shared.txt")
        self.assertEqual((self.root / "shared.txt").read_text(), "hidden edit\n")
        self.assertTrue(self.linked.is_dir())

    def test_save_sync_and_squash_preserve_primary_index(self):
        (self.root / ".wt").mkdir()
        target = self.root / ".wt/login"
        self.cli("new-wt", BRANCH, ".wt/login")
        (target / "old.txt").unlink()
        (target / "new [item].txt").write_text("login\n", encoding="utf-8")
        self.cli("save-wt", ".wt/login", "login changes")
        self.assertEqual(self.git("log", "-1", "--format=%s", cwd=target), "login changes")
        (self.root / "shared.txt").write_text("upstream\n", encoding="utf-8")
        self.git("commit", "-am", "primary change")
        before = self.git("rev-parse", "HEAD")
        self.cli("sync-to-wt", BRANCH)
        self.assertEqual((target / "shared.txt").read_text(), "upstream\n")
        source = self.git("rev-parse", "HEAD", cwd=target)
        staged = self.root / "staged.txt"
        staged.write_text("staged\n", encoding="utf-8")
        self.git("add", "staged.txt")
        staged.write_text("unstaged\n", encoding="utf-8")
        (self.root / "local.txt").write_text("private\n", encoding="utf-8")
        status = self.git("status", "--porcelain")
        self.cli("merge-wt", BRANCH)
        self.assertEqual(self.git("log", "-1", "--format=%P"), before)
        self.assertIn(f"Worktree-Source: {source}", self.git("log", "-1", "--format=%B"))
        self.assertEqual(self.git("show", "HEAD:staged.txt"), "base")
        self.assertEqual(self.git("show", ":staged.txt"), "staged")
        self.assertEqual(staged.read_text(), "unstaged\n")
        self.assertEqual(self.git("status", "--porcelain"), status)
        self.assertEqual((self.root / "new [item].txt").read_text(), "login\n")
        self.assertFalse((self.root / "old.txt").exists())
        self.assertFalse(target.exists())
        self.assertEqual(self.git("branch", "--list", BRANCH), "")
        self.assertFalse((self.root / ".ai").exists())

    def test_delete_checks_cleanliness_and_ancestry_before_removing_anything(self):
        self.cli("new-wt", BRANCH, self.linked)
        ignored = self.linked / "private.log"
        ignored.touch()
        self.assertIn("clean", self.cli("delete-wt", BRANCH, fails=True))
        self.assertTrue(ignored.exists())
        ignored.unlink()
        (self.linked / "extra.txt").touch()
        self.assertIn("clean", self.cli("sync-to-wt", self.linked, fails=True))
        self.assertIn("clean", self.cli("delete-wt", self.linked, fails=True))
        self.cli("save-wt", BRANCH, "add file")
        self.assertIn("not merged", self.cli("delete-wt", self.linked, fails=True))
        self.assertTrue(self.linked.exists())
        self.git("merge", "--ff-only", BRANCH)
        self.cli("delete-wt", BRANCH)
        self.assertFalse(self.linked.exists())
        self.assertEqual(self.git("branch", "--list", BRANCH), "")

    def test_sync_explicit_local_branch_and_recover_conflicts_in_target(self):
        self.cli("new-wt", BRANCH, self.linked)
        self.git("switch", "-c", "release")
        (self.root / "shared.txt").write_text("release\n", encoding="utf-8")
        self.git("commit", "-am", "release")
        self.git("tag", "only-a-tag")
        self.git("switch", "main")
        self.cli("sync-to-wt", self.linked, "only-a-tag", fails=True)
        self.cli("sync-to-wt", "../login work", "release")
        self.assertEqual((self.linked / "shared.txt").read_text(), "release\n")
        (self.root / "shared.txt").write_text("main change\n", encoding="utf-8")
        self.git("commit", "-am", "main change")
        primary = self.git("rev-parse", "HEAD")
        self.cli("merge-wt", self.linked, fails=True)
        self.assertEqual(self.git("rev-parse", "HEAD"), primary)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertTrue(self.git("ls-files", "-u", cwd=self.linked))
        self.cli("save-wt", BRANCH, "too early", fails=True)
        self.assertTrue(self.git("ls-files", "-u", cwd=self.linked))
        (self.linked / "shared.txt").write_text("resolved\n", encoding="utf-8")
        self.git("add", "shared.txt", cwd=self.linked)
        self.cli("save-wt", ".", "resolve conflict", cwd=self.linked)
        self.cli("merge-wt", self.linked)
        self.assertEqual((self.root / "shared.txt").read_text(), "resolved\n")

    def test_overlapping_primary_edit_and_forged_delivery_keep_worktree(self):
        self.cli("new-wt", BRANCH, self.linked)
        (self.linked / "shared.txt").write_text("linked\n", encoding="utf-8")
        self.cli("save-wt", BRANCH, "linked")
        source = self.git("rev-parse", "HEAD", cwd=self.linked)
        (self.root / "shared.txt").write_text("local\n", encoding="utf-8")
        self.git("add", "shared.txt")
        self.assertIn("overlaps", self.cli("merge-wt", BRANCH, fails=True))
        self.assertEqual(self.git("show", ":shared.txt"), "local")
        self.git("commit", "-m", f"Squash {BRANCH} into main", "-m", f"Worktree-Source: {source}")
        self.assertIn("cannot verify", self.cli("merge-wt", BRANCH, fails=True))
        self.assertTrue(self.linked.exists())
        self.assertEqual(self.git("rev-parse", BRANCH), source)

    def test_verified_prior_squash_only_retries_cleanup(self):
        self.cli("new-wt", BRANCH, self.linked)
        (self.linked / "new.txt").write_text("delivered\n", encoding="utf-8")
        self.cli("save-wt", BRANCH, "add file")
        source = self.git("rev-parse", BRANCH)
        self.git("merge", "--squash", BRANCH)
        self.git("commit", "-m", f"Squash {BRANCH} into main", "-m", f"Worktree-Source: {source}")
        delivered = self.git("rev-parse", "HEAD")
        self.cli("merge-wt", self.linked)
        self.assertEqual(self.git("rev-parse", "HEAD"), delivered)
        self.assertFalse(self.linked.exists())
        self.assertEqual(self.git("branch", "--list", BRANCH), "")
