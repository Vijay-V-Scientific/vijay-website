#!/usr/bin/env python3
"""Round 5 - V-finger-sign (peace sign) hand marks: human, robot, badge."""
from pathlib import Path
OUT = Path(__file__).parent
P, I, IL = "#0F172A", "#6366F1", "#818CF8"
S = 200

# --- 1. Human V-sign (clean, solid fist) ---
def vsign():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <line x1="86" y1="130" x2="56" y2="36" stroke="{P}" stroke-width="17" stroke-linecap="round"/>
  <line x1="114" y1="130" x2="144" y2="36" stroke="{P}" stroke-width="17" stroke-linecap="round"/>
  <rect x="66" y="118" width="68" height="62" rx="18" fill="{P}"/>
  <line x1="80" y1="142" x2="120" y2="142" stroke="{I}" stroke-width="4" stroke-linecap="round"/>
  <line x1="80" y1="158" x2="120" y2="158" stroke="{I}" stroke-width="4" stroke-linecap="round"/>
</svg>'''

def vsign_dark():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <line x1="86" y1="130" x2="56" y2="36" stroke="#F8FAFC" stroke-width="17" stroke-linecap="round"/>
  <line x1="114" y1="130" x2="144" y2="36" stroke="#F8FAFC" stroke-width="17" stroke-linecap="round"/>
  <rect x="66" y="118" width="68" height="62" rx="18" fill="#F8FAFC"/>
  <line x1="80" y1="142" x2="120" y2="142" stroke="{IL}" stroke-width="4" stroke-linecap="round"/>
  <line x1="80" y1="158" x2="120" y2="158" stroke="{IL}" stroke-width="4" stroke-linecap="round"/>
</svg>'''

# --- 2. Robot V-sign (segmented fingers + panel fist) ---
def robot_vsign():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <line x1="86" y1="128" x2="74" y2="88" stroke="{P}" stroke-width="15" stroke-linecap="round"/>
  <line x1="69" y1="78" x2="57" y2="37" stroke="{P}" stroke-width="15" stroke-linecap="round"/>
  <circle cx="71" cy="83" r="5.5" fill="{I}"/>
  <line x1="114" y1="128" x2="126" y2="88" stroke="{P}" stroke-width="15" stroke-linecap="round"/>
  <line x1="131" y1="78" x2="143" y2="37" stroke="{P}" stroke-width="15" stroke-linecap="round"/>
  <circle cx="129" cy="83" r="5.5" fill="{I}"/>
  <rect x="66" y="118" width="68" height="62" rx="16" fill="none" stroke="{P}" stroke-width="6"/>
  <line x1="80" y1="150" x2="120" y2="150" stroke="{I}" stroke-width="4" stroke-linecap="round"/>
  <circle cx="76" cy="127" r="2.6" fill="{P}"/>
  <circle cx="124" cy="127" r="2.6" fill="{P}"/>
  <circle cx="76" cy="171" r="2.6" fill="{P}"/>
  <circle cx="124" cy="171" r="2.6" fill="{P}"/>
</svg>'''

def robot_vsign_dark():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <line x1="86" y1="128" x2="74" y2="88" stroke="#F8FAFC" stroke-width="15" stroke-linecap="round"/>
  <line x1="69" y1="78" x2="57" y2="37" stroke="#F8FAFC" stroke-width="15" stroke-linecap="round"/>
  <circle cx="71" cy="83" r="5.5" fill="{IL}"/>
  <line x1="114" y1="128" x2="126" y2="88" stroke="#F8FAFC" stroke-width="15" stroke-linecap="round"/>
  <line x1="131" y1="78" x2="143" y2="37" stroke="#F8FAFC" stroke-width="15" stroke-linecap="round"/>
  <circle cx="129" cy="83" r="5.5" fill="{IL}"/>
  <rect x="66" y="118" width="68" height="62" rx="16" fill="none" stroke="#F8FAFC" stroke-width="6"/>
  <line x1="80" y1="150" x2="120" y2="150" stroke="{IL}" stroke-width="4" stroke-linecap="round"/>
  <circle cx="76" cy="127" r="2.6" fill="#F8FAFC"/>
  <circle cx="124" cy="127" r="2.6" fill="#F8FAFC"/>
  <circle cx="76" cy="171" r="2.6" fill="#F8FAFC"/>
  <circle cx="124" cy="171" r="2.6" fill="#F8FAFC"/>
</svg>'''
# --- 3. V-sign badge (hand in a circle) ---
def badge():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <circle cx="100" cy="100" r="94" fill="none" stroke="{P}" stroke-width="5"/>
  <line x1="88" y1="120" x2="66" y2="52" stroke="{P}" stroke-width="14" stroke-linecap="round"/>
  <line x1="112" y1="120" x2="134" y2="52" stroke="{P}" stroke-width="14" stroke-linecap="round"/>
  <rect x="74" y="112" width="52" height="44" rx="13" fill="{I}"/>
</svg>'''

def badge_dark():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">
  <circle cx="100" cy="100" r="94" fill="none" stroke="#F8FAFC" stroke-width="5"/>
  <line x1="88" y1="120" x2="66" y2="52" stroke="#F8FAFC" stroke-width="14" stroke-linecap="round"/>
  <line x1="112" y1="120" x2="134" y2="52" stroke="#F8FAFC" stroke-width="14" stroke-linecap="round"/>
  <rect x="74" y="112" width="52" height="44" rx="13" fill="{IL}"/>
</svg>'''

CONCEPTS = [
    ("vsign", "Human V-sign", "A clean, solid hand: index + middle finger in a V over a closed fist. Human, friendly, instant V. Best in the wordmark lockup.", vsign, vsign_dark),
    ("robot_vsign", "Robot V-sign", "Your exact idea: a robotic hand, segmented fingers with indigo joint dots, a panel-seamed fist with corner screws. Clearly a machine giving the V.", robot_vsign, robot_vsign_dark),
    ("vsign_badge", "V-sign badge", "The V-sign compacted inside a ring, the fist as a solid indigo block. Most compact form: favicon, app icon, social avatar.", badge, badge_dark),
]

def card(cid, name, desc, light_fn, dark_fn):
    (OUT / f"{cid}-light.svg").write_text(light_fn())
    (OUT / f"{cid}-dark.svg").write_text(dark_fn())
    return f'''
    <section class="card">
      <div class="grid">
        <div class="stage light"><div class="art">{light_fn()}</div></div>
        <div class="stage dark"><div class="art">{dark_fn()}</div></div>
        <div class="stage brand"><div class="art">{light_fn().replace(P, "#FFFFFF").replace(I, IL)}</div>
          <div class="lockup"><span class="name">V-Scientific</span><span class="tag">AI · ROBOTICS · RESEARCH</span></div></div>
      </div>
      <h3>{name}</h3>
      <p>{desc}</p>
      <div class="small"><span class="lbl">24 px (favicon scale)</span>{light_fn().replace('viewBox="0 0 200 200"', 'viewBox="0 0 200 200" width="24" height="24"')}</div>
    </section>'''

html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>V-Scientific — Logo, Round 5 (V-sign hand)</title>
<style>
 body{{font-family:Inter,system-ui,sans-serif;background:#f1f5f9;margin:0;padding:40px;color:#0f172a}}
 h1{{font-size:26px;margin:0 0 8px}} .sub{{color:#64748b;margin:0 0 32px;max-width:1100px}}
 .card{{background:#fff;border-radius:16px;padding:24px;box-shadow:0 1px 3px rgba(15,23,42,.08);margin-bottom:28px;max-width:1100px}}
 .grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:14px}}
 .stage{{border-radius:12px;padding:18px;display:flex;flex-direction:column;align-items:center;gap:10px;justify-content:center;min-height:200px}}
 .light{{background:#fff;border:1px solid #e2e8f0}} .dark{{background:#0b1220}}
 .brand{{background:linear-gradient(135deg,#0f172a,#312e81)}}
 .art{{width:110px;height:110px}} .art svg{{width:100%;height:100%}}
 .lockup{{display:flex;flex-direction:column;align-items:center;gap:3px}}
 .name{{color:#fff;font-weight:700;font-size:16px;letter-spacing:.2px}}
 .tag{{color:#a5b4fc;font-size:7px;letter-spacing:2.4px}}
 h3{{margin:14px 0 4px;font-size:17px}} p{{color:#475569;margin:0;font-size:13px;line-height:1.5}}
 .small{{margin-top:14px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:10px 14px;display:flex;align-items:center;gap:12px}}
 .lbl{{font-size:11px;color:#94a3b8}}
</style></head><body>
<h1>V-Scientific — logo, round 5: the V-finger-sign hand</h1>
<p class="sub">A hand giving the V-sign is literally the letter V, and it is humanoid. Three ways to draw it: human, robot, and as a compact badge.</p>
{''.join(card(*c) for c in CONCEPTS)}
</body></html>'''
(OUT / "concepts5.html").write_text(html)
print("round 5 written")
