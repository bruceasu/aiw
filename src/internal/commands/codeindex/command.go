package codeindex

import (
	"embed"
	"fmt"
	"os"
	"path/filepath"
	"runtime"

	"aiw/internal/plugin"
)

//go:embed ai-code-index generate-ai-index third_party/universal-ctags/linux-amd64/ctags third_party/universal-ctags/windows-amd64/ctags.exe
var bundled embed.FS

func Run(command string, args []string) (int, error) {
	directory, err := os.MkdirTemp("", "aiw-code-index-")
	if err != nil {
		return 0, fmt.Errorf("create code index runtime directory: %w", err)
	}
	defer os.RemoveAll(directory)

	files := []string{"ai-code-index", "generate-ai-index"}
	if runtime.GOARCH == "amd64" {
		switch runtime.GOOS {
		case "linux":
			files = append(files, "third_party/universal-ctags/linux-amd64/ctags")
		case "windows":
			files = append(files, "third_party/universal-ctags/windows-amd64/ctags.exe")
		}
	}
	for _, name := range files {
		data, err := bundled.ReadFile(name)
		if err != nil {
			return 0, fmt.Errorf("read bundled %s: %w", name, err)
		}
		destination := filepath.Join(directory, filepath.FromSlash(name))
		if err := os.MkdirAll(filepath.Dir(destination), 0700); err != nil {
			return 0, fmt.Errorf("prepare bundled %s: %w", name, err)
		}
		if err := os.WriteFile(destination, data, 0700); err != nil {
			return 0, fmt.Errorf("write bundled %s: %w", name, err)
		}
	}
	entrypoint := "ai-code-index"
	if command == "ai-gen-index" {
		entrypoint = "generate-ai-index"
	}
	return plugin.ExecPluginWithStartup(filepath.Join(directory, entrypoint), plugin.StartupPython, args, nil)
}
