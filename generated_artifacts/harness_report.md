# AutoTestDesign Harness Report

## Summary

- Requirements: 6
- Coverage items: 65
- Generated test cases: 89
- Optimized test cases: 53
- Skills loaded: 8
- Generation time: 0.0126s

## Assignment FR Checks

| Check | Pass |
| --- | --- |
| FR 1.0 input_parsing | YES |
| FR 1.1 requirement_structuring | YES |
| FR 2.0 risk_prioritization | YES |
| FR 3.0 black_box_design | YES |
| FR 4.0 white_box_modeling | YES |
| FR 5.0 oracle_generation | YES |
| FR 6.0 output_export | YES |
| FR 7.0 suite_optimization | YES |
| Interactive review | YES |
| Skill catalog | YES |

## Skill Coverage

| Skill | Evidence Count |
| --- | ---: |
| artifact-export | 1 |
| black-box-test-design | 69 |
| oracle-generation | 89 |
| requirement-analysis | 1 |
| risk-prioritization | 1 |
| suite-optimization | 1 |
| target-harness | 1 |
| white-box-state-modeling | 20 |

## Technique Coverage

| Technique | Test Cases |
| --- | ---: |
| Boundary Value Analysis | 34 |
| Decision Table Testing | 24 |
| Equivalence Partitioning | 11 |
| State Transition Testing | 20 |

## Pytest Execution

- Command: `python3 -m pytest -q tests/test_autotestdesign.py tests/test_target_app.py`
- Passed: True
- Return code: 0
- Duration: 0.5968s

```text
..........                                                               [100%]
10 passed in 0.35s
```

## Exported Evidence

- json: `/Users/jack/Desktop/大三下/软件测试/assignment2/generated_artifacts/autotestdesign_artifacts.json`
- csv: `/Users/jack/Desktop/大三下/软件测试/assignment2/generated_artifacts/generated_test_cases.csv`
- optimized_csv: `/Users/jack/Desktop/大三下/软件测试/assignment2/generated_artifacts/optimized_test_suite.csv`
- xlsx: `/Users/jack/Desktop/大三下/软件测试/assignment2/generated_artifacts/autotestdesign_artifacts.xlsx`
