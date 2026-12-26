package main

import (
	"fmt"
	"os"
	"strings"

	aiprovidercmd "aiw/internal/commands/aiprovider"
	askcmd "aiw/internal/commands/ask"
	assistcmd "aiw/internal/commands/assist"
	authcmd "aiw/internal/commands/auth"
	"aiw/internal/commands/codeindex"
	completioncmd "aiw/internal/commands/completion"
	help "aiw/internal/commands/help"
	initcmd "aiw/internal/commands/initcmd"
	"aiw/internal/commands/saycmd"
	"aiw/internal/util/env"
	"aiw/internal/version"

	plug "aiw/internal/plugin"
)

func main() {
	if err := env.LoadExecutableDefaults(); err != nil {
		fmt.Fprintln(os.Stderr, "error:", err)
		os.Exit(1)
	}
	if len(os.Args) < 2 {
		help.Dispatch(nil)
		return
	}
	command, args := os.Args[1], os.Args[2:]
	var err error
	var exitCode int
	switch command {
	case "-h", "--help":
		err = help.Dispatch(nil)
	case "-v", "--version", "version":
		fmt.Println("aiw " + version.Label())
	case "help":
		err = help.Dispatch(args)
	case "init":
		err = initcmd.Dispatch(args)
	case "auth":
		err = authcmd.Dispatch(args)
	case "completion":
		err = completioncmd.Dispatch(args)
	case "ask":
		err = askcmd.Dispatch(args)
	case "say":
		err = saycmd.Run(args, os.Stdin, os.Stdout)
	case "ai-gen-index", "ai-code-index":
		exitCode, err = codeindex.Run(command, args)
	case "__aiw_ai_provider":
		if len(args) != 0 {
			err = fmt.Errorf("internal AIW Provider bridge does not accept arguments")
		} else {
			err = aiprovidercmd.Dispatch()
		}
	case "research", "prototype", "edit-article", "teach":
		err = assistcmd.Dispatch(command, args)
	case "plugin", "skills":
		err = fmt.Errorf("command %s was removed; use aiw pkg entries or aiw pkg skill", command)
	default:
		pluginName := command
		switch command {
		case "issue":
			pluginName = "req"
		case "update":
			pluginName = "pkg"
			args = append([]string{"update"}, args...)
		}
		exitCode, err = dispatchPlugin(pluginName, args)
		// Direct plugin failures show root help. Aliases report the error alone.
		if err != nil && pluginName == command {
			fmt.Println(err)
			help.Dispatch(nil)
		}
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, "error:", err)
		os.Exit(1)
	}
	if exitCode != 0 {
		os.Exit(exitCode)
	}
}

func dispatchPlugin(pluginName string, args []string) (int, error) {
	plugin, err := plug.DiscoverPluginInfo(pluginName)
	if err != nil {
		return 0, fmt.Errorf("plugin discovery error: %w", err)
	}
	env := plug.InvocationEnvironment(pluginName, plugin.Path, strings.Join(append([]string{pluginName}, args...), " "))
	code, err := plug.ExecPluginWithStartup(plugin.Path, plugin.Startup, args, env)
	if err != nil {
		return 0, fmt.Errorf("plugin execution error: %w", err)
	}
	return code, nil
}
