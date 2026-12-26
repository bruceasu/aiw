package completion

import (
	"strings"
	"testing"
)

func TestCompletionScripts(t *testing.T) {
	tests := []struct {
		name        string
		script      func() string
		rootLine    string
		wtPosition  string
		outcomeList string
	}{
		{"powershell", powerShellScript, "$rootCommands =", `$aiwArgs.Count -eq 2 -and $aiwArgs[1] -eq "wt"`, "'Complete', 'Deferred', 'Closed'"},
		{"bash", bashScript, "== 0 )); then candidates=", `[[ "${args[1]}" == wt ]]; then candidates=`, "Complete Deferred Closed"},
		{"zsh", zshScript, "compadd -- init ", `$words[2] == git && $words[3] == wt ]] && (( CURRENT == 4 ))`, "Complete Deferred Closed"},
		{"fish", fishScript, "'__fish_use_subcommand' -a", `'__aiw_git_wt_position' -a`, "Complete Deferred Closed"},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			script := tt.script()
			_, root, found := strings.Cut(script, tt.rootLine)
			root, _, _ = strings.Cut(root, "\n")
			for _, command := range strings.FieldsFunc(root, func(r rune) bool {
				return strings.ContainsRune(" ',()", r)
			}) {
				if command == "wt" {
					t.Fatal("wt must not be suggested at the root")
				}
			}
			if !found || !strings.Contains(root, "git") {
				t.Fatalf("missing git root completion: %q", root)
			}
			for _, fragment := range []string{tt.wtPosition, tt.outcomeList, "cherry-pick", "show-report", "recover-worker"} {
				if !strings.Contains(script, fragment) {
					t.Errorf("missing %q in generated completion", fragment)
				}
			}
			if tt.name == "fish" && !strings.Contains(script, `string match -r '^FD-[0-9]+' "$base"`) {
				t.Error("Fish must emit the complete FD ID match")
			}
		})
	}
}
