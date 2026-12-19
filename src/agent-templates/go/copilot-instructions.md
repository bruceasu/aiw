# .github/copilot-instructions-for-go.md

Read `AGENTS.md` first, then `go/AGENTS.md`.

## Go Routing
- service markers:
  `cmd/server`, `internal/`, handler packages, config packages
  - also load `.agents/prompts/domains/go-service.md`
- CLI markers:
  `cobra`, `urfave/cli`, command trees under `cmd/`
  - also load `.agents/prompts/domains/go-cli.md`
- bugfix, feature, review, debugging, test, docs, or risky work:
  also load the matching file in `.agents/prompts/task-modes/`

## Defaults
- inspect local tests, config, and public contracts first
- respect package boundaries
- keep exported APIs and context flow stable unless the task requires change
- use static review by default
- do not run standalone vet, builds, verification scripts, external runtime network
  calls, or
  permission probes without project authorization
- public web research and project library dependency downloads follow
  `.agents/prompts/core/validation.md`

Local tests may be added, updated and run without approval under the shared validation policy.
