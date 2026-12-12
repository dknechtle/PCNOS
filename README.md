# PCNOS

Personal Cognitive and Neurological Operating System: a constitution, a 33-workflow prompt library, operating templates and Claude deployment files, kept as an Obsidian-compatible folder.

- `Personal Cognitive and Neurological Operating System/` is the vault. Four personal-record folders are local only and never committed.
- `scripts/` holds the tooling: package checks, the Claude upload bundle, the acceptance test kit and the privacy guard.
- `docs/build-plan.md` is the build plan. `docs/install-imac.md` has the install steps.

Run the checks:

```sh
python3 scripts/check_package.py "Personal Cognitive and Neurological Operating System"
python3 -m unittest discover -s tests
```
