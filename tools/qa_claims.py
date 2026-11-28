"""The site's own rule, and the one that makes it a research site: a measured
claim must sit next to its evidence. Also flags byte-identical duplicate
assets left behind by re-renders."""
from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from pathlib import Path

from qa_html import finding

# Dimensional performance units only. Lookarounds, not \b: \b is wrong after a
# unit that is not a word character. % is deliberately absent — on this site it
# marks a protocol spec ("±20% mass") or a price ("50% up front"), never a
# measured result, and matching it produced a false warning on every audit.
# The cost: a future "95% success rate" would not be checked.
NUMERIC_CLAIM = re.compile(
    r"(?<![\w.])\d+(?:\.\d+)?\s*(?:mm|cm|µm|um|fps|Hz|ms)(?![\w%])")
EVIDENCE = ("measured", "reproduc", "method", "seed", "benchmark", "csv",
            "json", "arxiv", "doi", "script", "headless", "zero tuning", "raw")


def check_claims(text_blocks, window=400):
    """Every number with a unit needs an evidence word within `window`
    characters on either side, or the claim is unverifiable as written.

    Whitespace is collapsed first so that `window` means about 400 characters
    of prose, not 400 characters of HTML indentation."""
    out = []
    body = re.sub(r"\s+", " ", " ".join(text_blocks)).strip()
    for m in NUMERIC_CLAIM.finditer(body):
        near = body[max(0, m.start() - window):m.end() + window].lower()
        if not any(k in near for k in EVIDENCE):
            out.append(finding("WARN", "claim-without-evidence",
                          f'number "{m.group(0).strip()}" with no method/data nearby'))
    return out


def check_duplicates(folder):
    """Byte-identical files in one folder: usually leftovers of a re-render."""
    folder = Path(folder)
    if not folder.is_dir():
        return []
    by_digest = defaultdict(list)
    for f in sorted(folder.rglob("*")):
        if f.is_file():
            by_digest[hashlib.md5(f.read_bytes()).hexdigest()].append(f.name)
    return [finding("WARN", "duplicate-asset", f"{names} are byte-identical")
            for names in by_digest.values() if len(names) > 1]
