// Tests for js/robots3d-viewer.js — the three.js half. We can't run WebGL in
// node, so we inject a tiny THREE stub and check makeGeometries builds the
// right primitives (and rotates the Z-axis ones), and that mountViewer bails
// cleanly when there is no THREE at all.
const { test } = require('node:test');
const assert = require('node:assert');
const VIEWER = require('../js/robots3d-viewer.js');
const SPEC = require('../js/robots3d-spec.js');

// A stub of the bits of three.js makeGeometries touches. Every geometry is a
// marker object; cylinders/capsules get a chainable rotateX we can observe.
function makeStubT() {
  const made = [];
  const rec = (kind) => (function () {
    const o = { kind, rotated: null, rotateX(a) { this.rotated = a; return this; } };
    made.push(o);
    return o;
  });
  return {
    made,
    BoxGeometry: rec('box'),
    SphereGeometry: rec('sphere'),
    CylinderGeometry: rec('cylinder'),
    CapsuleGeometry: rec('capsule'),
  };
}

test('makeGeometries builds one geometry per spec, in order', () => {
  const T = makeStubT();
  const specs = [
    { args: { primitive: 'box', width: 1, height: 1, depth: 1 } },
    { args: { primitive: 'sphere', radius: 0.5 } },
    { args: { primitive: 'cylinder', radius: 0.2, height: 1 } },
    { args: { primitive: 'capsule', radius: 0.2, length: 1 } },
  ];
  const out = VIEWER.makeGeometries(T, specs);
  assert.strictEqual(out.length, 4);
  assert.deepStrictEqual(out.map((m) => m.geo.kind), ['box', 'sphere', 'cylinder', 'capsule']);
});

test('Z-axis primitives are rotated onto three.js Y so a MuJoCo quaternion applies directly', () => {
  const T = makeStubT();
  const specs = [
    { args: { primitive: 'box', width: 1, height: 1, depth: 1 } },
    { args: { primitive: 'cylinder', radius: 0.2, height: 1 } },
  ];
  const out = VIEWER.makeGeometries(T, specs);
  assert.strictEqual(out[0].geo.rotated, null, 'box not rotated');
  assert.strictEqual(out[1].geo.rotated, Math.PI / 2, 'cylinder rotated 90 degrees');
});

test('mountViewer returns null when no three.js is available', () => {
  assert.strictEqual(VIEWER.mountViewer({}, [], null), null);
});

test('a real capsule spec survives the whole spec -> geometry mapping', () => {
  const T = makeStubT();
  const spec = SPEC.meshSpec({ type: 'capsule', pos: [0, 0, 0], quat: [1, 0, 0, 0], size: [0.032, 0.14, 0], rgba: [0.5, 0.5, 0.5, 1] });
  const out = VIEWER.makeGeometries(T, [spec]);
  assert.strictEqual(out[0].geo.kind, 'capsule');
  assert.strictEqual(out[0].geo.rotated, Math.PI / 2);
});
