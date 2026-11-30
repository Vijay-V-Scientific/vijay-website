/*
 * playground.js — entry point for the interactive playground.
 *
 * Fetches the arm kinematics (data/playground.json), builds one slider per
 * joint from its range, and on every slider move recomputes the arm pose and
 * the live end-effector position. The maths is in playground-spec.js and the
 * rendering in playground-viewer.js (both loaded first as script tags). Shows a
 * plain message if three.js or WebGL is unavailable.
 */
(function () {
    'use strict';

    function fmt(v) { return (v >= 0 ? ' ' : '') + v.toFixed(2); }

    function boot() {
        var stage = document.getElementById('playground-canvas');
        var panel = document.getElementById('playground-controls');
        var readout = document.getElementById('playground-readout');
        if (!stage || !panel) { return; }
        if (typeof THREE === 'undefined') { return; }
        var PS = window.PlaygroundSpec, VIEWER = window.PG_VIEWER;
        if (!PS || !VIEWER) { return; }

        fetch('data/playground.json').then(function (r) { return r.json(); })
            .then(function (doc) {
                var viewer;
                try {
                    viewer = VIEWER.mountPlayground(canvasIn(stage), doc);
                } catch (err) {
                    stage.innerHTML = '<p class="viewer-fallback">Your browser could not start 3D ' +
                        '(WebGL). The numbers behind this arm are in the benchmark table.</p>';
                    return;
                }

                var sliders = doc.joints.map(function (j) {
                    var row = document.createElement('div');
                    row.className = 'pg-slider';
                    var lo = (j.range[0] * 180 / Math.PI).toFixed(0);
                    var hi = (j.range[1] * 180 / Math.PI).toFixed(0);
                    row.innerHTML = '<label>' + j.name + ' <span class="pg-val">0°</span></label>' +
                        '<input type="range" min="' + j.range[0] + '" max="' + j.range[1] +
                        '" step="0.001" value="0" aria-label="' + j.name + '">';
                    var input = row.querySelector('input');
                    var val = row.querySelector('.pg-val');
                    input.addEventListener('input', function () { update(); });
                    row._input = input; row._val = val;
                    panel.appendChild(row);
                    return row;
                });

                function qpos() {
                    return sliders.map(function (row) { return parseFloat(row._input.value); });
                }
                function update() {
                    var q = qpos();
                    viewer.update(q);
                    sliders.forEach(function (row, i) {
                        row._val.textContent = (q[i] * 180 / Math.PI).toFixed(0) + '°';
                    });
                    if (readout) {
                        var e = PS.endEffector(doc, q);
                        readout.innerHTML = 'End-effector&nbsp;&nbsp;x <b>' + fmt(e[0]) +
                            '</b>&nbsp; y <b>' + fmt(e[1]) + '</b>&nbsp; z <b>' + fmt(e[2]) +
                            '</b> m';
                    }
                }
                update();
            })
            .catch(function () { /* network failed: leave placeholder */ });
    }

    function canvasIn(stage) {
        stage.innerHTML = '';
        var c = document.createElement('canvas');
        c.style.cssText = 'width:100%;height:100%;display:block';
        stage.appendChild(c);
        return c;
    }

    if (document.readyState !== 'loading') boot();
    else document.addEventListener('DOMContentLoaded', boot);
})();
