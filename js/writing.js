// Technical notes — short, honest write-ups of methods actually used in this
// work (no paper list yet). Math is written in LaTeX and rendered with KaTeX
// when it loads; if the CDN is blocked the notes still read as plain text.
// The note list and the HTML builder are pure so they can be unit-tested.
(function (root) {
  "use strict";

  const NOTES = [
    {
      id: "angle-wrapping",
      title: "Wrapping the tilt, not trusting it",
      when: "Sim-to-real",
      summary: "A pole that has fallen almost flat is 3.1 rad from upright — " +
        "but a naive abs(theta) reports 3.1 rad as huge and 6.2 rad as " +
        "enormous, when 6.2 rad is only 0.08 rad from upside-down.",
      body:
        "Angle error must be measured modulo a full turn, so the shortest way " +
        "back to upright is what gets counted:" +
        "\\[ e = \\left| \\operatorname{wrap}_{\\pi}(\\theta - \\theta_{\\text{up}}) \\right|, \\quad " +
        "\\operatorname{wrap}_{\\pi}(x) = ((x + \\pi) \\bmod 2\\pi) - \\pi \\]" +
        "Without the wrap, a controller tuned on a flat-earth error sees a " +
        "robot that is nearly inverted as \"almost perfect\" — one of the most " +
        "common sim-to-real bugs, and one the benchmark above is specifically " +
        "built to catch."
    },
    {
      id: "design-nominal-test-perturbed",
      title: "Design on the nominal, validate on the perturbed",
      when: "Control",
      summary: "One LQR gain is designed at the upright equilibrium of a clean " +
        "model, then driven through worlds whose mass, lag and noise were " +
        "never shown to the design.",
      body:
        "Linearising the cart-pole about upright gives \(\\dot{x} = Ax + Bu\). " +
        "The gain solves the Riccati equation for a weighting that values the " +
        "pole angle far more than the cart position, " +
        "\\(Q = \\mathrm{diag}(10,\\ 100,\\ 1,\\ 10)\\), \\(R = 0.1\\):" +
        "\\[ K = R^{-1}B^{\\top}P, \\qquad A^{\\top}P + PA - PBR^{-1}B^{\\top}P + Q = 0, \\qquad u = -Kx \\]" +
        "The point is not the formula — it is that the same fixed \\(K\\) is " +
        "then run against randomised hardware. It survives because the loop " +
        "closes on measured, lagged, noisy state, not on the model it was " +
        "tuned against."
    },
    {
      id: "honest-actuators",
      title: "Motors that saturate, and why the sim needs them",
      when: "Sim-to-real",
      summary: "Every joint is a position servo with explicit stiffness, " +
        "damping, torque limits and rotor inertia — because real ones do.",
      body:
        "A real joint cannot command infinite torque and its motor has inertia " +
        "of its own. Each joint is therefore modelled as a saturated PD servo," +
        "\\[ \\tau = k_p\\,(q^{*} - q) - k_v\\,\\dot q, \\qquad " +
        "\\tau \\in [\\tau_{\\min},\\ \\tau_{\\max}] \\]" +
        "with per-joint gains (knee \\(k_p = 140\\), waist \\(k_p = 120\\), ankle " +
        "\\(k_p = 40\\)) plus armature and damping. A controller built against " +
        "these limits is one that a real actuator can actually follow."
    }
  ];

  function esc(t) {
    return String(t).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  // Pure: the full HTML for the notes list. Math stays as LaTeX here; the
  // browser pass renders it with KaTeX if available.
  function notesHTML(notes) {
    return (notes || NOTES).map(function (n) {
      return '<article class="note" id="note-' + esc(n.id) + '">' +
        '<span class="note-when">' + esc(n.when) + '</span>' +
        '<h4 class="note-title">' + esc(n.title) + '</h4>' +
        '<p class="note-lead">' + esc(n.summary) + '</p>' +
        '<div class="note-body">' + n.body + '</div></article>';
    }).join("");
  }

  function renderMath(container) {
    if (!root.katex || !container) {
      // No KaTeX: drop the delimiters so the notes read as plain text.
      container.innerHTML = container.innerHTML
        .replace(/\\\[|\\\]/g, " ").replace(/\\\(|\\\)/g, " ");
      return;
    }
    // Render display ($$..$$ as \[..]) first, then inline \(..\) so we only
    // touch spans we wrote, not the whole page.
    var walk = /\\\[[\s\S]*?\\\]|\\\([\s\S]*?\\\)/g;
    container.querySelectorAll(".note-body").forEach(function (el) {
      var html = el.innerHTML, last = 0, out = "";
      html.replace(walk, function (m, i) {
        out += html.slice(last, i);
        var disp = m.slice(0, 2) === "\\[";
        var tex = m.slice(2, m.length - 2);
        try {
          out += root.katex.renderToString(tex, { displayMode: disp, throwOnError: false });
        } catch (e) { out += esc(m); }
        last = i + m.length;
        return m;
      });
      out += html.slice(last);
      el.innerHTML = out;
    });
  }

  function boot() {
    const box = document.getElementById("notes-list");
    if (!box) return;
    box.innerHTML = notesHTML();
    renderMath(box);
  }

  const api = { NOTES, esc, notesHTML, renderMath, boot };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.VSciWriting = api;
  if (typeof document !== "undefined") {
    if (document.readyState !== "loading") boot();
    else document.addEventListener("DOMContentLoaded", boot);
  }
})(typeof window !== "undefined" ? window : this);
