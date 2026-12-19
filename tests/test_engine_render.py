import json
import os
import tempfile
import unittest

from replyodds import engine, render
from replyodds.cli import main

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURE = os.path.join(ROOT, "fixtures", "example.json")


def load():
    return json.load(open(FIXTURE, encoding="utf-8"))


class TestEngine(unittest.TestCase):
    def setUp(self):
        self.d = load()
        self.a = engine.analyze(self.d["job"], self.d["company"], self.d["pool"], self.d["insights"], 78)

    def test_reply_rate_and_interval(self):
        f = self.a["funnel"]
        self.assertEqual(f["applied"], 191)
        self.assertLess(f["reply_low"], f["reply_rate"])
        self.assertGreater(f["reply_high"], f["reply_rate"])

    def test_odds_is_the_product_of_two_rates(self):
        o = self.a["odds"]
        self.assertAlmostEqual(o["value"], round(o["reply_rate"] * o["move_given_reply"], 4))

    def test_rank(self):
        r = self.a["rank"]
        self.assertEqual(r["pool"], 12)
        self.assertEqual(r["top_score"], 91)
        self.assertTrue(0.0 <= r["percentile"] <= 1.0)

    def test_pay_gap(self):
        self.assertTrue(self.a["pay"]["below_median"])
        self.assertIn("below", self.a["pay"]["note"])

    def test_verdict_has_a_sentence(self):
        self.assertTrue(self.a["verdict"]["line"])
        self.assertTrue(self.a["verdict"]["label"])

    def test_empty_funnel_says_no_data(self):
        a = engine.analyze({"title": "x"}, None, None, None)
        self.assertEqual(a["verdict"]["label"], "no data")
        self.assertIsNone(a["odds"])

    def test_small_sample_is_unproven(self):
        a = engine.analyze({"funnel": {"applied": 3, "heard_back": 2, "moved_forward": 1}})
        self.assertEqual(a["verdict"]["label"], "unproven")

    def test_deterministic(self):
        b = engine.analyze(self.d["job"], self.d["company"], self.d["pool"], self.d["insights"], 78)
        self.assertEqual(self.a, b)


class TestRender(unittest.TestCase):
    def setUp(self):
        self.data = json.load(open(os.path.join(ROOT, "docs", "data.json"), encoding="utf-8"))
        self.html = render.render(self.data)

    def test_placeholder_replaced(self):
        self.assertNotIn("__DATA_JSON__", self.html)

    def test_no_remote_scripts(self):
        self.assertNotRegex(self.html, r'<script[^>]+src="http')

    def test_token_is_never_persisted(self):
        for bad in ("localStorage", "sessionStorage", "document.cookie", "indexedDB"):
            self.assertNotIn(bad, self.html)

    def test_token_field_is_masked(self):
        self.assertIn('type="password"', self.html)

    def test_labels_the_fixture(self):
        self.assertIn("Fixture data", self.html)

    def test_escaping(self):
        data = json.loads(json.dumps(self.data))
        data["analysis"]["verdict"]["line"] = "</script><script>alert(1)</script>"
        self.assertNotIn("</script><script>alert(1)", render.render(data))


class TestCli(unittest.TestCase):
    def test_all_writes_both(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, "data.json")
            p = os.path.join(tmp, "index.html")
            self.assertEqual(main(["all", "--fixture", FIXTURE, "--data", d, "--page", p]), 0)
            self.assertTrue(os.path.getsize(d) > 500)
            self.assertTrue(os.path.getsize(p) > 5000)

    def test_live_without_a_token_fails_loudly(self):
        import contextlib, io
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = main(["live", "--job", "x", "--token", ""])
        self.assertEqual(rc, 3)
        self.assertIn("hirist MCP unavailable", err.getvalue())


if __name__ == "__main__":
    unittest.main()
