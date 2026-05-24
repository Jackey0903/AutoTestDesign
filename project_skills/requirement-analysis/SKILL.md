---
name: requirement-analysis
description: Parse imported software requirements into structured test-design ingredients. Use when AutoTestDesign ingests CSV, plain text, or manual requirements and must identify input fields, data ranges, conditions, expected actions, states, transitions, and coverage items.
---

# Requirement Analysis

## Workflow

1. Normalize each requirement into `requirement_id`, `module`, `title`, `raw_text`, and `source`.
2. Tokenize raw text and extract domain terms.
3. Identify testable ingredients:
   - input fields
   - data ranges and boundaries
   - conditions and predicates
   - expected actions
   - states and transitions
4. Emit editable coverage items for human designer review.

## Output Contract

Return structured requirements and coverage items with stable IDs. Do not generate final tests until the designer has an opportunity to review or revise coverage items.

