"""Drift guard between the quote tool (js/offer-spec.js) and the prices shown
on the page (index.html).

A JS unit test can assert the tool's numbers match a hardcoded dict — but that
dict can itself drift from the page. This test reads both real sources: it
parses the base prices out of offer-spec.js and checks that each one, formatted
the way the site shows it (£1,500), actually appears in index.html. Change a
price on one side and forget the other -> this fails."""
import re, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OFFER_JS = ROOT / "js" / "offer-spec.js"
INDEX = ROOT / "index.html"


def base_prices_from_js():
    """Return {name: base} parsed from the SERVICES array in offer-spec.js."""
    text = OFFER_JS.read_text(encoding="utf-8")
    # Each entry looks like: { id: 'x', name: 'Some Name', base: 1500 ... }
    entries = re.findall(
        r"name:\s*'([^']+)'[^}]*?base:\s*(\d+)", text, re.DOTALL
    )
    return {name: int(base) for name, base in entries}


def show(n):
    """Format a GBP integer the way the page prints it: £1,500."""
    return f"£{n:,}"


class TestOfferPrices(unittest.TestCase):
    def setUp(self):
        self.prices = base_prices_from_js()
        # The prices can live on any page after the multi-page split, so scan
        # every page in the site root, not just the home page.
        self.pages = "\n".join(
            p.read_text(encoding="utf-8") for p in sorted(ROOT.glob("*.html"))
        )

    def test_parser_found_all_six_services(self):
        # If the regex misses (e.g. someone renames fields), don't pass vacuously.
        self.assertEqual(len(self.prices), 6, f"expected 6 services, parsed {self.prices}")

    def test_every_tool_price_is_printed_on_the_page(self):
        for name, base in self.prices.items():
            self.assertIn(
                show(base),
                self.pages,
                f"the quote tool charges {show(base)} for {name!r}, but "
                f"that string is nowhere in the site pages — the prices drifted.",
            )

    def test_no_absurd_price(self):
        # Sanity: nothing below a fiver or above half a million is a real quote.
        for name, base in self.prices.items():
            self.assertGreaterEqual(base, 200, name)
            self.assertLess(base, 500_000, name)


if __name__ == "__main__":
    unittest.main()
