const { test } = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const PS = require('../js/playground-spec.js');

const doc = JSON.parse(
  fs.readFileSync(path.join(__dirname, '..', 'data', 'playground.json'), 'utf8'));

const MAX = 1e-4;   // MuJoCo FK to 4 decimal places

test('fixture set is present and has the 3 hinge joints', () => {
  assert.strictEqual(doc.joints.length, 3);
  assert.ok(doc.fixtures.length >= 3, 'need several FK poses');
});

test('JS forward kinematics reproduces MuJoCo geom world positions', () => {
  for (const f of doc.fixtures) {
    const got = PS.geomPositions(doc, f.qpos);
    assert.strictEqual(got.length, f.geoms.length);
    for (let i = 0; i < got.length; i++) {
      for (let k = 0; k < 3; k++) {
        assert.ok(Math.abs(got[i][k] - f.geoms[i][k]) < MAX,
          `fixture q=${f.qpos} geom${i} axis${k}: got ${got[i][k]} expected ${f.geoms[i][k]}`);
      }
    }
  }
});

test('end-effector matches MuJoCo and actually moves when joints move', () => {
  const rest = PS.endEffector(doc, [0, 0, 0]);
  assert.ok(Math.hypot(rest[0] - 0.375, rest[1], rest[2] - 0.43) < MAX);
  const moved = PS.endEffector(doc, [1.8, -0.6, 0.2]);
  const d = Math.hypot(rest[0] - moved[0], rest[1] - moved[1], rest[2] - moved[2]);
  assert.ok(d > 0.1, 'arm tip should move at least 10 cm');
});

test('out-of-range / missing qpos values are treated as 0 (no NaN)', () => {
  const p = PS.endEffector(doc, [0.3]);   // joints 2 and 3 absent
  assert.ok(p.every((c) => Number.isFinite(c)), JSON.stringify(p));
});

// geomTransforms positions must equal geomPositions, and every world-frame
// position for every fixture pose must match MuJoCo (a second FK cross-check).
test('geomTransforms positions match geomPositions and MuJoCo fixtures', () => {
  for (const f of doc.fixtures) {
    const tr = PS.geomTransforms(doc, f.qpos);
    const pos = PS.geomPositions(doc, f.qpos);
    for (let i = 0; i < tr.length; i++) {
      for (let k = 0; k < 3; k++) {
        assert.ok(Math.abs(tr[i].position[k] - pos[i][k]) < 1e-9);
        assert.ok(Math.abs(tr[i].position[k] - f.geoms[i][k]) < MAX);
      }
      const wxyz = tr[i].quat;
      assert.ok(Math.abs(Math.hypot(...wxyz) - 1) < 1e-9, 'quaternion stays unit');
    }
  }
});
