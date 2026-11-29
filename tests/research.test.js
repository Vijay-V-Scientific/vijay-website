const { test } = require("node:test");
const assert = require("node:assert");
const R = require("../js/research.js");

const NOW = Date.parse("2026-11-29T12:00:00Z");

test("sortByUpdated puts the newest push first, null-safe", () => {
  const out = R.sortByUpdated([
    { name: "old", pushed_at: "2026-10-20T00:00:00Z" },
    { name: "new", pushed_at: "2026-11-28T00:00:00Z" },
    { name: "mid", pushed_at: "2026-11-21T00:00:00Z" },
    { name: "nodate" },
  ]);
  assert.deepStrictEqual(out.map(r => r.name), ["new", "mid", "old", "nodate"]);
  assert.deepStrictEqual(R.sortByUpdated(undefined), []);
});

test("relativeDate reads the way people say it", () => {
  assert.strictEqual(R.relativeDate("2026-11-29T11:00:00Z", NOW), "today");
  assert.strictEqual(R.relativeDate("2026-11-28T12:00:00Z", NOW), "yesterday");
  assert.strictEqual(R.relativeDate("2026-11-19T12:00:00Z", NOW), "10 days ago");
  assert.strictEqual(R.relativeDate("2026-08-29T12:00:00Z", NOW), "3 months ago");
  assert.strictEqual(R.relativeDate("2025-11-01T12:00:00Z", NOW), "1 year ago");
  assert.strictEqual(R.relativeDate("2024-06-01T12:00:00Z", NOW), "2 years ago");
  assert.strictEqual(R.relativeDate("garbage", NOW), "");
});

test("normalize accepts a live API object and a snapshot object alike", () => {
  const live = R.normalize({
    name: "hearth", html_url: "https://github.com/x/hearth",
    stargazers_count: 4, language: "Python", pushed_at: "2026-11-21T00:00:00Z",
    description: "a home sim",
  });
  assert.strictEqual(live.url, "https://github.com/x/hearth");
  assert.strictEqual(live.stars, 4);
  const snap = R.normalize({
    name: "hearth", url: "https://github.com/x/hearth",
    stars: 0, language: null, pushed_at: "2026-11-21T00:00:00Z",
    description: null,
  });
  assert.strictEqual(snap.url, "https://github.com/x/hearth");
  assert.strictEqual(snap.stars, 0);
  assert.strictEqual(snap.language, null);
});

test("cardHTML never invents a description and escapes markup", () => {
  const html = R.cardHTML({ name: "a<b>", url: "https://x/y", stars: 0,
    language: "Python", pushed_at: "2026-11-28T00:00:00Z", description: null }, NOW);
  assert.ok(!html.includes("gh-desc"), "no description element when there is none");
  assert.ok(html.includes("a&lt;b&gt;"), "name escaped");
  assert.ok(html.includes("yesterday"), "relative date shown");
  assert.ok(!/★/.test(html), "zero stars not shown");
});

test("cardHTML shows description and stars when present", () => {
  const html = R.cardHTML({ name: "lit", url: "https://x/lit", stars: 7,
    language: "Python", pushed_at: "2026-11-28T00:00:00Z", description: 'a "robot" sim' }, NOW);
  assert.ok(html.includes("gh-desc"));
  assert.ok(html.includes("&quot;robot&quot;"), "description attribute-escaped");
  assert.ok(html.includes("★ 7"));
});

test("listHTML renders one card per repo, newest first", () => {
  const html = R.listHTML([
    { name: "old", url: "#", pushed_at: "2026-01-01T00:00:00Z" },
    { name: "new", url: "#", pushed_at: "2026-11-28T00:00:00Z" },
  ], NOW);
  assert.strictEqual((html.match(/gh-card/g) || []).length, 2);
  assert.ok(html.indexOf('gh-name">new<') < html.indexOf('gh-name">old<'),
    "newest repo appears first");
});
