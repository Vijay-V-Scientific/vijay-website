"""Build the 7-page V-Scientific site from the saved one-pager snapshot.

The original site was one long page, so on mobile a visitor scrolled through
everything at once. This script splits it into seven focused pages (Home,
Work, Robotics, Services, API, Notes, Contact). The work is done by small
modules — see siteconsts, pages, sections, rewrite, assemble — and this file
is just the command-line driver that ties them together.

    cd ~/projects/vijay-website && python3 tools/build_pages.py

Re-runnable: it only reads the snapshot, never the live index.html.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from assemble import assemble
from pages import PAGES
from sections import parse_sections
from siteconsts import ROOT, SRC


def main():
    src = SRC.read_text(encoding="utf-8")
    sections = parse_sections(src)
    have = set(sections)
    for spec in PAGES:
        missing = [s for s in spec["sections"] if s not in have]
        if missing:
            raise SystemExit(f"{spec['file']}: source has no sections {missing}. Have: {sorted(have)}")
        out = ROOT / spec["file"]
        out.write_text(assemble(spec, sections), encoding="utf-8")
        print(f"wrote {spec['file']:16s} ({len(spec['sections'])} sections)")
    print(f"{len(PAGES)} pages built from {SRC.name}")


if __name__ == "__main__":
    main()
