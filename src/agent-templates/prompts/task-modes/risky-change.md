# Risky Change

## Before Editing
- explain the blast radius
- identify the contracts, data, or environments at risk
- say what rollback or recovery path exists, if any

## Change Strategy
- prefer phased work over one large edit
- avoid broad refactors unless they are required for correctness
- separate verified facts from expected outcomes

## Validate
- plan phased validation and run isolated local tests
- use static boundary and rollback review first
- confirm authorization before restricted actions, with exact commands and cost
- ask again before widening beyond the approved scope
- call out what still needs human review or rollout checks
