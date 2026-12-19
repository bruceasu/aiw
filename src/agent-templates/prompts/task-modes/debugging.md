# Debugging

## First
- gather evidence before editing code
- inspect existing failure evidence first
- try to reproduce with local tests and report any gaps
- compare expected behavior with actual behavior

## Investigation
- inspect the nearest failing path first
- prefer small confirming experiments over broad rewrites
- add temporary logging or instrumentation only when needed

## Change
- fix the confirmed cause, not only the visible symptom
- remove temporary debug-only edits unless they are part of the final solution

## Validate
- add a regression test when practical
- run focused local tests as needed
- expand local tests as needed
- report the evidence chain from symptom to fix
