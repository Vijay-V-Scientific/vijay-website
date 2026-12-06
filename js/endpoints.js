// API reference renderer. Pure functions over data/endpoints.json (the
// committed snapshot of vscientific-api's 48 endpoints), plus a boot() that
// fetches it and fills #api-ref. The pure core is exported for node:test;
// boot() is a no-op where there is no #api-ref element.
(function (root) {
  function family(path) {
    // "/image/info" -> "image": the first path segment after the leading slash.
    // The API is flat two-level paths, so the first segment is the family.
    var segs = (path || "").split("/").filter(function (s) { return s.length; });
    return segs[0] || "other";
  }

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  // Families appear in the order their first endpoint is listed, so the
  // reference reads in the same order the worker exports it.
  function groupEndpoints(endpoints) {
    var order = [], map = {};
    (endpoints || []).forEach(function (e) {
      var f = family(e.path);
      if (!map[f]) { map[f] = []; order.push(f); }
      map[f].push(e);
    });
    return order.map(function (f) { return { family: f, endpoints: map[f] }; });
  }

  function rowHTML(e) {
    return '<div class="api-endpoint ep">' +
      '<code class="verb">' + esc(e.method) + '</code>' +
      '<code class="path">' + esc(e.path) + '</code>' +
      '<span class="ep-desc">' + esc(e.description) + '</span>' +
      '<span class="ep-cost">' + e.cost + ' cr</span>' +
      '</div>';
  }

  function groupHTML(group) {
    return '<div class="api-ref-group">' +
      '<h4 class="api-ref-h">' + esc(group.family) +
      ' <span class="api-ref-n">' + group.endpoints.length + '</span></h4>' +
      '<div class="api-ref-list">' +
      group.endpoints.map(rowHTML).join("") +
      '</div></div>';
  }

  function buildHTML(endpoints) {
    var n = (endpoints || []).length;
    var groups = groupEndpoints(endpoints);
    return '<p class="api-ref-lead">' + n + ' endpoints, all on the same ' +
      'credit-based pay-as-you-go. Each takes an <code>x-api-key</code> header ' +
      'and is stateless — GET for small inputs, POST with a form body for ' +
      'files or text. Full parameter reference: ' +
      '<code>https://api.vijay-v-scientific.com/docs</code> (live, generated ' +
      'from the same code).</p>' +
      '<div class="api-ref-grid">' + groups.map(groupHTML).join("") + '</div>';
  }

  function boot() {
    var grid = document.getElementById("api-ref");
    if (!grid) return;
    fetch("data/endpoints.json").then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    }).then(function (data) {
      grid.innerHTML = buildHTML(data.endpoints || []);
    }).catch(function (e) {
      grid.innerHTML = '<p class="api-ref-fallback">Endpoint list unavailable right now ' +
        '(' + esc(e.message) + "). See the live docs at " +
        'https://api.vijay-v-scientific.com/docs.</p>';
    });
  }

  var api = { family: family, esc: esc, groupEndpoints: groupEndpoints,
              rowHTML: rowHTML, groupHTML: groupHTML, buildHTML: buildHTML,
              boot: boot };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.VSciEndpoints = api;
  if (typeof document !== "undefined") {
    if (document.readyState !== "loading") boot();
    else document.addEventListener("DOMContentLoaded", boot);
  }
})(typeof window !== "undefined" ? window : this);
