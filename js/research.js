// Live GitHub feed. Tries the GitHub API first; if that fails (offline, rate
// limited, or a blocked network) it renders the snapshot in data/repos.json,
// which was itself taken from the GitHub API. Pure helpers are exported so
// they can be unit-tested with node --test.
(function (root) {
  "use strict";

  const USER = "Vijay-V-Scientific";
  const API = "https://api.github.com/users/" + USER + "/repos?sort=updated";

  // Newest push first. Missing dates sink to the bottom; never throws.
  function sortByUpdated(repos) {
    return (repos || []).slice().sort(function (a, b) {
      const ta = Date.parse(a && a.pushed_at) || 0;
      const tb = Date.parse(b && b.pushed_at) || 0;
      return tb - ta;
    });
  }

  // A coarse "n days ago" for a display date. now is injectable for tests.
  function relativeDate(iso, now) {
    const t = Date.parse(iso);
    if (!t) return "";
    const days = Math.floor(((now || Date.now()) - t) / 86400000);
    if (days <= 0) return "today";
    if (days === 1) return "yesterday";
    if (days < 30) return days + " days ago";
    if (days < 365) { const m = Math.round(days / 30); return m + (m === 1 ? " month" : " months") + " ago"; }
    const y = Math.round(days / 365); return y + (y === 1 ? " year" : " years") + " ago";
  }

  // The fields we render, normalised from either a live API object or the
  // offline snapshot. description stays null when GitHub has none — we do not
  // invent one.
  function normalize(r) {
    return {
      name: r.name || "unnamed",
      url: r.html_url || r.url || "#",
      stars: r.stargazers_count != null ? r.stargazers_count : (r.stars || 0),
      language: r.language || null,
      pushed_at: r.pushed_at || null,
      description: r.description || null,
    };
  }

  function cardHTML(r, now) {
    const when = r.pushed_at ? relativeDate(r.pushed_at, now) : "";
    const meta = [r.language, when].filter(Boolean)
      .map(function (m) { return '<span>' + esc(m) + '</span>'; }).join('<span class="gh-dot">·</span>');
    return '<a class="gh-card" href="' + esc(r.url) + '" target="_blank" rel="noopener">' +
      '<div class="gh-name">' + esc(r.name) + '</div>' +
      (r.description ? '<p class="gh-desc">' + esc(r.description) + '</p>' : '') +
      '<div class="gh-meta">' + meta +
      (r.stars ? '<span class="gh-stars">★ ' + r.stars + '</span>' : '') +
      '</div></a>';
  }

  function listHTML(repos, now) {
    return sortByUpdated(repos.map(normalize))
      .map(function (r) { return cardHTML(r, now); }).join("");
  }

  // ---- browser ----
  function boot() {
    const box = document.getElementById("gh-repos");
    if (!box) return;
    const render = function (repos, note) {
      box.innerHTML = listHTML(repos);
      const stamp = document.getElementById("gh-stamp");
      if (stamp) stamp.textContent = note;
    };
    fetch(API, { headers: { Accept: "application/vnd.github+json" } })
      .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
      .then(function (repos) { render(repos, "Live from github.com/" + USER + "."); })
      .catch(function () {
        // live failed — fall back to the committed snapshot, and say so
        fetch("data/repos.json").then(function (r) { return r.json(); })
          .then(function (d) { render(d.repos || [], "Snapshot (" + d.fetched_utc.slice(0,10) + "); live GitHub unreachable right now."); })
          .catch(function () { box.innerHTML = '<p class="gh-desc">GitHub feed unavailable.</p>'; });
      });
  }

  function esc(t) {
    return String(t).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  const api = { sortByUpdated, relativeDate, normalize, cardHTML, listHTML, boot };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.VSciResearch = api;
  if (typeof document !== "undefined") {
    if (document.readyState !== "loading") boot();
    else document.addEventListener("DOMContentLoaded", boot);
  }
})(typeof window !== "undefined" ? window : this);
