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

  // Texts reveal (18) is CSS only since P7A (motion.css): hero copy is visible without this file.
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

  // P7B form error summary: move focus to it once, so keyboard and screen-reader users start at
  // the list of problems. Without JavaScript, role="alert" still announces it.
  var errorSummary = document.querySelector("[data-bz-error-summary]");
  if (errorSummary) errorSummary.focus();

  // P7B disclosure menus (<details data-bz-menu>): the account menu and the mobile navigation.
  // They open and close natively without JavaScript; this adds Escape (focus returns to the
  // summary), click-outside closing, and keeps only one menu open at a time.
  var menus = Array.prototype.slice.call(document.querySelectorAll("details[data-bz-menu]"));
  function closeMenu(menu, refocus) {
    if (!menu.open) return;
    menu.open = false;
    if (refocus) menu.querySelector("summary").focus();
  }
  menus.forEach(function (menu) {
    menu.addEventListener("toggle", function () {
      if (!menu.open) return;
      menus.forEach(function (other) { if (other !== menu) closeMenu(other, false); });
    });
    menu.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && menu.open) {
        event.preventDefault();
        closeMenu(menu, true);
      }
    });
  });
  if (menus.length) {
    document.addEventListener("click", function (event) {
      menus.forEach(function (menu) { if (!menu.contains(event.target)) closeMenu(menu, false); });
    });
  }

  // ---- P7C ingestion enhancements. Every page works without them: native file input, native
  // POSTs, <details> disclosures and a manual "Check for results" link stay the baseline. ----
  document.documentElement.classList.add("bz-js");

  function formatBytes(size) {
    if (size < 1024) return size + " bytes";
    if (size < 1024 * 1024) return (size / 1024).toFixed(1) + " KB";
    return (size / (1024 * 1024)).toFixed(1) + " MB";
  }

  // Upload: show the chosen file's name and size (textContent only, never HTML), and let a file be
  // dropped on the area around the native input. Limits are the server's to enforce and report.
  document.querySelectorAll("[data-bz-upload]").forEach(function (zone) {
    var input = zone.querySelector('input[type="file"]');
    var out = zone.querySelector(".bz-dropzone-file");
    if (!input) return;
    function show() {
      var file = input.files && input.files[0];
      if (out) out.textContent = file ? "Selected: " + file.name + " (" + formatBytes(file.size) + ")" : "";
    }
    input.addEventListener("change", show);
    ["dragenter", "dragover"].forEach(function (type) {
      zone.addEventListener(type, function (event) {
        event.preventDefault();
        zone.classList.add("is-dragover");
      });
    });
    ["dragleave", "dragend"].forEach(function (type) {
      zone.addEventListener(type, function () { zone.classList.remove("is-dragover"); });
    });
    zone.addEventListener("drop", function (event) {
      event.preventDefault();
      zone.classList.remove("is-dragover");
      var files = event.dataTransfer && event.dataTransfer.files;
      if (!files || !files.length || typeof DataTransfer === "undefined") return;
      var one = new DataTransfer();
      one.items.add(files[0]);
      input.files = one.files;
      show();
    });
    show();
  });

  // Double-submit guard: the first submit goes through as a normal POST; repeats are ignored and
  // the button says what is happening. Reset when the page is restored from the back/forward cache.
  document.querySelectorAll("form[data-bz-submit-once]").forEach(function (form) {
    var button = form.querySelector('[type="submit"]');
    var original = button ? button.textContent : "";
    form.addEventListener("submit", function (event) {
      if (form.getAttribute("aria-busy") === "true") { event.preventDefault(); return; }
      form.setAttribute("aria-busy", "true");
      if (button && button.getAttribute("data-bz-busy-label")) button.textContent = button.getAttribute("data-bz-busy-label");
      var note = form.querySelector("[data-bz-busy-note]");
      if (note) note.hidden = false;
    });
    window.addEventListener("pageshow", function (event) {
      if (!event.persisted) return;
      form.removeAttribute("aria-busy");
      if (button) button.textContent = original;
    });
  });

  // A link to a section inside a closed <details> (e.g. #change-mapping) opens it.
  document.querySelectorAll('a[href^="#"]').forEach(function (link) {
    link.addEventListener("click", function () {
      var target = document.getElementById(link.getAttribute("href").slice(1));
      var details = target && target.closest("details");
      if (details) details.open = true;
    });
  });
  // The same on arrival: /versions/1/#change-mapping opens the disclosure and shows it.
  if (location.hash.length > 1) {
    var arrival = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    var arrivalDetails = arrival && arrival.closest("details");
    if (arrivalDetails && !arrivalDetails.open) {
      arrivalDetails.open = true;
      arrival.scrollIntoView();
    }
  }

  // Pending validation: re-request the same version page (GET, the existing route) a bounded
  // number of times and reload only when the backend state or its retry eligibility (P7C-H03,
  // which can turn true while the state is still pending) has changed. No progress or ETA is
  // shown because none is measured. A failed or refused request stops polling.
  var poll = document.querySelector("[data-bz-poll]");
  var holder = document.querySelector("[data-bz-version-state]");
  if (poll && holder && window.fetch && window.DOMParser) {
    var status = poll.querySelector("[data-bz-poll-status]");
    var current = holder.getAttribute("data-bz-version-state");
    var currentRetry = holder.getAttribute("data-bz-retry-available");
    // Poll the version page itself, never a POST route the browser may be showing after a 409.
    var pollUrl = poll.getAttribute("data-bz-poll") || window.location.href;
    var attempts = 0;
    var maxAttempts = 12;
    var delay = 5000;
    if (status) status.textContent = "This page checks for results automatically for about a minute.";
    var check = function () {
      if (document.visibilityState === "hidden") { window.setTimeout(check, delay); return; }
      attempts += 1;
      fetch(pollUrl, { credentials: "same-origin", cache: "no-store", headers: { Accept: "text/html" } })
        .then(function (response) { return response.ok ? response.text() : Promise.reject(response.status); })
        .then(function (html) {
          var doc = new DOMParser().parseFromString(html, "text/html");
          var next = doc.querySelector("[data-bz-version-state]");
          if (next && next.getAttribute("data-bz-version-state") !== current) {
            if (status) status.textContent = "Validation has finished. Loading the results.";
            window.location.assign(pollUrl);
            return;
          }
          if (next && next.getAttribute("data-bz-retry-available") !== currentRetry) {
            if (status) status.textContent = "Validation can now be run again. Reloading the page.";
            window.location.assign(pollUrl);
            return;
          }
          if (attempts < maxAttempts) window.setTimeout(check, delay);
          else if (status) status.textContent = "Still validating. Refresh the page later to check again.";
        })
        .catch(function () {
          if (status) status.textContent = "Couldn't check automatically. Refresh the page to check for results.";
        });
    };
    window.setTimeout(check, delay);
  }

  // P7D: bounded polling for run status pages (analysis, optimization, opportunity runs). The
  // holder's data-bz-poll-state is the server's current state; data-bz-poll-url is a GET route of
  // the same page. Up to 12 checks, 5 s apart; reload only when the fetched page reports another
  // state, or when the server's retry eligibility (data-bz-poll-retry) changed. A failed request stops polling. The manual "Check status" link always works.
  var runPoll = document.querySelector("[data-bz-poll-state][data-bz-poll-url]");
  if (runPoll && window.fetch && window.DOMParser) {
    var runStatus = runPoll.querySelector("[data-bz-poll-status]");
    var runState = runPoll.getAttribute("data-bz-poll-state");
    var runRetry = runPoll.getAttribute("data-bz-poll-retry");
    var runUrl = runPoll.getAttribute("data-bz-poll-url") || window.location.href;
    var runAttempts = 0;
    var runMax = 12;
    var runDelay = 5000;
    if (runStatus) runStatus.textContent = "This page checks the status automatically for about a minute.";
    var runCheck = function () {
      if (document.visibilityState === "hidden") { window.setTimeout(runCheck, runDelay); return; }
      runAttempts += 1;
      fetch(runUrl, { credentials: "same-origin", cache: "no-store", headers: { Accept: "text/html" } })
        .then(function (response) {
          var type = response.headers.get("Content-Type") || "";
          return response.ok && type.indexOf("text/html") === 0 ? response.text() : Promise.reject(response.status);
        })
        .then(function (html) {
          var doc = new DOMParser().parseFromString(html, "text/html");
          var next = doc.querySelector("[data-bz-poll-state]");
          if (!next || next.getAttribute("data-bz-poll-state") !== runState || next.getAttribute("data-bz-poll-retry") !== runRetry) {
            if (runStatus) runStatus.textContent = "The status has changed. Loading the page.";
            window.location.assign(runUrl);
            return;
          }
          if (runAttempts < runMax) window.setTimeout(runCheck, runDelay);
          else if (runStatus) runStatus.textContent = "Still in progress. Refresh the page later to check again.";
        })
        .catch(function () {
          if (runStatus) runStatus.textContent = "Couldn't check automatically. Refresh the page to check the status.";
        });
    };
    window.setTimeout(runCheck, runDelay);
  }

  // P7D report citations: after following an F-number link, the evidence entry offers a link back
  // to that exact reference. Without scripts each entry keeps its "Back to contents" link.
  document.querySelectorAll("a.bz-cite[id]").forEach(function (cite) {
    cite.addEventListener("click", function () {
      var target = document.getElementById(cite.getAttribute("href").slice(1));
      if (!target) return;
      document.querySelectorAll(".bz-report-entry.is-target").forEach(function (el) { el.classList.remove("is-target"); });
      var entry = target.closest(".bz-report-entry") || target;
      entry.classList.add("is-target");
      var back = entry.querySelector("[data-bz-back-ref]");
      if (back) {
        back.setAttribute("href", "#" + cite.id);
        back.hidden = false;
      }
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
