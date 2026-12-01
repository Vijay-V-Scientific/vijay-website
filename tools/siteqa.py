"""siteqa — audit the V-Scientific site before it ships.

The rules live in qa_head, qa_links, qa_access and qa_claims; this module runs
them in order over one page and prints the report. From the repo root:

    python3 tools/siteqa.py              # report on index.html in the cwd
    python3 tools/siteqa.py --strict     # exit 1 if anything FAILED

Each finding carries a stable code, so a regression can be named and tested.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from qa_access import check_media_accessibility
from qa_claims import check_claims, check_duplicates
from qa_head import check_head, check_structured
from qa_html import element_ids, finding, parse
from qa_links import check_links


def audit(root, entry="index.html"):
    """Every finding for one page in a site folder."""
    root = Path(root)
    page = root / entry
    if not page.is_file():
        return [finding("FAIL", "missing-entry", f"{entry} not found")]
    text = page.read_text(encoding="utf-8", errors="replace")
    p = parse(text)
    tags = p.tags
    out = check_head(text, tags)
    out += check_structured(text)
    out += check_links(tags, root, element_ids(tags))
    out += check_media_accessibility(tags)
    out += check_claims(p.text)
    out += check_duplicates(root / "assets")
    return out


def audit_page(root, entry):
    """Findings for ONE page, without the whole-site duplicate check."""
    root = Path(root)
    page = root / entry
    if not page.is_file():
        return [finding("FAIL", "missing-entry", f"{entry} not found")]
    text = page.read_text(encoding="utf-8", errors="replace")
    p = parse(text)
    tags = p.tags
    out = check_head(text, tags)
    out += check_structured(text)
    out += check_links(tags, root, element_ids(tags))
    out += check_media_accessibility(tags)
    out += check_claims(p.text)
    return out


def audit_all(root):
    """Audit every page in the site root; the asset-duplicate check runs once."""
    root = Path(root)
    entries = sorted(p.name for p in root.glob("*.html"))
    out = []
    for entry in entries:
        out += [dict(f, page=entry) for f in audit_page(root, entry)]
    out += [dict(f, page="(site)") for f in check_duplicates(root / "assets")]
    return out


def report(findings, stream=None):
    """Print the findings (each may carry a page tag) and return the FAIL count."""
    fails = sum(f["level"] == "FAIL" for f in findings)
    for f in findings:
        where = f" [{f['page']}]" if f.get("page") else ""
        print(f"{f['level']:4}  {f['code']:24} {where} {f['msg']}".rstrip(),
              file=stream)
    print(f"\n{len(findings)} findings: {fails} FAIL, "
          f"{len(findings) - fails} WARN", file=stream)
    return fails


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    strict = "--strict" in argv
    pos = [a for a in argv if not a.startswith("--")]
    root = Path(pos[0]) if pos else Path.cwd()
    fails = report(audit_all(root))       # audit every page
    return 1 if strict and fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
