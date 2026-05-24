from __future__ import annotations

import time
from pathlib import Path

from .generators import build_state_model, generate_all_tests, select_strategies
from .models import ProjectArtifacts, RequirementInput, ReviewLogEntry
from .optimizer import optimize_suite
from .parser import load_requirements_from_csv, parse_plain_text, parse_requirements
from .risk import score_requirements
from .skill_registry import load_project_skills


def build_artifacts(
    requirements: list[RequirementInput],
    review_log: list[ReviewLogEntry] | None = None,
    max_optimized_cases: int | None = None,
) -> ProjectArtifacts:
    start = time.perf_counter()
    structured = parse_requirements(requirements)
    coverage_items = [item for requirement in structured for item in requirement.coverage_items]
    risks = score_requirements(requirements)
    strategies = select_strategies(structured)
    tests = generate_all_tests(structured, risks)
    optimized = optimize_suite(tests, max_cases=max_optimized_cases)
    elapsed = time.perf_counter() - start
    skills = [skill.to_dict() for skill in load_project_skills()]
    return ProjectArtifacts(
        requirements=requirements,
        structured_requirements=structured,
        coverage_items=coverage_items,
        risk_scores=risks,
        strategies=strategies,
        test_cases=tests,
        optimized_test_cases=optimized,
        review_log=review_log or [],
        state_model=build_state_model(),
        generation_time_seconds=round(elapsed, 4),
        skills=skills,
    )


def build_from_csv(path: str | Path) -> ProjectArtifacts:
    return build_artifacts(load_requirements_from_csv(path))


def build_from_text(text: str) -> ProjectArtifacts:
    return build_artifacts(parse_plain_text(text))
