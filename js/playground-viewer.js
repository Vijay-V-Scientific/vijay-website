/*
 * playground-viewer.js — the three.js scene for the interactive playground.
 *
 * Builds a mesh per geom from data/playground.json, then on every slider move
 * recomputes the forward kinematics (PlaygroundSpec.geomTransforms) and moves
 * the meshes — so dragging a joint slider drives the real arm geometry, exactly
 * as MuJoCo would (validated in tests). meshStates is the pure, testable half;
 * mountPlayground is the renderer. three.js (global THREE) and PlaygroundSpec
 * are required; meshSpec comes from robots3d-spec.js.
 */
(function () {
    'use strict';

    // Resolve dependencies from the browser globals, or from require under node
    // (so meshStates is unit-testable without three.js or a DOM).
    var _w = (typeof window !== 'undefined') ? window : null;
    var SPEC = (_w && _w.R3D_SPEC) || require('./robots3d-spec.js');
    var PS = (_w && _w.PlaygroundSpec) || require('./playground-spec.js');

    // Per-link accent colour so the arm reads as separate links.
    var PALETTE = { 1: 0x6b7fd7, 2: 0xf0883e, 3: 0x46c8a0, 4: 0xe86c8f };

    // Pure: (doc, qpos) -> [{ args, color, opacity, position, quaternion }] for
    // every geom, using FK for the pose. specFn (defaults to R3D_SPEC.meshSpec)
    // supplies the shape; the position/quaternion come from geomTransforms.
    function meshStates(doc, qpos, specFn) {
        specFn = specFn || SPEC.meshSpec;
        var tr = PS.geomTransforms(doc, qpos);
        return doc.geoms.map(function (g, i) {
            var sp = specFn(g);
            return {
                args: sp.args,
                color: PALETTE[g.body] !== undefined ? PALETTE[g.body] : sp.color,
                opacity: sp.opacity,
                position: tr[i].position,
                quaternion: tr[i].quat,
            };
        });
    }

    function geoFor(T, a) {
        if (a.primitive === 'box') return new T.BoxGeometry(a.width, a.height, a.depth);
        if (a.primitive === 'sphere') return new T.SphereGeometry(a.radius, 24, 16);
        if (a.primitive === 'cylinder') {
            var c = new T.CylinderGeometry(a.radius, a.radius, a.height, 28); c.rotateX(Math.PI / 2); return c;
        }
        var k = new T.CapsuleGeometry(a.radius, a.length, 8, 20); k.rotateX(Math.PI / 2); return k;
    }

    // Build the arm once; move it with .update(qpos). Camera orbits on drag.
    function mountPlayground(canvas, doc, T) {
        T = T || (typeof THREE !== 'undefined' ? THREE : null);
        if (!T) return null;
        var renderer = new T.WebGLRenderer({ canvas: canvas, antialias: true, alpha: true });
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
        var scene = new T.Scene();
        var camera = new T.PerspectiveCamera(45, 1, 0.01, 1000);
        camera.up.set(0, 0, 1);
        scene.add(new T.HemisphereLight(0x8888ff, 0x223344, 1.1));
        var key = new T.DirectionalLight(0xffffff, 1.5); key.position.set(1, -1.5, 2); scene.add(key);
        var grid = new T.GridHelper(2, 20, 0x334066, 0x1a223a); grid.rotation.x = Math.PI / 2; scene.add(grid);

        var group = new T.Group(); scene.add(group);
        var meshes = meshStates(doc, [0, 0, 0]).map(function (st) {
            var mat = new T.MeshStandardMaterial({ color: st.color, metalness: 0.3,
                roughness: 0.55, transparent: st.opacity < 1, opacity: st.opacity });
            var m = new T.Mesh(geoFor(T, st.args), mat);
            group.add(m); return m;
        });

        // Marker at the end-effector (last geom), moves with the tip.
        var tip = new T.Mesh(new T.SphereGeometry(0.02, 16, 12),
            new T.MeshBasicMaterial({ color: 0xffffff })); group.add(tip);

        function update(qpos) {
            var st = meshStates(doc, qpos);
            for (var i = 0; i < meshes.length; i++) {
                meshes[i].position.set(st[i].position[0], st[i].position[1], st[i].position[2]);
                meshes[i].quaternion.set(st[i].quaternion[1], st[i].quaternion[2],
                    st[i].quaternion[3], st[i].quaternion[0]);   // MuJoCo wxyz -> three xyzw
            }
            var e = st[st.length - 1];
            tip.position.set(e.position[0], e.position[1], e.position[2]);
        }

        var orbit = { az: 2.4, el: 0.5, dist: 1.15, dragging: false, px: 0, py: 0 };
        var centre = [0.18, 0, 0.34];
        function place() {
            camera.position.set(centre[0] + orbit.dist * Math.cos(orbit.el) * Math.cos(orbit.az),
                centre[1] + orbit.dist * Math.cos(orbit.el) * Math.sin(orbit.az),
                centre[2] + orbit.dist * Math.sin(orbit.el));
            camera.lookAt(centre[0], centre[1], centre[2]);
        }
        function resize() {
            var w = canvas.clientWidth || 560, h = canvas.clientHeight || 380;
            renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
        }
        canvas.addEventListener('pointerdown', function (e) { orbit.dragging = true; orbit.px = e.clientX; orbit.py = e.clientY; });
        window.addEventListener('pointerup', function () { orbit.dragging = false; });
        canvas.addEventListener('pointermove', function (e) {
            if (!orbit.dragging) return;
            orbit.az -= (e.clientX - orbit.px) * 0.01;
            orbit.el = Math.max(-1.4, Math.min(1.4, orbit.el + (e.clientY - orbit.py) * 0.01));
            orbit.px = e.clientX; orbit.py = e.clientY; place();
        });
        canvas.addEventListener('wheel', function (e) {
            e.preventDefault(); orbit.dist = Math.max(0.5, Math.min(4, orbit.dist * (1 + Math.sign(e.deltaY) * 0.1))); place();
        }, { passive: false });

        resize(); window.addEventListener('resize', resize);
        place(); update([0, 0, 0]);
        var raf; (function loop() { raf = requestAnimationFrame(loop); renderer.render(scene, camera); })();
        return { update: update, dispose: function () { cancelAnimationFrame(raf); renderer.dispose(); } };
    }

    if (typeof module !== 'undefined' && module.exports) module.exports = { meshStates: meshStates };
    if (typeof window !== 'undefined') window.PG_VIEWER = { mountPlayground: mountPlayground, meshStates: meshStates };
})();
