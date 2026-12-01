"""Rewrite internal links so each page points at the page that now holds its
target: same-page anchors stay, cross-page anchors become page.html#id, and a
Buy/Get-this button becomes contact.html?subject=... so the form pre-fills."""
import re
from urllib.parse import quote

from pages import SECTION_PAGE


def anchor_target(x, on_page):
    if x in on_page:
        return "#" + x
    if x == "home":
        return "index.html"
    page = SECTION_PAGE.get(x)
    if page:
        return (page if page == "index.html" else page) + "#" + x
    return "#" + x


def rewrite_anchor(m, on_page):
    tag = m.group(0)
    if 'data-subject=' in tag and 'href="#contact"' in tag:
        subj = re.search(r'data-subject="([^"]*)"', tag).group(1)
        return tag.replace('href="#contact"', 'href="contact.html?subject=' + quote(subj) + '"')
    hx = re.search(r'href="#([^"]+)"', tag)
    if hx:
        x = hx.group(1)
        return tag.replace('href="#' + x + '"', 'href="' + anchor_target(x, on_page) + '"')
    return tag


def rewrite_links(html, on_page):
    return re.sub(r"<a\b[^>]*>", lambda m: rewrite_anchor(m, on_page), html)
