"""Assemble one page: shared head, navigation, optional page hero, its own
sections (with links rewritten for this page), footer and per-page scripts."""
from rewrite import rewrite_links
from siteconsts import BASE, EMAILJS, HEAD_LINKS, JSONLD, NAV, script_lines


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
            <a href="index.html" class="logo"><img src="assets/robot-hand-dark.svg" alt="V-Scientific" class="logo-mark">V<span>.</span>Scientific</a>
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
    path = spec["file"]
    return (f'    <section class="pagehead"><div class="container">'
            f'<p class="pagehead-path">~/vijay-v-scientific/{path}</p>'
            f'<h1 class="pagehead-title">{title}</h1>'
            f'<p class="pagehead-sub">{sub}</p></div></section>')


FOOTER = '''    <footer class="footer">
        <div class="container">
            <div class="footer-top">
                <a href="index.html" class="logo logo-lg"><img src="assets/robot-hand-dark.svg" alt="V-Scientific" class="logo-mark">V-Scientific</a>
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
