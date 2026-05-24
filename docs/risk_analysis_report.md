# Risk Analysis Report: Login System

Cover Page

Team ID: TEAM-XX  
Members: Name 1 (Student ID), Name 2 (Student ID)  
Course: Software Testing  
Project: Assignment 2 Final Project  
Target Application: Login System  
Tool Used: AutoTestDesign

## 1. Objective

This report analyzes product risk for the selected target application, a Login System. The analysis is not about testing AutoTestDesign itself. It evaluates the risk of target application requirements and uses the AutoTestDesign tool to prioritize test design and execution.

## 2. Target Application Overview

The Login System supports username/password authentication, validation, account lockout after repeated failures, logout, protected dashboard access, and session expiration. These functions are high-value because authentication is a security boundary and a frequent entry point for users.

## 3. Risk Model

AutoTestDesign calculates a 0-100 risk score using:

| Factor | Weight | Meaning |
| --- | ---: | --- |
| Impact | 30% | Business and user impact if the function fails |
| Likelihood | 25% | Probability of defects based on input variety and failure modes |
| Security Impact | 20% | Authentication, authorization, credential, and session exposure |
| Complexity | 15% | Branching, state, and dependency complexity |
| Usage Frequency | 10% | Expected operational frequency |

Priority thresholds:

| Score Range | Priority |
| --- | --- |
| 75-100 | High |
| 45-74 | Medium |
| 0-44 | Low |

## 4. Risk Register

| Requirement | Feature | Key Product Risk | Score | Priority | Testing Focus |
| --- | --- | --- | ---: | --- | --- |
| LR-001 | Successful login | Authentication failure blocks legitimate users or creates wrong session | 76.0 | High | EP, decision table, state transition |
| LR-002 | Invalid credential rejection | Invalid credentials may be accepted or session may be created incorrectly | 79.3 | High | EP, decision table, negative testing |
| LR-003 | Input validation | Boundary or malformed inputs may bypass validation | 65.0 | Medium | EP and BVA |
| LR-004 | Account lockout | Brute-force protection may fail or lock accounts incorrectly | 79.4 | High | BVA, decision table, state transition |
| LR-005 | Logout | Session may remain valid after logout | 72.5 | Medium | State transition and functional tests |
| LR-006 | Protected dashboard and timeout | Unauthorized access may be allowed after timeout or without login | 76.6 | High | Decision table and state transition |

## 5. Main Risk Findings

Authentication and session management dominate the risk profile. Four requirements are High priority because they involve credential handling, access control, account lockout, or protected resources. LR-004 is the highest operational security risk because a boundary mistake at the third failed attempt directly weakens brute-force protection.

Input validation is Medium priority, but it supports the High-priority authentication requirements. Boundary failures can create security and reliability issues even when the validation feature itself appears simple.

## 6. Risk-Based Testing Implications

High-priority requirements are executed first and retained by the optimization algorithm even when some coverage overlaps. Medium-priority requirements are selected when they add new coverage, especially boundary and state coverage. Low-priority cases would be candidates for later execution or regression sampling; no Low-priority target requirement was identified in this application.

## 7. Conclusion

The Login System requires risk-based testing focused on authentication correctness, rejection of invalid credentials, lockout boundaries, session invalidation, and protected dashboard access. AutoTestDesign provides traceable risk scores that drive test suite priority and optimization.

