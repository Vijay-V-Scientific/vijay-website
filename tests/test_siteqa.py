"""Tests for tools/siteqa.py — the runner: audit() combines every rule set,
report() prints, main() returns the right exit code. The exit-code tests cover
a real bug found by hand: with `1 if strict and report(...)`, Python skipped
report() entirely when --strict was absent, so the tool printed nothing."""
import io, sys, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import siteqa
from siteqa import audit, main, report

PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>P</title><meta name="description" content="d">
<meta property="og:title" content="t"><meta property="og:description" content="d">
<meta property="og:image" content="i.png"><meta name="twitter:card" content="summary">
<meta name="viewport" content="width=device-width">
<link rel="canonical" href="https://vijay-v-scientific.com/">
<link rel="stylesheet" href="css/style.css">
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "Person"}</script>
</head><body><nav><a href="#top">x</a></nav><div id="top"><h1>P</h1>
<img src="i.png" alt="demo">
<p>Measured headless: 3.0 mm.</p></div></body></html>"""


def fixture(**extra):
    root = Path(tempfile.mkdtemp())
    (root / "css").mkdir()
    (root / "css" / "style.css").write_text("body{}")
    (root / "assets").mkdir()
    (root / "i.png").write_bytes(b"\x89PNG fake")
    (root / "index.html").write_text(PAGE)
    for name, body in extra.items():
        (root / name).write_text(body)
    return root


class TestAudit(unittest.TestCase):
    def test_a_clean_site_produces_no_findings_at_all(self):
        self.assertEqual(audit(fixture()), [])

    def test_missing_entry_is_the_only_finding_reported(self):
        f = audit(Path(tempfile.mkdtemp()))
        self.assertEqual([x["code"] for x in f], ["missing-entry"])

    def test_findings_from_several_rule_sets_reach_one_report(self):
        root = fixture()
        html = (root / "index.html").read_text()
        (root / "index.html").write_text(
            html.replace('alt="demo"', "").replace("css/style.css", "css/missing.css"))
        codes = [x["code"] for x in audit(root)]
        self.assertIn("broken-asset", codes)   # from qa_links
        self.assertIn("img-alt", codes)        # from qa_access


class TestReport(unittest.TestCase):
    def test_report_returns_the_fail_count_and_prints_every_line(self):
        f = [{"level": "FAIL", "code": "x", "msg": "one"},
             {"level": "WARN", "code": "y", "msg": "two"}]
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(report(f), 1)
        out = buf.getvalue()
        self.assertIn("one", out)
        self.assertIn("two", out)
        self.assertIn("2 findings: 1 FAIL, 1 WARN", out)


class TestMain(unittest.TestCase):
    def test_main_prints_a_summary_even_without_strict(self):
        root = fixture()
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main([str(root)])
        self.assertIn("findings:", buf.getvalue())   # regression: was silent
        self.assertEqual(code, 0)

    def test_main_returns_1_under_strict_when_a_check_fails(self):
        root = fixture()
        (root / "index.html").write_text("<html><body>no head at all</body></html>")
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(main([str(root), "--strict"]), 1)

    def test_main_returns_0_under_strict_on_a_clean_site(self):
        root = fixture()
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(main([str(root), "--strict"]), 0)

    def test_main_defaults_to_the_current_directory(self):
        root = fixture()
        cwd = Path.cwd()
        try:
            import os
            os.chdir(root)
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(main([]), 0)
        finally:
            os.chdir(cwd)


if __name__ == "__main__":
    unittest.main()
