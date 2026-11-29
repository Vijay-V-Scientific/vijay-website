#!/usr/bin/env python3
"""Regenerate data/repos.json from the GitHub API.

The site shows a live GitHub feed; this snapshot is what it falls back to when
the API can't be reached (offline, rate-limited, or a blocked network). Run it
occasionally — e.g. `python3 tools/refresh_repos.py` — and commit the result.
The GitHub API is the source of its own data, so no second source is needed.
"""
import json
import datetime
import urllib.request

USER = "Vijay-V-Scientific"
URL = "https://api.github.com/users/%s/repos?sort=updated" % USER
OUT = "data/repos.json"


def build_doc(live, fetched_utc):
    """The snapshot document, from the raw GitHub API list. Pure and tested."""
    repos = [{
        "name": r["name"],
        "url": r["html_url"],
        "stars": r["stargazers_count"],
        "language": r.get("language"),
        "pushed_at": r["pushed_at"],
        "fork": r["fork"],
        "description": r.get("description"),
    } for r in live]
    return {
        "source": URL,
        "note": ("Snapshot used when the live GitHub API cannot be reached "
                 "(offline, rate-limited, or blocked). Regenerate with "
                 "tools/refresh_repos.py."),
        "fetched_utc": fetched_utc,
        "repos": repos,
    }


def main():
    req = urllib.request.Request(URL, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "vijay-v-scientific site feed",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        live = json.load(r)
    doc = build_doc(live, datetime.datetime.now(
        datetime.timezone.utc).isoformat(timespec="seconds"))
    with open(OUT, "w") as f:
        json.dump(doc, f, indent=2)
        f.write("\n")
    print("wrote %d repos to %s" % (len(doc["repos"]), OUT))


if __name__ == "__main__":
    main()
