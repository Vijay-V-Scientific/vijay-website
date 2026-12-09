#!/usr/bin/env python3
"""Final V-Scientific logo: robot hand giving the V-sign.
Writes light/dark SVG + favicon/app-icon PNGs (via cairosvg)."""
from pathlib import Path
import cairosvg
OUT = Path(__file__).parent
VIEW = 200

def hand(stroke, joint, screw):
    """The robotic V-sign hand. stroke=edge colour, joint=servo dot, screw=screw dots."""
    return f'''<g fill="none" stroke-linecap="round">
  <!-- wrist segment -->
  <rect x="82" y="174" width="36" height="15" rx="5" fill="{stroke}"/>
  <!-- fist / knuckle panel -->
  <rect x="64" y="118" width="72" height="56" rx="15" fill="none" stroke="{stroke}" stroke-width="7"/>
  <line x1="76" y1="150" x2="124" y2="150" stroke="{joint}" stroke-width="4"/>
  <circle cx="74" cy="128" r="2.8" fill="{screw}"/>
  <circle cx="126" cy="128" r="2.8" fill="{screw}"/>
  <circle cx="74" cy="164" r="2.8" fill="{screw}"/>
  <circle cx="126" cy="164" r="2.8" fill="{screw}"/>
  <!-- left finger: proximal + distal segment, knuckle joint -->
  <line x1="84" y1="120" x2="72" y2="84" stroke="{stroke}" stroke-width="14"/>
  <line x1="72" y1="82" x2="56" y2="42" stroke="{stroke}" stroke-width="14"/>
  <circle cx="72" cy="84" r="6" fill="{joint}"/>
  <!-- right finger -->
  <line x1="116" y1="120" x2="128" y2="84" stroke="{stroke}" stroke-width="14"/>
  <line x1="128" y1="82" x2="144" y2="42" stroke="{stroke}" stroke-width="14"/>
  <circle cx="128" cy="84" r="6" fill="{joint}"/>
</g>'''

def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VIEW} {VIEW}">{body}</svg>')

# Dark-bg form: light strokes (for the indigo/slate header).
DARK = svg(hand("#F8FAFC", "#818CF8", "#F8FAFC"))
# Light-bg form: dark strokes (for white sections).
LIGHT = svg(hand("#0F172A", "#6366F1", "#0F172A"))
(OUT / "robot-hand-dark.svg").write_text(DARK)
(OUT / "robot-hand-light.svg").write_text(LIGHT)

# Favicon / app icon: hand on a dark tile so it holds at 16px.
BG = "#0b1220"
ICON = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VIEW} {VIEW}">'
        f'<rect width="{VIEW}" height="{VIEW}" rx="40" fill="{BG}"/>'
        f'<g transform="translate(20 20) scale(0.8)">{hand("#F8FAFC", "#818CF8", "#F8FAFC")}</g></svg>')
(OUT / "robot-hand-icon.svg").write_text(ICON)

for name, size in [("favicon-16.png", 16), ("favicon-32.png", 32),
                   ("apple-touch-icon-180.png", 180),
                   ("favicon-192.png", 192), ("favicon-512.png", 512)]:
    cairosvg.svg2png(bytestring=ICON.encode(), write_to=str(OUT / name),
                     output_width=size, output_height=size)
print("logo written:",
      [p.name for p in sorted(OUT.glob("robot-hand-*"))])
