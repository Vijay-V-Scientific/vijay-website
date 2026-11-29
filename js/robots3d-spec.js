/* Pure geometry maths for the 3D viewer — no three.js, no DOM, fully unit-
   tested. Turns each LitSim geom (data/robots.json) into a plain mesh spec and
   frames a camera around a set of them. LitSim/MuJoCo is Z-up; the renderer
   bakes a rotateX(90) into capsule/cylinder geometry so a mesh quaternion can
   be the MuJoCo orientation as-is. */
(function () {
    'use strict';

    // MuJoCo geom -> a plain mesh spec (primitive args + colour), or null if
    // the type isn't one of the four we can draw.
    function meshSpec(g) {
        var s = g.size, args;
        if (g.type === 'box') {
            args = { primitive: 'box', width: 2 * s[0], height: 2 * s[1], depth: 2 * s[2] };
        } else if (g.type === 'cylinder') {
            args = { primitive: 'cylinder', radius: s[0], height: 2 * s[1] };
        } else if (g.type === 'capsule') {
            args = { primitive: 'capsule', radius: s[0], length: 2 * s[1] };
        } else if (g.type === 'sphere') {
            args = { primitive: 'sphere', radius: s[0] };
        } else {
            return null;
        }
        var rgb = g.rgba;
        return {
            position: g.pos.slice(),
            quaternion: g.quat.slice(),
            args: args,
            color: (Math.round(rgb[0] * 255) << 16) |
                   (Math.round(rgb[1] * 255) << 8) | Math.round(rgb[2] * 255),
            opacity: rgb.length > 3 ? rgb[3] : 1,
        };
    }

    // Rough bounding radius so the camera can frame any robot.
    function specRadius(spec) {
        var a = spec.args;
        if (a.primitive === 'box') {
            return 0.5 * Math.sqrt(a.width * a.width + a.height * a.height + a.depth * a.depth);
        }
        if (a.primitive === 'sphere') { return a.radius; }
        var half = (a.primitive === 'capsule') ? (a.length / 2 + a.radius) : (a.height / 2);
        return Math.sqrt(half * half + a.radius * a.radius);
    }

    // Centre on the geoms and pull back far enough to see them all.
    function fitCamera(specs) {
        var c = [0, 0, 0], i, n = specs.length;
        if (!n) { return { center: c, distance: 2 }; }
        for (i = 0; i < n; i++) {
            c[0] += specs[i].position[0]; c[1] += specs[i].position[1]; c[2] += specs[i].position[2];
        }
        c = [c[0] / n, c[1] / n, c[2] / n + 0.1];
        var spread = 0;
        for (i = 0; i < n; i++) {
            var p = specs[i].position, dx = p[0] - c[0], dy = p[1] - c[1], dz = p[2] - c[2];
            spread = Math.max(spread, Math.sqrt(dx * dx + dy * dy + dz * dz) + specRadius(specs[i]));
        }
        return { center: c, distance: Math.max(1.2, spread * 2.6) };
    }

    var SPEC = { meshSpec: meshSpec, fitCamera: fitCamera, specRadius: specRadius };
    if (typeof module !== 'undefined' && module.exports) { module.exports = SPEC; }
    if (typeof window !== 'undefined') { window.R3D_SPEC = SPEC; }
})();
