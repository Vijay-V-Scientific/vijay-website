/* The three.js half of the viewer: turn mesh specs into a real scene group,
   and run a small pointer-drag / wheel / auto-rotate orbit (camera.up = +Z to
   match LitSim's Z-up world). Split from the pure maths (robots3d-spec.js) and
   the page boot (robots3d.js). */
(function () {
    'use strict';

    // specs (from SPEC.meshSpec) -> an array of {geometry, ...} descriptors.
    // Kept out of mountViewer so the geometry mapping can be tested with a
    // stubbed THREE, without a WebGL context.
    function makeGeometries(T, specs) {
        return specs.map(function (sp) {
            var a = sp.args, geo;
            if (a.primitive === 'box') { geo = new T.BoxGeometry(a.width, a.height, a.depth); }
            else if (a.primitive === 'sphere') { geo = new T.SphereGeometry(a.radius, 24, 16); }
            else if (a.primitive === 'cylinder') {
                geo = new T.CylinderGeometry(a.radius, a.radius, a.height, 28); geo.rotateX(Math.PI / 2);
            } else {
                geo = new T.CapsuleGeometry(a.radius, a.length, 8, 20); geo.rotateX(Math.PI / 2);
            }
            return { geo: geo, spec: sp };
        });
    }

    // Build the scene graph for one robot and orbit it. Returns a handle with
    // .dispose(). T is the THREE namespace and fitFn the framing function, both
    // injectable (defaults to the globals); this keeps the module testable and
    // its dependencies explicit.
    function mountViewer(canvas, specs, T, fitFn) {
        T = T || (typeof THREE !== 'undefined' ? THREE : null);
        if (!T) { return null; }
        fitFn = fitFn || (typeof R3D_SPEC !== 'undefined' ? R3D_SPEC.fitCamera : require('./robots3d-spec.js').fitCamera);
        var renderer = new T.WebGLRenderer({ canvas: canvas, antialias: true, alpha: true });
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
        var scene = new T.Scene();
        var camera = new T.PerspectiveCamera(45, 1, 0.01, 1000);
        camera.up.set(0, 0, 1);

        scene.add(new T.HemisphereLight(0x8888ff, 0x223344, 1.1));
        var key = new T.DirectionalLight(0xffffff, 1.6);
        key.position.set(1, -1.5, 2); scene.add(key);

        var group = new T.Group();
        makeGeometries(T, specs).forEach(function (m) {
            var sp = m.spec;
            var mat = new T.MeshStandardMaterial({
                color: sp.color, metalness: 0.35, roughness: 0.55,
                transparent: sp.opacity < 1, opacity: sp.opacity });
            var mesh = new T.Mesh(m.geo, mat);
            mesh.position.set(sp.position[0], sp.position[1], sp.position[2]);
            mesh.quaternion.set(sp.quaternion[1], sp.quaternion[2], sp.quaternion[3], sp.quaternion[0]);
            group.add(mesh);
        });
        scene.add(group);

        var grid = new T.GridHelper(4, 20, 0x334066, 0x1a223a);
        grid.rotation.x = Math.PI / 2; scene.add(grid);

        var fit = fitFn(specs);
        var orbit = { az: 0.7, el: 0.35, dist: fit.distance, dragging: false, px: 0, py: 0, spin: true };
        function place() {
            camera.position.set(
                fit.center[0] + orbit.dist * Math.cos(orbit.el) * Math.cos(orbit.az),
                fit.center[1] + orbit.dist * Math.cos(orbit.el) * Math.sin(orbit.az),
                fit.center[2] + orbit.dist * Math.sin(orbit.el));
            camera.lookAt(fit.center[0], fit.center[1], fit.center[2]);
        }
        function resize() {
            var w = canvas.clientWidth || 560, h = canvas.clientHeight || 380;
            renderer.setSize(w, h, false);
            camera.aspect = w / h; camera.updateProjectionMatrix();
        }
        canvas.addEventListener('pointerdown', function (e) { orbit.dragging = true; orbit.px = e.clientX; orbit.py = e.clientY; orbit.spin = false; });
        window.addEventListener('pointerup', function () { orbit.dragging = false; });
        canvas.addEventListener('pointermove', function (e) {
            if (!orbit.dragging) { return; }
            orbit.az -= (e.clientX - orbit.px) * 0.01;
            orbit.el = Math.max(-1.4, Math.min(1.4, orbit.el + (e.clientY - orbit.py) * 0.01));
            orbit.px = e.clientX; orbit.py = e.clientY;
        });
        canvas.addEventListener('wheel', function (e) {
            e.preventDefault();
            orbit.dist = Math.max(0.6, orbit.dist * (1 + Math.sign(e.deltaY) * 0.1));
        }, { passive: false });
        resize(); window.addEventListener('resize', resize);
        place();
        var raf;
        (function loop() { raf = requestAnimationFrame(loop); if (orbit.spin) { orbit.az += 0.004; place(); } renderer.render(scene, camera); })();
        return { dispose: function () { cancelAnimationFrame(raf); renderer.dispose(); } };
    }

    if (typeof module !== 'undefined' && module.exports) {
        module.exports = { mountViewer: mountViewer, makeGeometries: makeGeometries };
    }
    if (typeof window !== 'undefined') { window.R3D_VIEWER = { mountViewer: mountViewer, makeGeometries: makeGeometries }; }
})();
