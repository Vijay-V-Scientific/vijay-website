const { test } = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const PG = require('../js/playground-viewer.js');   // pulls in spec + linmath

const doc = JSON.parse(
  fs.readFileSync(path.join(__dirname, '..', 'data', 'playground.json'), 'utf8'));

test('meshStates gives every geom a position, quaternion and shape', () => {
  const st = PG.meshStates(doc, [0, 0, 0]);
  assert.strictEqual(st.length, doc.geoms.length);
  for (const s of st) {
    assert.ok(s.args && s.args.primitive, 'has a shape');
    assert.ok(s.position.length === 3 && s.position.every(Number.isFinite));
    assert.strictEqual(s.quaternion.length, 4);
    assert.ok(Math.abs(Math.hypot(...s.quaternion) - 1) < 1e-9);
    assert.ok(Number.isInteger(s.color));
  }
});

test('meshStates positions match MuJoCo across every fixture pose', () => {
  for (const f of doc.fixtures) {
    const st = PG.meshStates(doc, f.qpos);
    for (let i = 0; i < st.length; i++)
      for (let k = 0; k < 3; k++)
        assert.ok(Math.abs(st[i].position[k] - f.geoms[i][k]) < 1e-4,
          `q=${f.qpos} geom${i} axis${k}`);
  }
});

test('dragging a joint moves the tip mesh', () => {
  const a = PG.meshStates(doc, [0, 0, 0]).at(-1).position;
  const b = PG.meshStates(doc, [1.8, -0.6, 0.2]).at(-1).position;
  assert.ok(Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) > 0.1);
});
