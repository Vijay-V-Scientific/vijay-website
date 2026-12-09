"""V-Scientific brand exploration round 2: three non-letter symbols, each a
different shape language, each mapped to a facet of the brand.

 s1  Breaking the frontier  - a line punches through a dashed limit and peaks
 s2  Signal in the noise    - faint noise field, one clean spike emerges
 s3  The threshold          - a step function: flat -> sharp jump -> higher state
"""
import os
OUT = os.path.dirname(__file__)

GREY    = "#94A3B8"
PRIMARY = "#0F172A"
WHITE   = "#FFFFFF"
CYAN    = "#22D3EE"

VGRAD = """<defs>
  <linearGradient id="vgrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#6366F1"/>
    <stop offset="0.55" stop-color="#8B5CF6"/>
    <stop offset="1" stop-color="#22D3EE"/>
  </linearGradient>
</defs>"""

def icon_s1():
    # a faint dashed frontier line the solid line breaks through, then a peak + node
    frontier = ('<line x1="16" y1="54" x2="104" y2="54" stroke="#64748b" '
                'stroke-width="2" stroke-dasharray="5 6" opacity="0.7" stroke-linecap="round"/>')
    # rising line: starts low, breaks the line, peaks at top-right
    run = ('<path d="M22 92 L46 74 L64 52 L82 30 L98 22" fill="none" '
           'stroke="url(#vgrad)" stroke-width="9" stroke-linecap="round" '
           'stroke-linejoin="round"/>')
    node = f'<circle cx="98" cy="22" r="7" fill="{CYAN}"/>'
    node += f'<circle cx="98" cy="22" r="2.6" fill="{WHITE}"/>'
    return VGRAD + frontier + run + node

def icon_s2():
    # deterministic noise ticks across the field
    xs = list(range(20, 101, 5))
    hs = [5, 9, 4, 11, 6, 8, 5, 12, 7, 4, 9, 6, 10, 5, 8, 4, 11, 6, 7, 5, 9, 6]
    op = [0.30, 0.45, 0.25, 0.5, 0.35, 0.4, 0.3, 0.55, 0.4, 0.28, 0.45,
          0.35, 0.5, 0.3, 0.42, 0.28, 0.5, 0.35, 0.4, 0.3, 0.45, 0.35]
    base = 80
    ticks = []
    for x, h, o in zip(xs, hs, op):
        ticks.append(f'<line x1="{x}" y1="{base}" x2="{x}" y2="{base-h}" '
                     f'stroke="{GREY}" stroke-width="2.4" stroke-linecap="round" opacity="{o}"/>')
    # the one clean spike that emerges (off-centre, taller, gradient, node at tip)
    spike = ('<path d="M64 80 L64 30" fill="none" stroke="url(#vgrad)" '
             'stroke-width="9" stroke-linecap="round"/>')
    node = f'<circle cx="64" cy="28" r="7" fill="{CYAN}"/>'
    node += f'<circle cx="64" cy="28" r="2.6" fill="{WHITE}"/>'
    return VGRAD + "".join(ticks) + spike + node

def icon_s3():
    # step function: flat low, sharp near-vertical jump, higher plateau
    step = ('<path d="M20 80 L54 80 L58 44 L100 44" fill="none" '
            'stroke="url(#vgrad)" stroke-width="9" stroke-linecap="round" '
            'stroke-linejoin="round"/>')
    # threshold marker at the take-off corner
    node = f'<circle cx="54" cy="80" r="6.5" fill="{CYAN}"/>'
    node += f'<circle cx="54" cy="80" r="2.4" fill="{WHITE}"/>'
    return VGRAD + step + node

ICONS = {"s1": icon_s1, "s2": icon_s2, "s3": icon_s3}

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
    "s1": "Breaking the frontier — past what's already been done",
    "s2": "Signal in the noise — the result no one else sees",
    "s3": "The threshold — the exact point where things change",
}
for k, fn in ICONS.items():
    inner = fn()
    with open(os.path.join(OUT, f"{k}.svg"), "w") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="512" height="512">\n{inner}</svg>\n')
    with open(os.path.join(OUT, f"{k}l.svg"), "w") as f:
        f.write(lockup(inner))
    print(f"  {k}: {names[k]}")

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
print("\nRound-2 concept files written to", OUT)
