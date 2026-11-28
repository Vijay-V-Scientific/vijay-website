"""Accessibility basics the markup makes cheap to check: images need alt
text, form fields need a label, videos need a poster or a name, and the page
should have a nav landmark."""
from __future__ import annotations

from qa_html import attrs_of, finding


def check_media_accessibility(tags):
    out = []
    for a in attrs_of(tags, "img"):
        if a.get("alt") is None:
            out.append(finding("FAIL", "img-alt", f'<img {a.get("src")}> has no alt'))
    for a in attrs_of(tags, "video"):
        if not (a.get("poster") or a.get("aria-label")):
            out.append(finding("WARN", "video-label", "video without poster/aria-label"))
    labels = {a.get("for") for a in attrs_of(tags, "label") if a.get("for")}
    for a in attrs_of(tags, "input") + attrs_of(tags, "textarea") + attrs_of(tags, "select"):
        if a.get("type") in (None, "text", "email", "search"):
            if not (a.get("id") in labels or a.get("aria-label")
                    or a.get("placeholder")):
                out.append(finding("FAIL", "field-label",
                              f'<input {a.get("name") or a.get("id")}> has no label'))
    if not attrs_of(tags, "nav"):
        out.append(finding("WARN", "no-nav", "no <nav> landmark"))
    return out
