# Install PCNOS on the iMac

These steps take the build from GitHub to the iMac and bring the personal records over from the phone. The personal records never go into Git.

## 1. Make the repository private

On GitHub, open the repository's Settings, scroll to the Danger Zone, choose "Change visibility" and pick Private. Do this first.

## 2. Clone the repository

In Terminal:

```sh
cd ~/Documents
git clone https://github.com/dknechtle/PCNOS.git
cd PCNOS
git config core.hooksPath .githooks
```

The last line turns on the privacy guard, which blocks any commit that adds a personal-record file.

## 3. Move the personal records from the phone

The personal records are the four folders that are not in Git:

- `01 - Neurological Profile`
- `04 - Personal Responsibilities`
- `06 - Neurological and Cognitive Analyses`
- `08 - Primary Source Documents`

1. On the phone, open the Files app and find the copy of `Personal_Cognitive_Operating_System_v2.0.zip` (or the unzipped folder).
2. AirDrop it to the iMac. It lands in `~/Downloads`.
3. Unzip it by double-clicking, then copy only the four folders above into `~/Documents/PCNOS/Personal Cognitive and Neurological Operating System/`. Replace the placeholder README in each folder when asked.
4. Check that Git ignores them:

   ```sh
   git status
   ```

   It should say "nothing to commit, working tree clean". If any of those four folders shows up, stop and do not commit.
5. Delete the unzipped copy from `~/Downloads` once the folders are in place, so there is only one working copy.

## 4. Back up the personal records

Git does not back up those four folders. Confirm Time Machine (or another backup) covers `~/Documents/PCNOS`.

## 5. Build the Claude upload bundle and set up the Project

```sh
python3 scripts/check_package.py "Personal Cognitive and Neurological Operating System"
python3 scripts/build_claude_bundle.py "Personal Cognitive and Neurological Operating System" dist/claude-knowledge
```

This produces the deployment-edition layout from the v2.0 Claude Installation Package, generated from the vault so it never drifts:

1. Create a private Claude Project named "Personal Cognitive and Neurological Operating System (PCNOS)".
2. Paste all of `dist/claude-knowledge/01_PROJECT_INSTRUCTIONS.md` into Project Instructions.
3. Upload the 10 files in `dist/claude-knowledge/02_KNOWLEDGE/` one by one. Do not upload a ZIP or the whole vault.
4. Optional, after reviewing their contents and deciding cloud storage is acceptable: rebuild with your personal folders included and upload `05_Responsibilities.md` and the files in `03_OPTIONAL_PRIVATE_KNOWLEDGE/`:

   ```sh
   python3 scripts/build_claude_bundle.py "Personal Cognitive and Neurological Operating System" dist/claude-knowledge --include-personal "04 - Personal Responsibilities" "01 - Neurological Profile" "06 - Neurological and Cognitive Analyses" "08 - Primary Source Documents"
   ```

5. Start a new chat and paste `INITIALIZATION_PROMPT.txt` as the first message.
6. Run the acceptance tests in fresh chats with synthetic inputs only (step 6 below).

`MANIFEST.txt` lists a checksum for every uploaded file and every source section, so after any vault change you can see which consolidated files need replacing. The bundle leaves out each workflow's acceptance-test section so test chats can't see their own pass criteria. Add `--with-test-criteria` to reproduce the installation package byte for byte. `--individual` gives the older one-file-per-workflow layout.

## 6. Record acceptance test results

```sh
python3 scripts/make_test_kit.py "Personal Cognitive and Neurological Operating System" dist/acceptance
python3 scripts/test_report.py dist/acceptance "Personal Cognitive and Neurological Operating System" --write
```

The first command makes one result file per workflow and never overwrites existing results. The second rolls verdicts into the Constitutional Compliance Register.

## 7. Open as an Obsidian vault (later)

When ready, open `Personal Cognitive and Neurological Operating System` as a vault in Obsidian. Not part of this build.
