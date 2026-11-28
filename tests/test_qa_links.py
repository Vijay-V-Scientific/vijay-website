"""Tests for tools/qa_links.py — an anchor must point at an id that exists, a
relative file must exist on disk, and off-site links must be left alone."""
import os, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from qa_html import element_ids, parse
from qa_links import check_links


def codes(html, root):
    tags = parse(html).tags
    return [f["code"] for f in check_links(tags, root, element_ids(tags))]


class TestLinks(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        (self.root / "css").mkdir()
        (self.root / "css" / "style.css").write_text("body{}")

    def test_good_internal_asset_is_not_flagged(self):
        self.assertEqual(codes('<link href="css/style.css">', self.root), [])

    def test_missing_asset_is_broken(self):
        self.assertIn("broken-asset", codes('<link href="css/nope.css">', self.root))

    def test_anchor_pointing_at_a_real_id_is_fine(self):
        self.assertEqual(codes('<body><div id="top"></div><a href="#top">x</a></body>',
                               self.root), [])

    def test_anchor_pointing_at_nothing_is_dead(self):
        self.assertIn("dead-anchor", codes('<a href="#gone">x</a>', self.root))

    def test_bare_hash_link_is_not_dead(self):
        self.assertEqual(codes('<a href="#">x</a>', self.root), [])

    def test_external_links_are_ignored(self):
        html = ('<link href="https://cdn.example/x.css">'
                '<script src="//cdn.example/y.js"></script>'
                '<a href="mailto:a@b.c">m</a>')
        self.assertEqual(codes(html, self.root), [])

    def test_query_string_on_an_existing_file_still_resolves(self):
        self.assertEqual(codes('<link href="css/style.css?v=2">', self.root), [])

    def test_root_relative_url_resolves_against_the_site_root(self):
        # regression: a leading / made pathlib throw away the site folder and
        # look at the filesystem root, so /sitemap.xml was always "missing"
        self.assertEqual(codes('<link href="/css/style.css">', self.root), [])
        self.assertEqual(codes('<link href="/missing.css">', self.root),
                         ["broken-asset"])

    def tearDown(self):
        import shutil
        shutil.rmtree(self.root, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
