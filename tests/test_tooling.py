import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import build_claude_bundle  # noqa: E402
import check_package  # noqa: E402
import make_test_kit  # noqa: E402
import test_report  # noqa: E402
from pcnos_config import VAULT_DIR, is_personal  # noqa: E402

VAULT = os.path.join(ROOT, VAULT_DIR)


class ToolingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_vault_passes_checks(self):
        self.assertEqual(check_package.check(VAULT), [])

    def test_broken_vault_fails(self):
        copy = os.path.join(self.tmp, "v")
        shutil.copytree(VAULT, copy)
        target = os.path.join(copy, "02 - Prompt Library", "02 - Executive Function",
                              "84104 - Single-Next-Action Assistant.md")
        os.remove(target)
        self.assertTrue(any("84104" in p for p in check_package.check(copy)))

    def test_consolidated_bundle(self):
        a, b = os.path.join(self.tmp, "a"), os.path.join(self.tmp, "b")
        self.assertEqual(build_claude_bundle.build(VAULT, a, strip_tests=False), 10)
        build_claude_bundle.build(VAULT, b, strip_tests=False)
        ma = open(os.path.join(a, "MANIFEST.txt")).read()
        self.assertEqual(ma, open(os.path.join(b, "MANIFEST.txt")).read())
        self.assertNotIn("Archive", ma)
        self.assertNotIn("Personal Responsibilities", ma)
        self.assertFalse(os.path.exists(os.path.join(a, "03_OPTIONAL_PRIVATE_KNOWLEDGE")))
        lib = open(os.path.join(a, "02_KNOWLEDGE", "03_04_-_Neurological_Support.md")).read()
        self.assertEqual(lib.count("## Source: "), 8)
        self.assertIn("## Acceptance test", lib)

    def test_bundle_without_test_criteria(self):
        a = os.path.join(self.tmp, "a")
        build_claude_bundle.build(VAULT, a)
        for name in os.listdir(os.path.join(a, "02_KNOWLEDGE")):
            text = open(os.path.join(a, "02_KNOWLEDGE", name)).read()
            self.assertNotIn("## Acceptance test", text)
            self.assertNotIn("Pass criteria", text)
        lib = open(os.path.join(a, "02_KNOWLEDGE", "03_03_-_Cognitive_Fatigue.md")).read()
        self.assertIn("## Constitutional mapping", lib)

    def test_individual_bundle_is_stable_and_excludes_archive(self):
        a, b = os.path.join(self.tmp, "a"), os.path.join(self.tmp, "b")
        n = build_claude_bundle.build(VAULT, a, individual=True)
        build_claude_bundle.build(VAULT, b, individual=True)
        self.assertEqual(n, 38)
        ma = open(os.path.join(a, "MANIFEST.txt")).read()
        self.assertEqual(ma, open(os.path.join(b, "MANIFEST.txt")).read())
        self.assertNotIn("Archive", ma)

    def test_kit_and_report(self):
        out = os.path.join(self.tmp, "t")
        self.assertEqual(make_test_kit.make(VAULT, out), 33)
        self.assertEqual(make_test_kit.make(VAULT, out), 0)  # never overwrites
        p = os.path.join(out, "84118.md")
        text = open(p).read().replace("verdict: not-run", "verdict: pass").replace("## Date\n", "## Date\n2026-12-12")
        open(p, "w").write(text)
        res = test_report.results(out)
        self.assertEqual(res["84118"], ("pass", "2026-12-12"))
        vault = os.path.join(self.tmp, "v")
        shutil.copytree(VAULT, vault)
        test_report.update_register(vault, res)
        reg = open(os.path.join(vault, "05 - System Development", "Constitutional Compliance Register.md")).read()
        self.assertIn("| Pass 2026-12-12 |", reg)

    def test_personal_paths(self):
        self.assertTrue(is_personal(VAULT_DIR + "/01 - Neurological Profile/x.md"))
        self.assertFalse(is_personal(VAULT_DIR + "/02 - Prompt Library/x.md"))

    def test_no_personal_files_tracked(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "privacy_guard.py"), "--all"],
                           cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)


if __name__ == "__main__":
    unittest.main()
