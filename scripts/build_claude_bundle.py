"""Build the Claude Project upload bundle from the vault.

Usage:
  python3 scripts/build_claude_bundle.py <vault_dir> <out_dir> [--individual]
                                         [--with-test-criteria]
                                         [--include-personal FOLDER ...]

Default layout (deployment edition, matches PCNOS_Claude_Installation_Package_v2.0):
  01_PROJECT_INSTRUCTIONS.md        paste into Project Instructions
  02_KNOWLEDGE/*.md                 10 consolidated knowledge files to upload
  03_OPTIONAL_PRIVATE_KNOWLEDGE/    only with --include-personal
  INITIALIZATION_PROMPT.txt         first message in a new chat
  MANIFEST.txt                      sha256 of every file and every source section

--individual writes the 5 core files and 33 workflow files one by one instead.
By default each workflow's "## Acceptance test" section is left out, so a test
chat cannot see its own pass criteria (David's decision, 2026-12-12). The vault
is not changed. --with-test-criteria keeps them and reproduces the installation
package byte for byte.
The archive folder is never included. Personal folders are included only when
named with --include-personal.
"""
import hashlib
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pcnos_config import CORE_KNOWLEDGE, MANIFEST, PERSONAL_FOLDERS, PROJECT_INSTRUCTIONS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INIT_PROMPT = os.path.join(ROOT, "deploy", "initialization-prompt.md")
INTRO = ("Deployment consolidation of source v2.0; source sections reproduced without "
         "substantive edits. Original paths identify provenance.")
LIBRARY = "02 - Prompt Library"


def md_files(vault, folder):
    base = os.path.join(vault, folder)
    return sorted(os.path.join(folder, n) for n in os.listdir(base)
                  if n.endswith(".md") and os.path.isfile(os.path.join(base, n)))


def groups(vault, include_personal):
    """(subdir, filename, title, [vault-relative sources]) in upload order."""
    out = [
        ("02_KNOWLEDGE", "01_Constitution.md", "Governing constitution",
         md_files(vault, "00 - System Constitution")),
        ("02_KNOWLEDGE", "02_Routing_and_Register.md", "Prompt routing and register",
         [LIBRARY + "/README.md", LIBRARY + "/Prompt Register.md", "07 - Claude Deployment/Prompt Routing.md"]),
    ]
    for folder in sorted(d for d in os.listdir(os.path.join(vault, LIBRARY))
                         if os.path.isdir(os.path.join(vault, LIBRARY, d))):
        num = folder.split(" - ")[0]
        out.append(("02_KNOWLEDGE", "03_%s_-_%s.md" % (num, folder.split(" - ", 1)[1].replace(" ", "_")),
                    "Prompt library — " + folder, md_files(vault, LIBRARY + "/" + folder)))
    out.append(("02_KNOWLEDGE", "04_Operating_Records.md", "Operating records and templates",
                ["03 - Operating Records/README.md"] + md_files(vault, "03 - Operating Records/Templates")))
    personal = [
        ("04 - Personal Responsibilities", "02_KNOWLEDGE", "05_Responsibilities.md", "Personal responsibilities"),
        ("01 - Neurological Profile", "03_OPTIONAL_PRIVATE_KNOWLEDGE", "01_Neurological_Profile.md",
         "Neurological profile — sensitive"),
        ("06 - Neurological and Cognitive Analyses", "03_OPTIONAL_PRIVATE_KNOWLEDGE", "02_Neurological_Analyses.md",
         "Neurological and cognitive analyses — sensitive"),
        ("08 - Primary Source Documents", "03_OPTIONAL_PRIVATE_KNOWLEDGE", "03_Source_Inventory.md",
         "Primary source inventory"),
    ]
    for folder, sub, name, title in personal:
        if folder in include_personal:
            srcs = [s for s in md_files(vault, folder) if os.path.basename(s) != "README.md"]
            if not srcs:
                raise SystemExit("No personal files found in " + folder)
            out.append((sub, name, title, srcs))
    return out


STRIP_TESTS = False
TEST_SECTION = re.compile(r"^## Acceptance test\n.*?(?=^## |\Z)", re.M | re.S)


def read_source(vault, rel):
    with open(os.path.join(vault, rel), encoding="utf-8") as f:
        text = f.read()
    return TEST_SECTION.sub("", text) if STRIP_TESTS else text


def consolidate(vault, title, sources):
    parts = []
    for rel in sources:
        parts.append("## Source: %s\n\n%s" % (rel, read_source(vault, rel)))
    return "# %s\n\n%s\n\n%s" % (title, INTRO, "\n\n---\n\n".join(parts))


def project_instructions(vault):
    text = open(os.path.join(vault, PROJECT_INSTRUCTIONS), encoding="utf-8").read()
    marker = "Copy the following into Project Instructions.\n\n"
    return text.split(marker, 1)[1] if marker in text else text


def sha(data):
    return hashlib.sha256(data.encode("utf-8")).hexdigest()[:16]


def build_consolidated(vault, out, include_personal):
    lines, count = [], 0
    files = {"01_PROJECT_INSTRUCTIONS.md": project_instructions(vault)}
    for sub, name, title, srcs in groups(vault, include_personal):
        files[sub + "/" + name] = consolidate(vault, title, srcs)
        for s in srcs:
            lines.append("    section %s  %s" % (sha(open(os.path.join(vault, s), encoding="utf-8").read()), s))
        count += 1
    files["INITIALIZATION_PROMPT.txt"] = open(INIT_PROMPT, encoding="utf-8").read()
    manifest = ["Paste 01_PROJECT_INSTRUCTIONS.md into Project Instructions.",
                "Upload each file in 02_KNOWLEDGE individually. Review 03_OPTIONAL_PRIVATE_KNOWLEDGE before uploading.",
                "Start a new chat with INITIALIZATION_PROMPT.txt.", ""]
    for rel, data in files.items():
        path = os.path.join(out, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(data)
        manifest.append("%s  %s" % (sha(data), rel))
    manifest += ["", "Source sections:"] + lines
    with open(os.path.join(out, "MANIFEST.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(manifest) + "\n")
    return count


def version_of(path):
    text = open(path, encoding="utf-8").read()
    m = re.search(r'^version: "([^"]+)"', text, re.M) or re.search(r"[Vv](?:ersion:? ?)?(\d+\.\d+)", text)
    return m.group(1) if m else "?"


def build_individual(vault, out, include_personal):
    manifest = open(os.path.join(vault, MANIFEST), encoding="utf-8").read()
    files = list(CORE_KNOWLEDGE) + re.findall(r"^- (02 - .+\.md)$", manifest, re.M)
    for folder in include_personal:
        files += [s for s in md_files(vault, folder) if os.path.basename(s) != "README.md"]
    lines = []
    for rel in files:
        src = os.path.join(vault, rel)
        with open(os.path.join(out, os.path.basename(rel)), "w", encoding="utf-8") as f:
            f.write(read_source(vault, rel))
        digest = hashlib.sha256(open(src, "rb").read()).hexdigest()[:16]
        lines.append("%s  v%s  %s" % (digest, version_of(src), os.path.basename(rel)))
    with open(os.path.join(out, "project-instructions.txt"), "w", encoding="utf-8") as f:
        f.write(project_instructions(vault).strip() + "\n")
    shutil.copyfile(INIT_PROMPT, os.path.join(out, "INITIALIZATION_PROMPT.txt"))
    with open(os.path.join(out, "MANIFEST.txt"), "w", encoding="utf-8") as f:
        f.write("Upload every .md file here to the Claude Project knowledge.\n")
        f.write("Paste project-instructions.txt into the project instructions.\n\n")
        f.write("\n".join(lines) + "\n")
    return len(files)


def build(vault, out, include_personal=(), individual=False, strip_tests=True):
    global STRIP_TESTS
    STRIP_TESTS = strip_tests
    for folder in include_personal:
        if folder not in PERSONAL_FOLDERS:
            raise SystemExit("Not a personal folder: " + folder)
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)
    return (build_individual if individual else build_consolidated)(vault, out, include_personal)


if __name__ == "__main__":
    args = sys.argv[1:]
    individual = "--individual" in args
    strip = "--with-test-criteria" not in args
    args = [a for a in args if a not in ("--individual", "--with-test-criteria")]
    personal = []
    if "--include-personal" in args:
        i = args.index("--include-personal")
        personal, args = args[i + 1:], args[:i]
    if len(args) != 2:
        raise SystemExit(__doc__)
    n = build(args[0], args[1], personal, individual, strip)
    print("Bundle written to %s with %d knowledge files." % (args[1], n))
