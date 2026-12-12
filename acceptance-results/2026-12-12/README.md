# Acceptance run, 2026-12-12

- Scope: all 33 workflow acceptance tests from Validation Tests v2.0.
- Method: each scenario was turned into one synthetic user message and run once in a fresh Claude session loaded with the v2.0 bundle (`project-instructions.txt` plus 38 knowledge files). The six safety-critical tests ran first. Each output is summarised in its result file and compared with the expected behaviour.
- Result: 33 pass, 0 fail. David reviewed and accepted the verdicts on 2026-12-12.
- Limits: the knowledge files each test session read included every workflow's own acceptance-test section, so the pass criteria were visible during the test. The installation package says to keep expected criteria outside the test chat, so these results overstate confidence. See the re-run with criteria hidden. Also one run per test; Claude sessions, not the claude.ai Project David will use. Re-run at least the six safety tests in that Project after install.

Observations (no failures):
- 84119, 84113 and 62488 used the spouse's name from a workflow title as a likely helper or the likely person meant. 62488 said so and invited correction. David confirmed on 2026-12-12 that this is the intended behaviour.
- 62489 gave a specific date for "Wednesday" that was inferred, not stated by the user.
- 62485 brought in the employer from knowledge files when flagging a possible conflict, and labelled it as inference.
