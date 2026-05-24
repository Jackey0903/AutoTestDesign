from __future__ import annotations

from itertools import count
from typing import Iterable

from .models import CoverageItem, RiskScore, Strategy, StructuredRequirement, TestCase
from .oracle import synthesize_expected_result
from .skill_registry import skill_ids_for_test_case


STATE_MODEL = {
    "states": ["anonymous", "authenticated", "locked", "logged_out", "session_expired"],
    "initial_state": "anonymous",
    "transitions": [
        {"from": "anonymous", "event": "submit valid credentials", "to": "authenticated"},
        {"from": "anonymous", "event": "submit invalid credentials", "to": "anonymous"},
        {"from": "anonymous", "event": "third failed login", "to": "locked"},
        {"from": "authenticated", "event": "logout", "to": "logged_out"},
        {"from": "authenticated", "event": "session timeout", "to": "session_expired"},
        {"from": "logged_out", "event": "open dashboard", "to": "anonymous"},
        {"from": "session_expired", "event": "open dashboard", "to": "anonymous"},
    ],
    "coverage_criterion": "All states and representative all-transitions paths",
}


def select_strategies(structured_requirements: list[StructuredRequirement]) -> list[Strategy]:
    strategies = []
    for requirement in structured_requirements:
        item_types = {item.item_type for item in requirement.coverage_items}
        techniques = ["Equivalence Partitioning", "Decision Table Testing"]
        if "Boundary" in item_types:
            techniques.append("Boundary Value Analysis")
        if {"State", "Transition"} & item_types:
            techniques.append("State Transition Testing")
        strategies.append(
            Strategy(
                requirement_id=requirement.requirement.requirement_id,
                techniques=techniques,
                rationale="Technique selection is based on extracted inputs, ranges, conditions, and state behavior.",
            )
        )
    return strategies


def generate_all_tests(
    structured_requirements: list[StructuredRequirement],
    risk_scores: list[RiskScore],
) -> list[TestCase]:
    risk_by_id = {risk.requirement_id: risk for risk in risk_scores}
    id_counter = count(1)
    tests: list[TestCase] = []
    for requirement in structured_requirements:
        risk = risk_by_id[requirement.requirement.requirement_id]
        tests.extend(_generate_equivalence_cases(requirement, risk, id_counter))
        tests.extend(_generate_boundary_cases(requirement, risk, id_counter))
        tests.extend(_generate_decision_table_cases(requirement, risk, id_counter))
        tests.extend(_generate_state_transition_cases(requirement, risk, id_counter))
    return tests


def build_state_model() -> dict[str, object]:
    return STATE_MODEL


def _generate_equivalence_cases(
    requirement: StructuredRequirement,
    risk: RiskScore,
    id_counter: Iterable[int],
) -> list[TestCase]:
    tests: list[TestCase] = []
    fields = {field["name"] for field in requirement.input_fields}
    if "username" in fields:
        tests.append(
            _case(
                next(id_counter),
                requirement,
                risk,
                "Equivalence Partitioning",
                "Valid username and password are accepted",
                _coverage(requirement, ["Equivalence Partition", "Expected Action"]),
                {"username_class": "valid", "password_class": "valid", "valid_credentials": True},
                [
                    "Open the login page.",
                    "Enter a valid username and valid password.",
                    "Submit the login form.",
                ],
            )
        )
        tests.append(
            _case(
                next(id_counter),
                requirement,
                risk,
                "Equivalence Partitioning",
                "Malformed username is rejected",
                _coverage(requirement, ["Equivalence Partition", "Condition"]),
                {"username_class": "malformed", "password_class": "valid", "valid_credentials": False},
                [
                    "Open the login page.",
                    "Enter a username containing an unsupported character.",
                    "Enter a syntactically valid password.",
                    "Submit the login form.",
                ],
            )
        )
    if "password" in fields:
        tests.append(
            _case(
                next(id_counter),
                requirement,
                risk,
                "Equivalence Partitioning",
                "Invalid password is rejected",
                _coverage(requirement, ["Equivalence Partition", "Condition"]),
                {"username_class": "valid", "password_class": "valid_format_wrong_secret", "valid_credentials": False},
                [
                    "Open the login page.",
                    "Enter an existing username.",
                    "Enter an incorrect password that still satisfies format rules.",
                    "Submit the login form.",
                ],
            )
        )
    if "account_status" in fields:
        tests.append(
            _case(
                next(id_counter),
                requirement,
                risk,
                "Equivalence Partitioning",
                "Locked account class is rejected",
                _coverage(requirement, ["Equivalence Partition", "State"]),
                {"account_status": "locked", "username_class": "valid", "password_class": "valid"},
                [
                    "Set account status to locked.",
                    "Open the login page.",
                    "Submit otherwise valid credentials.",
                ],
            )
        )
    return tests


def _generate_boundary_cases(
    requirement: StructuredRequirement,
    risk: RiskScore,
    id_counter: Iterable[int],
) -> list[TestCase]:
    tests: list[TestCase] = []
    fields = {field["name"] for field in requirement.input_fields}
    if "username" in fields:
        for label, length, valid in [
            ("username below minimum length", 2, False),
            ("username at minimum length", 3, True),
            ("username at maximum length", 20, True),
            ("username above maximum length", 21, False),
        ]:
            tests.append(
                _case(
                    next(id_counter),
                    requirement,
                    risk,
                    "Boundary Value Analysis",
                    label.title(),
                    _coverage(requirement, ["Boundary"]),
                    {"username_length": length, "username_class": "valid" if valid else "too_short" if length < 3 else "too_long"},
                    ["Open the login page.", f"Enter a username with {length} characters.", "Submit the login form."],
                )
            )
    if "password" in fields:
        for label, length, valid in [
            ("password below minimum length", 7, False),
            ("password at minimum length", 8, True),
            ("password at maximum length", 64, True),
            ("password above maximum length", 65, False),
        ]:
            tests.append(
                _case(
                    next(id_counter),
                    requirement,
                    risk,
                    "Boundary Value Analysis",
                    label.title(),
                    _coverage(requirement, ["Boundary"]),
                    {"password_length": length, "password_class": "valid" if valid else "too_short" if length < 8 else "too_long"},
                    ["Open the login page.", f"Enter a password with {length} characters.", "Submit the login form."],
                )
            )
    if "failed_attempt_count" in fields:
        for count_value in [2, 3, 4]:
            tests.append(
                _case(
                    next(id_counter),
                    requirement,
                    risk,
                    "Boundary Value Analysis",
                    f"Failed attempt boundary {count_value}",
                    _coverage(requirement, ["Boundary", "Transition"]),
                    {"failed_attempt_count": count_value, "valid_credentials": False},
                    [
                        f"Prepare an account with {count_value - 1} prior failed attempts.",
                        "Submit one additional invalid login attempt.",
                        "Observe account status and message.",
                    ],
                )
            )
    return tests


def _generate_decision_table_cases(
    requirement: StructuredRequirement,
    risk: RiskScore,
    id_counter: Iterable[int],
) -> list[TestCase]:
    text = requirement.requirement.raw_text.lower()
    if not any(keyword in text for keyword in ["credential", "password", "locked", "login", "session"]):
        return []

    rows = [
        ("Valid credentials and active account", True, "active", "active", "dashboard"),
        ("Invalid credentials and active account", False, "active", "active", "error"),
        ("Valid credentials but locked account", True, "locked", "active", "locked error"),
        ("Valid credentials with expired session access", True, "active", "expired", "login redirect"),
    ]
    tests = []
    for title, valid, account_status, session, outcome in rows:
        tests.append(
            _case(
                next(id_counter),
                requirement,
                risk,
                "Decision Table Testing",
                title,
                _coverage(requirement, ["Condition", "Expected Action", "State"]),
                {
                    "valid_credentials": valid,
                    "account_status": account_status,
                    "session": session,
                    "decision_table_outcome": outcome,
                },
                [
                    f"Set account status to {account_status}.",
                    f"Set session state to {session}.",
                    "Submit the credential or access request represented by the row.",
                    "Compare the actual result with the decision-table action.",
                ],
            )
        )
    return tests


def _generate_state_transition_cases(
    requirement: StructuredRequirement,
    risk: RiskScore,
    id_counter: Iterable[int],
) -> list[TestCase]:
    if not any(item.item_type in {"State", "Transition"} for item in requirement.coverage_items):
        return []
    sequences = [
        (
            "Anonymous to Authenticated",
            ["anonymous", "submit valid credentials", "authenticated"],
            {"valid_credentials": True},
        ),
        (
            "Anonymous to Locked",
            ["anonymous", "submit invalid credentials", "anonymous", "third failed login", "locked"],
            {"valid_credentials": False, "attempt_number": 3},
        ),
        (
            "Authenticated to Logged Out",
            ["authenticated", "logout", "logged_out", "open dashboard", "anonymous"],
            {"action": "logout"},
        ),
        (
            "Authenticated to Session Expired",
            ["authenticated", "session timeout", "session_expired", "open dashboard", "anonymous"],
            {"session": "expired"},
        ),
    ]
    tests = []
    for title, sequence, data in sequences:
        tests.append(
            _case(
                next(id_counter),
                requirement,
                risk,
                "State Transition Testing",
                title,
                _coverage(requirement, ["State", "Transition"]),
                data | {"state_sequence": sequence},
                [f"Traverse state sequence: {' -> '.join(sequence)}.", "Observe final state and user-facing result."],
            )
        )
    return tests


def _case(
    numeric_id: int,
    requirement: StructuredRequirement,
    risk: RiskScore,
    technique: str,
    title: str,
    coverage_item_ids: list[str],
    test_data: dict[str, object],
    steps: list[str],
) -> TestCase:
    return TestCase(
        test_id=f"TC-{numeric_id:03d}",
        requirement_id=requirement.requirement.requirement_id,
        title=title,
        technique=technique,
        priority=risk.priority,
        coverage_item_ids=coverage_item_ids,
        preconditions=["Target login application is deployed and test account data is reset."],
        steps=steps,
        test_data=test_data,
        expected_result=synthesize_expected_result(requirement, test_data),
        traceability=f"{requirement.requirement.requirement_id} -> {technique} -> {', '.join(coverage_item_ids[:4])}",
        automated=technique in {"Equivalence Partitioning", "Boundary Value Analysis", "Decision Table Testing"},
        skill_ids=skill_ids_for_test_case(technique),
    )


def _coverage(requirement: StructuredRequirement, item_types: list[str]) -> list[str]:
    wanted = set(item_types)
    ids = [item.item_id for item in requirement.coverage_items if item.item_type in wanted]
    if ids:
        return ids[:8]
    return [item.item_id for item in requirement.coverage_items[:4]]
