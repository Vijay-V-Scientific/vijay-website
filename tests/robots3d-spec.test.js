// Tests for js/robots3d-spec.js — the pure geometry maths behind the 3D
// viewer, run against the real exported data/robots.json plus edge cases.
const { test } = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const SPEC = require('../js/robots3d-spec.js');
const DOC = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data', 'robots.json'), 'utf8'));

test('box: MuJoCo half-extents become three.js full dimensions', () => {
  const s = SPEC.meshSpec({ type: 'box', pos: [0, 0, 1], quat: [1, 0, 0, 0], size: [0.1, 0.1, 0.05], rgba: [1, 1, 1, 1] });
  assert.deepStrictEqual(s.args, { primitive: 'box', width: 0.2, height: 0.2, depth: 0.1 });
  assert.strictEqual(s.opacity, 1);
});

test('capsule: radius and half-length become radius and cylinder length', () => {
  const s = SPEC.meshSpec({ type: 'capsule', pos: [0, 0, 0], quat: [1, 0, 0, 0], size: [0.032, 0.14, 0], rgba: [0.5, 0.5, 0.5, 1] });
  assert.strictEqual(s.args.primitive, 'capsule');
  assert.strictEqual(s.args.radius, 0.032);
  assert.strictEqual(s.args.length, 0.28);
});

test('cylinder and sphere map their first two sizes', () => {
  const c = SPEC.meshSpec({ type: 'cylinder', pos: [0, 0, 0], quat: [1, 0, 0, 0], size: [0.06, 0.05, 0], rgba: [1, 1, 1, 1] });
  assert.strictEqual(c.args.radius, 0.06);
  assert.strictEqual(c.args.height, 0.1);
  const sp = SPEC.meshSpec({ type: 'sphere', pos: [0, 0, 0], quat: [1, 0, 0, 0], size: [0.05, 0, 0], rgba: [1, 1, 1, 1] });
  assert.strictEqual(sp.args.radius, 0.05);
});

test('colours: rgba becomes one 0xRRGGBB int plus opacity', () => {
  const s = SPEC.meshSpec({ type: 'sphere', pos: [0, 0, 0], quat: [1, 0, 0, 0], size: [1, 0, 0], rgba: [0.5, 0.5, 0.5, 0.4] });
  assert.strictEqual(s.color, 0x808080);
  assert.strictEqual(s.opacity, 0.4);
});

test('undrawable types return null', () => {
  assert.strictEqual(SPEC.meshSpec({ type: 'plane', pos: [0, 0, 0], quat: [1, 0, 0, 0], size: [0, 0, 1], rgba: [1, 1, 1, 1] }), null);
  assert.strictEqual(SPEC.meshSpec({ type: 'mesh', pos: [0, 0, 0], quat: [1, 0, 0, 0], size: [0, 0, 0], rgba: [1, 1, 1, 1] }), null);
});

test('fitCamera on an empty scene is still finite', () => {
  const f = SPEC.fitCamera([]);
  assert.ok(Number.isFinite(f.distance) && f.distance > 0);
});

test('fitCamera frames every real robot without NaN', () => {
  for (const robot of DOC.robots) {
    const specs = robot.geoms.map(SPEC.meshSpec).filter(Boolean);
    assert.ok(specs.length > 0, robot.id + ' has drawable geoms');
    const f = SPEC.fitCamera(specs);
    assert.ok(Number.isFinite(f.distance) && f.distance >= 1.2, robot.id + ' camera distance sane');
    f.center.forEach((v) => assert.ok(Number.isFinite(v), robot.id + ' camera centre finite'));
  }
});

test('every geom of every exported robot produces a spec with positive size', () => {
  for (const robot of DOC.robots) {
    for (const g of robot.geoms) {
      const s = SPEC.meshSpec(g);
      assert.notStrictEqual(s, null, robot.id + '/' + g.name + ' is drawable');
      assert.ok(s.args.radius === undefined || s.args.radius > 0, g.name + ' radius positive');
      assert.ok(s.args.width === undefined || s.args.width > 0, g.name + ' width positive');
    }
  }
});
