"""V-Scientific brand exploration: three NON-letter symbolic marks.

 c1  Aperture  - instrument/sensor iris framing an idea (robotics perception)
 c2  Attractor - field lines converging on one point (the 'very' point) + motion
 c3  Novelty   - a new node lighting up and connecting existing ones
Each: icon SVG+PNG(512) and a light lockup SVG+PNG. Gallery in concepts.html.
"""
import os
OUT = os.path.dirname(__file__)

GREY    = "#94A3B8"   # slate-400 (muted / established)
PRIMARY = "#0F172A"   # slate-900
WHITE   = "#FFFFFF"
CYAN    = "#22D3EE"
CYAN_LT = "#A5F3FC"

VGRAD = """<defs>
  <linearGradient id="vgrad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#6366F1"/>
    <stop offset="0.5" stop-color="#8B5CF6"/>
    <stop offset="1" stop-color="#22D3EE"/>
  </linearGradient>
</defs>"""

# ── c1: Aperture / sensor iris ─────────────────────────────
def icon_aperture():
    return f'''{VGRAD}
    <circle cx="60" cy="60" r="34" fill="none" stroke="url(#vgrad)"
            stroke-width="12" stroke-dasharray="25 10"
            stroke-linecap="round" transform="rotate(-90 60 60)"/>
    <path d="M46 50 L60 76 L74 50" fill="none" stroke="url(#vgrad)"
          stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
'''

# ── c2: Attractor / convergence on the very point ──────────
def icon_attractor():
    import math
    arcs = []
    for r, op, w in [(42, 0.5, 7), (30, 0.75, 7), (18, 1.0, 8)]:
        C = 2 * math.pi * r
        arc = 0.72 * C
        arcs.append(
            f'<circle cx="60" cy="60" r="{r}" fill="none" stroke="url(#vgrad)" '
            f'stroke-width="{w}" stroke-dasharray="{arc:.1f} {C-arc:.1f}" '
            f'stroke-linecap="round" opacity="{op}" transform="rotate(-90 60 60)"/>')
    head = f'<circle cx="60" cy="18" r="4.5" fill="{CYAN}"/>'
    tail = f'<circle cx="73" cy="20" r="2.6" fill="{CYAN}" opacity="0.5"/>'
    core = f'<circle cx="60" cy="60" r="9" fill="url(#vgrad)"/>'
    core += f'<circle cx="60" cy="60" r="3" fill="{WHITE}"/>'
    return VGRAD + "\n".join(arcs) + head + tail + core

# ── c3: Novelty node / the connection not yet made ─────────
def icon_novelty():
    A, B, C = (60, 30), (36, 84), (84, 84)
    base  = f'<line x1="{B[0]}" y1="{B[1]}" x2="{C[0]}" y2="{C[1]}" stroke="{GREY}" stroke-width="3" opacity="0.55" stroke-linecap="round"/>'
    new1  = f'<line x1="{A[0]}" y1="{A[1]}" x2="{B[0]}" y2="{B[1]}" stroke="url(#vgrad)" stroke-width="4" stroke-linecap="round"/>'
    new2  = f'<line x1="{A[0]}" y1="{A[1]}" x2="{C[0]}" y2="{C[1]}" stroke="url(#vgrad)" stroke-width="4" stroke-linecap="round"/>'
    b     = f'<circle cx="{B[0]}" cy="{B[1]}" r="6.5" fill="{GREY}"/>'
    c     = f'<circle cx="{C[0]}" cy="{C[1]}" r="6.5" fill="{GREY}"/>'
    glow  = f'<circle cx="{A[0]}" cy="{A[1]}" r="15" fill="none" stroke="{CYAN}" stroke-width="2" opacity="0.35"/>'
    node  = f'<circle cx="{A[0]}" cy="{A[1]}" r="8" fill="{CYAN}"/>'
    core  = f'<circle cx="{A[0]}" cy="{A[1]}" r="3" fill="{WHITE}"/>'
    return VGRAD + base + new1 + new2 + b + c + glow + node + core

ICONS = {"c1": icon_aperture, "c2": icon_attractor, "c3": icon_novelty}

def lockup(icon_inner):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 580 120" width="1160" height="240">
{VGRAD}
  <g transform="translate(6 6) scale(0.92)">{icon_inner}</g>
  <text x="140" y="64" font-family="'Inter','Helvetica Neue',Arial,sans-serif"
        font-weight="800" font-size="44" letter-spacing="-1">
    <tspan fill="url(#vgrad)">V</tspan><tspan fill="{PRIMARY}">-Scientific</tspan>
  </text>
  <rect x="142" y="74" width="190" height="3" rx="1.5" fill="url(#vgrad)" opacity="0.9"/>
  <text x="142" y="98" font-family="'Inter','Helvetica Neue',Arial,sans-serif"
        font-weight="500" font-size="15" fill="{GREY}" letter-spacing="3">
    AI · ROBOTICS · RESEARCH
  </text>
</svg>
'''

names = {
    "c1": "The Aperture — a sensor/iris framing an idea",
    "c2": "The Attractor — convergence on the very point",
    "c3": "The Novelty Node — the link that hasn't been made",
}
for k, fn in ICONS.items():
    inner = fn()
    with open(os.path.join(OUT, f"{k}.svg"), "w") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="512" height="512">\n{inner}</svg>\n')
    lk = lockup(inner)
    with open(os.path.join(OUT, f"{k}l.svg"), "w") as f:
        f.write(lk)
    print(f"  {k}.svg  {k}l.svg   {names[k]}")

try:
    import cairosvg
    for k in ICONS:
        cairosvg.svg2png(url=os.path.join(OUT, f"{k}.svg"),
                         write_to=os.path.join(OUT, f"{k}.png"), output_width=512, output_height=512)
        cairosvg.svg2png(url=os.path.join(OUT, f"{k}l.svg"),
                         write_to=os.path.join(OUT, f"{k}l.png"), output_width=1160, output_height=240)
        print(f"  {k}.png  {k}l.png")
except ImportError as e:
    print(f"  (PNG skipped: {e})")
print("\nConcept files written to", OUT)
