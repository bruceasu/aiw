# Test Work

## Goal
- test behavior, not implementation details
- protect the public contract or failure mode that matters

## Design
- keep tests deterministic
- prefer small fixtures and focused setup
- create a failing test first when practical
- prefer focused tests that prove the changed contract over a broad suite

## Execution
- run relevant local tests and expand coverage as needed
- diagnose failures before rerunning
- follow the shared validation policy for external or destructive effects

## Coverage
- cover the changed path
- cover important edge cases and error handling
- avoid broad golden outputs when a smaller assertion is enough
- keep the scope narrow unless the task is specifically about broader coverage

## Report
- state what behavior is now protected
- state what still is not covered
- state the exact focused test result or why it was intentionally left unrun
