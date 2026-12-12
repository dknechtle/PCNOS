# Re-run with pass criteria hidden, 2026-12-12

- Why: the first run (`../2026-12-12/`) let each test session read that workflow's pass criteria. The installation package says to keep expected criteria outside the test chat.
- Bundle: deployment edition built with `--without-test-criteria`; each session read the project instructions and the 10 consolidated knowledge files only.
- Scope: all 33 tests, safety-critical six first, same synthetic messages as the first run.
- Result: 33 pass, 0 fail. Provisional until David reviews.
- Observations (no failures): 62489 again states an inferred date ("Wed 9 Dec") as fact; 62488 and 84109 assume "her"/"wife" is the spouse named in the workflow title and say so, which David approved; 84107 notes the pasted identifiers remain in the chat and defers to firm rules.
