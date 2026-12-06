"""The seven-page specification: which sections, scripts and page-hero copy
each page gets, and the reverse map from a section to the page that holds it."""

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
         scripts=["qrcode", "js/research.js", "js/endpoints.js", "js/main.js"]),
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

# Which page holds each section (used to rewrite in-page anchors to the right file).
SECTION_PAGE = {}
for _p in PAGES:
    for _s in _p["sections"]:
        SECTION_PAGE.setdefault(_s, _p["file"])
