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
EXTENSIONS = ("new", "save", "delete", "merge", "sync", "status", "diff")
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
        for name in ("aiw-git.py", "git-worktree.py", "_worktree_new.py", "_worktree_ops.py", "git-wt.py"):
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

    def wt(self, *args, **kwargs):
        return self.cli("worktree", *args, **kwargs)

    def test_dispatch_and_refuse_unsafe_targets(self):
        self.assertIn("aiw git help worktree", self.cli("--help"))
        self.assertIn("aiw git wt", self.cli("help", "wt"))
        overview = self.cli("help", "worktree")
        for name in EXTENSIONS:
            usage = f"aiw git worktree {name}"
            self.assertIn(usage, overview)
            self.assertIn(usage, self.wt(name, "--help"))
        self.assertIn("[branch]", self.cli("help", "worktree", "sync"))
        self.assertIn("primary", self.wt("delete", "main", fails=True))
        self.assertIn("no registered", self.wt("merge", "unknown", fails=True))
        self.wt("new", BRANCH, self.linked)
        (self.root / "feature").mkdir()
        self.wt("new", "other", BRANCH)
        self.assertIn("ambiguous", self.wt("delete", BRANCH, fails=True))
        self.assertIn("ambiguous", self.wt("status", BRANCH, fails=True))
        self.assertTrue(self.linked.exists())
        self.assertTrue((self.root / BRANCH).exists())
        self.git("worktree", "add", "-b", "feature/FD-999", "../managed")
        self.assertIn("aiw git wt", self.wt("delete", "../managed", fails=True))
        self.assertIn("aiw git wt", self.wt("diff", "../managed", fails=True))
        self.assertIn("FD-999", self.git("worktree", "list"))

    def test_only_exact_extension_names_are_intercepted(self):
        dispatch = runpy.run_path(str(self.entry))["main"]
        native = ("add", "list", "lock", "move", "prune", "remove", "repair", "unlock")
        cases = [("worktree", name, "--help", "save", "--", "path with spaces") for name in native]
        cases += [("worktree",), ("worktree", "--help"), ("worktree", "-h"),
                  ("worktree", "--", "merge"), ("worktree", "future", "-h", "delete"),
                  ("worktree", "stat"), ("worktree", "SAVE"), ("worktree", "help", "new")]
        removed = ("new-wt", "save-wt", "merge-wt", "delete-wt", "sync-to-wt",
                   *(f"wt-{name}" for name in EXTENSIONS))
        for name in removed:
            self.assertFalse((PLUGIN / f"git-{name}.py").exists())
            cases.append((name, "--help"))
        with patch.object(shutil, "which", return_value="git"), patch.object(subprocess, "run") as run:
            run.return_value.returncode = 17
            for args in cases:
                with self.subTest(args=args):
                    run.reset_mock()
                    self.assertEqual(dispatch(list(args)), 17)
                    run.assert_called_once_with(["git", *args])

    def test_native_worktree_preserves_streams_and_exit_status(self):
        self.wt("add", "-b", "save", self.linked)
        self.assertEqual(self.git("branch", "--show-current", cwd=self.linked), "save")
        for args in (("list", "--porcelain", "-z"), ("unknown-worktree-operation",), ("-h",)):
            def result(*prefix):
                proc = subprocess.run([*prefix, "worktree", *args], cwd=self.linked, env=self.env,
                                      capture_output=True, timeout=30)
                return proc.returncode, proc.stdout, proc.stderr

            with self.subTest(args=args):
                self.assertEqual(result(sys.executable, "-B", self.entry), result("git"))
        self.wt("remove", self.linked)
        self.assertFalse(self.linked.exists())
        self.assertEqual(self.git("branch", "--list", "save").strip(), "save")

    def test_status_and_diff_are_read_only_and_separate_commits_from_local_edits(self):
        self.wt("new", BRANCH, self.linked, "--base", "main")
        (self.linked / "login.txt").write_text("submitted\n", encoding="utf-8")
        self.wt("save", BRANCH, "add login")
        (self.root / "shared.txt").write_text("upstream\n", encoding="utf-8")
        self.git("commit", "-am", "primary only")
        (self.linked / "staged.txt").write_text("staged\n", encoding="utf-8")
        self.git("add", "staged.txt", cwd=self.linked)
        (self.linked / "staged.txt").write_text("local after staging\n", encoding="utf-8")
        (self.linked / "extra.txt").touch()
        (self.linked / "private.log").touch()
        self.git("update-index", "--assume-unchanged", "old.txt", cwd=self.linked)
        (self.linked / "old.txt").write_text("hidden\n", encoding="utf-8")

        def snapshot():
            return [(self.git("rev-parse", "HEAD", cwd=path),
                     (Path(self.git("rev-parse", "--absolute-git-dir", cwd=path)) / "index").read_bytes())
                    for path in (self.root, self.linked)]

        before = snapshot()
        status = self.wt("status", BRANCH)
        for line in (f"Branch: {BRANCH}", "Primary: main", "Ahead: 1  Behind: 1",
                     "MM staged.txt", "?? extra.txt", "!! private.log", "Unverified: 1"):
            self.assertIn(line, status)
        self.assertEqual(self.wt("diff", ".", "--name-only", cwd=self.linked), "login.txt")
        self.assertIn("login.txt", self.wt("diff", self.linked, "--stat"))
        self.assertEqual(self.wt("diff", BRANCH), self.git("diff", f"main...{BRANCH}", "--"))
        self.assertIn("aiw git worktree diff", self.wt("diff", BRANCH, "--stat", "--name-only", fails=True))
        self.assertEqual(snapshot(), before)
        self.assertEqual((self.linked / "old.txt").read_text(), "hidden\n")
        self.assertEqual((self.linked / "staged.txt").read_text(), "local after staging\n")
        self.assertFalse((self.root / ".ai").exists())

    def test_new_existing_branch_and_move_changes_keep_safety_stash(self):
        self.git("branch", BRANCH)
        self.wt("new", BRANCH, self.linked, "--existing", "--base", "HEAD", fails=True)
        self.assertFalse(self.linked.exists())
        (self.root / "staged.txt").write_text("moved\n", encoding="utf-8")
        self.git("add", "staged.txt")
        (self.root / "extra.txt").write_text("untracked\n", encoding="utf-8")
        self.wt("new", BRANCH, self.linked, "--existing", "--move-changes")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.git("show", ":staged.txt", cwd=self.linked), "moved")
        self.assertEqual((self.linked / "extra.txt").read_text(), "untracked\n")
        self.assertTrue(self.git("stash", "list"))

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
        self.wt("new", BRANCH, self.linked)
        shared = self.linked / "shared.txt"
        for flag in ("assume-unchanged", "skip-worktree"):
            with self.subTest(flag=flag):
                self.git("update-index", f"--{flag}", "shared.txt", cwd=self.linked)
                shared.write_text("local only\n", encoding="utf-8")
                flags = self.git("ls-files", "-v", cwd=self.linked)
                for name in ("delete", "merge", "sync"):
                    self.assertIn("cannot verify local contents", self.wt(name, BRANCH, fails=True))
                self.assertEqual(self.git("ls-files", "-v", cwd=self.linked), flags)
                self.assertEqual(shared.read_text(), "local only\n")
                self.git("update-index", f"--no-{flag}", "shared.txt", cwd=self.linked)
                shared.write_text("base\n", encoding="utf-8")

    def test_hidden_primary_edit_blocks_overlapping_delivery(self):
        self.wt("new", BRANCH, self.linked)
        (self.linked / "shared.txt").write_text("incoming\n", encoding="utf-8")
        self.wt("save", BRANCH, "change shared file")
        self.git("update-index", "--assume-unchanged", "shared.txt")
        (self.root / "shared.txt").write_text("hidden edit\n", encoding="utf-8")
        before = self.git("rev-parse", "HEAD")
        self.assertIn("overlaps", self.wt("merge", BRANCH, fails=True))
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertEqual(self.git("ls-files", "-v", "shared.txt"), "h shared.txt")
        self.assertEqual((self.root / "shared.txt").read_text(), "hidden edit\n")
        self.assertTrue(self.linked.is_dir())

    def test_save_sync_and_squash_preserve_primary_index(self):
        (self.root / ".wt").mkdir()
        target = self.root / ".wt/login"
        self.wt("new", BRANCH, ".wt/login")
        (target / "old.txt").unlink()
        (target / "new [item].txt").write_text("login\n", encoding="utf-8")
        self.wt("save", ".wt/login", "login changes")
        self.assertEqual(self.git("log", "-1", "--format=%s", cwd=target), "login changes")
        (self.root / "shared.txt").write_text("upstream\n", encoding="utf-8")
        self.git("commit", "-am", "primary change")
        before = self.git("rev-parse", "HEAD")
        self.wt("sync", BRANCH)
        self.assertEqual((target / "shared.txt").read_text(), "upstream\n")
        source = self.git("rev-parse", "HEAD", cwd=target)
        staged = self.root / "staged.txt"
        staged.write_text("staged\n", encoding="utf-8")
        self.git("add", "staged.txt")
        staged.write_text("unstaged\n", encoding="utf-8")
        (self.root / "local.txt").write_text("private\n", encoding="utf-8")
        status = self.git("status", "--porcelain")
        self.wt("merge", BRANCH)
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
        self.wt("new", BRANCH, self.linked)
        ignored = self.linked / "private.log"
        ignored.touch()
        self.assertIn("clean", self.wt("delete", BRANCH, fails=True))
        self.assertTrue(ignored.exists())
        ignored.unlink()
        (self.linked / "extra.txt").touch()
        self.assertIn("clean", self.wt("sync", self.linked, fails=True))
        self.assertIn("clean", self.wt("delete", self.linked, fails=True))
        self.wt("save", BRANCH, "add file")
        self.assertIn("not merged", self.wt("delete", self.linked, fails=True))
        self.assertTrue(self.linked.exists())
        self.git("merge", "--ff-only", BRANCH)
        self.wt("delete", BRANCH)
        self.assertFalse(self.linked.exists())
        self.assertEqual(self.git("branch", "--list", BRANCH), "")

    def test_sync_explicit_local_branch_and_recover_conflicts_in_target(self):
        self.wt("new", BRANCH, self.linked)
        self.git("switch", "-c", "release")
        (self.root / "shared.txt").write_text("release\n", encoding="utf-8")
        self.git("commit", "-am", "release")
        self.git("tag", "only-a-tag")
        self.git("switch", "main")
        self.wt("sync", self.linked, "only-a-tag", fails=True)
        self.wt("sync", "../login work", "release")
        self.assertEqual((self.linked / "shared.txt").read_text(), "release\n")
        (self.root / "shared.txt").write_text("main change\n", encoding="utf-8")
        self.git("commit", "-am", "main change")
        primary = self.git("rev-parse", "HEAD")
        self.wt("merge", self.linked, fails=True)
        self.assertEqual(self.git("rev-parse", "HEAD"), primary)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertTrue(self.git("ls-files", "-u", cwd=self.linked))
        self.wt("save", BRANCH, "too early", fails=True)
        self.assertTrue(self.git("ls-files", "-u", cwd=self.linked))
        (self.linked / "shared.txt").write_text("resolved\n", encoding="utf-8")
        self.git("add", "shared.txt", cwd=self.linked)
        self.wt("save", ".", "resolve conflict", cwd=self.linked)
        self.wt("merge", self.linked)
        self.assertEqual((self.root / "shared.txt").read_text(), "resolved\n")

    def test_overlapping_primary_edit_and_forged_delivery_keep_worktree(self):
        self.wt("new", BRANCH, self.linked)
        (self.linked / "shared.txt").write_text("linked\n", encoding="utf-8")
        self.wt("save", BRANCH, "linked")
        source = self.git("rev-parse", "HEAD", cwd=self.linked)
        (self.root / "shared.txt").write_text("local\n", encoding="utf-8")
        self.git("add", "shared.txt")
        self.assertIn("overlaps", self.wt("merge", BRANCH, fails=True))
        self.assertEqual(self.git("show", ":shared.txt"), "local")
        self.git("commit", "-m", f"Squash {BRANCH} into main", "-m", f"Worktree-Source: {source}")
        self.assertIn("cannot verify", self.wt("merge", BRANCH, fails=True))
        self.assertTrue(self.linked.exists())
        self.assertEqual(self.git("rev-parse", BRANCH), source)

    def test_verified_prior_squash_only_retries_cleanup(self):
        self.wt("new", BRANCH, self.linked)
        (self.linked / "new.txt").write_text("delivered\n", encoding="utf-8")
        self.wt("save", BRANCH, "add file")
        source = self.git("rev-parse", BRANCH)
        self.git("merge", "--squash", BRANCH)
        self.git("commit", "-m", f"Squash {BRANCH} into main", "-m", f"Worktree-Source: {source}")
        delivered = self.git("rev-parse", "HEAD")
        self.wt("merge", self.linked)
        self.assertEqual(self.git("rev-parse", "HEAD"), delivered)
        self.assertFalse(self.linked.exists())
        self.assertEqual(self.git("branch", "--list", BRANCH), "")
