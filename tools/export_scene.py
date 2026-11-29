#!/usr/bin/env python3
"""Export LitSim robot scenes to data/robots.json for the site's 3D viewer.

LitSim builds every model from MJCF primitives, so the scene is fully
described by each geom's type, world pose, size and colour after one MuJoCo
forward pass — no mesh files needed, and three.js draws them exactly. The
geometry is whatever LitSim really contains; this tool only reads it.

Run with LitSim on the path (its venv has MuJoCo):

    PYTHONPATH=~/projects/litsim python3 tools/export_scene.py
"""
import json
import datetime

# MuJoCo is only needed to read a compiled model. The pure formatting in
# geom_record() — the part under test — runs without it, so the site's plain
# python3 test suite can import this file.
try:
    import mujoco
except ImportError:          # e.g. TLP's own python3, which has no MuJoCo
    mujoco = None

OUT = "data/robots.json"
LABELS = {
    "arm": ("3-DoF arm", "pick-and-place with RRT + impedance, sim-to-real verified"),
    "cartpole": ("Cart-pole", "the balancing benchmark, LQR + iLQR + RL"),
    "quadruped": ("Quadruped", "legged base with a rail payload"),
    "quadrotor": ("Quadrotor", "under-actuated attitude control"),
}
# MuJoCo geom types we can draw as three.js primitives. A plane becomes the
# viewer's own ground, and anything unlisted is skipped rather than guessed at.
KEEP = {
    "mjGEOM_BOX": "box",
    "mjGEOM_CAPSULE": "capsule",
    "mjGEOM_CYLINDER": "cylinder",
    "mjGEOM_SPHERE": "sphere",
}


def geom_record(type_name, name, pos, quat, size, rgba):
    """One geom -> a JSON-ready dict, or None if not drawable. Pure, no MuJoCo.

    Orientation is a MuJoCo quaternion [w, x, y, z]; the viewer sets
    mesh.quaternion from it. Capsule/cylinder axes are MuJoCo local-Z (the
    viewer maps them onto three.js Y). Only the four primitive types pass."""
    if type_name not in KEEP.values():
        return None
    return {
        "type": type_name,
        "name": name,
        "pos": [round(float(v), 4) for v in pos],
        "quat": [round(float(v), 5) for v in quat],
        "size": [round(float(v), 4) for v in size],
        "rgba": [round(float(v), 3) for v in rgba],
    }


def _geom_type_name(type_id):
    """MuJoCo geom-type enum -> the short three.js name, or None."""
    return KEEP.get(mujoco.mjtGeom(int(type_id)).name)


def robot_scene(model, data, robot_id):
    """Every drawable geom of a compiled model, in its settled pose."""
    geoms = []
    for g in range(model.ngeom):
        tname = _geom_type_name(model.geom_type[g])
        if tname is None:
            continue
        quat = [0.0] * 4
        mujoco.mju_mat2Quat(quat, data.geom_xmat[g])
        rec = geom_record(
            tname,
            mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, g) or "geom%d" % g,
            data.geom_xpos[g], quat, model.geom_size[g], model.geom_rgba[g],
        )
        if rec:
            geoms.append(rec)
    label, subtitle = LABELS.get(robot_id, (robot_id, ""))
    return {"id": robot_id, "label": label, "subtitle": subtitle, "geoms": geoms}


def build_document(robots):
    return {
        "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(
            timespec="seconds"),
        "note": "Geometry exported from LitSim's own MJCF via MuJoCo; three.js "
                "draws these primitives. Source: github.com/Vijay-V-Scientific/"
                "robotics-sim",
        "robots": robots,
    }


def main():
    if mujoco is None:
        raise SystemExit("this tool needs MuJoCo (the litsim venv has it)")
    from litsim import robots as lib
    out = []
    for name in ["arm", "cartpole", "quadruped", "quadrotor"]:
        if name not in lib.LIBRARY:
            continue
        s = lib.load(name)
        doc = robot_scene(s.model, s.data, name)
        if doc["geoms"]:
            out.append(doc)
    with open(OUT, "w") as f:
        json.dump(build_document(out), f, indent=1)
        f.write("\n")
    print("wrote %s: %s" % (
        OUT, ", ".join("%d %s" % (len(r["geoms"]), r["id"]) for r in out)))


if __name__ == "__main__":
    main()
