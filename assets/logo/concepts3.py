#!/usr/bin/env python3
"""Round 3 - space-tech mark concepts, pure SVG."""
from pathlib import Path
OUT = Path(__file__).parent
P, I, IL = "#0F172A", "#6366F1", "#818CF8"
S = 200

def delta():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <polygon points="36,44 164,44 100,168" fill="{P}"/>
  <line x1="58" y1="72" x2="142" y2="72" stroke="{I}" stroke-width="7" stroke-linecap="round"/>
</svg>'''

def delta_dark():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <polygon points="36,44 164,44 100,168" fill="#F8FAFC"/>
  <line x1="58" y1="72" x2="142" y2="72" stroke="{IL}" stroke-width="7" stroke-linecap="round"/>
</svg>'''

def trajectory():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <line x1="44" y1="36" x2="100" y2="148" stroke="{P}" stroke-width="16" stroke-linecap="round"/>
  <line x1="156" y1="36" x2="100" y2="148" stroke="{P}" stroke-width="16" stroke-linecap="round"/>
  <line x1="100" y1="148" x2="100" y2="184" stroke="{I}" stroke-width="6" stroke-linecap="round"/>
  <circle cx="44" cy="36" r="7" fill="{IL}"/>
  <circle cx="156" cy="36" r="7" fill="{IL}"/>
  <circle cx="100" cy="148" r="5" fill="{P}"/>
</svg>'''

def trajectory_dark():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <line x1="44" y1="36" x2="100" y2="148" stroke="#F8FAFC" stroke-width="16" stroke-linecap="round"/>
  <line x1="156" y1="36" x2="100" y2="148" stroke="#F8FAFC" stroke-width="16" stroke-linecap="round"/>
  <line x1="100" y1="148" x2="100" y2="184" stroke="{IL}" stroke-width="6" stroke-linecap="round"/>
  <circle cx="44" cy="36" r="7" fill="{IL}"/>
  <circle cx="156" cy="36" r="7" fill="{IL}"/>
  <circle cx="100" cy="148" r="5" fill="#F8FAFC"/>
</svg>'''

def orbit():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <circle cx="100" cy="100" r="64" fill="none" stroke="{P}" stroke-width="5"/>
  <path d="M 100 36 A 64 64 0 0 1 158 72" fill="none" stroke="{I}" stroke-width="9" stroke-linecap="round"/>
  <circle cx="155" cy="68" r="10" fill="{I}"/>
  <circle cx="100" cy="100" r="7" fill="{P}"/>
</svg>'''

def orbit_dark():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <circle cx="100" cy="100" r="64" fill="none" stroke="#F8FAFC" stroke-width="5"/>
  <path d="M 100 36 A 64 64 0 0 1 158 72" fill="none" stroke="{IL}" stroke-width="9" stroke-linecap="round"/>
  <circle cx="155" cy="68" r="10" fill="{IL}"/>
  <circle cx="100" cy="100" r="7" fill="#F8FAFC"/>
</svg>'''

CONCEPTS = [
    ("delta", "Delta",
     "A filled inverted triangle - nose-down delta-wing / reusable lander. The indigo strip near the top is the sensor line. Reads as: spacecraft, direction, V. One bold shape, works at any size.",
     delta, delta_dark),
    ("trajectory", "Trajectory",
     "The V is a two-burn manoeuvre (dotted start points, solid strokes converging to the burn point). The thin indigo tail below is the resulting trajectory path. Reads as: trajectory planning, V, motion.",
     trajectory, trajectory_dark),
    ("orbit", "Orbit",
     "A thin circle (orbital path) with a filled dot on its edge (the ship). The thicker indigo arc shows motion along the orbit. The centre dot is the body being orbited. Reads as: orbital mechanics, operation in space.",
     orbit, orbit_dark),
]

# --- write SVG files ---
for cid, title, desc, light_fn, dark_fn in CONCEPTS:
    (OUT / f"{cid}-light.svg").write_text(light_fn())
    (OUT / f"{cid}-dark.svg").write_text(dark_fn())
    print(f"  wrote {cid}-light.svg  {cid}-dark.svg")

# --- build concepts3.html ---
cards = []
for cid, title, desc, light_fn, dark_fn in CONCEPTS:
    light_svg = light_fn()
    dark_svg = dark_fn()
    cards.append(f'''
  <div class="card">
    <div class="stages">
      <div class="stage light">{light_svg}<span class="label">Light</span></div>
      <div class="stage dark">{dark_svg}<span class="label">Dark</span></div>
      <div class="stage brand">{light_svg}<span class="label">Brand</span></div>
    </div>
    <div class="lockup">
      <div class="lock-light">{light_svg}<span class="wm">V-Scientific</span><span class="tag">AI &middot; ROBOTICS &middot; RESEARCH</span></div>
      <div class="lock-dark">{dark_svg}<span class="wm d">V-Scientific</span><span class="tag d">AI &middot; ROBOTICS &middot; RESEARCH</span></div>
    </div>
    <div class="small">
      <span class="s-light">{light_svg}</span>
      <span class="s-dark">{dark_svg}</span>
      <span class="s-label">24&nbsp;px</span>
    </div>
    <h3>{title}</h3>
    <p>{desc}</p>
  </div>''')

html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>V-Scientific &mdash; Logo concepts (round 3: space)</title>
<style>
  :root {{ --ink:#0F172A; --paper:#F8FAFC; --indigo:#6366F1; --indigo-lt:#818CF8; --slate-400:#94A3B8; --slate-200:#E2E8F0; --slate-100:#F1F5F9; }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ font-family:'Inter','Helvetica Neue',Helvetica,Arial,sans-serif; background:var(--paper); color:var(--ink); padding:48px 24px; -webkit-font-smoothing:antialiased; }}
  .wrap {{ max-width:1080px; margin:0 auto; }}
  header {{ margin-bottom:40px; }}
  header h1 {{ font-size:22px; font-weight:700; letter-spacing:-0.3px; }}
  header p {{ margin-top:6px; font-size:14px; color:#475569; max-width:640px; line-height:1.5; }}
  .grid {{ display:grid; gap:32px; }}
  .card {{ background:#fff; border:1px solid var(--slate-200); border-radius:14px; padding:28px; box-shadow:0 1px 3px rgba(15,23,42,.04); }}
  .stages {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:12px; margin-bottom:20px; }}
  .stage {{ border-radius:10px; display:flex; flex-direction:column; align-items:center; justify-content:center; padding:24px 12px; position:relative; }}
  .stage svg {{ width:110px; height:110px; }}
  .stage .label {{ position:absolute; bottom:8px; right:12px; font-size:10px; letter-spacing:1.5px; text-transform:uppercase; opacity:.45; font-weight:600; }}
  .stage.light {{ background:var(--slate-100); border:1px solid var(--slate-200); }}
  .stage.dark {{ background:#0F172A; }}
  .stage.brand {{ background:var(--indigo); }}
  .lockup {{ display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-bottom:16px; }}
  .lock-light, .lock-dark {{ display:flex; align-items:center; gap:12px; padding:16px 20px; border-radius:10px; }}
  .lock-light {{ background:var(--slate-100); border:1px solid var(--slate-200); }}
  .lock-dark {{ background:#0F172A; }}
  .lock-light svg, .lock-dark svg {{ width:44px; height:44px; flex-shrink:0; }}
  .wm {{ font-size:20px; font-weight:700; letter-spacing:-0.3px; }}
  .wm.d {{ color:#F8FAFC; }}
  .tag {{ font-size:10px; letter-spacing:2.5px; color:var(--slate-400); margin-left:auto; font-weight:500; }}
  .small {{ display:flex; align-items:center; gap:16px; margin-bottom:16px; padding:10px 16px; background:var(--slate-100); border-radius:8px; width:fit-content; }}
  .small svg {{ width:24px; height:24px; }}
  .s-dark {{ background:#0F172A; border-radius:4px; padding:3px; }}
  .s-label {{ font-size:11px; color:var(--slate-400); font-weight:600; letter-spacing:1px; }}
  .card h3 {{ font-size:17px; font-weight:700; margin-bottom:6px; }}
  .card p {{ font-size:13.5px; color:#475569; line-height:1.55; }}
</style></head>
<body><div class="wrap">
<header>
  <h1>V-Scientific &mdash; Logo concepts, round 3 (space tech)</h1>
  <p>Three space-themed marks. Pick a direction (or mix elements) and I'll refine the chosen one into a final SVG + PNG set.</p>
</header>
<div class="grid">{''.join(cards)}
</div>
</div></body></html>'''

(OUT / "concepts3.html").write_text(html)
print("  wrote concepts3.html")
print("Done.")
