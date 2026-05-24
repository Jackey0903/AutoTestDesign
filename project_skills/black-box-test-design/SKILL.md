---
name: black-box-test-design
description: Generate black-box test cases using ISO 29119-4 techniques. Use when AutoTestDesign must satisfy FR 3.0 with Equivalence Partitioning, Boundary Value Analysis, Decision Table Testing, coverage traceability, and concrete login-system test data.
---

# Black-Box Test Design

## Techniques

Use at least three ISO 29119-4 techniques:

- Equivalence Partitioning: valid and invalid classes for username, password, credentials, account status, and session state.
- Boundary Value Analysis: username length 2/3/20/21, password length 7/8/64/65, failed-attempt count 2/3/4.
- Decision Table Testing: credential validity, account status, session state, and expected action.

## Output Contract

Each test case must include:

- requirement ID
- technique
- priority
- coverage item IDs
- concrete test data
- expected result
- traceability string

Do not silently drop designer-edited coverage items.

