# Test Plan: Login System Tested With AutoTestDesign

Cover Page

Team ID: TEAM-XX  
Members: Name 1 (Student ID), Name 2 (Student ID)  
Course: Software Testing  
Project: Assignment 2 Final Project  
Target Application: Login System  
Tool Used: AutoTestDesign

## 1. Project Scope

This test plan covers the testing activity for a self-chosen Login System target application. The goal is to demonstrate that AutoTestDesign can transform requirements into risk-based, traceable, executable testing artifacts. The testing scope includes authentication, input validation, account lockout, logout, dashboard protection, and session timeout.

Out of scope: production-grade password storage, real database integration, administrator reset workflows, and load testing beyond the documented performance target for test generation.

## 2. Test Items

| Item | Description | Main Components |
| --- | --- | --- |
| Login form | Username/password input and form submission | Flask route `/`, `/login`, validation rules |
| Authentication decision | Validate credentials and account status | In-memory user records and session creation |
| Account lockout | Lock account after 3 failed attempts | Failed-attempt counter and account status |
| Logout | Invalidate current session | `/logout` route and session clearing |
| Protected dashboard | Prevent unauthenticated access | `/dashboard` guard |
| Session timeout | Reject expired sessions | `last_active` timestamp and timeout check |

Architecture:

```text
Browser or test client -> Flask routes -> validation/authentication logic -> session store -> dashboard/logout response
```

## 3. High-Level Test Suite Design

| Suite | Requirements | Techniques | Rationale |
| --- | --- | --- | --- |
| Authentication success and rejection | LR-001, LR-002 | Equivalence Partitioning, Decision Table Testing | Valid and invalid credential classes plus account status decisions |
| Input validation boundaries | LR-003 | Equivalence Partitioning, Boundary Value Analysis | Username and password ranges have clear valid/invalid boundaries |
| Lockout security | LR-004 | Boundary Value Analysis, Decision Table Testing, State Transition Testing | The third failed attempt is a critical boundary and transition |
| Session and access control | LR-005, LR-006 | Decision Table Testing, State Transition Testing | Behavior depends on authenticated, logged-out, or expired states |
| Optimized regression suite | All | Risk-based greedy optimization | Execute High-priority and highest coverage tests first |

## 4. Schedule And Checklist

| Phase | Objective | Entry Criteria | Exit Criteria |
| --- | --- | --- | --- |
| Requirement analysis | Import and structure requirements | Target requirements available | Coverage items reviewed |
| Risk analysis | Prioritize requirements | Structured requirements available | Risk register produced |
| Test design | Generate traceable test cases | Coverage items and strategy reviewed | Test cases exported |
| Test execution | Run pytest tests on target app | Target app code available | Test results recorded |
| Optimization | Minimize and prioritize suite | Full suite generated | Optimized suite exported |
| Reporting | Produce final PDFs and PPT | Test result evidence available | Submission package ready |

## 5. Organization Chart

| Role | Responsibility |
| --- | --- |
| Test Lead | Defines scope, approves risk model, reviews final artifacts |
| Test Designer | Uses AutoTestDesign, reviews coverage items, revises strategies, accepts test cases |
| Automation Engineer | Implements pytest scripts and verifies target application behavior |
| Tool Engineer | Maintains AutoTestDesign parser, generator, optimizer, and exporter |
| Presenter | Demonstrates tool workflow and explains evidence in Q&A |

For this assignment, one student may play multiple roles. The important evidence is that the human designer actively reviews and revises design items instead of accepting generated output blindly.

## 6. Chosen Testing Framework And Rationale

The project uses `pytest` for executable tests because it is lightweight, readable, and suitable for Flask test-client testing. The plan also includes Playwright-compatible UI testing as an extension path for browser-level flows. For this project scale, pytest provides fast feedback and deterministic results, which supports the generation-time performance target and the 15-minute presentation constraint.

## 7. Skill-Based Tool Architecture

AutoTestDesign is organized as a skill-based testing workflow. This makes the implementation easier to explain, audit, and extend.

| Project Skill | Assignment Link | Evidence |
| --- | --- | --- |
| requirement-analysis | FR 1.0, FR 1.1 | Structured requirements and editable coverage items |
| risk-prioritization | FR 2.0 | Risk register and High/Medium/Low priorities |
| black-box-test-design | FR 3.0 | EP, BVA, and Decision Table test cases |
| white-box-state-modeling | FR 4.0 | Login lifecycle states and state-transition tests |
| oracle-generation | FR 5.0 | Expected results attached to every generated test case |
| artifact-export | FR 6.0 | JSON, CSV, and Excel artifacts |
| suite-optimization | FR 7.0 | Optimized suite preserving risk and coverage |
| target-harness | In-depth analysis and usefulness | FR checks, skill coverage, pytest execution, report evidence |

## 8. Harness Strategy

The harness is an executable evidence chain. It loads the target requirements, builds AutoTestDesign artifacts, records a representative designer review action, exports all artifacts, validates FR 1.0-FR 7.0, checks skill and technique coverage, runs pytest against the Login System, and writes `harness_report.json` plus `harness_report.md`.

Command:

```bash
python3 -m harness.run
```

Harness acceptance criteria:

| Check | Expected Result |
| --- | --- |
| FR coverage | FR 1.0-FR 7.0 all pass |
| Skill catalog | At least 8 skills loaded |
| Black-box evidence | EP, BVA, and Decision Table Testing present |
| White-box evidence | State Transition Testing present |
| Target execution | Target-app pytest tests pass |
| Export evidence | JSON, CSV, Excel, and harness reports produced |

## 9. Cost Estimation

| Activity | Manual Approach | With AutoTestDesign |
| --- | ---: | ---: |
| Requirement reading and structuring | 4 hours | 1 hour |
| Risk analysis | 2 hours | 0.5 hour |
| Test design for login module | 6 hours | 1.5 hours |
| Traceability and export formatting | 3 hours | 0.5 hour |
| Test automation scripting | 4 hours | 3 hours |
| Reporting and evidence organization | 5 hours | 3 hours |
| Total | 24 hours | 9.5 hours |

Estimated saving: 14.5 person-hours, about 60%. The main saving comes from structured coverage extraction, automatic generation of traceable cases, and export-ready artifacts. Human review remains necessary for missing coverage, risk calibration, and final acceptance.

## 10. Non-Functional Requirements For AutoTestDesign

| NFR | Target | Evidence |
| --- | --- | --- |
| Performance | Generate sample suite under 2 seconds | pytest performance test checks `generation_time_seconds < 2.0` |
| Usability | Editable workflow and export buttons | Streamlit app supports review tables and downloads |
| Security | No external API key required by default | Deterministic local pipeline |
| Maintainability | Modular Python package | Parser, risk, generator, oracle, optimizer, exporter separated |

## 11. Acceptance Criteria

The testing activity is successful if AutoTestDesign imports the Login System requirements, extracts coverage items, assigns risk priorities, generates test cases using at least three black-box techniques, includes state-transition tests, exports structured artifacts, and executes target application tests successfully.
