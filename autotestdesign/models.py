from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class RequirementInput:
    requirement_id: str
    module: str
    title: str
    raw_text: str
    source: str = "manual"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CoverageItem:
    item_id: str
    requirement_id: str
    item_type: str
    name: str
    description: str
    data_range: str = ""
    source: str = "auto"
    rationale: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class StructuredRequirement:
    requirement: RequirementInput
    tokens: list[str]
    input_fields: list[dict[str, str]]
    data_ranges: list[dict[str, str]]
    conditions: list[str]
    expected_actions: list[str]
    states: list[str]
    transitions: list[dict[str, str]]
    coverage_items: list[CoverageItem] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["requirement"] = self.requirement.to_dict()
        data["coverage_items"] = [item.to_dict() for item in self.coverage_items]
        return data


@dataclass
class RiskScore:
    requirement_id: str
    likelihood: int
    impact: int
    security_impact: int
    complexity: int
    usage_frequency: int
    total_score: float
    priority: str
    rationale: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Strategy:
    requirement_id: str
    techniques: list[str]
    rationale: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class TestCase:
    test_id: str
    requirement_id: str
    title: str
    technique: str
    priority: str
    coverage_item_ids: list[str]
    preconditions: list[str]
    steps: list[str]
    test_data: dict[str, Any]
    expected_result: str
    traceability: str
    automated: bool = False
    skill_ids: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ReviewLogEntry:
    entry_id: str
    artifact_type: str
    artifact_id: str
    designer_action: str
    before: str
    after: str
    rationale: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ProjectArtifacts:
    requirements: list[RequirementInput]
    structured_requirements: list[StructuredRequirement]
    coverage_items: list[CoverageItem]
    risk_scores: list[RiskScore]
    strategies: list[Strategy]
    test_cases: list[TestCase]
    optimized_test_cases: list[TestCase]
    review_log: list[ReviewLogEntry]
    state_model: dict[str, Any]
    generation_time_seconds: float
    skills: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "requirements": [item.to_dict() for item in self.requirements],
            "structured_requirements": [item.to_dict() for item in self.structured_requirements],
            "coverage_items": [item.to_dict() for item in self.coverage_items],
            "risk_scores": [item.to_dict() for item in self.risk_scores],
            "strategies": [item.to_dict() for item in self.strategies],
            "test_cases": [item.to_dict() for item in self.test_cases],
            "optimized_test_cases": [item.to_dict() for item in self.optimized_test_cases],
            "review_log": [item.to_dict() for item in self.review_log],
            "state_model": self.state_model,
            "generation_time_seconds": self.generation_time_seconds,
            "skills": self.skills,
        }
