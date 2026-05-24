from pathlib import Path

from autotestdesign.exporter import artifacts_to_excel_bytes, artifacts_to_json, test_cases_to_csv
from autotestdesign.pipeline import build_from_csv


SAMPLE = Path("sample_data/login_requirements.csv")


def test_pipeline_generates_required_artifacts():
    artifacts = build_from_csv(SAMPLE)

    assert len(artifacts.requirements) == 6
    assert len(artifacts.coverage_items) >= 30
    assert len(artifacts.test_cases) >= 20
    assert {case.technique for case in artifacts.test_cases} >= {
        "Equivalence Partitioning",
        "Boundary Value Analysis",
        "Decision Table Testing",
        "State Transition Testing",
    }
    assert any(risk.priority == "High" for risk in artifacts.risk_scores)
    assert artifacts.optimized_test_cases


def test_parser_extracts_key_requirement_components():
    artifacts = build_from_csv(SAMPLE)
    structured = {item.requirement.requirement_id: item for item in artifacts.structured_requirements}

    validation = structured["LR-003"]
    assert {"username", "password"} <= {field["name"] for field in validation.input_fields}
    assert any("3-20" in item["range"] for item in validation.data_ranges)
    assert validation.expected_actions


def test_exports_are_structured():
    artifacts = build_from_csv(SAMPLE)

    assert '"requirements"' in artifacts_to_json(artifacts)
    assert "test_id,requirement_id,title" in test_cases_to_csv(artifacts.test_cases)
    assert artifacts_to_excel_bytes(artifacts).startswith(b"PK")


def test_generation_performance_under_two_seconds():
    artifacts = build_from_csv(SAMPLE)
    assert artifacts.generation_time_seconds < 2.0

