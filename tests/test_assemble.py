import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from assemble import assemble, head_for, nav_for  # noqa: E402


def spec(**over):
    s = dict(file="demo.html", nav="home", title="T", desc="D",
             pagehero=("Hero title", "Hero sub"),
             sections=["pricing"], scripts=["js/main.js"])
    s.update(over)
    return s


def sections():
    return {"pricing": '<section id="pricing"><h2>Pricing</h2>'
                       '<a href="#contact" data-subject="X">Buy</a></section>'}


class TestAssemble(unittest.TestCase):
    def test_canonical_is_per_page(self):
        self.assertIn('href="https://vijay-v-scientific.com/demo.html"', head_for(spec()))
        self.assertIn('href="https://vijay-v-scientific.com/">',
                      head_for(spec(file="index.html")))

    def test_nav_marks_exactly_one_active(self):
        nav = nav_for("home")
        self.assertIn('<a href="index.html" class="nav-link active">Home</a>', nav)
        self.assertEqual(nav.count("nav-link active"), 1)
        self.assertEqual(nav.count('class="nav-link"'), 6)

    def test_assemble_one_h1_rewrites_and_includes_scripts(self):
        html = assemble(spec(), sections())
        self.assertEqual(html.count("<h1"), 1)
        self.assertIn("contact.html?subject=X", html)
        self.assertIn('src="js/main.js"', html)
        self.assertTrue(html.strip().startswith("<!DOCTYPE html>"))

    def test_assemble_no_pagehero_uses_sections_h1(self):
        s = spec()
        del s["pagehero"]
        html = assemble(s, {"pricing": '<section id="pricing"><h1>Only H1</h1></section>'})
        self.assertEqual(html.count("<h1"), 1)


if __name__ == "__main__":
    unittest.main()
