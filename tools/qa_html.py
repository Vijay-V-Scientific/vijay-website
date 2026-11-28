"""Parsing primitives shared by the siteqa checks.

One HTMLParser pass records start tags (name, attrs, line) and text, so every
rule can look at attributes and ids instead of regexing over markup."""
from __future__ import annotations

import json
import re
from html.parser import HTMLParser

EXTERNAL = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//|#)", re.I)
LD_JSON = re.compile(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>",
                     re.I | re.S)


def finding(level, code, msg):
    """One result line: FAIL blocks a deploy, WARN is advisory."""
    return {"level": level, "code": code, "msg": msg}


class _Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs), self.getpos()[0]))

    def handle_data(self, data):
        self.text.append(data)


def parse(text):
    """Run the parser over a whole document and return it."""
    p = _Parser()
    p.feed(text)
    p.close()
    return p


def attrs_of(tags, name=None):
    """Attribute dicts for tags named `name`, or for every tag if name is None."""
    if name is None:
        return [a for _, a, _ in tags]
    return [a for t, a, _ in tags if t == name]


def meta_names(tags):
    """Lowercased name=/property= values of every <meta>."""
    return {(a.get("name") or a.get("property") or "").lower()
            for a in attrs_of(tags, "meta")}


def element_ids(tags):
    return {a["id"] for a in attrs_of(tags) if a.get("id")}


def jsonld_blocks(text):
    """JSON-LD <script> blocks, each with its parsed payload under _json
    (None when the JSON will not parse). Read from the document text, not by
    counting parser lines: a block may sit on one line or on fifty, and
    HTMLParser reports 1-based lines while splitlines() is 0-based."""
    out = []
    for m in LD_JSON.finditer(text):
        try:
            payload = json.loads(m.group(1))
        except Exception:
            payload = None
        out.append({"_raw": m.group(0), "_json": payload})
    return out
