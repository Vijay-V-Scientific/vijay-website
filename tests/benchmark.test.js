const { test } = require("node:test");
const assert = require("node:assert");
const B = require("../js/benchmark.js");

test("fmt keeps one decimal and the unit", () => {
  assert.strictEqual(B.fmt(3.0, "mm"), "3.0 mm");
  assert.strictEqual(B.fmt(11.34, "cm"), "11.3 cm");
  assert.strictEqual(B.fmt(null, "mm"), "—");
});

test("ratio and pct read [hit,total] pairs", () => {
  assert.strictEqual(B.ratio([16, 16]), "16/16");
  assert.strictEqual(B.ratio(null), "—");
  assert.strictEqual(B.pct([3, 12]), 25);
  assert.strictEqual(B.pct([16, 16]), 100);
  assert.strictEqual(B.pct(null), null);
});

test("buildRows turns a showcase entry into a display row", () => {
  const rows = B.buildRows([{
    robot: "ur5e", task: "pick & place", metric: "mm",
    open_reached: [0, 16], closed_reached: [16, 16],
    open_worst: 202.5, closed_worst: 3.0, closed_median: 2.2,
  }]);
  assert.strictEqual(rows.length, 1);
  const r = rows[0];
  assert.strictEqual(r.robot, "ur5e");
  assert.strictEqual(r.openErrText, "202.5 mm");
  assert.strictEqual(r.closedErrText, "3.0 mm");
  assert.strictEqual(r.closedLabel, "16/16");
  assert.strictEqual(r.closedPct, 100);
  assert.strictEqual(r.openPct, 0);
});

test("buildRows is null-safe on empty input", () => {
  assert.deepStrictEqual(B.buildRows(undefined), []);
  assert.deepStrictEqual(B.buildRows([]), []);
});

test("buildSpeed formats realtime and steps/s", () => {
  const rows = B.buildSpeed([
    { robot: "cartpole", dof: 2, realtime_factor: 8152, steps_per_sec: 815177 },
    { robot: "nav", dof: 6, realtime_factor: 342, steps_per_sec: 170802 },
  ]);
  assert.strictEqual(rows[0].realtimeText, "8,152× realtime");
  assert.strictEqual(rows[0].stepsText, "815k steps/s");
  assert.strictEqual(rows[1].realtimeText, "342× realtime");
  assert.strictEqual(rows[1].stepsText, "171k steps/s");
});

test("cardHTML shows real mm numbers and never the string 'undefined'", () => {
  const html = B.cardHTML({
    robot: "ur5e", task: "pick & place", metric: "mm",
    open_reached: [0, 16], closed_reached: [16, 16],
    open_worst: 202.5, closed_worst: 3.0, closed_median: 2.2,
  });
  // The exact bug: a card read pre-formatted fields that only buildRows makes,
  // so the live dashboard showed "undefined" next to every bar.
  assert.ok(!/undefined/.test(html), "card must not contain the word undefined");
  assert.ok(html.includes("202.5 mm"), "open-loop bar must show the mm value");
  assert.ok(html.includes("3.0 mm"), "LitSim bar must show the mm value");
  assert.ok(html.includes("16/16"), "hit ratio must appear");
  // bars must carry a width so the picture matches the number
  assert.ok(/bench-bar-open" style="width:100%/.test(html), "open-loop bar is the full scale");
  assert.ok(/bench-bar-closed" style="width:(?!100%)\d+%/.test(html), "LitSim bar is shorter than full");
});

test("cardHTML on the success-only robot (no worst error) renders the ratio note", () => {
  const html = B.cardHTML({
    robot: "g1", task: "stand", metric: "mm",
    open_reached: [0, 17], closed_reached: [17, 17],
    open_worst: null, closed_worst: null,
  });
  assert.ok(!/undefined/.test(html), "no undefined for a null-error robot");
  assert.ok(html.includes("17/17"), "success ratio shown");
});
