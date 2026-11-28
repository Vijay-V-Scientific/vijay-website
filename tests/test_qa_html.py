"""Tests for tools/qa_html.py — the parsing primitives every other check is
built on, so these test that tags, attributes, meta names, ids, JSON-LD and
the external-link pattern are read exactly as the rules assume."""
import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from qa_html import (EXTERNAL, attrs_of, element_ids, finding, jsonld_blocks,
                     meta_names, parse)

DOC = """<!DOCTYPE html><html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width">
<meta property="og:title" content="T"><title>T</title>
<script type="application/ld+json">{"@context": "https://schema.org"}</script>
</head><body><div id="main"><a href="#main">x</a></div></body></html>"""


class TestParse(unittest.TestCase):
    def test_records_tags_with_attributes_and_lines(self):
        tags = parse(DOC).tags
        html = [a for t, a, _ in tags if t == "html"]
        self.assertEqual(html[0]["lang"], "en")

    def test_collects_text_between_tags(self):
        self.assertIn("x", " ".join(parse(DOC).text))


class TestLookups(unittest.TestCase):
    def setUp(self):
        self.tags = parse(DOC).tags

    def test_attrs_of_filters_by_tag_name(self):
        self.assertEqual(len(attrs_of(self.tags, "meta")), 3)

    def test_attrs_of_none_returns_every_tag(self):
        self.assertGreater(len(attrs_of(self.tags)), len(attrs_of(self.tags, "meta")))

    def test_meta_names_reads_name_and_property_lowercased(self):
        names = meta_names(self.tags)
        self.assertIn("viewport", names)
        self.assertIn("og:title", names)

    def test_element_ids_collects_ids(self):
        self.assertEqual(element_ids(self.tags), {"main"})


class TestJsonLd(unittest.TestCase):
    def test_parses_a_valid_block(self):
        b = jsonld_blocks(DOC)
        self.assertEqual(len(b), 1)
        self.assertEqual(b[0]["_json"]["@context"], "https://schema.org")

    def test_block_written_on_one_line_is_found(self):
        # regression: the first version counted parser lines and missed these
        one = ('<html><head><script type="application/ld+json">'
               '{"a": 1}</script></head></html>')
        self.assertEqual(jsonld_blocks(one)[0]["_json"], {"a": 1})

    def test_multiline_block_is_found(self):
        many = ('<script type="application/ld+json">\n{\n "a": 1,\n'
                ' "b": 2\n}\n</script>')
        self.assertEqual(jsonld_blocks(many)[0]["_json"], {"a": 1, "b": 2})

    def test_two_blocks_are_both_returned(self):
        two = ('<script type="application/ld+json">{"n": 1}</script>'
               '<script type="application/ld+json">{"n": 2}</script>')
        self.assertEqual([b["_json"]["n"] for b in jsonld_blocks(two)], [1, 2])

    def test_invalid_json_is_marked_not_raised(self):
        bad = DOC.replace('{"@context": "https://schema.org"}', "{oops}")
        self.assertIsNone(jsonld_blocks(bad)[0]["_json"])

    def test_document_without_jsonld_yields_no_blocks(self):
        self.assertEqual(jsonld_blocks("<html></html>"), [])

    def test_ordinary_scripts_are_not_mistaken_for_jsonld(self):
        self.assertEqual(jsonld_blocks('<script src="js/main.js"></script>'), [])


class TestExternalPattern(unittest.TestCase):
    def test_matches_schemes_protocol_relative_and_anchors(self):
        for u in ("https://x.com/a", "mailto:a@b.c", "//cdn/x.js", "#top"):
            self.assertTrue(EXTERNAL.match(u), u)

    def test_rejects_relative_paths(self):
        for u in ("css/style.css", "assets/og.png", "index.html"):
            self.assertIsNone(EXTERNAL.match(u), u)


class TestFinding(unittest.TestCase):
    def test_finding_shape_is_a_dict_with_level_code_msg(self):
        f = finding("FAIL", "some-code", "message")
        self.assertEqual(f, {"level": "FAIL", "code": "some-code", "msg": "message"})


if __name__ == "__main__":
    unittest.main()
