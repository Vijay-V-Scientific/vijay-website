const { test } = require('node:test');
const assert = require('node:assert');
const M = require('../js/linmath.js');

test('quatToMat identity and a 90-degree Z turn are correct', () => {
  assert.deepStrictEqual(M.quatToMat([1, 0, 0, 0]).map(Math.round), [1, 0, 0, 0, 1, 0, 0, 0, 1]);
  const q90 = [Math.SQRT1_2, 0, 0, Math.SQRT1_2];   // 90deg about +Z
  const v = M.apply3(M.quatToMat(q90), [1, 0, 0]);
  assert.ok(Math.abs(v[0]) < 1e-9 && Math.abs(v[1] - 1) < 1e-9, JSON.stringify(v));
});

test('matToQuat inverts quatToMat for arbitrary rotations', () => {
  for (const q of [[0.5, 0.5, 0.5, 0.5], [0.9239, 0, 0.3827, 0],
                   [-0.1, 0.7, 0.2, 0.69], [0, 1, 0, 0]]) {
    const R = M.quatToMat(q);
    const R2 = M.quatToMat(M.matToQuat(R));
    for (let i = 0; i < 9; i++) assert.ok(Math.abs(R[i] - R2[i]) < 1e-9, `elem ${i} for ${q}`);
  }
});

test('matToQuat always returns a unit quaternion', () => {
  for (const q of [[0.5, 0.5, 0.5, 0.5], [0.2, 0.4, -0.6, 0.66], [1, 0, 0, 0]]) {
    const back = M.matToQuat(M.quatToMat(q));
    assert.ok(Math.abs(Math.hypot(...back) - 1) < 1e-9, JSON.stringify(back));
  }
});

test('composeT applies B then A; trans is a pure translation', () => {
  const A = { R: M.rotAxis([0, 0, 1], Math.PI / 2), p: [10, 0, 0] };
  const B = M.trans([1, 0, 0]);
  const AB = M.composeT(A, B);            // rotate the point (1,0,0)... plus A.p
  const p = M.applyT(AB, [0, 0, 0]);
  // B sends origin->(1,0,0); A rotates that to (0,1,0) and adds (10,0,0).
  assert.ok(Math.abs(p[0] - 10) < 1e-9 && Math.abs(p[1] - 1) < 1e-9, JSON.stringify(p));
});

test('rotAxis of 0 is identity; a 90 turn sends X to Y', () => {
  const idn = M.rotAxis([0, 0, 1], 0);
  assert.deepStrictEqual(idn.map(Math.round), [1, 0, 0, 0, 1, 0, 0, 0, 1]);
  const y = M.apply3(M.rotAxis([0, 0, 1], Math.PI / 2), [1, 0, 0]);
  assert.ok(Math.abs(y[0]) < 1e-9 && Math.abs(y[1] - 1) < 1e-9, JSON.stringify(y));
});
