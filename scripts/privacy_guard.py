"""Block commits that would add personal-record files or denied text.

Usage:
  python3 scripts/privacy_guard.py            # check staged files (pre-commit)
  python3 scripts/privacy_guard.py --all      # check every tracked file (CI)

Optional deny list: one term per line in ~/.pcnos-denylist (kept outside Git).
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pcnos_config import is_personal  # noqa: E402

DENYLIST = os.path.expanduser("~/.pcnos-denylist")
ALLOWED_PLACEHOLDER = "README.md"


def git(*args):
    return subprocess.run(["git"] + list(args), capture_output=True, text=True, check=True).stdout


def main(all_files):
    if all_files:
        paths = git("ls-files", "-z").split("\0")
    else:
        paths = git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z").split("\0")
    paths = [p for p in paths if p]
    terms = []
    if os.path.isfile(DENYLIST):
        terms = [t.strip().lower() for t in open(DENYLIST, encoding="utf-8") if t.strip()]
    problems = []
    for p in paths:
        if is_personal(p) and os.path.basename(p) != ALLOWED_PLACEHOLDER:
            problems.append("personal-record file: " + p)
            continue
        if terms and os.path.isfile(p):
            text = open(p, encoding="utf-8", errors="ignore").read().lower()
            hits = [t for t in terms if t in text]
            if hits:
                problems.append("%s contains %d denied term(s)" % (p, len(hits)))
    for msg in problems:
        print("BLOCKED", msg)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main("--all" in sys.argv))
