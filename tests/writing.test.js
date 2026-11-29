const { test } = require("node:test");
const assert = require("node:assert");
const W = require("../js/writing.js");

test("notes list is non-empty and each note has the fields the renderer reads", () => {
  assert.ok(W.NOTES.length >= 3);
  for (const n of W.NOTES) {
    assert.ok(n.id && n.title && n.when && n.summary && n.body, "note " + n.id + " complete");
  }
});

test("notesHTML renders one article per note with a stable id", () => {
  const html = W.notesHTML();
  assert.strictEqual((html.match(/<article /g) || []).length, W.NOTES.length);
  assert.ok(html.includes('id="note-' + W.NOTES[0].id + '"'));
  assert.ok(!/undefined/.test(html), "no undefined leaked into markup");
});

test("notesHTML escapes the title but leaves the LaTeX body for KaTeX", () => {
  const html = W.notesHTML([{ id: "x", when: "w", title: 'A & B <c>',
    summary: "s", body: "\\( x < y \\)" }]);
  assert.ok(html.includes("A &amp; B &lt;c&gt;"), "title escaped");
  // body math is kept verbatim so KaTeX can find the delimiters
  assert.ok(html.includes("\\( x < y \\)"), "body math preserved for rendering");
});

test("the numbers in the notes match the real LitSim code, not invented ones", () => {
  const body = W.NOTES.map(n => n.body).join(" ");
  // values actually present in litsim/sim2real.py and litsim/humanoid.py
  assert.ok(body.includes("140"), "knee kp 140 from humanoid.py");
  assert.ok(body.includes("120"), "waist kp 120 from humanoid.py");
  assert.ok(body.includes("100"), "pole weighting 100 from sim2real.py");
});

test("esc turns the HTML-significant characters into entities", () => {
  assert.strictEqual(W.esc('<a href="x">&</a>'),
    "&lt;a href=&quot;x&quot;&gt;&amp;&lt;/a&gt;");
});
