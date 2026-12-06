const { test } = require("node:test");
const assert = require("node:assert");
const E = require("../js/endpoints.js");

const EPS = [
  { method: "POST", path: "/image/info", description: "Read image dimensions.", cost: 1 },
  { method: "POST", path: "/image/blur", description: "Gaussian blur.", cost: 2 },
  { method: "GET",  path: "/id/uuid",    description: "UUIDv4.", cost: 1 },
  { method: "POST", path: "/text/case",  description: "Case conversion.", cost: 2 },
];

test("family() takes the first path segment", () => {
  assert.equal(E.family("/image/info"), "image");
  assert.equal(E.family("/id/uuid"), "id");
  assert.equal(E.family("/text/case"), "text");
  assert.equal(E.family("no-slash"), "no-slash");
  assert.equal(E.family("/"), "other");
});

test("groupEndpoints() groups and preserves list order of families", () => {
  const g = E.groupEndpoints(EPS);
  assert.deepEqual(g.map((x) => x.family), ["image", "id", "text"]);
  assert.equal(g[0].endpoints.length, 2);   // image has 2
  assert.equal(g[2].endpoints.length, 1);   // text has 1
});

test("buildHTML() renders every path and the total count", () => {
  const html = E.buildHTML(EPS);
  assert.ok(html.includes("/image/info"));
  assert.ok(html.includes("/image/blur"));
  assert.ok(html.includes("/id/uuid"));
  assert.ok(html.includes("/text/case"));
  assert.ok(html.includes("4 endpoints"));
  assert.ok(html.includes("api-ref-grid"));
  assert.ok(html.includes("image"));
  assert.ok(html.includes("id"));
});

test("rowHTML() escapes HTML in method, path and description", () => {
  const row = E.rowHTML({ method: "GET", path: "/a<b/c", description: "x & y", cost: 3 });
  assert.ok(row.includes("a&lt;b/c"));
  assert.ok(row.includes("x &amp; y"));
  assert.ok(!row.includes("/a<b/c"));
});

test("esc() neutralises &, < and >", () => {
  assert.equal(E.esc("<a>&b</a>"), "&lt;a&gt;&amp;b&lt;/a&gt;");
  assert.equal(E.esc(null), "");
});
