"""Tests for tools/qa_head.py — head/spec rules. Each test breaks exactly one
thing and expects exactly that finding, so a passing suite means no rule can
silently stop working."""
import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from qa_head import check_head, check_structured
from qa_html import parse

GOOD = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Good page</title>
<meta name="description" content="d">
<meta property="og:title" content="t"><meta property="og:description" content="d">
<meta property="og:image" content="i.png"><meta name="twitter:card" content="summary">
<meta name="viewport" content="width=device-width">
<link rel="canonical" href="https://vijay-v-scientific.com/">
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "Person", "name": "Vijay"}</script>
</head><body><h1>One heading</h1></body></html>"""


def codes(text):
    p = parse(text)
    return [f["code"] for f in check_head(text, p.tags) + check_structured(text)]


class TestHead(unittest.TestCase):
    def test_a_well_formed_head_produces_no_findings(self):
        self.assertEqual(codes(GOOD), [])

    def test_missing_doctype(self):
        self.assertIn("missing-doctype", codes(GOOD.replace("<!DOCTYPE html>", "")))

    def test_missing_lang(self):
        self.assertIn("missing-lang", codes(GOOD.replace(' lang="en"', "")))

    def test_missing_charset(self):
        self.assertIn("missing-charset", codes(GOOD.replace('<meta charset="utf-8">', "")))

    def test_missing_title(self):
        self.assertIn("missing-title", codes(GOOD.replace("<title>Good page</title>", "")))

    def test_each_required_meta_is_named(self):
        for meta in ('<meta name="description" content="d">',
                     '<meta property="og:title" content="t">',
                     '<meta property="og:image" content="i.png">',
                     '<meta name="twitter:card" content="summary">'):
            with self.subTest(meta=meta):
                self.assertIn("missing-meta", codes(GOOD.replace(meta, "")))

    def test_two_h1s_are_flagged(self):
        self.assertIn("h1-count", codes(GOOD.replace("<h1>One heading</h1>", "<h1>a</h1><h1>b</h1>")))

    def test_no_h1_is_flagged(self):
        self.assertIn("h1-count", codes(GOOD.replace("<h1>One heading</h1>", "")))

    def test_http_canonical_is_flagged(self):
        self.assertIn("canonical", codes(GOOD.replace("https://vijay-v-scientific.com/",
 "http://vijay-v-scientific.com/")))


class TestStructured(unittest.TestCase):
    def test_no_jsonld_is_a_warning_not_a_failure(self):
        f = check_structured(GOOD.replace(
            '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "Person", "name": "Vijay"}</script>', ""))
        self.assertEqual([(x["level"], x["code"]) for x in f], [("WARN", "no-jsonld")])

    def test_unparseable_jsonld_is_a_failure(self):
        doc = GOOD.replace('"@context": "https://schema.org", "@type": "Person", "name": "Vijay"', "{bad")
        self.assertIn("jsonld-unparseable", [x["code"] for x in check_structured(doc)])


if __name__ == "__main__":
    unittest.main()
