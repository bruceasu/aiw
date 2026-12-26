package codeindex

import (
	"os"
	"os/exec"
	"path/filepath"
	"testing"
)

func TestBundledIndexCommands(t *testing.T) {
	python, err := exec.LookPath("python")
	if err != nil {
		python, err = exec.LookPath("python3")
	}
	if err != nil {
		t.Skip("Python interpreter is unavailable")
	}
	root := t.TempDir()
	t.Setenv("AIW_PYTHON", python)
	t.Setenv("HOME", root)
	t.Setenv("USERPROFILE", root)
	repo := filepath.Join(root, "fixture")
	if err := os.Mkdir(repo, 0700); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(repo, "hello.go"), []byte("package sample\nfunc Hello() {}\n"), 0600); err != nil {
		t.Fatal(err)
	}
	if code, err := Run("ai-gen-index", []string{"--help"}); code != 0 || err != nil {
		t.Fatalf("embedded generator help: exit %d, %v", code, err)
	}
	if code, err := Run("ai-code-index", []string{"scan", repo, "--run-generator", "--symbols", "builtin"}); code != 0 || err != nil {
		t.Fatalf("embedded indexer scan: exit %d, %v", code, err)
	}
	for _, path := range []string{
		filepath.Join(repo, ".ai", "symbols.jsonl"),
		filepath.Join(root, ".ai-code-index", "db.sqlite"),
	} {
		if info, err := os.Stat(path); err != nil || info.Size() == 0 {
			t.Fatalf("missing or empty output %s: %v", path, err)
		}
	}
}
