# AutoTestDesign Final Project

Team ID: `TEAM-XX`  
Members: `Name 1 (Student ID)`, `Name 2 (Student ID)`

AutoTestDesign is an AI-assisted software testing design tool for requirement ingestion, requirement structuring, risk analysis, ISO 29119-4 black-box test design, state-transition modeling, oracle generation, optimization, and structured export.

The repository also contains a separate Flask target application, a Login System, used to demonstrate the tool's effectiveness.

The tool is organized as a project-level skill system. Each major capability has a `SKILL.md` contract under `project_skills/`, and the harness verifies that generated artifacts actually exercise those skills.

## Delivered Requirements

| Assignment Requirement | Implementation |
| --- | --- |
| FR 1.0 Input/Parsing | CSV upload, plain text parsing, and manual table input in Streamlit |
| FR 1.1 Requirement Structuring | Tokenization plus extraction of input fields, ranges, conditions, actions, states, and transitions |
| FR 2.0 Risk Analysis | Weighted 0-100 risk score and High/Medium/Low priority |
| FR 3.0 Black-Box Test Design | Equivalence Partitioning, Boundary Value Analysis, Decision Table Testing |
| FR 4.0 White-Box Modeling | State transition model and generated state-sequence tests |
| FR 5.0 Test Oracle Generation | Rule-based expected-result synthesis from requirement intent and test data |
| FR 6.0 Output & Export | JSON, CSV, and Excel exports |
| FR 7.0 Suite Optimization | Greedy risk-and-coverage suite minimization |
| Interactive Review | Editable Streamlit tables plus persistent designer review log |

## Project Structure

```text
autotestdesign/          Core parser, risk, generators, oracle, optimizer, exporter
project_skills/          Skill contracts for requirement analysis, black-box, white-box, oracle, export, optimization, harness
harness/                 End-to-end evidence harness for FR checks, skill coverage, pytest execution, and reports
target_app/              Separate Flask Login System under test
streamlit_app.py         Interactive AutoTestDesign tool
sample_data/             Login System requirements CSV
prompts/                 Prompt templates used by the AI-assisted workflow
tests/                   Unit, integration, and target-app tests
docs/                    Report sources and demo script
scripts/                 Artifact generation script
generated_artifacts/     Generated JSON, CSV, and Excel outputs
output/pdf/              PDF reports generated from docs
output/presentation/     Final presentation PPTX and PDF
output/package/          Submission zip package
```

## Skill-Based Architecture

| Skill | Purpose |
| --- | --- |
| `requirement-analysis` | Parse requirements into fields, ranges, conditions, actions, states, transitions, and coverage items |
| `risk-prioritization` | Assign weighted risk scores and High/Medium/Low priority |
| `black-box-test-design` | Generate EP, BVA, and Decision Table tests |
| `white-box-state-modeling` | Generate state-transition tests for login lifecycle behavior |
| `oracle-generation` | Synthesize expected results from requirement intent and test data |
| `suite-optimization` | Reduce and prioritize the suite by risk and coverage efficiency |
| `artifact-export` | Export JSON, CSV, Excel, review log, and skill catalog |
| `target-harness` | Run the evidence chain against the target Login System |

## Setup

```bash
python3 -m pip install -r requirements.txt
```

## Run The AutoTestDesign Tool

```bash
streamlit run streamlit_app.py --server.port 8501
```

Open `http://localhost:8501`.

Recommended demo path:

1. Load `Sample CSV`.
2. Review extracted coverage items.
3. Add review evidence for the missing third-failed-login transition.
4. Inspect risk scores and selected strategies.
5. Review generated and optimized test cases.
6. Open `Skill Map` and `Harness` to show the skill-based design and evidence report.
7. Download JSON, CSV, and Excel artifacts.

## Run The Target Login Application

```bash
python3 target_app/app.py
```

Open `http://localhost:5001`.

Default demo accounts:

| Username | Password | Status |
| --- | --- | --- |
| `alice` | `Password123!` | active |
| `bob` | `CorrectHorse9` | active |

## Run Tests

```bash
pytest -q
```

Expected result in the prepared environment:

```text
13 passed
```

## Run The Harness

```bash
python3 -m harness.run
```

The harness performs an end-to-end evidence run:

- builds artifacts from `sample_data/login_requirements.csv`
- records a representative designer review log entry
- validates FR 1.0 through FR 7.0 plus interactive review and skill catalog evidence
- checks black-box and white-box technique coverage
- runs target-app pytest tests
- writes `generated_artifacts/harness_report.json`
- writes `generated_artifacts/harness_report.md`

## Generate Submission Artifacts

```bash
python3 scripts/generate_deliverables.py
```

This creates:

- `generated_artifacts/autotestdesign_artifacts.json`
- `generated_artifacts/harness_report.json`
- `generated_artifacts/harness_report.md`
- `generated_artifacts/generated_test_cases.csv`
- `generated_artifacts/optimized_test_suite.csv`
- `generated_artifacts/autotestdesign_artifacts.xlsx`
- `output/pdf/Risk_Analysis_Report.pdf`
- `output/pdf/Test_Plan.pdf`
- `output/pdf/Detailed_Test_Design_Execution.pdf`
- `output/presentation/AutoTestDesign_Final_Presentation.pptx`
- `output/presentation/AutoTestDesign_Final_Presentation.pdf`
- `output/package/AutoTestDesign_Tool_Submission.zip`

## Notes On AI Usage

The tool is AI-driven in design but deterministic by default so it can run without external API keys during assessment. Prompt templates are included under `prompts/`; an LLM adapter can be added later by sending the same structured prompt inputs to a model and then loading the reviewed output into the existing pipeline.
