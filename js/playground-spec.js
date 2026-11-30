/*
 * playground-spec.js — forward kinematics for the playground's 3-DoF arm.
 *
 * The browser moves the arm with joint sliders, so it must compute each body's
 * world transform the way MuJoCo does. MuJoCo FK: a body's pose = parent * T(
 * body_pos) * R(body_quat) * R(joint_axis, angle). This reimplements that using
 * the linear algebra in linmath.js, and tests/playground-spec.test.js checks it
 * reproduces MuJoCo's own mj_forward output (fixtures in data/playground.json)
 * to 1e-4 m — so the browser agrees with the simulator, not just with itself.
 *
 * Pure: no three.js, no DOM. Depends on linmath.js (window.LinMath / require).
 */
const M = (typeof window !== 'undefined') ? window.LinMath : require('./linmath.js');

// Map body id -> its hinge joint (at most one per body here).
function jointsByBody(doc) {
  const m = {};
  for (const j of doc.joints) m[j.body] = j;
  return m;
}

// World transform of every body for a given qpos (angle per joint, in joint
// order). Returns an array indexed by body id.
function bodyWorldFrames(doc, qpos) {
  const jb = jointsByBody(doc);
  const world = new Array(doc.bodies.length);
  world[0] = M.trans([0, 0, 0]);              // root "world" body is identity
  for (let b = 1; b < doc.bodies.length; b++) {
    const body = doc.bodies[b];
    const local = { R: M.quatToMat(body.quat), p: body.pos.slice() };
    const parent = world[body.parent] || M.trans([0, 0, 0]);
    let T = M.composeT(parent, local);
    const joint = jb[b];
    if (joint) {
      const angle = qpos[joint.qadr] || 0;
      T = M.composeT(T, { R: M.rotAxis(joint.axis, angle), p: [0, 0, 0] });
    }
    world[b] = T;
  }
  return world;
}

// World position of every drawable geom, in the same order as doc.geoms.
function geomPositions(doc, qpos) {
  const world = bodyWorldFrames(doc, qpos);
  return doc.geoms.map(function (g) {
    const local = { R: M.quatToMat(g.quat), p: g.pos.slice() };
    return M.applyT(M.composeT(world[g.body], local), [0, 0, 0]);
  });
}

// Full world pose (position + quaternion, MuJoCo w x y z) of every drawable
// geom — what the playground needs to move the meshes.
function geomTransforms(doc, qpos) {
  const world = bodyWorldFrames(doc, qpos);
  return doc.geoms.map(function (g) {
    const local = { R: M.quatToMat(g.quat), p: g.pos.slice() };
    const T = M.composeT(world[g.body], local);
    return { position: T.p, quat: M.matToQuat(T.R) };
  });
}

// The end-effector is the last geom (g3, on the final link).
function endEffector(doc, qpos) {
  const p = geomPositions(doc, qpos);
  return p.length ? p[p.length - 1] : [0, 0, 0];
}

const PlaygroundSpec = {
  jointsByBody, bodyWorldFrames, geomPositions, geomTransforms, endEffector,
};
if (typeof module !== 'undefined') module.exports = PlaygroundSpec;
if (typeof window !== 'undefined') window.PlaygroundSpec = PlaygroundSpec;
