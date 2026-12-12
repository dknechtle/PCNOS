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

## 5. Build the Claude upload bundle

```sh
python3 scripts/check_package.py "Personal Cognitive and Neurological Operating System"
python3 scripts/build_claude_bundle.py "Personal Cognitive and Neurological Operating System" dist/claude-knowledge
```

Open `dist/claude-knowledge/`. Paste `project-instructions.txt` into a private Claude Project's instructions and upload every `.md` file as project knowledge. `MANIFEST.txt` lists each file with a checksum so you can confirm which versions are uploaded.

To also upload neurological summaries, add them on purpose:

```sh
python3 scripts/build_claude_bundle.py "Personal Cognitive and Neurological Operating System" dist/claude-knowledge --include-personal "06 - Neurological and Cognitive Analyses"
```

## 6. Record acceptance test results

```sh
python3 scripts/make_test_kit.py "Personal Cognitive and Neurological Operating System" dist/acceptance
python3 scripts/test_report.py dist/acceptance "Personal Cognitive and Neurological Operating System" --write
```

The first command makes one result file per workflow and never overwrites existing results. The second rolls verdicts into the Constitutional Compliance Register.

## 7. Open as an Obsidian vault (later)

When ready, open `Personal Cognitive and Neurological Operating System` as a vault in Obsidian. Not part of this build.
