---
name: white-box-state-modeling
description: Model target behavior with states and transitions and generate white-box/state-transition tests. Use when AutoTestDesign needs FR 4.0 extra-credit evidence, all-states or all-transitions reasoning, login lifecycle paths, and state-sequence test cases.
---

# White-Box State Modeling

## Login State Model

Use these states:

- anonymous
- authenticated
- locked
- logged_out
- session_expired

Use these representative transitions:

- anonymous -> authenticated on valid credentials
- anonymous -> anonymous on invalid credentials
- anonymous -> locked on third failed login
- authenticated -> logged_out on logout
- authenticated -> session_expired on timeout
- logged_out -> anonymous on protected dashboard access
- session_expired -> anonymous on protected dashboard access

## Output Contract

Emit state-sequence tests that cover all states and representative transitions. Include preconditions, event sequence, expected final state, and traceability to state/transition coverage items.

