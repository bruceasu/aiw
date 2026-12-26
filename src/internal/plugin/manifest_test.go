package plugin

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestOptionalPluginManifest(t *testing.T) {
	const manifest = `schema = 1
[[plugins]]
name = "sample"
description = "Sample plugin"
entrypoint = "runner.py"
startup = "python"
`
	tests := []struct {
		name     string
		manifest string
		wantFile string
		startup  StartupMode
	}{
		{"absent", "", "aiw-sample.py", StartupAuto},
		{"valid", manifest, "runner.py", StartupPython},
		{"malformed", "schema = [", "", ""},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			base := t.TempDir()
			directory := filepath.Join(base, "sample")
			if err := os.Mkdir(directory, 0755); err != nil {
				t.Fatal(err)
			}
			files := map[string]string{"aiw-sample.py": "", "runner.py": ""}
			if tt.manifest != "" {
				files[manifestFileName] = tt.manifest
			}
			for name, contents := range files {
				if err := os.WriteFile(filepath.Join(directory, name), []byte(contents), 0644); err != nil {
					t.Fatal(err)
				}
			}
			paths := []string{base}
			found, findErr := DiscoverPluginInfoIn(paths, "sample")
			listed, listErr := ListPluginsIn(paths)
			if tt.wantFile == "" {
				for _, err := range []error{findErr, listErr} {
					if err == nil || !strings.Contains(err.Error(), filepath.Join(directory, manifestFileName)) {
						t.Errorf("expected error identifying malformed manifest, got %v", err)
					}
				}
				return
			}
			if findErr != nil || listErr != nil {
				t.Fatalf("discover: %v, list: %v", findErr, listErr)
			}
			if len(listed) != 1 || listed[0] != found {
				t.Fatalf("discovery and listing differ: found %+v, listed %+v", found, listed)
			}
			if filepath.Base(found.Path) != tt.wantFile || found.Startup != tt.startup {
				t.Errorf("expected %s (%s), got %+v", tt.wantFile, tt.startup, found)
			}
		})
	}
}
