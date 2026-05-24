---
name: suite-optimization
description: Prioritize and minimize generated suites using risk and coverage efficiency. Use when AutoTestDesign needs FR 7.0 extra-credit optimization, regression-suite reduction, duplicate coverage removal, or High-priority-first execution order.
---

# Suite Optimization

## Algorithm

Use greedy risk-and-coverage selection:

1. Sort tests by priority: High, Medium, Low.
2. Prefer tests that add uncovered coverage item IDs.
3. Retain High-priority tests even when overlap exists.
4. Remove duplicate signatures with the same requirement, expected result, and coverage set.

## Output Contract

Emit an optimized suite that is smaller than or equal to the full suite and preserves traceability to requirements, coverage items, techniques, and risk priority.

