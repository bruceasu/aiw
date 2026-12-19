# Bugfix

## First
- identify the broken behavior
- say how the problem was observed or reproduced
- locate the contract that is failing

## Change
- prefer a small fix close to the root cause
- avoid unrelated cleanup
- avoid speculative rewrites

## Validate
- add or update a regression test when it materially protects the fix
- statically trace the corrected path first
- run a focused local regression test
- expand local tests as needed
- note nearby behavior that still was not verified

## Report
- explain the cause
- explain the fix
- explain what was verified
