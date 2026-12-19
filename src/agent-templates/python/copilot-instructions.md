# .github/copilot-instructions-for-python.md

Read `AGENTS.md` first, then `python/AGENTS.md`.

## Python Routing
- service or API markers:
  `fastapi`, `django`, `flask`, `pydantic`, `app/`, `tests/`
  - also load `.agents/prompts/domains/python-service.md`
- CLI or tool markers:
  `typer`, `click`, `argparse`, `__main__.py`
  - also load `.agents/prompts/domains/python-cli.md`
- bugfix, feature, review, debugging, test, docs, or risky work:
  also load the matching file in `.agents/prompts/task-modes/`

## Defaults
- inspect local tests, schemas, and config first
- keep typing and config patterns consistent
- keep framework glue thin
- use static review by default
- do not run formatters, linters, type checks, builds, verification
  scripts, external runtime network calls, or permission probes without project
  authorization
- public web research and project library dependency downloads follow
  `.agents/prompts/core/validation.md`

Local tests may be added, updated and run without approval under the shared validation policy.
