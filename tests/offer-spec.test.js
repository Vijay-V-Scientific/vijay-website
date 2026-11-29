const { test } = require('node:test');
const assert = require('node:assert');
const { SERVICES, SCOPE, estimate, formatGBP, quoteLine, scopeMultiplier, round50 } = require('../js/offer-spec.js');

// --- the numbers the tool charges must be the numbers the page prints ---
// If someone edits a price on the site and forgets the tool, this fails.
const ADVERTISED = {
  prototype: 1500, mlmodel: 2500, vision: 3000, agent: 2000, robotics: 4000, review: 250,
};
test('base prices match the prices advertised on the page', () => {
  for (const s of SERVICES) {
    assert.strictEqual(s.base, ADVERTISED[s.id], `${s.id} price drifted`);
  }
});

test('all-standalone scope is just the base price (no hidden markup)', () => {
  const q = estimate('vision', {});
  assert.strictEqual(q.low, 3000);
  assert.strictEqual(q.high, 3000);
  assert.strictEqual(scopeMultiplier({}), 1.0);
});

test('each scope option multiplies the upper end and never lowers it', () => {
  const q = estimate('robotics', { integration: 'product', deploy: 'hosted', hardware: 'real', timeline: 'rush' });
  // 4000 * 1.3 * 1.2 * 1.25 * 1.3 = 10140 -> rounds up to 10150
  assert.strictEqual(q.low, 4000);
  assert.strictEqual(q.high, 10150);
  assert.ok(q.high > q.low);
});

test('an unknown scope id falls back to the cheapest option (no crash)', () => {
  const q = estimate('agent', { integration: 'does-not-exist', deploy: 'hosted' });
  assert.strictEqual(q.high, round50(2000 * 1.2));
});

test('the fixed-fee review has no band', () => {
  const q = estimate('review', { hardware: 'real', timeline: 'rush' });
  assert.strictEqual(q.fixed, true);
  assert.strictEqual(q.low, 250);
  assert.strictEqual(q.high, 250);
});

test('round50 rounds up to a tidy number', () => {
  assert.strictEqual(round50(10140), 10150);
  assert.strictEqual(round50(1500), 1500);
  assert.strictEqual(round50(1), 50);
});

test('formatGBP uses a thousands separator and the pound sign', () => {
  assert.strictEqual(formatGBP(10150), '£10,150');
  assert.strictEqual(formatGBP(250), '£250');
});

test('quoteLine never says "undefined" and labels the review as credited', () => {
  const band = quoteLine(estimate('mlmodel', { deploy: 'hosted' }));
  assert.ok(!/undefined|NaN/.test(band), band);
  assert.match(band, /Custom ML Model/);
  assert.match(band, /£2,500/);
  const fixed = quoteLine(estimate('review', {}));
  assert.match(fixed, /credited/);
});

test('every scope choice is one of its own ids (tabs render real options)', () => {
  for (const g of SCOPE) {
    assert.ok(g.choices.length >= 2, `${g.id} needs at least two options`);
    for (const c of g.choices) assert.ok(c.id && c.label, 'choice needs id + label');
  }
});
