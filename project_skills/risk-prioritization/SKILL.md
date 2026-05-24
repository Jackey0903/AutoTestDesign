---
name: risk-prioritization
description: Assign requirement risk scores and High/Medium/Low priorities for risk-based testing. Use when AutoTestDesign needs FR 2.0 risk analysis, high-risk ordering, or cost-effective suite prioritization.
---

# Risk Prioritization

## Scoring Model

Calculate a 0-100 score:

- Impact: 30%
- Likelihood: 25%
- Security impact: 20%
- Complexity: 15%
- Usage frequency: 10%

Priority thresholds:

- High: 75-100
- Medium: 45-74
- Low: 0-44

## Output Contract

For each requirement, emit factor scores, total score, priority, and rationale. Preserve the score in exported artifacts so the test suite can be sorted or optimized by risk.

