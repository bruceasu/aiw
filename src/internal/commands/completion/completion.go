package completion

import (
	"fmt"
	"strings"
)

var rootCommands = []string{
	"init", "ask", "say", "ai-gen-index", "ai-code-index", "auth", "research", "prototype", "edit-article", "teach", "completion", "help", "version", "issue", "req", "update", "fd", "git",
}

var fdOutcomes = []string{"Complete", "Deferred", "Closed"}

var fdIDCommands = []string{
	"show", "show-report", "show-review", "emit", "claim", "resume", "request-review", "refresh-worker", "recover-worker",
	"cancel-event", "set-status", "force-emit", "refresh-tester", "reopen", "close",
}

var worktreeCommands = []string{
	"add", "status", "commit", "sync", "cherry-pick", "delete", "local-merge", "list",
}

func Dispatch(args []string) error {
	if len(args) != 1 {
		return fmt.Errorf("usage: aiw completion <powershell|bash|zsh|fish>")
	}
	var script string
	switch strings.ToLower(args[0]) {
	case "powershell", "pwsh":
		script = powerShellScript()
	case "bash":
		script = bashScript()
	case "zsh":
		script = zshScript()
	case "fish":
		script = fishScript()
	default:
		return fmt.Errorf("unsupported completion shell: %s", args[0])
	}
	fmt.Print(script)
	return nil
}

func quoted(values []string) string {
	parts := make([]string, len(values))
	for i, value := range values {
		parts[i] = fmt.Sprintf("'%s'", value)
	}
	return strings.Join(parts, ", ")
}

func spaceSeparated(values []string) string {
	return strings.Join(values, " ")
}

func render(template string, format func([]string) string) string {
	return strings.NewReplacer(
		"__ROOT_COMMANDS__", format(rootCommands),
		"__FD_COMMANDS__", format(append([]string{"new", "list"}, fdIDCommands...)),
		"__FD_OUTCOMES__", format(fdOutcomes),
		"__FD_ID_COMMANDS__", format(fdIDCommands),
		"__WORKTREE_COMMANDS__", format(worktreeCommands),
	).Replace(template)
}

func powerShellScript() string {
	const script = `Register-ArgumentCompleter -CommandName aiw, aiw.exe -ScriptBlock {
    param($wordToComplete, $commandAst, $cursorPosition)
    $aiwArgs = @($commandAst.CommandElements | Select-Object -Skip 1 | ForEach-Object { $_.Value })
    if ($wordToComplete -and $aiwArgs.Count -gt 0) {
        if ($aiwArgs.Count -eq 1) { $aiwArgs = @() }
        else { $aiwArgs = @($aiwArgs[0..($aiwArgs.Count - 2)]) }
    }
    $rootCommands = @(__ROOT_COMMANDS__)
    $fdCommands = @(__FD_COMMANDS__)
    $fdOutcomes = @(__FD_OUTCOMES__)
    $fdIdCommands = @(__FD_ID_COMMANDS__)
    $worktreeCommands = @(__WORKTREE_COMMANDS__)
    $candidates = @()

    if ($aiwArgs.Count -eq 0) { $candidates = $rootCommands }
    elseif ($aiwArgs[0] -eq "fd") {
        if ($aiwArgs.Count -eq 1) { $candidates = $fdCommands }
        elseif ($aiwArgs[1] -in $fdIdCommands) {
            if ($aiwArgs.Count -eq 2) {
                $fdIds = foreach ($folder in @("docs/features", "docs/features/archive")) {
                    if (Test-Path -LiteralPath $folder) {
                        $fdFolders = @($folder) + @(Get-ChildItem -LiteralPath $folder -Directory -Filter "FD-*" | ForEach-Object { $_.FullName })
                        foreach ($fdFolder in $fdFolders) {
                            Get-ChildItem -LiteralPath $fdFolder -Filter "FD-*.md" -File |
                                ForEach-Object { if ($_.BaseName -match "^(FD-\d+)_[A-Z0-9_]+$") { $Matches[1] } }
                        }
                    }
                }
                $candidates = @($fdIds | Sort-Object -Unique)
            }
            elseif ($aiwArgs[1] -eq "close" -and $aiwArgs.Count -eq 3) { $candidates = $fdOutcomes }
        }
    }
    elseif ($aiwArgs[0] -eq "git") {
        if ($aiwArgs.Count -eq 1) { $candidates = @("wt") }
        elseif ($aiwArgs.Count -eq 2 -and $aiwArgs[1] -eq "wt") { $candidates = $worktreeCommands }
    }

    $candidates | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
        [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
    }
}
`
	return render(script, quoted)
}

func bashScript() string {
	const script = `_aiw_fd_ids() {
    local path base id
    for path in docs/features/FD-*.md docs/features/FD-*/FD-*.md docs/features/archive/FD-*.md docs/features/archive/FD-*/FD-*.md; do
        [[ -f "$path" ]] || continue
        base=${path##*/}
        base=${base%.md}
        id=${base%%_*}
        [[ "$id" =~ ^FD-[0-9]+$ ]] && printf '%s\n' "$id"
    done
}

_aiw_complete() {
    local cur="${COMP_WORDS[COMP_CWORD]}"
    local id
    local -a args candidates fd_ids
    local -a fd_id_commands=(__FD_ID_COMMANDS__)
    args=("${COMP_WORDS[@]:1:COMP_CWORD-1}")

    if (( ${#args[@]} == 0 )); then candidates=(__ROOT_COMMANDS__)
    elif [[ "${args[0]}" == fd ]]; then
        if (( ${#args[@]} == 1 )); then candidates=(__FD_COMMANDS__)
        elif [[ " ${fd_id_commands[*]} " == *" ${args[1]} "* ]]; then
            if (( ${#args[@]} == 2 )); then
                while IFS= read -r id; do fd_ids+=("$id"); done < <(_aiw_fd_ids)
                candidates=("${fd_ids[@]}")
            elif [[ "${args[1]}" == close ]] && (( ${#args[@]} == 3 )); then candidates=(__FD_OUTCOMES__)
            fi
        fi
    elif [[ "${args[0]}" == git ]]; then
        if (( ${#args[@]} == 1 )); then candidates=(wt)
        elif (( ${#args[@]} == 2 )) && [[ "${args[1]}" == wt ]]; then candidates=(__WORKTREE_COMMANDS__)
        fi
    fi

    COMPREPLY=($(compgen -W "${candidates[*]}" -- "$cur"))
}
complete -F _aiw_complete aiw
`
	return render(script, spaceSeparated)
}

func zshScript() string {
	const script = `#compdef aiw
_aiw_fd_ids() {
    local path base
    for path in docs/features/FD-*.md(N) docs/features/FD-*/FD-*.md(N) docs/features/archive/FD-*.md(N) docs/features/archive/FD-*/FD-*.md(N); do
        base=${path:t:r}
        print -r -- ${base%%_*}
    done
}

_aiw_complete() {
    if (( CURRENT == 2 )); then
        compadd -- __ROOT_COMMANDS__
    elif [[ $words[2] == fd ]] && (( CURRENT == 3 )); then
        compadd -- __FD_COMMANDS__
    elif [[ $words[2] == fd && " __FD_ID_COMMANDS__ " == *" $words[3] "* ]] && (( CURRENT == 4 )); then
        local -a fd_ids
        fd_ids=(${(f)"$(_aiw_fd_ids)"})
        compadd -- "${fd_ids[@]}"
    elif [[ $words[2] == fd && $words[3] == close ]] && (( CURRENT == 5 )); then
        compadd -- __FD_OUTCOMES__
    elif [[ $words[2] == git ]] && (( CURRENT == 3 )); then
        compadd -- wt
    elif [[ $words[2] == git && $words[3] == wt ]] && (( CURRENT == 4 )); then
        compadd -- __WORKTREE_COMMANDS__
    fi
}
compdef _aiw_complete aiw
`
	return render(script, spaceSeparated)
}

func fishScript() string {
	const script = `function __aiw_fd_ids
    for file in docs/features/FD-*.md docs/features/FD-*/FD-*.md docs/features/archive/FD-*.md docs/features/archive/FD-*/FD-*.md
        if test -f "$file"
            set base (basename "$file" .md)
            string match -r '^FD-[0-9]+' "$base"
        end
    end
end

function __aiw_fd_command_position
    set tokens (commandline -opc)
    test (count $tokens) -eq 2; and test "$tokens[2]" = fd
end

function __aiw_fd_id_position
    set tokens (commandline -opc)
    if test (count $tokens) -eq 3; and test "$tokens[2]" = fd
        contains -- "$tokens[3]" __FD_ID_COMMANDS__
    end
end

function __aiw_fd_outcome_position
    set tokens (commandline -opc)
    test (count $tokens) -eq 4; and test "$tokens[2]" = fd; and test "$tokens[3]" = close
end

function __aiw_git_wt_position
    set tokens (commandline -opc)
    test (count $tokens) -eq 3; and test "$tokens[2]" = git; and test "$tokens[3]" = wt
end

complete -c aiw -f -n '__fish_use_subcommand' -a '__ROOT_COMMANDS__'
complete -c aiw -f -n '__aiw_fd_command_position' -a '__FD_COMMANDS__'
complete -c aiw -f -n '__aiw_fd_id_position' -a '(__aiw_fd_ids)'
complete -c aiw -f -n '__aiw_fd_outcome_position' -a '__FD_OUTCOMES__'
complete -c aiw -f -n '__fish_seen_subcommand_from git; and test (count (commandline -opc)) -eq 2' -a 'wt'
complete -c aiw -f -n '__aiw_git_wt_position' -a '__WORKTREE_COMMANDS__'
`
	return render(script, spaceSeparated)
}
