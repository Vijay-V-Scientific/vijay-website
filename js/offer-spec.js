/*
 * offer-spec.js — the pricing maths behind the "build your quote" tool.
 *
 * Every base price here is COPIED from the prices printed on the page
 * (services + pricing sections of index.html) — never invented. A Python test
 * (tests/test_offer_prices.py) checks the page and this file agree, so if a
 * price is changed on one side and not the other the test fails.
 *
 * The tool turns a base price + the scope the client picks into an INDICATIVE
 * band (a low and a high). It is explicitly not a binding quote — the copy
 * says the final fixed price is agreed after the free call, same as the rest
 * of the site. No DOM, no three.js: pure functions, unit-tested with node.
 */

// Base prices, in GBP, exactly as shown on the page. `review` is a fixed fee
// (credited toward a build), not a band, so it has no scope multipliers.
const SERVICES = [
  { id: 'prototype', name: 'Rapid AI Prototype', base: 1500 },
  { id: 'mlmodel', name: 'Custom ML Model', base: 2500 },
  { id: 'vision', name: 'Computer Vision System', base: 3000 },
  { id: 'agent', name: 'LLM / RAG Agent', base: 2000 },
  { id: 'robotics', name: 'Robotics Prototype', base: 4000 },
  { id: 'review', name: 'AI Feasibility Review', base: 250, fixed: true },
];

// Scope options that raise the indicative upper end. Each label states plainly
// what makes it cost more, so the multiplier is never a black box.
const SCOPE = [
  { id: 'integration', label: 'Where it runs',
    choices: [
      { id: 'standalone', label: 'A standalone demo / script', mult: 1.0 },
      { id: 'product', label: 'Built into my existing product', mult: 1.3 },
    ] },
  { id: 'deploy', label: 'Delivery',
    choices: [
      { id: 'code', label: 'Source code only', mult: 1.0 },
      { id: 'hosted', label: 'Deployed and hosted for me', mult: 1.2 },
    ] },
  { id: 'hardware', label: 'Hardware',
    choices: [
      { id: 'sim', label: 'Simulation / my data', mult: 1.0 },
      { id: 'real', label: 'Real hardware / cameras', mult: 1.25 },
    ] },
  { id: 'timeline', label: 'Timing',
    choices: [
      { id: 'standard', label: 'Standard schedule', mult: 1.0 },
      { id: 'rush', label: 'Rush (faster than usual)', mult: 1.3 },
    ] },
];

function service(id) {
  return SERVICES.find((s) => s.id === id) || SERVICES[0];
}

// Round up to a tidy £50 so the quote doesn't show £3,147.
function round50(n) {
  return Math.ceil(n / 50) * 50;
}

// Pick the multiplier for each scope group (defaults to the first, cheapest,
// option). Returns 1.0 when every choice is the standalone option.
function scopeMultiplier(opts) {
  let m = 1;
  for (const group of SCOPE) {
    const chosenId = opts[group.id];
    const chosen = group.choices.find((c) => c.id === chosenId);
    m *= chosen ? chosen.mult : 1.0;
  }
  return m;
}

// The indicative band for a service + chosen scope.
// low  = base (all-standalone, standard timing)
// high = base × every multiplier the client picked, rounded up to £50.
// A fixed-fee service (the review) has low === high === base.
function estimate(serviceId, opts) {
  const s = service(serviceId);
  if (s.fixed) return { service: s.name, base: s.base, low: s.base, high: s.base, fixed: true };
  const high = round50(s.base * scopeMultiplier(opts));
  return { service: s.name, base: s.base, low: s.base, high, fixed: false };
}

function formatGBP(n) {
  return '£' + new Intl.NumberFormat('en-GB').format(n);
}

// One-line summary shown in the quote box and used to prefill the contact form.
function quoteLine(q) {
  if (q.fixed) {
    return `${q.service} — ${formatGBP(q.base)} (credited toward any build)`;
  }
  const band = q.low === q.high ? formatGBP(q.low) : `${formatGBP(q.low)} – ${formatGBP(q.high)}`;
  return `${q.service} — indicative ${band}`;
}

const OfferSpec = {
  SERVICES, SCOPE, service, estimate, formatGBP, quoteLine, scopeMultiplier, round50,
};
if (typeof module !== 'undefined') {
  module.exports = OfferSpec;
}
if (typeof window !== 'undefined') {
  window.OfferSpec = OfferSpec;
}
