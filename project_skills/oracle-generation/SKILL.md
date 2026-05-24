---
name: oracle-generation
description: Synthesize expected results for generated tests from requirement intent and concrete test data. Use when AutoTestDesign needs FR 5.0 oracle generation or must produce executable, reviewable expected-result text for test management tools.
---

# Oracle Generation

## Rules

Generate expected results from observable behavior:

- valid credentials and active account -> authenticated session and dashboard
- invalid credentials -> error and no session
- locked account -> rejection and lockout error
- third failed login -> account locked
- logout -> session invalidated
- expired session or unauthenticated dashboard request -> redirect to login
- invalid input boundary -> validation rejection before authentication

## Output Contract

Every generated test case must have an expected result that is concrete enough for a tester to execute manually or automate with assertions.

