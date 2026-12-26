"""Offline coverage of the source plugins and their shared index format."""

import json
import os
from pathlib import Path
import platform
import runpy
import sqlite3
import subprocess
import sys
from contextlib import closing
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch


SRC = Path(__file__).resolve().parents[1] / "src"
GENERATOR = SRC / "internal/commands/codeindex/generate-ai-index"
INDEXER = SRC / "internal/commands/codeindex/ai-code-index"
NATIVE = (platform.system() in {"Windows", "Linux"}
          and platform.machine().lower() in {"amd64", "x86_64"})


class CodeIndexTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        # Ignored ancestors must not hide the selected root.
        self.repo = self.home / "build" / "demo"
        self.repo.mkdir(parents=True)
        self.index = self.repo / ".ai"
        self.store = self.home / ".ai-code-index"

    def cli(self, script, *args, success=True):
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                   PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
        result = subprocess.run([sys.executable, "-B", script, *args], cwd=self.home, env=env,
                                capture_output=True, encoding="utf-8", errors="replace")
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result

    def titles(self):
        with closing(sqlite3.connect(self.store / "db.sqlite")) as db:
            return {row[0] for row in db.execute("SELECT title FROM records WHERE source='symbols'")}

    def test_import_rejects_missing_or_corrupt_snapshot_before_replacing_records(self):
        self.index.mkdir()
        symbols = self.index / "symbols.jsonl"
        files = self.index / "files.jsonl"
        symbols.write_bytes(b'{"file":"a.ts","owner":"First","name":"save"}\n')
        (self.index / "apis.jsonl").touch()
        self.cli(INDEXER, "scan", self.repo, success=False)
        self.assertFalse((self.store / "repos.json").exists())
        files.touch()
        self.cli(INDEXER, "scan", self.repo)
        self.assertEqual(self.titles(), {"First#save"})
        symbols.write_bytes(b'{"file":"b.ts","name":"other"}\n')
        files.unlink()
        self.assertIn("files.jsonl", self.cli(INDEXER, "update", success=False).stderr)
        self.assertEqual(self.titles(), {"First#save"})
        for invalid in [b"{", b"[]", b"{}", b"\xff", b"", b'{"file":"x","line_count":-1}']:
            with self.subTest(invalid=invalid):
                files.write_bytes(b'{"file":"a.ts"}\n' + invalid + b"\n")
                error = self.cli(INDEXER, "scan", self.repo, success=False).stderr
                self.assertIn("files.jsonl:2", error)
                self.assertEqual(self.titles(), {"First#save"})
        files.write_bytes(b"")
        symbols.write_bytes(b"")
        self.cli(INDEXER, "update")
        self.assertEqual(self.titles(), set())

    def test_update_continues_after_missing_repo_and_reports_failure(self):
        missing = self.home / "removed"
        self.cli(GENERATOR, "--root", missing, success=False)
        self.assertFalse(missing.exists())
        self.cli(INDEXER, "repo", "add", missing)
        self.cli(INDEXER, "repo", "add", self.repo)
        (self.repo / "main.py").write_text("\n\ndef save():\n    pass\n", encoding="utf-8")
        (self.repo / "build").mkdir()
        (self.repo / "build/ignored.py").write_text("def skip(): pass\n", encoding="utf-8")
        result = self.cli(INDEXER, "update", "--run-generator", "--symbols", "builtin", success=False)
        self.assertIn("removed", result.stderr)
        self.assertEqual(self.titles(), {"save()"})
        symbol = json.loads((self.index / "symbols.jsonl").read_text(encoding="utf-8"))
        self.assertEqual(symbol["line_start"], 3)

    def test_empty_ctags_result_and_unhandled_file_are_distinct(self):
        generator = runpy.run_path(str(SRC / "internal/commands/codeindex/generate-ai-index"))
        selected = {}
        for name in ("empty.py", "fallback.py"):
            path = self.repo / name
            path.write_text(f"def {path.stem}(): pass\n", encoding="utf-8")
            selected[path] = name
        tag = {"_type": "tag", "path": str(self.repo / "empty.py"), "kind": "file"}
        parse = generator["parse_ctags_output"]
        parsed = parse([json.dumps(tag).encode()], selected)
        build = generator["build_index"]
        with patch.dict(build.__globals__, read_ctags=lambda *a, **kw: parsed):
            self.assertEqual([s.name for s in build(self.repo).symbols], ["fallback"])
        tag.update(kind="function", name="empty", line=1)
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            parse([json.dumps(tag).encode()], selected)
        tag["line"] = False
        with self.assertRaisesRegex(ValueError, "Invalid"):
            parse([json.dumps(tag).encode()], selected)

    def test_unavailable_backend_and_explicit_modes(self):
        generator = runpy.run_path(str(SRC / "internal/commands/codeindex/generate-ai-index"))
        (self.repo / "fallback.py").write_text("class Example:\n    pass\n", encoding="utf-8")
        build = generator["build_index"]
        unavailable = Mock(side_effect=generator["CtagsUnavailable"]("unavailable"))
        with patch.dict(build.__globals__, read_ctags=unavailable):
            self.assertEqual(build(self.repo, symbols="builtin").symbols[0].name, "Example")
            unavailable.assert_not_called()
            self.assertEqual(build(self.repo).symbols[0].name, "Example")
            with self.assertRaisesRegex(SystemExit, "unavailable"):
                build(self.repo, symbols="ctags")

    def test_sqlite_insert_failure_rolls_back_previous_records(self):
        self.index.mkdir()
        (self.index / "files.jsonl").touch()
        (self.index / "apis.jsonl").touch()
        symbols = self.index / "symbols.jsonl"
        symbols.write_bytes(b'{"file":"a.py","name":"before"}\n')
        self.cli(INDEXER, "scan", self.repo)
        with closing(sqlite3.connect(self.store / "db.sqlite")) as db:
            db.execute("CREATE TRIGGER reject_update BEFORE INSERT ON records "
                       "BEGIN SELECT RAISE(ABORT, 'rejected'); END")
            db.commit()
        symbols.write_bytes(b'{"file":"b.py","name":"after"}\n')
        self.assertIn("rejected", self.cli(INDEXER, "update", success=False).stderr)
        self.assertEqual(self.titles(), {"before"})

    def test_registration_and_commit_failures_preserve_previous_records(self):
        self.index.mkdir()
        (self.index / "files.jsonl").touch()
        (self.index / "apis.jsonl").touch()
        symbols = self.index / "symbols.jsonl"
        symbols.write_bytes(b'{"file":"old.py","name":"before"}\n')
        self.cli(INDEXER, "scan", self.repo)
        # An unregistered path can still have old search results.
        registry = self.store / "repos.json"
        previous = [{"name": "other", "path": str(self.home / "other")}]
        registry.write_text(json.dumps(previous), encoding="utf-8")
        db_path = self.store / "db.sqlite"
        scan = runpy.run_path(str(SRC / "internal/commands/codeindex/ai-code-index"))["scan_repo"]
        with patch.dict(scan.__globals__, APP_DIR=self.store, REPOS_JSON=registry, DB_PATH=db_path):
            for replacement in (b"", b'{"file":"new.py","name":"after"}\n'):
                symbols.write_bytes(replacement)
                with patch.object(Path, "replace", side_effect=OSError("registry failed")):
                    with self.assertRaisesRegex(OSError, "registry failed"):
                        scan(str(self.repo))
                self.assertEqual(self.titles(), {"before"})
                self.assertEqual(json.loads(registry.read_text(encoding="utf-8")), previous)

            # A deferred constraint fails only when SQLite commits, after registration.
            db = sqlite3.connect(db_path)
            self.addCleanup(db.close)
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("CREATE TABLE pinned(id INTEGER REFERENCES records(id) "
                       "DEFERRABLE INITIALLY DEFERRED)")
            db.execute("INSERT INTO pinned SELECT id FROM records")
            db.commit()
            with patch.dict(scan.__globals__, open_db=lambda: db):
                with self.assertRaises(sqlite3.IntegrityError):
                    scan(str(self.repo))
            self.assertEqual(self.titles(), {"before"})
            self.assertEqual(json.loads(registry.read_text(encoding="utf-8")), previous)

        registry.write_bytes(b"{")
        self.assertIn("repos.json", self.cli(INDEXER, "scan", self.repo, success=False).stderr)
        self.assertEqual(registry.read_bytes(), b"{")
        self.assertEqual(self.titles(), {"before"})

    @unittest.skipUnless(NATIVE, "bundled Ctags requires Windows or Linux x64")
    def test_bundled_ctags_preserves_scopes_and_definitions(self):
        (self.repo / "types.ts").write_text(
            "export class First {\n  save() {}\n}\nexport class Second {\n  save() {}\n}\n"
            "export const load = (n: number) => n;\nexport const limit = 10;\n", encoding="utf-8")
        (self.repo / "store.go").write_text(
            "package demo\ntype Store interface {\n Save() error\n}\ntype Alias = Store\n",
            encoding="utf-8")
        (self.repo / "Api.java").write_text(
            '@RestController\npublic class Api {\n @GetMapping("/health")\n'
            ' public void health() {}\n}\n', encoding="utf-8")
        (self.repo / "panel.tsx").write_text(
            "export class Panel {\n render() { return <div />; }\n}\n", encoding="utf-8")
        (self.repo / "service.py").write_text(
            "class Service:\n    def send(self): pass\n", encoding="utf-8")
        (self.repo / "empty.py").touch()
        self.cli(INDEXER, "scan", self.repo, "--run-generator", "--symbols", "ctags")
        titles = self.titles()
        self.assertIn("First#save", titles)
        self.assertIn("Second#save", titles)
        self.assertIn("load", titles)
        self.assertNotIn("limit", titles)
        self.assertIn("Panel#render", titles)
        self.assertTrue(any(title.startswith("Service#send") for title in titles))
        rows = [json.loads(line) for line in
                (self.index / "symbols.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertTrue(any(r["name"] == "Alias" and r["type"] == "type" for r in rows))
        self.assertTrue(any(r["name"] == "Save" and r["owner"].endswith("Store")
                            and r["line_start"] == 3 for r in rows))
        self.assertTrue(any(r["name"] == "Api" and r["kind"] == "Controller" for r in rows))
        route = json.loads((self.index / "apis.jsonl").read_text(encoding="utf-8"))
        self.assertEqual((route["path"], route["handler"]), ("/health", "Api#health"))
