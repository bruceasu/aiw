# AGENTS.md

## Purpose
This is the default local rule file for Python subtrees.
Use it when the task is mostly Python or the current directory contains Python markers.

## Inspect First
- `pyproject.toml`, `requirements*.txt`, or environment files
- the nearest package or app entrypoints
- tests near the touched code
- config or settings modules

## Detect The Python Domain
- Service or API markers:
  `fastapi`, `django`, `flask`, `pydantic`, `app/`, `src/`, `tests/`
  - also load `.agents/prompts/domains/python-service.md`
- CLI or tool markers:
  `typer`, `click`, `argparse`, `__main__.py`, `scripts/`
  - also load `.agents/prompts/domains/python-cli.md`

Use one domain prompt by default.
Load both only when the task truly spans both service and CLI code.

## Keep Stable
- existing typing style
- request, response, and validation behavior
- config and environment loading patterns
- packaging and entrypoint conventions

## High-Risk Python Areas
- dependency changes
- async, multiprocessing, or task-queue behavior
- auth, schema, or migration changes
- runtime or deployment config

## Validation Options
Review the diff and run relevant local tests. After implementation, check compilation as follows:
prefer `scripts/compile*` or root `compile*`, otherwise use the narrowest
language-level compiler command without retaining a final distributable
artifact. Do not run `scripts/verify.sh`, formatters, linters, type checks,
`build*` scripts, or final-artifact builds.

Example local test commands:
- `pytest tests/test_name.py`

Expand local test coverage as needed. Ask before other repository-wide commands.

## Escalation
If a deeper subtree has its own `AGENTS.md`, prefer that local file.
