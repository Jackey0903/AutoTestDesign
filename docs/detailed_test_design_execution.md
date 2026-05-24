# Detailed Test Design and Execution: Login Module

Cover Page

Team ID: TEAM-XX  
Members: Name 1 (Student ID), Name 2 (Student ID)  
Course: Software Testing  
Project: Assignment 2 Final Project  
Target Application: Login System  
Selected Module: Login and Authentication

## 1. Concept

The Login module controls access to the target application. It accepts username and password input, validates input format, authenticates active users, rejects invalid credentials, locks accounts after repeated failure, creates sessions on success, invalidates sessions on logout, and blocks protected dashboard access when the session is absent or expired.

The design combines black-box and white-box techniques:

- Equivalence Partitioning for valid and invalid input classes.
- Boundary Value Analysis for username length, password length, and failed-attempt count.
- Decision Table Testing for credential validity, account status, and session state.
- State Transition Testing for anonymous, authenticated, locked, logged-out, and session-expired states.

## 2. Coverage Item Identification

AutoTestDesign extracts these representative coverage items:

| Coverage Item | Source Requirement | Type | Purpose |
| --- | --- | --- | --- |
| Username valid and invalid classes | LR-003 | Equivalence Partition | Cover valid, empty, malformed, too short, and too long username input |
| Password valid and invalid classes | LR-003 | Equivalence Partition | Cover valid format, wrong secret, empty, too short, and too long password input |
| Username 3 and 20 character boundaries | LR-003 | Boundary | Exercise exact lower and upper accepted lengths |
| Password 8 and 64 character boundaries | LR-003 | Boundary | Exercise exact lower and upper accepted lengths |
| Valid credential active account | LR-001 | Condition/action | Verify authentication and dashboard redirect |
| Invalid credential active account | LR-002 | Condition/action | Verify rejection and no session creation |
| Third failed login transition | LR-004 | Boundary/transition | Verify lockout occurs at the correct attempt |
| Logout transition | LR-005 | State transition | Verify session invalidation |
| Expired session dashboard access | LR-006 | Decision/state | Verify redirect to login |

## 3. Coverage Strategy And Method

| Requirement | Risk Priority | Strategy | Reason |
| --- | --- | --- | --- |
| LR-001 | High | EP, Decision Table, State Transition | Successful login is a core authentication path |
| LR-002 | High | EP, Decision Table | Invalid credentials must never create a session |
| LR-003 | Medium | EP, BVA | Input ranges have explicit boundaries |
| LR-004 | High | BVA, Decision Table, State Transition | Failed-attempt boundary is security critical |
| LR-005 | Medium | State Transition | Logout must change session state |
| LR-006 | High | Decision Table, State Transition | Dashboard access depends on session state |

## 4. Test Cases And Traceability

Representative generated test cases:

| Test Case | Requirement | Technique | Coverage | Expected Result |
| --- | --- | --- | --- | --- |
| TC-001 | LR-001 | EP | Valid username/password class | User is authenticated and dashboard is displayed |
| TC-003 | LR-001 | EP | Wrong secret class | Login rejected and no session created |
| TC-010 | LR-003 | BVA | Username length 2 | Username validation rejects request |
| TC-011 | LR-003 | BVA | Username length 3 | Username boundary accepted as syntactically valid |
| TC-018 | LR-003 | BVA | Password length 65 | Password validation rejects request |
| TC-045 | LR-004 | BVA | Failed attempt count 3 | Account is locked after third failure |
| TC-060 | LR-005 | State Transition | Authenticated -> logged_out | Session invalidated and dashboard inaccessible |
| TC-076 | LR-006 | Decision Table | Expired session | Dashboard access redirects to login |

The complete generated suite and optimized suite are exported to `generated_artifacts/`.

## 5. Prompt Design

The project includes two reusable prompt templates:

- `prompts/requirements_analysis_prompt.md`: identifies input fields, ranges, conditions, actions, states, transitions, and candidate coverage items.
- `prompts/test_generation_prompt.md`: generates traceable test cases from reviewed coverage items, selected strategies, and risk priority.

The default implementation is deterministic so the assessor can run it without an API key. The prompts document how the same workflow can be connected to an LLM while preserving human review.

## 6. Skill Packaging

The detailed login-module design is implemented through project skills rather than a single monolithic generator.

| Skill | Role In Detailed Login Design |
| --- | --- |
| black-box-test-design | Produces equivalence partition, boundary value, and decision table test cases |
| white-box-state-modeling | Produces state-transition sequences for anonymous, authenticated, locked, logged-out, and expired states |
| oracle-generation | Converts each test data row into an expected result |
| suite-optimization | Selects the regression subset by risk and new coverage |
| target-harness | Runs the generated evidence chain and validates assignment FR coverage |

Generated test cases include `skill_ids`, so the assessor can trace each case to the skill that produced it. For example, BVA and Decision Table cases trace to `black-box-test-design`, while state-sequence cases trace to `white-box-state-modeling`.

## 7. Interactive Review And Improvement Evidence

Initial generation identifies login inputs, boundaries, decision conditions, and state transitions. During review, the designer checks whether lockout behavior is represented explicitly enough. The improvement action is:

| Review Step | Before | Designer Change | After |
| --- | --- | --- | --- |
| Coverage review | Lockout requirement extracted, but third-attempt transition may not be prominent in the review evidence | Add explicit coverage item for `anonymous --third failed login--> locked` | New transition coverage drives BVA and state-transition cases for the lockout boundary |

This demonstrates that the tool supports the required process:

Concept -> Coverage Item Identification -> Coverage Strategy & Method -> Test Cases and Traceability -> Prompt Design -> Result Analysis -> Improvement with Evidence.

## 8. Harness And Test Tool Implementation

The executable tests use pytest and Flask's test client. The harness wraps the tool generation and target execution into one command:

```bash
python3 -m harness.run
```

The harness verifies:

- FR 1.0-FR 7.0 assignment coverage.
- Skill catalog presence and skill coverage.
- Black-box technique coverage.
- White-box state-transition coverage.
- Export artifact existence.
- Target-app pytest execution.

The implemented pytest tests verify:

- Successful login redirects to dashboard.
- Invalid credentials are rejected.
- Username and password boundary validation is enforced.
- Three consecutive failed logins lock the account.
- Logout blocks future dashboard access.
- Expired session redirects to login.

Command:

```bash
pytest -q
```

Observed result:

```text
13 passed
```

Harness output files:

| File | Purpose |
| --- | --- |
| generated_artifacts/harness_report.json | Machine-readable evidence summary |
| generated_artifacts/harness_report.md | Human-readable evidence summary |
| generated_artifacts/autotestdesign_artifacts.xlsx | Multi-sheet export including skills |

## 9. Test Result Analysis

The target application passed the implemented pytest suite. The result supports the effectiveness of the generated design because the executable tests cover the same high-risk behaviors identified in the risk analysis: credential correctness, validation boundaries, lockout threshold, logout, and session-based access control.

The optimized suite keeps high-risk requirements and removes redundant coverage. This is useful for regression testing because it maintains traceability while reducing execution effort.

## 10. Limitations And Future Improvement

The target app uses in-memory user records rather than a production database. The current tool uses deterministic extraction rules rather than a live LLM by default. Future work can add an LLM adapter, stronger natural-language parsing, browser-level Playwright scripts for every generated UI test, and mutation testing to evaluate test suite fault detection more rigorously.
