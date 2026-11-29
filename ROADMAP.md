# ROADMAP — vijay-v-scientific.com

**Goal.** The most technical research website on the planet: every claim a
visitor can verify, every demo a visitor can run in the browser, every number
downloadable with the script that produced it. It is also the funding engine:
it must earn while Vijay works on research only.

## State today (measured 28 Nov 2026, not remembered)

| Fact | Value |
|---|---|
| Page | single `index.html`, 675 lines / 45.7 KB, identical to live |
| Assets | `css/style.css` 35 KB, `js/main.js` 252 lines, 8.5 MB of media (7.3 MB mp4) |
| Commerce | 12 live Stripe checkout links; `api.vijay-v-scientific.com` answers (POST /key → 200) |
| Proof | 6 measured sim-to-real videos (hero, Franka, Go2, Skydio, G1, rover) |
| Papers / arXiv / DOI mentions | **0** |
| Blog / notes / changelog | **0** |
| Link to github.com/Vijay-V-Scientific | **0** (the 4 "source code" matches are sales copy) |
| Methodology / seed / benchmark framing | **0** |
| space 1, aerospace / marine / underwater / aviation / drone / satellite / defence / quantum / energy / medical / agriculture | **0 each** |

**Diagnosis.** The site sells services well. It does not yet read as a
research lab, and an expert cannot verify a single number on it. "Most
technical" is not an aesthetic; it is *demonstration and reproducibility*.

## Build steps — one module ≈ 100 lines, each with its own test

- **M1 `siteqa.py` + `tests/test_siteqa.py`** — the audit tool behind the table
  above: structure, links, meta/OG, JSON-LD, accessibility, and a
  claim-needs-evidence check. Run before every deploy. Removes the 4 duplicate
  posters found above.
- **M2 `js/research.js` + `tests/research.test.mjs`** — live GitHub and arXiv
  feeds for the org, rendered from data with an offline snapshot fallback, so
  new repos and papers appear without touching HTML.
- **M3 `js/benchmark.js` + `data/bench.json` + test** — interactive sim-to-real
  dashboard. Numbers move out of prose into data exported from LitSim
  (`.venv/bin/python -m litsim.bench --json`), which the page fetches; visitor
  picks robot, controller, seed and sees open-loop vs closed-loop error.
- **M4 `js/robots3d.js` + test** — real 3D robot viewer (three.js) with
  MJCF/GLTF models: orbit, drive the joint sliders, watch the same controller
  hold or fail.
- **M5 `js/playground.js` + `data/scenarios.json` + test** — LitSim in the
  browser: the visitor presses Run and reproduces the result themselves. The
  single biggest jump from "claims a result" to "proves it".
- **M6 `js/writing.js` + `papers/` + test** — publications and technical notes
  with KaTeX math, numbered citations and one-click BibTeX; arXiv + DOI on
  every entry. Fixes the zero-papers gap.
- **M7 `js/offer.js` + test** — research-intake and quote pipeline (scope →
  fixed quote → Stripe), and product/licence tiers, so demand arrives already
  qualified and needs no sales call.

## Pages to add

`/lab` (space, marine, aviation, industry — one verified result per domain),
`/benchmarks` (M3), `/papers` (M6), `/notes` (engineering notes with math),
`/api` (the API that already works, documented properly).

## The money model (why this, and not more services)

Measured ceiling of the current model, using the site's own prices: 4 retainers
at £3,500/mo + 12 builds at £2,500 = **£198,000/yr** at 100% utilisation, every
week of the year, saving all of it: £1M in ~5 years, £10M in ~50 years.
The richest person alive is worth ~$862–893bn (Forbes real-time, Nov 2026),
about **3.4 million times** that annual billing rate. Billing hours cannot
reach it: every top-10 fortune is **equity in something they built** (Tesla,
Amazon, Google, Meta, Dell, Oracle, Zara) or investing (Buffett).

So: keep fixed-price work as *research funding*, and make the website sell
**products, licences and equity** — the API (£9–99/mo), LitSim licences, then
the IP that the research produces. Time buys the lab; equity is the wealth.

## Progress (18 Nov 2026)

M1 siteqa (done, runs before every deploy), M2 research.js (done, committed
01630cc), M3 benchmark.js + data/results.json (done, 0dc170c), M6 writing.js +
KaTeX (done, 3612f10 — repurposed to technical notes per Vijay: no papers yet).
Now building M4 robots3d, then M7 offer; M5 playground last, timeboxed.

### M4 robots3d — tiny modules, each with its own test

1. `tools/export_scene.py` → `data/robots.json` — walk LitSim's compiled model,
   read each geom's world pose/size/colour after `mj_forward`, emit primitives
   only. Check: `tests/test_export_scene.py` on the pure `geom_record()`.
2. `js/robots3d.js` — `buildScene(json)` → array of mesh specs + a small three.js
   renderer with orbit + auto-rotate. Check: `tests/robots3d.test.js` asserts a
   capsule/box/cylinder/sphere become finite, non-undefined meshes.
3. Integrate a `#viewer` section in `index.html` + CSS. Check: headless browser,
   fresh port, `look` at a screenshot — geometry visible, no `undefined`/errors.
