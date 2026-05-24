from __future__ import annotations

import csv
import re
from io import StringIO
from pathlib import Path
from typing import Iterable

from .models import CoverageItem, RequirementInput, StructuredRequirement


REQUIRED_COLUMNS = ["requirement_id", "module", "title", "raw_text", "source"]

FIELD_PATTERNS = {
    "username": {
        "aliases": ["username", "user name", "login id"],
        "range": "3-20 characters; letters, digits, underscore",
    },
    "password": {
        "aliases": ["password"],
        "range": "8-64 characters; at least one letter and one digit",
    },
    "credentials": {
        "aliases": ["credential", "credentials"],
        "range": "valid or invalid credential pair",
    },
    "failed_attempt_count": {
        "aliases": ["failed attempt", "failed login", "attempt"],
        "range": "0-3 failed attempts before lockout",
    },
    "account_status": {
        "aliases": ["account status", "locked", "active account", "disabled"],
        "range": "active, locked, disabled",
    },
    "session": {
        "aliases": ["session", "timeout", "authenticated"],
        "range": "active, expired, absent",
    },
    "remember_me": {
        "aliases": ["remember me"],
        "range": "checked or unchecked",
    },
}

STATE_KEYWORDS = {
    "anonymous": ["anonymous", "not authenticated", "unauthenticated", "login page"],
    "authenticated": ["authenticated", "dashboard", "logged in"],
    "locked": ["locked", "lockout"],
    "logged_out": ["logout", "logged out"],
    "session_expired": ["expired", "timeout"],
}


def load_requirements_from_csv(path_or_text: str | Path) -> list[RequirementInput]:
    """Load requirements from a CSV path or raw CSV string."""
    candidate = Path(str(path_or_text))
    is_path = isinstance(path_or_text, Path) or ("\n" not in str(path_or_text) and len(str(path_or_text)) < 260 and candidate.exists())
    if is_path:
        text = Path(path_or_text).read_text(encoding="utf-8")
    else:
        text = str(path_or_text)

    reader = csv.DictReader(StringIO(text))
    missing = [col for col in REQUIRED_COLUMNS if col not in (reader.fieldnames or [])]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    requirements: list[RequirementInput] = []
    for row in reader:
        raw_text = (row.get("raw_text") or "").strip()
        if not raw_text:
            continue
        requirements.append(
            RequirementInput(
                requirement_id=(row.get("requirement_id") or "").strip(),
                module=(row.get("module") or "").strip(),
                title=(row.get("title") or "").strip(),
                raw_text=raw_text,
                source=(row.get("source") or "csv").strip(),
            )
        )
    return requirements


def parse_plain_text(text: str, module: str = "Authentication") -> list[RequirementInput]:
    """Parse free text into requirement records using line and sentence boundaries."""
    records: list[RequirementInput] = []
    chunks = [line.strip(" -\t") for line in text.splitlines() if line.strip()]
    if len(chunks) <= 1:
        chunks = [part.strip() for part in re.split(r"(?<=[.!?])\s+", text) if part.strip()]

    for index, chunk in enumerate(chunks, start=1):
        match = re.match(r"(?P<id>[A-Za-z]+[-_]?\d+(?:\.\d+)?)\s*[:.-]\s*(?P<body>.+)", chunk)
        requirement_id = match.group("id").upper() if match else f"REQ-{index:03d}"
        body = match.group("body") if match else chunk
        title = body.split(".")[0][:80]
        records.append(
            RequirementInput(
                requirement_id=requirement_id,
                module=module,
                title=title,
                raw_text=body,
                source="plain_text",
            )
        )
    return records


def parse_requirements(requirements: Iterable[RequirementInput]) -> list[StructuredRequirement]:
    return [structure_requirement(requirement) for requirement in requirements]


def structure_requirement(requirement: RequirementInput) -> StructuredRequirement:
    text = requirement.raw_text
    lower_text = text.lower()
    tokens = re.findall(r"[A-Za-z0-9_']+", lower_text)
    input_fields = _extract_fields(lower_text)
    data_ranges = _extract_ranges(text, input_fields)
    conditions = _extract_conditions(text)
    expected_actions = _extract_expected_actions(text)
    states = _extract_states(lower_text)
    transitions = _extract_transitions(lower_text, states)
    coverage_items = _build_coverage_items(
        requirement=requirement,
        input_fields=input_fields,
        data_ranges=data_ranges,
        conditions=conditions,
        expected_actions=expected_actions,
        states=states,
        transitions=transitions,
    )

    return StructuredRequirement(
        requirement=requirement,
        tokens=tokens,
        input_fields=input_fields,
        data_ranges=data_ranges,
        conditions=conditions,
        expected_actions=expected_actions,
        states=states,
        transitions=transitions,
        coverage_items=coverage_items,
    )


def _extract_fields(lower_text: str) -> list[dict[str, str]]:
    fields = []
    for field_name, config in FIELD_PATTERNS.items():
        if any(alias in lower_text for alias in config["aliases"]):
            fields.append({"name": field_name, "data_range": config["range"]})
    return fields


def _extract_ranges(text: str, fields: list[dict[str, str]]) -> list[dict[str, str]]:
    ranges = [{"field": field["name"], "range": field["data_range"]} for field in fields]
    for match in re.finditer(r"(\d+)\s*(?:-|to|and)\s*(\d+)\s*(characters?|attempts?|minutes?)", text, re.I):
        ranges.append(
            {
                "field": "detected_numeric_range",
                "range": f"{match.group(1)}-{match.group(2)} {match.group(3).lower()}",
            }
        )
    return _unique_dicts(ranges)


def _extract_conditions(text: str) -> list[str]:
    matches = re.findall(r"\b(if|when|unless|after|before)\b([^.;]+)", text, flags=re.I)
    conditions = [f"{word} {body}".strip() for word, body in matches]
    if not conditions and any(keyword in text.lower() for keyword in ["valid", "invalid", "locked", "expired"]):
        conditions.append("implicit validity or account-state condition")
    return _unique_strings(conditions)


def _extract_expected_actions(text: str) -> list[str]:
    actions = []
    for match in re.finditer(r"\b(shall|must|should|will)\b([^.;]+)", text, re.I):
        actions.append(match.group(2).strip())
    if not actions:
        action_keywords = ["redirect", "display", "lock", "reject", "create", "invalidate", "allow", "deny"]
        for keyword in action_keywords:
            if keyword in text.lower():
                actions.append(f"{keyword} behavior stated by requirement")
    return _unique_strings(actions)


def _extract_states(lower_text: str) -> list[str]:
    states = []
    for state, keywords in STATE_KEYWORDS.items():
        if any(keyword in lower_text for keyword in keywords):
            states.append(state)
    return _unique_strings(states)


def _extract_transitions(lower_text: str, states: list[str]) -> list[dict[str, str]]:
    transitions = []
    if "valid" in lower_text and "credential" in lower_text:
        transitions.append({"from": "anonymous", "event": "submit valid credentials", "to": "authenticated"})
    if "invalid" in lower_text and ("credential" in lower_text or "password" in lower_text):
        transitions.append({"from": "anonymous", "event": "submit invalid credentials", "to": "anonymous"})
    if "lock" in lower_text:
        transitions.append({"from": "anonymous", "event": "third failed login", "to": "locked"})
    if "logout" in lower_text:
        transitions.append({"from": "authenticated", "event": "logout", "to": "logged_out"})
    if "timeout" in lower_text or "expired" in lower_text:
        transitions.append({"from": "authenticated", "event": "session timeout", "to": "session_expired"})
    for state in states:
        if not any(item["to"] == state or item["from"] == state for item in transitions):
            transitions.append({"from": state, "event": "observed state", "to": state})
    return transitions


def _build_coverage_items(
    requirement: RequirementInput,
    input_fields: list[dict[str, str]],
    data_ranges: list[dict[str, str]],
    conditions: list[str],
    expected_actions: list[str],
    states: list[str],
    transitions: list[dict[str, str]],
) -> list[CoverageItem]:
    items: list[CoverageItem] = []
    req_id = requirement.requirement_id

    for field in input_fields:
        items.append(
            CoverageItem(
                item_id=f"{req_id}-CI-FIELD-{field['name'].upper()}",
                requirement_id=req_id,
                item_type="Input Field",
                name=field["name"],
                description=f"Validate input field '{field['name']}'.",
                data_range=field["data_range"],
                rationale="FR 1.1 coverage item extracted from input-field terminology.",
            )
        )
        items.append(
            CoverageItem(
                item_id=f"{req_id}-CI-EP-{field['name'].upper()}",
                requirement_id=req_id,
                item_type="Equivalence Partition",
                name=f"{field['name']} valid and invalid classes",
                description=f"Partition '{field['name']}' into valid, invalid, empty, and malformed classes.",
                data_range=field["data_range"],
                rationale="Supports ISO 29119-4 equivalence partitioning.",
            )
        )

    for data_range in data_ranges:
        if any(char.isdigit() for char in data_range["range"]):
            items.append(
                CoverageItem(
                    item_id=f"{req_id}-CI-BVA-{_slug(data_range['field']).upper()}-{len(items)+1}",
                    requirement_id=req_id,
                    item_type="Boundary",
                    name=f"{data_range['field']} boundary values",
                    description=f"Exercise boundary values for {data_range['field']}.",
                    data_range=data_range["range"],
                    rationale="Supports ISO 29119-4 boundary value analysis.",
                )
            )

    for index, condition in enumerate(conditions, start=1):
        items.append(
            CoverageItem(
                item_id=f"{req_id}-CI-COND-{index:02d}",
                requirement_id=req_id,
                item_type="Condition",
                name=f"Condition {index}",
                description=condition,
                rationale="Supports decision table condition identification.",
            )
        )

    for index, action in enumerate(expected_actions, start=1):
        items.append(
            CoverageItem(
                item_id=f"{req_id}-CI-ACTION-{index:02d}",
                requirement_id=req_id,
                item_type="Expected Action",
                name=f"Expected action {index}",
                description=action,
                rationale="Supports oracle generation and expected-result traceability.",
            )
        )

    for state in states:
        items.append(
            CoverageItem(
                item_id=f"{req_id}-CI-STATE-{state.upper()}",
                requirement_id=req_id,
                item_type="State",
                name=state,
                description=f"State model includes '{state}'.",
                rationale="Supports white-box/state-transition modeling.",
            )
        )

    for index, transition in enumerate(transitions, start=1):
        items.append(
            CoverageItem(
                item_id=f"{req_id}-CI-TRANS-{index:02d}",
                requirement_id=req_id,
                item_type="Transition",
                name=f"{transition['from']} -> {transition['to']}",
                description=f"{transition['from']} --{transition['event']}--> {transition['to']}",
                rationale="Supports all-states and all-transitions sequence generation.",
            )
        )

    return _unique_coverage_items(items)


def _slug(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "_", value).strip("_") or "item"


def _unique_strings(values: list[str]) -> list[str]:
    seen: set[str] = set()
    unique = []
    for value in values:
        cleaned = re.sub(r"\s+", " ", value).strip()
        key = cleaned.lower()
        if cleaned and key not in seen:
            seen.add(key)
            unique.append(cleaned)
    return unique


def _unique_dicts(values: list[dict[str, str]]) -> list[dict[str, str]]:
    seen: set[tuple[str, str]] = set()
    unique = []
    for value in values:
        key = (value.get("field", ""), value.get("range", ""))
        if key not in seen:
            seen.add(key)
            unique.append(value)
    return unique


def _unique_coverage_items(values: list[CoverageItem]) -> list[CoverageItem]:
    seen: set[str] = set()
    unique = []
    for item in values:
        if item.item_id not in seen:
            seen.add(item.item_id)
            unique.append(item)
    return unique
