// BizAnalytic V2 - lightweight prototype interactions (no framework, no build step)
(function () {
  "use strict";

  // ---- Motion helpers (transitions.dev snippets in static/css/motion.css) ----
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Read a duration custom property (e.g. --panel-open-dur) so JS timing stays in
  // sync with the :root values in motion.css / tokens.css.
  function cssMs(name, fallback) {
    var v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    var n = parseFloat(v);
    if (isNaN(n)) return fallback;
    return /ms$/.test(v) ? n : (/s$/.test(v) ? n * 1000 : n);
  }

  // Panel reveal (07): the incoming panel slides up 8px out of a 2px blur. The class is
  // added only here, so panels are fully visible without JS, and it is dropped from the
  // settled state so no transform lingers on the panel.
  function revealPanel(panel) {
    if (reduceMotion) return;
    panel.classList.remove("is-settled");
    panel.removeAttribute("data-open");
    panel.classList.add("t-panel-slide");
    void panel.offsetHeight; // reflow so the closed state is painted before opening
    panel.setAttribute("data-open", "true");
    window.setTimeout(function () {
      if (panel.getAttribute("data-open") === "true") panel.classList.add("is-settled");
    }, cssMs("--panel-open-dur", 400) + 50);
  }

  // Success check (10): measure each path once (the skill's dynamic stroke-dasharray),
  // then replay: out -> reflow -> in.
  function playChecks(root) {
    root.querySelectorAll(".t-success-check").forEach(function (check) {
      if (!check.getClientRects().length) return; // inside a hidden panel; plays when revealed
      check.querySelectorAll("svg path").forEach(function (path) {
        if (path.getAttribute("data-bz-len")) return;
        var len = Math.ceil(path.getTotalLength()) + 1;
        path.style.strokeDasharray = len;
        path.style.strokeDashoffset = len;
        path.setAttribute("data-bz-len", String(len));
      });
      check.setAttribute("data-state", "out");
      void check.offsetWidth;
      check.setAttribute("data-state", "in");
    });
  }

  // Texts reveal (18): hero copy rises in line by line once the first frame is painted.
  // A timer backs up the double requestAnimationFrame: where frames are throttled or paused
  // (unfocused windows, some renderers), the copy still appears within 250 ms instead of
  // waiting on a frame. Whichever fires first wins.
  var staggers = document.querySelectorAll(".t-stagger");
  if (staggers.length) {
    var revealed = false;
    var reveal = function () {
      if (revealed) return;
      revealed = true;
      staggers.forEach(function (s) { s.classList.add("is-shown"); });
      window.setTimeout(function () {
        staggers.forEach(function (s) { s.classList.add("is-settled"); });
      }, cssMs("--stagger-dur", 500) + cssMs("--stagger-stagger", 40) * 4 + 50);
    };
    requestAnimationFrame(function () { requestAnimationFrame(reveal); });
    window.setTimeout(reveal, 250);
  }
  playChecks(document);

  // Accessible chart -> data table toggles. Each toggle button controls an
  // adjacent element via aria-controls / aria-expanded so screen readers
  // announce the state change.
  document.querySelectorAll("[data-bz-toggle='chart-table']").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var targetId = btn.getAttribute("aria-controls");
      var target = targetId && document.getElementById(targetId);
      if (!target) return;
      var expanded = btn.getAttribute("aria-expanded") === "true";
      btn.setAttribute("aria-expanded", String(!expanded));
      target.hidden = expanded;
      btn.textContent = expanded ? btn.dataset.showLabel : btn.dataset.hideLabel;
    });
  });

  // Generic state-switcher (prototype only): any group of
  // [data-bz-view-tab="GROUP"] buttons shows/hides matching
  // [data-bz-view-panel="GROUP"] panels by data-bz-view-value, so one page
  // can hold several independent preview switchers (dashboard persona,
  // ingestion step, advisory service, etc.) without colliding.
  document.querySelectorAll("[data-bz-view-tab]").forEach(function (tab) {
    tab.addEventListener("click", function () {
      var group = tab.getAttribute("data-bz-view-tab");
      var value = tab.getAttribute("data-bz-view-value");
      // Selection follows the value, not the clicked element, so in-content
      // "Continue"/"Back" buttons sharing the group also move the switch.
      // Only role="tab" elements carry selected state.
      document.querySelectorAll('[role="tab"][data-bz-view-tab="' + group + '"]').forEach(function (t) {
        var selected = t.getAttribute("data-bz-view-value") === value;
        t.classList.toggle("active", selected);
        t.setAttribute("aria-selected", selected ? "true" : "false");
      });
      var shown = null;
      document.querySelectorAll('[data-bz-view-panel="' + group + '"]').forEach(function (panel) {
        var show = panel.getAttribute("data-bz-view-value") === value;
        if (!show) {
          // No exit animation: the outgoing panel leaves at once so the two never overlap.
          panel.hidden = true;
          panel.removeAttribute("data-open");
          panel.classList.remove("t-panel-slide", "is-settled");
          return;
        }
        if (!panel.hidden) return;
        panel.hidden = false;
        shown = panel;
        revealPanel(panel);
        playChecks(panel);
      });
      // An in-content control ("Change mapping", "Finalize") can sit far down a tall panel. Bring the
      // new panel's top into view and move focus to it, so neither sighted nor keyboard users are left
      // mid-page. The tab strip itself keeps focus where it is.
      if (shown && tab.getAttribute("role") !== "tab") {
        if (!shown.hasAttribute("tabindex")) shown.setAttribute("tabindex", "-1");
        shown.focus({ preventScroll: true });
        shown.scrollIntoView({ block: "start" });
      }
    });
  });

  // Prototype only: sign-out is a POST form (P4 contract), but the static preview server can't take
  // a POST, so forms marked data-bz-prototype-get just follow their action. Remove in P7.
  document.querySelectorAll("form[data-bz-prototype-get]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      window.location.href = form.getAttribute("action");
    });
  });

  // Deep link to a view state, e.g. advisory.html#ecommerce selects the E-commerce intake path.
  if (location.hash.length > 1) {
    var wanted = decodeURIComponent(location.hash.slice(1));
    document.querySelectorAll('[role="tab"][data-bz-view-tab]').forEach(function (tab) {
      if (tab.getAttribute("data-bz-view-value") === wanted) tab.click();
    });
  }
})();
