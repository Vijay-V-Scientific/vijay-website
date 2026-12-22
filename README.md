# V-Scientific — Lab Website

The research-lab website at [very-scientific.com](https://very-scientific.com), and the front end for the **V-Scientific API** (image, QR, CSV, text and data utilities with credit-metered billing).

## Pages

| Page | Purpose |
|---|---|
| `index.html` | Home — lab overview, what the API does |
| `services.html` | Services and pricing |
| `api.html` | API documentation for end users |
| `robotics.html` | Robotics research — LitSim, sim-to-real series |
| `notes.html` | Technical notes |
| `contact.html` | Contact form (posts to the API's mail endpoint) |

## Stack

- **Site:** static HTML/CSS/JS — no build step; `tools/assemble.py` regenerates the nav and footer into every page
- **API backend:** [vscientific-api](https://github.com/Vijay-V-Scientific/vscientific-api) — Cloudflare Workers + D1
- **Analytics:** Cloudflare Web Analytics beacon on every page
- **Deploy:** GitHub Pages from this repo (legacy build, branch `main`, site root, custom domain in `CNAME`) — `git push origin main` is the deploy, live in seconds

## Tests

Python (site build + QA checks, `unittest`):

    python -m unittest discover tests -v

JavaScript (API endpoint tables, `node:test`):

    node --test tests/

## Notes

`DEPLOY.md` predates the GitHub Pages setup and describes the old Netlify flow.
