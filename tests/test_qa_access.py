"""Tests for tools/qa_access.py — images need alt text, fields need labels,
videos need a poster or a name, and a page should have a <nav>.

Assertions target one rule code at a time rather than comparing the whole
finding list: the module runs several independent rules, and a test that
demanded "no findings at all" would break whenever any other rule fires."""
import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from qa_access import check_media_accessibility
from qa_html import parse


def hits(html, code):
    """How many findings with this rule code the fragment produces."""
    return [f["code"] for f in check_media_accessibility(parse(html).tags)].count(code)


class TestAltText(unittest.TestCase):
    def test_image_without_alt_fails(self):
        self.assertEqual(hits('<img src="a.png">', "img-alt"), 1)

    def test_image_with_empty_alt_is_allowed(self):
        # alt="" is the correct markup for a decorative image
        self.assertEqual(hits('<img src="a.png" alt="">', "img-alt"), 0)

    def test_image_with_alt_passes(self):
        self.assertEqual(hits('<img src="a.png" alt="LitSim arm demo">', "img-alt"), 0)

    def test_every_unlabelled_image_is_counted_not_just_the_first(self):
        self.assertEqual(hits('<img src="a.png"><img src="b.png">', "img-alt"), 2)


class TestFieldLabels(unittest.TestCase):
    def test_input_with_matching_label_for_passes(self):
        self.assertEqual(hits('<label for="e">Email</label><input id="e" type="email">',
                              "field-label"), 0)

    def test_input_with_aria_label_passes(self):
        self.assertEqual(hits('<input type="text" aria-label="QR text">', "field-label"), 0)

    def test_bare_input_fails(self):
        self.assertEqual(hits('<input type="text" name="x">', "field-label"), 1)

    def test_hidden_and_button_inputs_need_no_label(self):
        html = '<input type="hidden" name="t"><input type="submit" value="Go">'
        self.assertEqual(hits(html, "field-label"), 0)

    def test_textarea_and_select_are_checked_too(self):
        self.assertEqual(hits('<textarea name="m"></textarea>', "field-label"), 1)
        self.assertEqual(hits('<select name="s"></select>', "field-label"), 1)


class TestVideoLabels(unittest.TestCase):
    def test_video_without_poster_or_name_warns(self):
        self.assertEqual(hits("<video src='v.mp4'></video>", "video-label"), 1)

    def test_video_with_poster_is_fine(self):
        self.assertEqual(hits("<video src='v.mp4' poster='p.jpg'></video>", "video-label"), 0)

    def test_video_with_aria_label_is_fine(self):
        self.assertEqual(hits("<video src='v.mp4' aria-label='demo'></video>",
                              "video-label"), 0)


class TestLandmarks(unittest.TestCase):
    def test_page_without_nav_warns(self):
        self.assertEqual(hits("<body><p>hi</p></body>", "no-nav"), 1)

    def test_page_with_nav_is_fine(self):
        self.assertEqual(hits("<body><nav><a href='#'>x</a></nav></body>", "no-nav"), 0)


if __name__ == "__main__":
    unittest.main()
