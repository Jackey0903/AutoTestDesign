# Video Demonstration Script

## Scene 1: Project Overview

Show the repository structure. Explain that AutoTestDesign is the developed tool and the Flask Login System is the separate target application under test.

## Scene 2: Start AutoTestDesign

Run:

```bash
streamlit run streamlit_app.py --server.port 8501
```

Open `http://localhost:8501`.

## Scene 3: Import Requirements

Select `Sample CSV` and click `Load sample login requirements`. Show the requirement table with LR-001 to LR-006.

## Scene 4: Coverage Review

Open `Coverage Review`. Show extracted input fields, boundaries, conditions, expected actions, states, and transitions. Add the review evidence:

- Before: Missing explicit third failed login transition.
- After: Add transition anonymous --third failed login--> locked.
- Rationale: Improves lockout coverage and demonstrates designer validation.

## Scene 5: Risk And Strategies

Open `Risk`. Show that authentication, invalid credential rejection, lockout, and protected dashboard access are High priority. Open `Strategies` and show EP, BVA, Decision Table, and State Transition techniques.

## Scene 6: Test Cases And Optimization

Open `Test Cases`. Show generated test cases and traceability. Show the optimized suite. Explain that optimization keeps High-risk and new-coverage tests first.

## Scene 7: Skill Map

Open `Skill Map`. Show that requirement analysis, risk prioritization, black-box design, white-box state modeling, oracle generation, optimization, export, and target harness are packaged as skills.

## Scene 8: Harness

Open `Harness`. Click `Run harness now` or run:

```bash
python3 -m harness.run
```

Show that FR 1.0-FR 7.0 checks pass, skill coverage is reported, and pytest passes.

## Scene 9: Export

Open `Export`. Download JSON, CSV, and Excel. Show generated files in `generated_artifacts/`.

## Scene 10: Execute Tests

Run:

```bash
pytest -q
```

Show `13 passed` for the complete project suite, or `10 passed` when running only the target-app and core AutoTestDesign tests used by the harness.

## Scene 11: Final Evidence

Show PDF reports and the final PPTX/PDF presentation under `output/`.
