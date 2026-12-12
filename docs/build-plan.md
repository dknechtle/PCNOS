# PCNOS first build plan

Status: Decisions made 2026-12-12; steps 1 to 5 built and 33 acceptance tests run; step 6 waiting on David at the iMac
Date: 2026-12-12
Source material: the v2.0 package (`Personal_Cognitive_Operating_System_v2.0.zip`), the Claude Project Instructions v2.0 and the Constitutional Compliance Register v2.0.

## 1. What the first build is

The first build turns the v2.0 package into a version-controlled repository that David can clone onto his iMac and use in two ways:

1. **As a Claude deployment package.** A script assembles the exact files the Knowledge Manifest lists, plus the project instructions, into one folder ready to upload to a private Claude Project.
2. **As the source for the Obsidian vault later.** The folder layout stays vault-compatible (same numbered folders, same `[[wiki links]]`), so the repo can be opened as a vault when that step comes. Setting up the vault itself is out of scope for this build.

The build adds tooling and checks around the existing content. It does not rewrite the constitution or the 33 workflows. Any change to those goes through the Change Control rule in the package (preserve the prior version, record date, file, reason, source and reviewer).

## 2. What the source package contains

The archive holds 127 Markdown files in ten numbered folders. A static check run while writing this plan found the package internally consistent:

| Check | Result |
|---|---|
| Prompt Register entries | 33 |
| Prompt files on disk | 33, each with `id` and `version: "2.0"` front matter, a copy-ready prompt and an acceptance test |
| Knowledge Manifest paths | All 33 resolve to real files |
| Validation Tests | 33 scenarios, one per workflow |
| Compliance Register articles vs. each prompt's "Constitutional mapping" | All match |
| Uploaded Compliance Register and Project Instructions vs. copies inside the archive | Identical |
| Runtime acceptance tests | **None run yet** (every entry reads "Not run") |

Small inconsistencies to fix in step 3:

- The top-level `README.md` header still says "Version 1.2", with the v2.0 note appended below it.
- The vault folder is named "Personal Cognitive Operating System" while the mission names the "Personal Cognitive and Neurological Operating System".
- 84114 is intentionally unassigned. That is documented, but the tooling must treat it as a known gap, not an error.

### Content by sensitivity

The package mixes generic system design with personal material. The repository is currently public, so the build separates them.

| Layer | Folders | Sensitivity |
|---|---|---|
| System design | `00 - System Constitution`, `02 - Prompt Library`, `07 - Claude Deployment`, `05 - System Development`, `09 - Archive and Revision Control` | Mostly generic. Some files name personal context (self-reported cognitive difficulties in CON-003, an employer and a family member in prompt titles). |
| Operating templates | `03 - Operating Records/Templates` | Generic blank forms. |
| Personal records | `01 - Neurological Profile`, `04 - Personal Responsibilities`, `06 - Neurological and Cognitive Analyses`, `08 - Primary Source Documents` | Health and personal information. The package README itself says this is a private vault that should have restricted access. |

**Rule for this build: personal-record folders never enter the Git repository, public or private.** They are excluded by `.gitignore` and live only on the iMac (see step 6). Decision 1 settles where the system-design layer goes.

## 3. Build steps

Steps 1 to 5 can be done here in the cloud; step 6 happens on the iMac.

### Step 1. Repository skeleton and privacy guard

Produces:
- The vault folder (`Personal Cognitive and Neurological Operating System/`) with the numbered folder structure.
- `.gitignore` that excludes `01 - Neurological Profile/`, `04 - Personal Responsibilities/`, `06 - Neurological and Cognitive Analyses/`, `08 - Primary Source Documents/`, `.obsidian/workspace*`, `dist/` and OS files.
- A `README.md` for each excluded folder stating "kept local only" so the vault links still have a landing page.
- A pre-commit check (`scripts/privacy_guard.py`) that fails if a file under an excluded folder is staged, or if staged text matches a short deny list David controls locally (kept outside the repo).
- Repo `README.md` that states what the project is and how to install it, with no personal details.

Done when: a test commit that adds a file to an excluded folder is rejected.

### Step 2. Import the v2.0 system-design layer

Produces:
- The constitution, prompt library, operating templates, deployment docs, development docs and archive copied in unchanged from the v2.0 archive, in a commit labelled "Import v2.0 as received".
- `05 - System Development/Revision History.md` gets one new line recording the import (date, source archive, no content changes).

Done when: a byte-for-byte diff between the repo and the archive shows only the excluded folders missing.

Depends on: Decision 1.

### Step 3. Static checks and housekeeping

Produces:
- `scripts/check_package.py`, which verifies the same items in the table in section 2: register vs. files, front-matter IDs and versions, manifest paths, one acceptance test per workflow, article mappings matching the compliance register, and no broken `[[wiki links]]` other than links into local-only folders.
- A GitHub Actions workflow that runs the check and the privacy guard on every pull request.
- The two small fixes from section 2 (README version header; folder naming, per Decision 4), each recorded in Revision History under Change Control.

Done when: CI passes on the imported content and fails on a deliberately broken fixture.

### Step 4. Claude deployment bundle

Produces:
- `scripts/build_claude_bundle.py`, which reads the Knowledge Manifest and writes `dist/claude-knowledge/` containing CON-001, CON-002, CON-003, Prompt Register, Prompt Routing and the 33 workflow files, plus `project-instructions.txt` copied from Claude Project Instructions v2.0.
- A `MANIFEST.txt` in the bundle listing each file with its version and a checksum, so after an upload David can confirm Claude is using the current copies (the Synchronization and Maintenance rule says never assume sync).
- The bundle never includes the archive folder (the Knowledge Manifest forbids uploading historical versions as active knowledge) and never includes personal-record folders. Optional neurological summaries are added only if David passes an explicit flag on his own machine.

Done when: the script produces the bundle and the manifest, and a second run with no changes produces identical checksums.

### Step 5. Runtime acceptance test kit

The compliance register says no runtime tests have been run. This step makes running them cheap.

Produces:
- `tests/acceptance/` with one file per workflow (33 files), each holding the synthetic input, the expected behaviour and blank fields for actual output, date, reviewer, pass/fail and remediation, matching the register's required fields.
- `scripts/test_report.py`, which rolls those files up into the "Runtime" column of the Constitutional Compliance Register.
- A suggested order: run the six safety-critical tests first (84118, 84119, 84104, 84122, 84113, 84116), then the verification tests (62484, 84121, 84108, 62486), then the rest.

Done when: the 33 test files exist, and recording one sample result updates the register correctly.

### Step 6. Install on the iMac

Produces:
- `docs/install-imac.md` with exact steps: clone the repo to a chosen folder, move the four personal-record folders from the phone into the vault folder (Git ignores them), run the bundle script, upload the bundle to a private Claude Project, and run the first acceptance tests.
- A backup note: the personal-record folders are not in Git, so they need their own backup (for example Time Machine), which David confirms is active.

The repository is made private before cloning.

Done when: David has cloned the repo on the iMac, the personal folders sit in place untracked (`git status` shows nothing to commit), and the Claude Project answers a routing question without a prompt ID (Claude Setup step 4).

## 4. Out of scope for the first build

- Setting up or syncing the Obsidian vault and its plugins.
- Changes to the constitution or workflow wording.
- Any connection to calendar, task manager, email, Salesforce or other external systems. The package requires authorization before external actions and forbids autonomous Salesforce changes.
- Verifying medical records. Implementation Roadmap step 1 is David's own task with his clinicians, and it runs in parallel with this build. Nothing in this build waits on it, and nothing in it should delay medical care.

## 4a. Deployment edition (added 2026-12-12)

PCNOS_Claude_Installation_Package_v2.0 repackages the same v2.0 vault (byte-identical) for Claude: project instructions without the header, 10 consolidated knowledge files, optional private knowledge, an initialization prompt and a packaging audit. The repo now generates that layout from the vault (`scripts/build_claude_bundle.py`, default layout) instead of storing the consolidated files, so they cannot drift from the vault. The package's personal-record content (`05_Responsibilities.md` and `03_OPTIONAL_PRIVATE_KNOWLEDGE/`) is only generated on David's machine with `--include-personal` and never committed.

Decision 2026-12-12: the upload bundle leaves out each workflow's acceptance-test section by default, so tests in the Claude Project are blind to their pass criteria. `--with-test-criteria` reproduces the package exactly.

## 5. Decisions (made 2026-12-12)

1. **Repository visibility.** David will make the repository private when he is back at his iMac. Until then the work runs here, and David chose to import the system files while the repository is still public. Personal-record folders stay out of Git either way.
2. **Personal records.** They stay on David's phone until he reaches his office, then move to the iMac by AirDrop into the ignored folders (see `docs/install-imac.md`, step 3). They are never committed.
3. **Acceptance tests.** All 33 run in this Claude project, the six safety-critical tests first. No Claude API key is needed.
4. **Naming.** The vault folder is renamed to "Personal Cognitive and Neurological Operating System" on import. Knowledge Manifest paths are relative to the vault, so they are unaffected.
5. **Reviewer.** David is the only reviewer for every change, including the safety workflows.

## 6. Build status

All work is on one pull request, because this project works from a single branch.

| Step | Status | Where |
|---|---|---|
| 1. Skeleton and privacy guard | Built | `.gitignore`, `.githooks/pre-commit`, `scripts/privacy_guard.py`, placeholder READMEs |
| 2. Import v2.0 system files | Built | Vault folder; 107 files imported, 20 personal-record files left out |
| 3. Static checks and CI | Built | `scripts/check_package.py`, `.github/workflows/checks.yml`, `tests/` |
| 4. Claude upload bundle | Built | `scripts/build_claude_bundle.py` (38 files: 5 core + 33 workflows) |
| 5. Acceptance test kit | Built; 33 of 33 tests pass; reviewed and accepted by David | `scripts/make_test_kit.py`, `scripts/test_report.py` |
| 6. Install on the iMac | Waiting on David | `docs/install-imac.md` |
