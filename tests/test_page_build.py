import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestPageBuild(unittest.TestCase):
    def test_page_is_reproducible_from_the_committed_data(self):
        before = open(os.path.join(ROOT, "docs", "index.html"), encoding="utf-8").read()
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build_page.py")],
                       cwd=ROOT, check=True, capture_output=True)
        after = open(os.path.join(ROOT, "docs", "index.html"), encoding="utf-8").read()
        self.assertEqual(before, after)

    def test_page_holds_no_key_and_states_provenance(self):
        html = open(os.path.join(ROOT, "docs", "index.html"), encoding="utf-8").read()
        self.assertNotIn('type="password"', html)
        self.assertIn("Real hirist MCP data", html)


if __name__ == "__main__":
    unittest.main()
