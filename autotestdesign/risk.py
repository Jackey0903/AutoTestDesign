from __future__ import annotations

from .models import RequirementInput, RiskScore


WEIGHTS = {
    "impact": 0.30,
    "likelihood": 0.25,
    "security_impact": 0.20,
    "complexity": 0.15,
    "usage_frequency": 0.10,
}


def score_requirement(requirement: RequirementInput) -> RiskScore:
    text = f"{requirement.module} {requirement.title} {requirement.raw_text}".lower()
    likelihood = _factor(text, base=50, keywords={"invalid": 18, "boundary": 10, "timeout": 14, "failed": 18})
    impact = _factor(text, base=58, keywords={"login": 15, "dashboard": 10, "reject": 10, "redirect": 8, "lock": 15})
    security_impact = _factor(text, base=45, keywords={"password": 25, "credential": 24, "session": 22, "lock": 25})
    complexity = _factor(text, base=40, keywords={"if": 10, "when": 12, "after": 16, "attempt": 16, "timeout": 14})
    usage_frequency = _factor(text, base=60, keywords={"login": 22, "logout": 10, "dashboard": 16, "session": 14})

    total = (
        impact * WEIGHTS["impact"]
        + likelihood * WEIGHTS["likelihood"]
        + security_impact * WEIGHTS["security_impact"]
        + complexity * WEIGHTS["complexity"]
        + usage_frequency * WEIGHTS["usage_frequency"]
    )
    priority = "High" if total >= 75 else "Medium" if total >= 45 else "Low"
    rationale = (
        "Weighted risk score = impact 30% + likelihood 25% + security impact 20% "
        "+ complexity 15% + usage frequency 10%."
    )
    return RiskScore(
        requirement_id=requirement.requirement_id,
        likelihood=likelihood,
        impact=impact,
        security_impact=security_impact,
        complexity=complexity,
        usage_frequency=usage_frequency,
        total_score=round(total, 2),
        priority=priority,
        rationale=rationale,
    )


def score_requirements(requirements: list[RequirementInput]) -> list[RiskScore]:
    return [score_requirement(requirement) for requirement in requirements]


def _factor(text: str, base: int, keywords: dict[str, int]) -> int:
    value = base
    for keyword, boost in keywords.items():
        if keyword in text:
            value += boost
    return max(0, min(100, value))
