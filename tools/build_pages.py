"""Build the 7-page V-Scientific site from the saved one-pager snapshot.

The original site was one long page, so on mobile a visitor scrolled through
everything at once. This script splits it into seven focused pages (Home,
Work, Robotics, Services, API, Notes, Contact). It extracts every top-level
<section> from tools/onepage.source.html verbatim and wraps it in a fresh
head, navigation bar, page hero and footer — so no video URL, price or piece
of markup is ever retyped. Internal anchors are rewritten to point at the
page that now holds them.

    cd ~/projects/vijay-website && python3 tools/build_pages.py

Re-runnable: it only reads the snapshot, never the live index.html.
"""
from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "tools" / "onepage.source.html"
BASE = "https://vijay-v-scientific.com"

# ---- head links shared by every page-----
HEAD_LINKS = '''    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="theme-color" content="#06060f">
    <meta name="author" content="Vijay Yadav">
    <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
    <link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
    <link rel="stylesheet" href="css/style.css">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.19.1/dist/katex.min.css" crossorigin="anonymous">
    <link rel="sitemap" type="application/xml" href="/sitemap.xml">'''

JSONLD = '''    <script type="application/ld+json">
    {
      "@context": "https://schema.org",
      "@graph": [
        {"@type": "Person", "name": "Vijay Yadav", "url": "https://vijay-v-scientific.com/",
         "jobTitle": "AI & Robotics Engineer", "email": "vijay.v.scientific@gmail.com",
         "knowsAbout": ["Machine Learning", "Computer Vision", "Large Language Models", "Robotics", "Reinforcement Learning", "Software as a Service"],
         "alumniOf": {"@type": "CollegeOrUniversity", "name": "University of Hertfordshire"}},
        {"@type": "ProfessionalService", "name": "V-Scientific — AI & Robotics Engineering",
         "brand": {"@type": "Brand", "name": "V-Scientific"}, "founder": "Vijay Yadav",
         "url": "https://vijay-v-scientific.com/", "email": "vijay.v.scientific@gmail.com",
         "priceRange": "£££", "areaServed": "Worldwide",
         "description": "Fixed-price AI, machine learning, computer vision, LLM agent and robotics engineering services, plus a developer API, paid tools and licensable software."}
      ]
    }
    </script>'''

# ---- navigation (shared, active item varies) -----------------------------
NAV = [
    ("Home",     "index.html",     "home"),
    ("Work",     "work.html",      "work"),
    ("Robotics", "robotics.html",  "robotics"),
    ("Services", "services.html",  "services"),
    ("API",      "api.html",       "api"),
    ("Notes",    "notes.html",     "notes"),
    ("Contact",  "contact.html",   "contact"),
]

# ---- external scripts pulled in only where they are used -----------------
THREE = '<script src="https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.min.js"></script>'
KATEX = '<script src="https://cdn.jsdelivr.net/npm/katex@0.19.1/dist/katex.min.js" crossorigin="anonymous"></script>'
QRCODE = '<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script>'
EMAILJS = ('<script src="https://cdn.jsdelivr.net/npm/@emailjs/browser@4/dist/email.min.js"></script>\n'
           '    <script>emailjs.init({ publicKey: "7b1wBp8iwugrGESbQ" });</script>')


def script_lines(names):
    out = []
    for n in names:
        if n == "three":
            out.append(THREE)
        elif n == "katex":
            out.append(KATEX)
        elif n == "qrcode":
            out.append(QRCODE)
        elif n == "emailjs":
            out.append(EMAILJS)
        else:
            out.append(f'<script src="{n}"></script>')
    return out
def parse_sections(html):
    """Return {tag: full_html} for every top-level <section>, in document order.

    Tags are the section's id, or a positional name (trust / cta) for the two
    id-less bands. Sections are flat (max nesting depth 1, verified), so a
    section runs from its <section ...> to the next <section> or the footer.
    """
    opens = [(m.start(), m.group(0)) for m in re.finditer(r"<section\b[^>]*>", html)]
    stop = html.find("<footer")
    out = {}
    pos_counter = 0
    for i, (start, tag) in enumerate(opens):
        gid = re.search(r'id="([^"]+)"', tag)
        if gid:
            key = gid.group(1)
        elif "cta-band" in tag:
            key = "cta-band"
        elif "trust" in tag:
            key = "trust"
        else:
            pos_counter += 1
            key = f"section-{pos_counter}"
        nxt = opens[i + 1][0] if i + 1 < len(opens) else stop
        end = html.rfind("</section>", start, nxt if nxt > start else stop)
        if end == -1:
            end = html.find("</section>", start)
        out[key] = html[start:end + len("</section>")].strip()
    return out
# Which page holds each section (used to rewrite in-page anchors to the right file).
SECTION_PAGE = {}

# Per-page specification: file -> sections, scripts, and page-hero copy.
PAGES = [
    dict(file="index.html", nav="home",
         title="V-Scientific — AI & Robotics Engineer | Custom ML, Computer Vision, LLM Agents & API",
         desc="Hire an AI & Robotics engineer. Fixed-price services: custom machine learning, computer vision, LLM/RAG agents and robotics prototypes. Plus a developer API, paid tools and licensable CV software. MSc AI & Robotics (with Commendation).",
         sections=["home", "trust", "about", "cta-band"],
         scripts=["js/main.js"]),
    dict(file="work.html", nav="work",
         title="Work & Sim-to-Real Benchmarks — V-Scientific",
         desc="Real results: computer vision, LLM agents and robotics projects, with a live sim-to-real benchmark of the LitSim planner — error, speed and success across five robots.",
         pagehero=("Work & results", "Selected projects and the sim-to-real benchmarks behind the LitSim planner — measured, reproducible evidence rather than slides."),
         sections=["showcase", "benchmark"],
         scripts=["js/benchmark.js", "js/main.js"]),
    dict(file="robotics.html", nav="robotics",
         title="Robotics — 3D Viewer & Playground — V-Scientific",
         desc="Drive a real robot arm in your browser. An interactive 3D viewer and playground using forward kinematics verified against MuJoCo — the same maths that runs the LitSim sim-to-real stack.",
         pagehero=("Robotics, live in your browser", "Rotate the 3D robots and drag the sliders to move a real arm. The kinematics are the same code that drives the sim-to-real planner — verified against MuJoCo to 0.1 mm."),
         sections=["viewer", "playground"],
         scripts=["three", "js/robots3d-spec.js", "js/robots3d-viewer.js", "js/robots3d.js",
                  "js/linmath.js", "js/playground-spec.js", "js/playground-viewer.js",
                  "js/playground.js", "js/main.js"]),
    dict(file="services.html", nav="services",
         title="Services, Pricing & Quote — V-Scientific",
         desc="Fixed-price AI services: ML models, computer vision, LLM agents and robotics prototypes. Build an instant quote, see pricing packages and how an engagement runs.",
         pagehero=("Services & pricing", "Fixed price agreed up front, you own the code. Pick a service and build an indicative quote in seconds, or see the packages below."),
         sections=["services", "pricing", "process"],
         scripts=["js/offer-spec.js", "js/offer.js", "js/main.js"]),
    dict(file="api.html", nav="api",
         title="Developer API, Tools & Software — V-Scientific",
         desc="A pay-as-you-go developer API for image, QR and data endpoints, paid desktop tools and licensable computer-vision software. Grab a free key and start calling in one click.",
         pagehero=("API, tools & software", "Stateless image, QR and data endpoints on pay-as-you-go credits, plus off-the-shelf tools and licensable computer-vision software."),
         sections=["api", "tools", "software", "oss"],
         scripts=["qrcode", "js/research.js", "js/main.js"]),
    dict(file="notes.html", nav="notes",
         title="Technical Notes — V-Scientific",
         desc="Short technical notes on AI and robotics: the maths and engineering behind the work, written out and rendered with real equations.",
         pagehero=("Technical notes", "Short, honest notes on the maths and engineering behind the projects — what was tried, what worked and what didn't."),
         sections=["notes"],
         scripts=["katex", "js/writing.js", "js/main.js"]),
    dict(file="contact.html", nav="contact",
         title="Contact — V-Scientific",
         desc="Start a project with an independent AI & Robotics engineer. A free 20-minute call, a fixed-price quote and code you own. Replies within one working day.",
         pagehero=("Start a conversation", "Tell me the outcome you want. A free 20-minute call, a fixed price agreed up front and code you own — I reply within one working day."),
         sections=["contact"],
         scripts=["emailjs", "js/main.js"]),
]
for _p in PAGES:
    for _s in _p["sections"]:
        SECTION_PAGE.setdefault(_s, _p["file"])


def anchor_target(x, on_page):
    if x in on_page:
        return "#" + x
    if x == "home":
        return "index.html"
    page = SECTION_PAGE.get(x)
    if page:
        return (page if page == "index.html" else page) + "#" + x
    return "#" + x


def rewrite_anchor(m, on_page):
    tag = m.group(0)
    if 'data-subject=' in tag and 'href="#contact"' in tag:
        subj = re.search(r'data-subject="([^"]*)"', tag).group(1)
        return tag.replace('href="#contact"', 'href="contact.html?subject=' + quote(subj) + '"')
    hx = re.search(r'href="#([^"]+)"', tag)
    if hx:
        x = hx.group(1)
        return tag.replace('href="#' + x + '"', 'href="' + anchor_target(x, on_page) + '"')
    return tag


def rewrite_links(html, on_page):
    return re.sub(r"<a\b[^>]*>", lambda m: rewrite_anchor(m, on_page), html)
def head_for(spec):
    canon = f"{BASE}/" if spec["file"] == "index.html" else f"{BASE}/{spec['file']}"
    return f'''  <head>
{HEAD_LINKS}
    <title>{spec["title"]}</title>
    <meta name="description" content="{spec["desc"]}">
    <link rel="canonical" href="{canon}">
    <meta property="og:type" content="website">
    <meta property="og:url" content="{canon}">
    <meta property="og:title" content="{spec["title"]}">
    <meta property="og:description" content="{spec["desc"]}">
    <meta property="og:image" content="{BASE}/assets/og.png">
    <meta property="og:site_name" content="V-Scientific">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{spec["title"]}">
    <meta name="twitter:description" content="{spec["desc"]}">
    <meta name="twitter:image" content="{BASE}/assets/og.png">
{JSONLD}
  </head>'''


def nav_for(active):
    items = []
    for label, href, key in NAV:
        cls = 'nav-link active' if key == active else 'nav-link'
        items.append(f'                <li><a href="{href}" class="{cls}">{label}</a></li>')
    lis = "\n".join(items)
    return f'''    <nav class="navbar" id="navbar">
        <div class="nav-container">
            <a href="index.html" class="logo">V<span>.</span></a>
            <ul class="nav-links">
{lis}
            </ul>
            <button class="nav-toggle" id="nav-toggle" aria-label="Toggle menu">
                <span></span><span></span><span></span>
            </button>
        </div>
    </nav>'''


def pagehero_for(spec):
    title, sub = spec["pagehero"]
    return (f'    <section class="pagehead"><div class="container">'
            f'<h1 class="pagehead-title">{title}</h1>'
            f'<p class="pagehead-sub">{sub}</p></div></section>')


FOOTER = '''    <footer class="footer">
        <div class="container">
            <div class="footer-top">
                <a href="index.html" class="logo logo-lg">V-Scientific</a>
                <p class="footer-tag">AI &amp; Robotics Engineering — custom ML, computer vision, LLM agents, robotics &amp; a developer API. By Vijay Yadav.</p>
            </div>
            <div class="footer-bottom">
                <a href="mailto:vijay.v.scientific@gmail.com">vijay.v.scientific@gmail.com</a>
                <span class="footer-divider"></span>
                <a href="work.html">Work</a>
                <a href="services.html">Services</a>
                <a href="services.html#pricing">Pricing</a>
                <a href="api.html">API</a>
                <a href="api.html#tools">Tools</a>
                <a href="api.html#software">Software</a>
                <a href="contact.html">Contact</a>
                <p class="footer-copy">© 2026 Vijay Yadav. All rights reserved.</p>
            </div>
        </div>
    </footer>'''


def assemble(spec, sections):
    on_page = set(spec["sections"])
    body = []
    if "pagehero" in spec:
        body.append(pagehero_for(spec))
    for key in spec["sections"]:
        body.append(sections[key])
    inner = "\n\n".join(body)
    inner = rewrite_links(inner, on_page)
    scripts = "\n    ".join(script_lines(spec["scripts"]))
    return f'''<!DOCTYPE html>
<html lang="en">
{head_for(spec)}
<body>
{nav_for(spec["nav"])}
{inner}

{FOOTER}
    {scripts}
</body>
</html>
'''


def main():
    html = SRC.read_text(encoding="utf-8")
    sections = parse_sections(html)
    have = set(sections)
    for spec in PAGES:
        missing = [s for s in spec["sections"] if s not in have]
        if missing:
            raise SystemExit(f"{spec['file']}: source has no sections {missing}. Have: {sorted(have)}")
        out = ROOT / spec["file"]
        out.write_text(assemble(spec, sections), encoding="utf-8")
        print(f"wrote {spec['file']:16s} ({len(sections) and sum(1 for _ in spec['sections'])} sections)")
    print(f"{len(PAGES)} pages built from {SRC.name}")


if __name__ == "__main__":
    main()
