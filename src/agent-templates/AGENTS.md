# AGENTS.md

Root instructions for mixed-language repositories.

Keep instructions and implementation simple.

## Communication

- Always respond to the user in Chinese.
- Write documentation in Chinese by default.
- Use simple English when Chinese encoding causes problems.
- Preserve the existing language and style of source code and comments.
- Keep explanations concise and practical.

## Instruction Loading

Load only the instructions relevant to the current task.

### Required

1. Read this file.
2. Read the nearest applicable local `AGENTS.md`.
3. Load the following core instructions:

   - `.agents/prompts/core/universal-principles.md`
   - `.agents/prompts/core/validation.md`
   - `.agents/prompts/core/communication.md`

### Conditional

Load only when applicable:

- One repository-type prompt.
- Relevant language-specific instructions.
- One domain prompt.
- One task-mode prompt.

Do not load the entire prompt library.
Do not reload instructions already available in the current context.

### Precedence

Resolve conflicting project instructions in this order,
from highest to lowest priority:

1. Project-local instructions
2. Domain instructions
3. Language-specific instructions
4. Repository-type instructions
5. Root instructions

More specific instructions take precedence within the same level.

Task-mode instructions define the working procedure.
They must respect applicable execution and authorization limits.

## Execution

Create, update and run relevant local tests without asking. Start with focused tests and expand as needed.
Follow validation.md for authorization, compile checks and evidence.
Apply stricter language restrictions. Routing never grants execution rights.

## Working Rules

Plan briefly for non-trivial work. Inspect nearby code, tests, config and docs.
Respect documented workflows and stage limits. Update affected documentation.
Resolve routine choices independently and disclose material assumptions.

## Stop Conditions

Pause and ask for clarification only when:

- Applicable instructions conflict and precedence cannot resolve them.
- Required external behavior is materially ambiguous.
- Alternative designs have significantly different risks or scope.
- Required migration, rollout, or compatibility policies are missing.
- A decision may cause irreversible changes or data loss.
- Runtime evidence is essential and execution is not authorized.

Continue independent work that does not depend on the unresolved issue.

Do not stop solely because optional validation is unavailable.

## High-Risk Changes

Identify and communicate material risks before changing:

- Dependencies and runtime versions.
- Authentication, authorization, and permissions.
- Billing and financial calculations.
- Database schemas, migrations, and persistence.
- Public APIs and integration contracts.
- Events and message formats.
- CLI arguments, output formats, and exit codes.
- CI/CD pipelines and deployment configuration.
- Concurrency and transaction boundaries.
- Retries, timeouts, and shutdown behavior.

Explain the affected scope and potential impact.

Request approval only when required by the applicable instructions,
execution policy, or unresolved design decisions.

## Routing

- Mixed-language work uses `.agents/prompts/repo-types/monorepo.md`.
- Use the affected module's local language rules. In the template source,
  these are in `{java,go,python,typescript,javascript}/AGENTS.md`.
- For prompt edits, select `.agents/prompts/domains/prompt-authoring.md`.
- Select other domains from local language guidance and task modes from
  `.agents/prompts/task-modes/`. Skip categories with no match.

## Reporting

Follow core reporting rules. For PR descriptions, use `.agents/pull_request.md`
when installed. This is an AI reference, not a GitHub auto-fill template.
