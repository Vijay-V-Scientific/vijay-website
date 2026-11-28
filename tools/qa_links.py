"""Link and asset rules: an internal anchor must have a target, and a
referenced relative file must exist. Absolute http(s) links are left to a
live check, since they point off this machine."""
from __future__ import annotations

from qa_html import EXTERNAL, finding


def check_links(tags, root, ids):
    out = []
    for tag, a, line in tags:
        ref = a.get("href") or a.get("src")
        if not ref:
            continue
        if ref.startswith("#"):
            if len(ref) > 1 and ref[1:] not in ids:
                out.append(finding("FAIL", "dead-anchor",
                              f"{tag} -> {ref} has no target (line {line})"))
        elif not EXTERNAL.match(ref):
            # A leading / is relative to the SITE root, not the filesystem
            # root: without the strip, pathlib drops `root` entirely and every
            # root-relative href is falsely reported broken.
            path = ref.split("#")[0].split("?")[0].lstrip("/")
            target = root / path
            if not target.exists():
                out.append(finding("FAIL", "broken-asset",
                              f"{tag} -> {ref} does not exist (line {line})"))
    return out
