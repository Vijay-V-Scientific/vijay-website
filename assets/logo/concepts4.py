#!/usr/bin/env python3
"""Round 4 - more space-tech marks."""
from pathlib import Path
OUT = Path(__file__).parent
P, I, IL = "#0F172A", "#6366F1", "#818CF8"
S = 200

def capsule():
    """Rounded top (dome), flat bottom (heat shield). A thin line across the
    lower third (the heat-shield seam). Filled shape."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <path d="M 40 140 L 40 100 Q 40 36 100 36 Q 160 36 160 100 L 160 140 Z" fill="{P}"/>
  <line x1="40" y1="140" x2="160" y2="140" stroke="{I}" stroke-width="8" stroke-linecap="round"/>
</svg>'''

def capsule_dark():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <path d="M 40 140 L 40 100 Q 40 36 100 36 Q 160 36 160 100 L 160 140 Z" fill="#F8FAFC"/>
  <line x1="40" y1="140" x2="160" y2="140" stroke="{IL}" stroke-width="8" stroke-linecap="round"/>
</svg>'''

def nozzle():
    """Rocket engine bell: narrow at top, flaring wide at bottom. A thin
    exhaust line below the bell. The bell is an outline (not filled) for a
    lighter, more technical feel. Two thin horizontal lines inside the bell
    (nozzle contour lines)."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <path d="M 80 40 L 50 150 L 150 150 L 120 40 Z" fill="none" stroke="{P}" stroke-width="6" stroke-linejoin="round"/>
  <line x1="72" y1="80" x2="128" y2="80" stroke="{P}" stroke-width="3"/>
  <line x1="64" y1="110" x2="136" y2="110" stroke="{P}" stroke-width="3"/>
  <line x1="100" y1="150" x2="100" y2="180" stroke="{I}" stroke-width="6" stroke-linecap="round"/>
  <circle cx="100" cy="180" r="5" fill="{I}"/>
</svg>'''

def nozzle_dark():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <path d="M 80 40 L 50 150 L 150 150 L 120 40 Z" fill="none" stroke="#F8FAFC" stroke-width="6" stroke-linejoin="round"/>
  <line x1="72" y1="80" x2="128" y2="80" stroke="#F8FAFC" stroke-width="3"/>
  <line x1="64" y1="110" x2="136" y2="110" stroke="#F8FAFC" stroke-width="3"/>
  <line x1="100" y1="150" x2="100" y2="180" stroke="{IL}" stroke-width="6" stroke-linecap="round"/>
  <circle cx="100" cy="180" r="5" fill="{IL}"/>
</svg>'''

def telemetry():
    """Oscilloscope trace: a V-shaped spike (signal pulse). Dots at the two
    endpoints (data points). A thin horizontal baseline below. Reads as:
    signal, data, precision, V-shape. Very AI/robotics."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <line x1="40" y1="50" x2="40" y2="150" stroke="{P}" stroke-width="5" stroke-linecap="round"/>
  <line x1="40" y1="150" x2="100" y2="60" stroke="{P}" stroke-width="8" stroke-linecap="round"/>
  <line x1="100" y1="60" x2="160" y2="150" stroke="{P}" stroke-width="8" stroke-linecap="round"/>
  <line x1="160" y1="150" x2="160" y2="50" stroke="{P}" stroke-width="5" stroke-linecap="round"/>
  <circle cx="100" cy="60" r="7" fill="{I}"/>
  <line x1="30" y1="170" x2="170" y2="170" stroke="{I}" stroke-width="3" stroke-linecap="round"/>
</svg>'''

def telemetry_dark():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <line x1="40" y1="50" x2="40" y2="150" stroke="#F8FAFC" stroke-width="5" stroke-linecap="round"/>
  <line x1="40" y1="150" x2="100" y2="60" stroke="#F8FAFC" stroke-width="8" stroke-linecap="round"/>
  <line x1="100" y1="60" x2="160" y2="150" stroke="#F8FAFC" stroke-width="8" stroke-linecap="round"/>
  <line x1="160" y1="150" x2="160" y2="50" stroke="#F8FAFC" stroke-width="5" stroke-linecap="round"/>
  <circle cx="100" cy="60" r="7" fill="{IL}"/>
  <line x1="30" y1="170" x2="170" y2="170" stroke="{IL}" stroke-width="3" stroke-linecap="round"/>
</svg>'''

CONCEPTS = [
    ("capsule", "Capsule",
     "A re-entry capsule silhouette: rounded dome on top, flat base (heat shield) with the indigo seam line. Filled, bold, reads as: we build hardware for space. Instantly recognisable shape.",
     capsule, capsule_dark),
    ("nozzle", "Nozzle",
     "A rocket engine bell: narrow throat at top flaring to the exit plane, with two contour lines inside. A thin indigo exhaust line and dot below (the plume). Technical, precise, reads as: propulsion, hardware, we get it there.",
     nozzle, nozzle_dark),
    ("telemetry", "Telemetry",
     "An oscilloscope signal pulse: the V-shaped spike is the data, endpoint dots are the sample points, the thin baseline is the zero reference. Reads as: signal processing, AI, precision, data. More robotics/AI than space.",
     telemetry, telemetry_dark),
]

for cid, title, desc, lf, df in CONCEPTS:
    (OUT / f"{cid}-light.svg").write_text(lf())
    (OUT / f"{cid}-dark.svg").write_text(df())
    print(f"  wrote {cid}-light.svg  {cid}-dark.svg")

cards = []
for cid, title, desc, lf, df in CONCEPTS:
    ls, ds = lf(), df()
    cards.append(f'''
  <div class="card">
    <div class="stages">
      <div class="stage light">{ls}<span class="label">Light</span></div>
      <div class="stage dark">{ds}<span class="label">Dark</span></div>
      <div class="stage brand">{ls}<span class="label">Brand</span></div>
    </div>
    <div class="lockup">
      <div class="lock-light">{ls}<span class="wm">V-Scientific</span><span class="tag">AI &middot; ROBOTICS &middot; RESEARCH</span></div>
      <div class="lock-dark">{ds}<span class="wm d">V-Scientific</span><span class="tag d">AI &middot; ROBOTICS &middot; RESEARCH</span></div>
    </div>
    <div class="small">
      <span>{ls}</span>
      <span class="s-dark">{ds}</span>
      <span class="s-label">24&nbsp;px</span>
    </div>
    <h3>{title}</h3>
    <p>{desc}</p>
  </div>''')

html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>V-Scientific &mdash; Logo concepts (round 4: space)</title>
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
  <h1>V-Scientific &mdash; Logo concepts, round 4 (space tech, second pass)</h1>
  <p>Three more space/hardware marks. Pick one or mix elements and I will refine it into the final logo set.</p>
</header>
<div class="grid">{''.join(cards)}
</div>
</div></body></html>'''

(OUT / "concepts4.html").write_text(html)
print("  wrote concepts4.html")
print("Done.")
