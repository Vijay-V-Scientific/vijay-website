"""Rules about the document head: doctype, language, encoding, metadata, the
single <h1>, the canonical URL, and schema.org JSON-LD."""
from __future__ import annotations

from qa_html import attrs_of, finding, jsonld_blocks, meta_names

MUST_HAVE_META = ("description", "og:title", "og:description",
                  "og:image", "twitter:card", "viewport")


def check_head(text, tags):
    """Spec-level requirements every page must satisfy before it deploys."""
    out = []
    if not text.lstrip().lower().startswith("<!doctype html"):
        out.append(finding("FAIL", "missing-doctype", "no <!DOCTYPE html>"))
    if not any(a.get("lang") for a in attrs_of(tags, "html")):
        out.append(finding("FAIL", "missing-lang", "<html> needs lang="))
    if not any(a.get("charset") for a in attrs_of(tags, "meta")):
        out.append(finding("FAIL", "missing-charset", "no <meta charset>"))
    for want in MUST_HAVE_META:
        if want not in meta_names(tags):
            out.append(finding("FAIL", "missing-meta", f"no <meta {want}>"))
    if not attrs_of(tags, "title"):
        out.append(finding("FAIL", "missing-title", "no <title> element"))
    n_h1 = len(attrs_of(tags, "h1"))
    if n_h1 != 1:
        out.append(finding("FAIL", "h1-count", f"{n_h1} <h1> (want exactly 1)"))
    canonical = next((a.get("href") for a in attrs_of(tags, "link")
                      if a.get("rel") == "canonical"), None)
    if not canonical or not canonical.startswith("https://"):
        out.append(finding("FAIL", "canonical", "canonical missing or not https"))
    return out


def check_structured(text):
    """JSON-LD must parse when present; having none at all is advisory."""
    out = []
    blocks = jsonld_blocks(text)
    if not blocks:
        out.append(finding("WARN", "no-jsonld", "no structured data (schema.org)"))
    for b in blocks:
        if b["_json"] is None:
            out.append(finding("FAIL", "jsonld-unparseable", "bad JSON-LD block"))
    return out
