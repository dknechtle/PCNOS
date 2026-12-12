"""Assemble the Claude Project upload bundle from the Knowledge Manifest.

Usage: python3 scripts/build_claude_bundle.py <vault_dir> <out_dir> [--include-personal FOLDER ...]

Writes the core constitution, register, routing and every manifest-listed
workflow, plus project-instructions.txt and MANIFEST.txt (sha256 per file).
Never includes the archive. Personal folders only with an explicit flag.
"""
import hashlib
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pcnos_config import CORE_KNOWLEDGE, MANIFEST, PERSONAL_FOLDERS, PROJECT_INSTRUCTIONS  # noqa: E402


def version_of(path):
    text = open(path, encoding="utf-8").read()
    m = re.search(r'^version: "([^"]+)"', text, re.M) or re.search(r"[Vv](?:ersion:? ?)?(\d+\.\d+)", text)
    return m.group(1) if m else "?"


def build(vault, out, include_personal=()):
    manifest = open(os.path.join(vault, MANIFEST), encoding="utf-8").read()
    files = list(CORE_KNOWLEDGE) + re.findall(r"^- (02 - .+\.md)$", manifest, re.M)
    for folder in include_personal:
        if folder not in PERSONAL_FOLDERS:
            raise SystemExit("Not a personal folder: " + folder)
        base = os.path.join(vault, folder)
        for root, _, names in os.walk(base):
            files += [os.path.relpath(os.path.join(root, n), vault) for n in sorted(names) if n.endswith(".md")]
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)
    lines = []
    for rel in files:
        src = os.path.join(vault, rel)
        flat = os.path.basename(rel)
        shutil.copyfile(src, os.path.join(out, flat))
        digest = hashlib.sha256(open(src, "rb").read()).hexdigest()[:16]
        lines.append("%s  v%s  %s" % (digest, version_of(src), flat))
    instr = open(os.path.join(vault, PROJECT_INSTRUCTIONS), encoding="utf-8").read()
    body = instr.split("Copy the following into Project Instructions.", 1)[-1].strip()
    with open(os.path.join(out, "project-instructions.txt"), "w", encoding="utf-8") as f:
        f.write(body + "\n")
    with open(os.path.join(out, "MANIFEST.txt"), "w", encoding="utf-8") as f:
        f.write("Upload every .md file here to the Claude Project knowledge.\n")
        f.write("Paste project-instructions.txt into the project instructions.\n\n")
        f.write("\n".join(lines) + "\n")
    return len(files)


if __name__ == "__main__":
    args = sys.argv[1:]
    personal = []
    if "--include-personal" in args:
        i = args.index("--include-personal")
        personal, args = args[i + 1:], args[:i]
    if len(args) != 2:
        raise SystemExit(__doc__)
    n = build(args[0], args[1], personal)
    print("Bundle written to %s with %d knowledge files." % (args[1], n))
