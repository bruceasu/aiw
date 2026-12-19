# Validation

## Default

Review the change and select relevant tests.

- inspect the final diff;
- trace changed types, config, contracts, and call paths;
- check docs and prompt consistency.

After code changes, check compilation where applicable. Inspect scripts/compile*
or root compile* before use. Otherwise use a scoped compiler command.
Avoid final distributable artifacts and restricted side effects.
Skip compilation for documentation-only changes. Report unavailable checks.
Respect stricter local rules.

Packaging, formatters, linters, standalone type checks, standalone vet,
verification scripts and automated review require authorization.
Permission probes and privilege escalation require explicit permission.

## Tests

Create, change and run relevant local tests without asking. This includes
unit tests, isolated integration and end-to-end tests, full local suites,
coverage and TDD cycles. Start focused and expand as needed. Normal test
compilation, test runners, local fixtures and disposable services are allowed.
Respect explicit requests for analysis or test cases only.

## Authorization

Check side effects before running unfamiliar scripts. Obtain authorization
for external service calls, shared data changes, destructive operations,
privileged access or unrelated restricted actions bundled with tests.
Use isolated alternatives when practical. Optional fd-test and legacy Planner
workflows retain their own approval rules when explicitly selected.

## Scope

Keep checks relevant to the changed behavior. Ask before expanding beyond
the authorized scope. Investigate failures before retrying. Report unresolved
failures and continue independent work.

## Network And Permissions

- Read-only searches of public web pages and documentation are allowed when
  relevant to the task. Keep queries limited to the question and non-sensitive
  context; do not send local file contents or secrets unless the user explicitly
  asks to share them.
- When needed for the task, use the project's package manager to resolve or
  download project library dependencies, including normal dependency install
  and build hooks. Examples include Maven, pip, uv, and npm. Keep installation
  scoped to the project and respect its declared versions and lockfiles.
- Installing or downloading a standalone executable, CLI, compiler, browser,
  or other tool remains gated on explicit user authorization, even if a package
  manager or install hook would fetch it.
- External network access by the program or test being run, including requests to
  external APIs/services, transmitting local or user data, and remote side
  effects, remains off by default and follows the authorization rules above.
- Do not probe permissions with a command expected to fail.
- Ask for permission only when it is essential to the requested outcome.
- Explain the exact action, scope, expected cost, and risk before asking.

## Evidence

- Report exact commands run and their result.
- Report tests, builds, or checks intentionally not run.
- Say what remains unverified and why.
- Never imply runtime success from static review alone.
