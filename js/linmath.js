/*
 * linmath.js — tiny row-major 3x3 matrix + quaternion helpers.
 *
 * Pure maths, no three.js, no DOM, no knowledge of robots: just the linear
 * algebra the robot kinematics is built from. Used by playground-spec.js and
 * usable anywhere 3D transforms are needed. Transforms are { R:[9], p:[3] }
 * (R row-major); quaternions are MuJoCo order [w, x, y, z]. Tested in
 * tests/linmath.test.js.
 */

const I3 = [1, 0, 0, 0, 1, 0, 0, 0, 1];

function mul3(A, B) {                 // 3x3 row-major multiply
  const C = new Array(9);
  for (let r = 0; r < 3; r++)
    for (let c = 0; c < 3; c++)
      C[r * 3 + c] = A[r * 3] * B[c] + A[r * 3 + 1] * B[3 + c] + A[r * 3 + 2] * B[6 + c];
  return C;
}

function apply3(R, v) {              // R * v
  return [
    R[0] * v[0] + R[1] * v[1] + R[2] * v[2],
    R[3] * v[0] + R[4] * v[1] + R[5] * v[2],
    R[6] * v[0] + R[7] * v[1] + R[8] * v[2],
  ];
}

// A rigid transform applied to a point.
function applyT(T, v) {
  const r = apply3(T.R, v);
  return [r[0] + T.p[0], r[1] + T.p[1], r[2] + T.p[2]];
}

// Compose: returns "do B then A".
function composeT(A, B) {
  return { R: mul3(A.R, B.R), p: applyT(A, B.p) };
}

function trans(p) { return { R: I3.slice(), p: p.slice() }; }

// Unit quaternion [w,x,y,z] -> rotation matrix.
function quatToMat(q) {
  let [w, x, y, z] = q;
  const n = Math.hypot(w, x, y, z) || 1;
  w /= n; x /= n; y /= n; z /= n;
  return [
    1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w),
    2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w),
    2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y),
  ];
}

// Rotation matrix -> unit quaternion [w, x, y, z] (Shepperd's method, branch
// by the largest diagonal). Row-major R: R00=R[0] R01=R[1] ... R22=R[8].
function matToQuat(R) {
  const R00 = R[0], R01 = R[1], R02 = R[2],
    R10 = R[3], R11 = R[4], R12 = R[5],
    R20 = R[6], R21 = R[7], R22 = R[8];
  const t = R00 + R11 + R22;
  let w, x, y, z;
  if (t > 0) {
    const s = Math.sqrt(t + 1) * 2;
    w = 0.25 * s; x = (R21 - R12) / s; y = (R02 - R20) / s; z = (R10 - R01) / s;
  } else if (R00 > R11 && R00 > R22) {
    const s = Math.sqrt(1 + R00 - R11 - R22) * 2;
    w = (R21 - R12) / s; x = 0.25 * s; y = (R01 + R10) / s; z = (R02 + R20) / s;
  } else if (R11 > R22) {
    const s = Math.sqrt(1 + R11 - R00 - R22) * 2;
    w = (R02 - R20) / s; x = (R01 + R10) / s; y = 0.25 * s; z = (R12 + R21) / s;
  } else {
    const s = Math.sqrt(1 + R22 - R00 - R11) * 2;
    w = (R10 - R01) / s; x = (R02 + R20) / s; y = (R12 + R21) / s; z = 0.25 * s;
  }
  return [w, x, y, z];
}

// Rodrigues rotation of angle about a (unit-ish) axis.
function rotAxis(axis, angle) {
  const n = Math.hypot(axis[0], axis[1], axis[2]) || 1;
  const [x, y, z] = [axis[0] / n, axis[1] / n, axis[2] / n];
  const c = Math.cos(angle), s = Math.sin(angle), C = 1 - c;
  return [
    c + x * x * C, x * y * C - z * s, x * z * C + y * s,
    y * x * C + z * s, c + y * y * C, y * z * C - x * s,
    z * x * C - y * s, z * y * C + x * s, c + z * z * C,
  ];
}

const LinMath = {
  I3, mul3, apply3, applyT, composeT, trans, quatToMat, matToQuat, rotAxis,
};
if (typeof module !== 'undefined') module.exports = LinMath;
if (typeof window !== 'undefined') window.LinMath = LinMath;
