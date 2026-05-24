from pathlib import Path

from harness import run_harness
from autotestdesign.pipeline import build_from_csv
from autotestdesign.skill_registry import load_project_skills


def test_project_skills_are_discoverable():
    skills = load_project_skills()
    skill_ids = {skill.skill_id for skill in skills}

    assert {
        "requirement-analysis",
        "risk-prioritization",
        "black-box-test-design",
        "white-box-state-modeling",
        "oracle-generation",
        "suite-optimization",
        "artifact-export",
        "target-harness",
    } <= skill_ids


def test_test_cases_include_skill_traceability():
    artifacts = build_from_csv("sample_data/login_requirements.csv")

    assert artifacts.skills
    assert all(case.skill_ids for case in artifacts.test_cases)
    assert any("black-box-test-design" in case.skill_ids for case in artifacts.test_cases)
    assert any("white-box-state-modeling" in case.skill_ids for case in artifacts.test_cases)


def test_harness_generates_evidence_reports(tmp_path):
    result = run_harness(
        requirements_path="sample_data/login_requirements.csv",
        output_dir=tmp_path,
        run_pytest=False,
    )

    assert all(result.assignment_fr_checks.values())
    assert result.counts["generated_test_cases"] >= result.counts["optimized_test_cases"] > 0
    assert result.skill_coverage["black-box-test-design"] > 0
    assert result.skill_coverage["white-box-state-modeling"] > 0
    assert (tmp_path / "harness_report.json").exists()
    assert (tmp_path / "harness_report.md").exists()
    assert Path(result.exports["json"]).exists()

