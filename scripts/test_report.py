"""Summarise acceptance-test results and update the compliance register.

Usage: python3 scripts/test_report.py <tests_dir> [<vault_dir> --write]

Reads `verdict:` and `date` from each result file. With --write, replaces the
Runtime column in the Constitutional Compliance Register.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pcnos_config import COMPLIANCE_REGISTER  # noqa: E402

LABEL = {"pass": "Pass", "fail": "Fail", "not-run": "Not run"}


def results(tests_dir):
    out = {}
    for f in sorted(glob.glob(os.path.join(tests_dir, "[0-9][0-9][0-9][0-9][0-9].md"))):
        text = open(f, encoding="utf-8").read()
        pid = os.path.basename(f)[:5]
        verdict = re.search(r'^verdict: (\S+)', text, re.M)
        date = re.search(r"^## Date\n(\S.*)$", text, re.M)
        v = verdict.group(1) if verdict else "not-run"
        out[pid] = (v, date.group(1).strip() if date else "")
    return out


def runtime_cell(v, date):
    label = LABEL.get(v, v)
    return "%s %s" % (label, date) if date and v != "not-run" else label


def update_register(vault, res):
    path = os.path.join(vault, COMPLIANCE_REGISTER)
    lines = open(path, encoding="utf-8").read().split("\n")
    for i, line in enumerate(lines):
        m = re.match(r"^\| (\d{5}) — ", line)
        if m and m.group(1) in res:
            cells = line.split("|")
            cells[-2] = " %s " % runtime_cell(*res[m.group(1)])
            lines[i] = "|".join(cells)
    open(path, "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 4):
        raise SystemExit(__doc__)
    res = results(sys.argv[1])
    counts = {}
    for v, _ in res.values():
        counts[v] = counts.get(v, 0) + 1
    print(", ".join("%s: %d" % (LABEL.get(k, k), n) for k, n in sorted(counts.items())))
    if len(sys.argv) == 4 and sys.argv[3] == "--write":
        update_register(sys.argv[2], res)
        print("Compliance register updated.")
