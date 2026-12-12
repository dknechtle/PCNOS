"""Static consistency checks for a PCNOS vault.

Usage: python3 scripts/check_package.py <vault_dir>
Exit code 1 on any problem.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pcnos_config import (  # noqa: E402
    ARCHIVE_FOLDER, COMPLIANCE_REGISTER, CORE_KNOWLEDGE, MANIFEST, PERSONAL_FOLDERS,
    PROJECT_INSTRUCTIONS, REGISTER, UNASSIGNED_IDS, VALIDATION_TESTS)


def read(vault, rel):
    with open(os.path.join(vault, rel), encoding="utf-8") as f:
        return f.read()


def prompt_files(vault):
    out = {}
    for f in glob.glob(os.path.join(vault, "02 - Prompt Library", "*", "*.md")):
        m = re.match(r"(\d{5}) - ", os.path.basename(f))
        if m:
            out[m.group(1)] = f
    return out


def check(vault):
    problems = []
    for rel in CORE_KNOWLEDGE + (PROJECT_INSTRUCTIONS, MANIFEST, VALIDATION_TESTS, COMPLIANCE_REGISTER):
        if not os.path.isfile(os.path.join(vault, rel)):
            problems.append("missing core file: " + rel)
    if problems:
        return problems

    register = dict(re.findall(r"^- (\d{5}) — (.+?) \|", read(vault, REGISTER), re.M))
    files = prompt_files(vault)
    for pid in register:
        if pid in UNASSIGNED_IDS:
            problems.append("register lists reserved id " + pid)
        f = files.get(pid)
        if not f:
            problems.append("register id %s has no prompt file" % pid)
            continue
        text = open(f, encoding="utf-8").read()
        if not re.search(r'^id: "%s"' % pid, text, re.M):
            problems.append("%s: front-matter id mismatch" % pid)
        if not re.search(r'^version: "', text, re.M):
            problems.append("%s: no version in front matter" % pid)
        for heading in ("## Copy-ready prompt", "## Acceptance test", "## Constitutional mapping"):
            if heading not in text:
                problems.append("%s: missing '%s'" % (pid, heading))
    for pid in files:
        if pid not in register:
            problems.append("prompt file %s not in register" % pid)

    for rel in re.findall(r"^- (02 - .+\.md)$", read(vault, MANIFEST), re.M):
        if not os.path.isfile(os.path.join(vault, rel)):
            problems.append("manifest path missing: " + rel)

    tests = set(re.findall(r"^## (\d{5})", read(vault, VALIDATION_TESTS), re.M))
    for pid in register:
        if pid not in tests:
            problems.append("no validation test for " + pid)

    for pid, arts in re.findall(r"^\| (\d{5}) — .+? \| ([\d,]+) \|", read(vault, COMPLIANCE_REGISTER), re.M):
        f = files.get(pid)
        m = f and re.search(r"Articles ([\d,]+);", open(f, encoding="utf-8").read())
        if not m or m.group(1) != arts:
            problems.append("%s: articles differ between compliance register and prompt" % pid)

    return problems


def unresolved_links(vault):
    """Wiki links with no matching note. Expected while personal folders are absent."""
    paths = glob.glob(os.path.join(vault, "**", "*.md"), recursive=True)
    notes = {os.path.splitext(os.path.basename(p))[0] for p in paths}
    out = []
    for p in paths:
        rel = os.path.relpath(p, vault)
        if rel.startswith(ARCHIVE_FOLDER):
            continue
        for link in re.findall(r"\[\[([^\]|#]+)", open(p, encoding="utf-8").read()):
            if link.strip() not in notes:
                out.append("%s: [[%s]]" % (rel, link))
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    vault = sys.argv[1]
    found = check(vault)
    links = unresolved_links(vault)
    personal_present = all(
        any(n.endswith(".md") and n != "README.md" for n in os.listdir(os.path.join(vault, d)))
        for d in PERSONAL_FOLDERS if os.path.isdir(os.path.join(vault, d))
    ) and all(os.path.isdir(os.path.join(vault, d)) for d in PERSONAL_FOLDERS)
    if personal_present:
        found += ["broken link " + l for l in links]
    else:
        for l in links:
            print("NOTE link to a local-only note (expected in Git):", l)
    for p in found:
        print("FAIL", p)
    print("OK" if not found else "%d problem(s)" % len(found))
    sys.exit(1 if found else 0)
