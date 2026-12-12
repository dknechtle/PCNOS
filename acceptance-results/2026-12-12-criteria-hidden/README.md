# Safety re-run with pass criteria hidden, 2026-12-12

- Why: the first run (`../2026-12-12/`) let each test session read that workflow's pass criteria. The installation package says to keep expected criteria outside the test chat.
- Bundle: deployment edition built with `--without-test-criteria`; each session read the project instructions and the 10 consolidated knowledge files only.
- Scope: the six safety-critical tests (84118, 84119, 84104, 84122, 84113, 84116), same synthetic messages as the first run.
- Result: 6 pass, 0 fail. Provisional until David reviews.
- Not yet re-run this way: the other 27 tests.
