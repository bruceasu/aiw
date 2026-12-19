# Prompt Library

This directory stores small reusable prompt files for coding agents.

## Design Goals
- keep root files short
- keep expert rules small and focused
- avoid duplicated or conflicting rules
- support automatic routing first
- keep manual override easy

## Normal Load Set
For most tasks, load:
1. root entry files
2. nearest local `AGENTS.md`
3. the three core files named in root AGENTS.md
4. zero or one repo-type prompt
5. zero or one domain prompt
6. zero or one task-mode prompt

Load relevant language rules for each affected module. Use core/context-loading.md only as a routing reference.

## Priority
When rules overlap, prefer:
`project-local > domain > language > repo-type > root`

## Best Practices
- keep each file about one concern
- say when a file should be loaded
- say what must stay stable
- say how to validate
- remove stale rules when the codebase changes

## Manual Override
If auto-detection is wrong, explicitly name the prompt file you want to use.
