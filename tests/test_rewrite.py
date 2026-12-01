import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import rewrite  # noqa: E402


class TestRewrite(unittest.TestCase):
    def test_anchor_target_same_page_and_cross(self):
        self.assertEqual(rewrite.anchor_target("pricing", {"pricing"}), "#pricing")
        self.assertEqual(rewrite.anchor_target("pricing", {"other"}), "services.html#pricing")
        self.assertEqual(rewrite.anchor_target("home", set()), "index.html")
        self.assertEqual(rewrite.anchor_target("ghost", set()), "#ghost")

    def test_buy_button_becomes_prefilled_contact_link(self):
        tag = '<a class="btn" href="#contact" data-subject="Custom LLM agent">'
        out = rewrite.rewrite_links(tag, set())
        self.assertIn("contact.html?subject=Custom%20LLM%20agent", out)

    def test_same_page_anchor_left_alone(self):
        self.assertIn('href="#pricing"',
                      rewrite.rewrite_links('<a href="#pricing">P</a>', {"pricing"}))

    def test_non_anchor_tags_untouched(self):
        self.assertEqual(rewrite.rewrite_links("<div>x</div>", set()), "<div>x</div>")


if __name__ == "__main__":
    unittest.main()
