#!/usr/bin/env python3
"""Refresh data/endpoints.json — the website's API-reference snapshot.

The source of truth is the vscientific-api worker's committed
data/endpoints.json (~/vijay-api-worker), which its own tools/export_endpoints.py
regenerates from app.openapi() — so the descriptions are the endpoint
docstrings and the per-call costs are the plans._COST table. The worker's
export is the only place that has the cost data, so this script copies from
there and validates the shape, rather than re-deriving anything.

Run:  python3 tools/refresh_endpoints.py     then commit the result.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# The worker repo sits in the home dir, not next to this project; the
# VSCIENTIFIC_API_WORKER env var overrides for anyone with a different layout.
WORKER = Path(__import__("os").environ.get(
    "VSCIENTIFIC_API_WORKER", str(ROOT.parents[1] / "vijay-api-worker")))
SOURCE = WORKER / "data" / "endpoints.json"
OUT = ROOT / "data" / "endpoints.json"

NOTE = ("Offline snapshot of the vscientific-api endpoint list. Copied and "
        "validated from the worker repo's committed data/endpoints.json "
        "(itself regenerated from app.openapi() by "
        "tools/export_endpoints.py there). Refresh with "
        "tools/refresh_endpoints.py.")


def validate(doc):
    """Check a snapshot document has the exact shape the site's renderer
    reads. Raises ValueError on anything unexpected; returns endpoint count."""
    if not isinstance(doc, dict):
        raise ValueError("snapshot must be a JSON object")
    eps = doc.get("endpoints")
    if not isinstance(eps, list) or not eps:
        raise ValueError("endpoints must be a non-empty list")
    for i, e in enumerate(eps):
        if not isinstance(e, dict):
            raise ValueError(f"endpoint {i} is not an object: {e!r}")
        if e.get("method") not in ("GET", "POST"):
            raise ValueError(f"endpoint {i} method {e.get('method')!r} "
                             f"is not GET/POST")
        path = e.get("path")
        if not isinstance(path, str) or not path.startswith("/") or len(path) < 2:
            raise ValueError(f"endpoint {i} path {path!r} is not an absolute "
                             f"path")
        desc = e.get("description")
        if not isinstance(desc, str) or not desc.strip():
            raise ValueError(f"endpoint {i} ({path}) has no description")
        if not isinstance(e.get("cost"), int) or e["cost"] < 0:
            raise ValueError(f"endpoint {i} ({path}) cost {e.get('cost')!r} "
                             f"is not a non-negative int")
    if doc.get("count") != len(eps):
        raise ValueError(f"count {doc.get('count')!r} != {len(eps)} endpoints")
    return len(eps)


def build_doc(doc):
    """Return the site snapshot: the worker doc, provenance added. Pure."""
    validate(doc)
    return {
        "source": str(SOURCE),
        "note": NOTE,
        "generated": doc.get("generated"),
        "name": doc.get("name"),
        "version": doc.get("version"),
        "count": doc["count"],
        "endpoints": doc["endpoints"],
    }


def main():
    if not SOURCE.exists():
        sys.exit(f"worker snapshot not found: {SOURCE} "
                 f"(run tools/export_endpoints.py in the worker repo first)")
    doc = json.loads(SOURCE.read_text())
    out = build_doc(doc)
    OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {out['count']} endpoints to {OUT}")


if __name__ == "__main__":
    main()
