"""Site-wide constants shared by the page builder: paths, the shared <head>
links, structured data, the navigation bar and the external scripts."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "tools" / "onepage.source.html"
BASE = "https://very-scientific.com"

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
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.19.1/dist/katex.min.css" crossorigin="anonymous">
    <link rel="sitemap" type="application/xml" href="/sitemap.xml">'''

JSONLD = '''    <script type="application/ld+json">
    {
      "@context": "https://schema.org",
      "@graph": [
        {"@type": "Person", "name": "Vijay Yadav", "url": "https://very-scientific.com/",
         "jobTitle": "AI & Robotics Engineer", "email": "vijay.v.scientific@gmail.com",
         "knowsAbout": ["Machine Learning", "Computer Vision", "Large Language Models", "Robotics", "Reinforcement Learning", "Software as a Service"],
         "alumniOf": {"@type": "CollegeOrUniversity", "name": "University of Hertfordshire"}},
        {"@type": "ProfessionalService", "name": "V-Scientific — AI & Robotics Engineering",
         "brand": {"@type": "Brand", "name": "V-Scientific"}, "founder": "Vijay Yadav",
         "url": "https://very-scientific.com/", "email": "vijay.v.scientific@gmail.com",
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
