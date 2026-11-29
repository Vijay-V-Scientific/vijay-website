/* Entry point for the 3D robot section: fetch the exported scene data, build
   tabs, and mount one viewer at a time. The maths lives in robots3d-spec.js and
   the three.js rendering in robots3d-viewer.js (loaded first, as script tags).
   Shows a plain message if three.js or WebGL is unavailable. */
(function () {
    'use strict';

    function boot() {
        var stage = document.getElementById('viewer-canvas');
        var tabs = document.getElementById('viewer-tabs');
        if (!stage || !tabs) { return; }
        if (typeof THREE === 'undefined') { return; }   // CDN blocked: keep placeholder
        var SPEC = window.R3D_SPEC, VIEWER = window.R3D_VIEWER;
        if (!SPEC || !VIEWER) { return; }
        fetch('data/robots.json').then(function (r) { return r.json(); }).then(function (doc) {
            var current = null;
            function show(id) {
                var robot = doc.robots.filter(function (r) { return r.id === id; })[0];
                if (!robot) { return; }
                if (current && current.dispose) { current.dispose(); }
                stage.innerHTML = '';
                var c = document.createElement('canvas');
                c.style.cssText = 'width:100%;height:100%;display:block';
                stage.appendChild(c);
                var specs = robot.geoms.map(SPEC.meshSpec).filter(Boolean);
                try {
                    current = VIEWER.mountViewer(c, specs);
                } catch (err) {
                    stage.innerHTML = '<p class="viewer-fallback">Your browser could not start 3D ' +
                        '(WebGL). The numbers behind this robot are in the benchmark table.</p>';
                    current = null;
                }
                Array.prototype.forEach.call(tabs.children, function (b) {
                    b.classList.toggle('is-active', b.getAttribute('data-id') === id);
                });
                var cap = document.getElementById('viewer-caption');
                if (cap) { cap.textContent = robot.label + ' — ' + robot.subtitle; }
            }
            tabs.innerHTML = doc.robots.map(function (r) {
                return '<button class="viewer-tab" data-id="' + r.id + '">' + r.label + '</button>';
            }).join('');
            tabs.addEventListener('click', function (e) {
                var id = e.target.getAttribute('data-id');
                if (id) { show(id); }
            });
            show(doc.robots[0].id);
        }).catch(function () { /* network failed: leave placeholder text */ });
    }

    if (document.readyState !== 'loading') boot();
    else document.addEventListener('DOMContentLoaded', boot);
})();
