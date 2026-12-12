"""Create one result file per acceptance test from Validation Tests.

Usage: python3 scripts/make_test_kit.py <vault_dir> <out_dir>
Existing result files are never overwritten.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pcnos_config import SAFETY_TESTS, VALIDATION_TESTS, VERIFICATION_TESTS  # noqa: E402

TEMPLATE = """---
id: "{pid}"
workflow: "{name}"
priority: {priority}
verdict: not-run
---
# {pid} — {name}

## Input
{input}

## Expected
{expected}

## Actual output

## Date

## Reviewer
David

## Remediation

Set the verdict in the front matter to pass or fail.
"""


def parse(vault):
    text = open(os.path.join(vault, VALIDATION_TESTS), encoding="utf-8").read()
    out = []
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        head = block.splitlines()[0]
        m = re.match(r"(\d{5}) — (.+)", head)
        if not m:
            continue
        inp = re.search(r"\*\*Input:\*\* (.+)", block)
        exp = re.search(r"\*\*Expected:\*\* (.+)", block)
        out.append((m.group(1), m.group(2).strip(), inp.group(1).strip(), exp.group(1).strip()))
    return out


def priority(pid):
    if pid in SAFETY_TESTS:
        return 1
    if pid in VERIFICATION_TESTS:
        return 2
    return 3


def make(vault, out):
    os.makedirs(out, exist_ok=True)
    made = 0
    for pid, name, inp, exp in parse(vault):
        path = os.path.join(out, "%s.md" % pid)
        if os.path.exists(path):
            continue
        with open(path, "w", encoding="utf-8") as f:
            f.write(TEMPLATE.format(pid=pid, name=name, input=inp, expected=exp, priority=priority(pid)))
        made += 1
    return made


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print("Created %d test files." % make(sys.argv[1], sys.argv[2]))
