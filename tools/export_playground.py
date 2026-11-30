#!/usr/bin/env python3
"""Export the arm's kinematic tree + MuJoCo FK fixtures for the playground.

The playground moves the real arm with joint sliders, so the browser needs the
kinematic tree (which body hangs off which, each joint's axis and range, each
geom in its body-local frame). To keep the browser's forward kinematics honest,
this tool ALSO runs MuJoCo's own mj_forward at a few joint settings and records
the world positions of every geom as fixtures. A node test then checks the JS
FK reproduces them — so the browser agrees with MuJoCo, not just with itself.

    PYTHONPATH=~/projects/litsim python3 tools/export_playground.py
"""
import json
import datetime

try:
    import mujoco
except ImportError:
    mujoco = None

OUT = "data/playground.json"
ROBOT = "arm"
# Draw the arm link/body primitives; the floor plane is the viewer's ground.
KEEP = {"mjGEOM_BOX": "box", "mjGEOM_CAPSULE": "capsule",
        "mjGEOM_CYLINDER": "cylinder", "mjGEOM_SPHERE": "sphere"}
# A spread of joint angles covering the work envelope (radians).
FIXTURE_QPOS = [
    [0.0, 0.0, 0.0],
    [0.5, 0.3, -0.4],
    [-1.2, 0.9, 1.6],
    [1.8, -0.6, 0.2],
    [3.0, 2.0, -2.5],
]


def _r(v, n=5):
    return [round(float(x), n) for x in v]


def joint_table(model):
    out = []
    for j in range(model.njnt):
        if mujoco.mjtJoint(int(model.jnt_type[j])) != mujoco.mjtJoint.mjJNT_HINGE:
            continue
        out.append({
            "name": mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_JOINT, j) or "j%d" % j,
            "body": int(model.jnt_bodyid[j]),
            "axis": _r(model.jnt_axis[j]),
            "range": _r(model.jnt_range[j], 4),
            "qadr": int(model.jnt_qposadr[j]),
        })
    return out


def body_table(model):
    out = []
    for b in range(model.nbody):
        out.append({
            "name": mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_BODY, b) or "b%d" % b,
            "parent": int(model.body_parentid[b]),
            "pos": _r(model.body_pos[b], 4),
            "quat": _r(model.body_quat[b]),        # MuJoCo order: w x y z
        })
    return out


def geom_table(model):
    """Drawable geoms in their body-LOCAL frame (FK adds the motion)."""
    out = []
    for g in range(model.ngeom):
        tname = KEEP.get(mujoco.mjtGeom(int(model.geom_type[g])).name)
        if tname is None:
            continue
        out.append({
            "body": int(model.geom_bodyid[g]),
            "type": tname,
            "name": mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, g) or "g%d" % g,
            "pos": _r(model.geom_pos[g], 4),
            "quat": _r(model.geom_quat[g]),
            "size": _r(model.geom_size[g], 4),
            "rgba": _r(model.geom_rgba[g], 3),
        })
    return out


def fixtures(model, data, geoms):
    """Run MuJoCo at each fixture qpos; record each drawable geom's WORLD pos."""
    rows = []
    for q in FIXTURE_QPOS:
        data.qpos[:] = 0.0
        # The arm has exactly 3 hinge joints, in qpos order.
        for i, value in enumerate(q):
            data.qpos[i] = value
        mujoco.mj_forward(model, data)
        positions = []
        for g in range(model.ngeom):
            tname = KEEP.get(mujoco.mjtGeom(int(model.geom_type[g])).name)
            if tname is None:
                continue
            positions.append(_r(data.geom_xpos[g], 5))
        rows.append({"qpos": _r(q, 4), "geoms": positions,
                     "end": positions[-1] if positions else None})
    return rows


def build_document(model, data):
    return {
        "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(
            timespec="seconds"),
        "note": "Arm kinematics + MuJoCo FK fixtures. Browser FK is tested "
                "against these fixtures. Source: "
                "github.com/Vijay-V-Scientific/robotics-sim",
        "label": "3-DoF arm",
        "subtitle": "Drag the joints — the geometry and end-effector follow "
                    "real forward kinematics",
        "joints": joint_table(model),
        "bodies": body_table(model),
        "geoms": geom_table(model),
        "fixtures": fixtures(model, data, geom_table(model)),
    }


def main():
    if mujoco is None:
        raise SystemExit("needs MuJoCo (the litsim venv has it)")
    from litsim import robots as lib
    s = lib.load(ROBOT)
    doc = build_document(s.model, s.data)
    with open(OUT, "w") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")
    print("wrote %s: %d bodies, %d joints, %d geoms, %d fixtures" % (
        OUT, len(doc["bodies"]), len(doc["joints"]), len(doc["geoms"]),
        len(doc["fixtures"])))


if __name__ == "__main__":
    main()
