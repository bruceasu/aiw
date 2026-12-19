# [Common](http://AGENTS.md)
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
Do not load the entire prompt library. Do not reload instructions already available in the current context.

### Precedence
Resolve conflicting project instructions in this order, from highest to lowest priority:

1. Project-local instructions
2. Domain instructions
3. Language-specific instructions
4. Repository-type instructions
5. Root instructions
More specific instructions take precedence within the same level.

Task-mode instructions define the working procedure. They must respect applicable execution and authorization limits.

## Execution
Create, update and run relevant local tests without asking. Start with focused tests and expand as needed. Follow validation.md for authorization, compile checks and evidence. Apply stricter language restrictions. Routing never grants execution rights.

## Working Rules
Plan briefly for non-trivial work. Inspect nearby code, tests, config and docs. Respect documented workflows and stage limits. Update affected documentation. Resolve routine choices independently and disclose material assumptions.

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

Request approval only when required by the applicable instructions, execution policy, or unresolved design decisions.

## Routing
- Mixed-language work uses `.agents/prompts/repo-types/monorepo.md`.
- Use the affected module's local language rules. In the template source,these are in `{java,go,python,typescript,javascript}/AGENTS.md`.
- For prompt edits, select `.agents/prompts/domains/prompt-authoring.md`.
- Select other domains from local language guidance and task modes from`.agents/prompts/task-modes/`. Skip categories with no match.

## Reporting
Follow core reporting rules. For PR descriptions, use `.agents/pull_request.md` when installed. This is an AI reference, not a GitHub auto-fill template.

# FD
Always respond in Chinese. Write document in Easy English if occure encoding problem with Chinese.

## FD Workflow
Before coding, read the selected numbered FD and its Work Items, the approved Issue when present, and relevant stable specs under `openspec/specs/`. Read a linked OpenSpec change only when one exists and affects the work:

- `openspec/changes/<id>/`
The numbered FD is the primary plan for new work. An OpenSpec change is optional.

- Work on one FD at a time.
- Keep changes scoped and reviewable.
- Do not refactor unrelated modules.
- Preserve backward compatibility unless explicitly required.
- Update TODO and Verification before finishing.
- Record unresolved risks or questions with `%%` notes instead of guessing.
- Update stable specs or design notes only when their requirements or decisionschanged.
Select the workspace before writing the FD plan:

- Outside Git, use the current workspace; do not initialize Git or create a worktree.
- Inside Git, use the current workspace by default. Use a worktree only whenthe user explicitly requests one or explicitly selects auto.
- For explicit auto inside Git, planning, implementation, any required review,evidence and archive all run in the FD worktree. Ordinary automaticcontinuation of a full FD request does not itself select auto.
When a worktree is selected, use:

- branch: `feature/<fd-id>`
- worktree: `.wt/<fd-id>`
For a new FD, `aiw fd new "title" --worktree` prepares the worktree before writing the plan. An existing FD uses `aiw git wt add <fd-id>` with its existing plan present in HEAD. Unrelated parent edits do not block creation. Related FD edits require a user choice: scoped commit first or explicit --from-head creation without carrying them. Inspect related code as well as FD documents. Keep all subsequent FD artifacts and scoped commits, including archive, in that worktree; only final tool-managed squash delivery writes to the recorded parent. Verify delivery before cleanup. Preserve explicit no-commit/no-merge limits and never silently run auto in the parent after a worktree error.

A request to implement a numbered FD includes its normal local lifecycle: scoped commits when Git applies, self-checks or required independent review, and Complete archive. For selected worktrees, archive and commit inside the worktree before final squash delivery and verified cleanup. Non-Git work skips Git operations. Continue automatically when the current review and delivery gates pass; no second `auto` request is needed. Explicit planning-only, implementation-only, review-only, partial-item, or no-merge limits take priority. Stop for unresolved blockers, stale review, a dirty FD worktree, unresolved merge conflicts, or failed delivery/cleanup/archive; preserve state and report the gate. Parent edits are allowed during conflict-free delivery when their content and staging are preserved and excluded from the squash. Branch conflicts with a dirty parent require it to be clean before recovery; never auto-stash/reset. For a delivery conflict in the full FD lifecycle, first load `resolving-merge-conflicts` for one bounded attempt at clearly supported resolutions. If any conflict remains uncertain or unsafe, preserve the merge state without abort/reset or partial commit. Follow the shared recovery and fresh-review requirements before retrying delivery. This scope excludes push, release, deployment, tests, builds, and network requests made by programs. Read-only public research and project library dependency resolution follow the Resource Budget below.

New FDs use `Review policy: Self`. Require `Independent` for material public interface, permission/auth, persistence/migration, concurrency or cross-module effects, uncertain impact, or an explicit review request. A handoff does not trigger review. Unmarked historical FDs and legacy Independent Tester FDs retain independent review. Record routine progress, self-checks and blockers in the FD; commit coherent changes rather than every Work Item separately.

## Runtime Authorization
Run a test or executable validation other than compile-only only when:

- the user explicitly asks for it;
- the task is specifically to create or repair tests; or
- runtime evidence is decisive and static analysis cannot answer the question; or
- the FD Planner has recorded approval for that exact Tester command andimplementation revision.
For the third case, pause first and state the exact command, why it is needed, expected duration, scope, and any network or permission risk. Wait for approval. For the Planner case, inspect the invoked test code and side effects first. Approve without human review only when the command is focused, offline, inspectable, and confined to its assigned workspace or temporary files. Escalate commands involving unrelated writes/deletes, secrets, external-service requests, standalone executable downloads, privilege changes, release artifacts, or unknown effects to the human before recording approval. Project library dependency resolution follows the Resource Budget. A Tester handoff alone does not authorize execution.

Even when runtime validation is authorized:

- run one focused command first;
- allow one rerun only after a relevant code or environment change;
- ask before widening to a package, module, repository, integration, or fullbuild scope.
Network access is off by default. Do not probe permissions by intentionally running a command expected to fail. Request permission only when it is essential to the user's requested outcome.

## Working Rules
- For engineering work, read `src/skills/work-management.md`. Use numbered FDs fornew work. Use OpenSpec for stablecapability specs and explicit change requests. Work in the primary workspaceby default.
- Plan first for non-trivial work.
- Inspect the nearest code, tests, config, and docs.
- Expand only when current evidence is insufficient.
- Prefer static analysis and minimal edits.
- Keep interfaces and package boundaries stable.
- Pause before dependency, public API, concurrency, persistence, auth,migration, deployment, or CI changes.
- Git writes require user authorization. A numbered FD implementation requestprovides the scoped local lifecycle authorization above; other Git writesand explicit stage limits retain their existing boundaries.

## Validation And Reporting
Static review is the default validation:

- inspect the final diff;
- trace changed types, config, and call paths;
- check instruction and documentation consistency.
After implementation, run one compile-only check. Prefer `scripts/compile`* or root *`compile`; otherwise use the narrowest language-level compiler command. Do not run `build`* scripts, *`scripts/verify.sh`*, tests, final-artifact builds, formatters, linters, or vet by default.*

*Report:*

- *what changed and why;*
- *static evidence reviewed;*
- *commands actually run;*
- *tests, final-artifact builds, or checks intentionally not run;*
- *remaining risks or optional focused commands the user may authorize.*
*Never claim a runtime result for a command that was not run.*

# [](http://AGENTS.md)[G](http://AGENTS.md)o

## Purpose
This is the default local rule file for Go subtrees. Use it when the task is mostly Go or the current directory contains Go markers.

## Inspect First
- `go.mod` and module layout
- `cmd/` entrypoints, handlers, services, and `internal/` packages
- config packages and tests near the touched code

## Detect The Go Domain
- Service markers:`cmd/server`, `internal/`, handler packages, config packages
  - also load `.agents/prompts/domains/go-service.md`
- CLI markers:`cobra`, `urfave/cli`, command trees under `cmd/`, single-binary tools
  - also load `.agents/prompts/domains/go-cli.md`
Use one domain prompt by default. Load both only when the task truly spans both service and CLI code.

## Keep Stable
- package boundaries and `internal/` ownership
- exported APIs
- `context.Context` flow
- concurrency, retry, and shutdown behavior

## High-Risk Go Areas
- dependency changes
- exported API changes
- context or concurrency changes
- auth, schema, or deployment changes

## Validation Options
Review the diff and run relevant local tests. After implementation, check compilation as follows: prefer `scripts/compile`* or root *`compile`, otherwise run the narrowest applicable `go build` command without retaining a final artifact. Do not run `scripts/verify.sh`, vet, `build*` scripts, or final-artifact builds.

For Go work, use current compile evidence and an independent static review. Add or update Go tests as needed. Run `go test` for affected packages.

Expand local test coverage as needed. Ask before other repository-wide commands.

## Go Cache Isolation
Use the repository compile script, which owns its cache settings. Do not change global Go settings or `GOMODCACHE`.

## Escalation
If a deeper subtree has its own `AGENTS.md`, prefer that local file.