// P3 verification runner: loads every preview in an iframe at 375/768/1280 px, runs _audit.js,
// then reveals all state panels and modals and checks computed text contrast (WCAG 1.4.3 thresholds).
// Results land in window.__bzAudit. A heuristic aid only, not a WCAG certification.
window.__bzAudit = { done: false, out: [] };
(async function () {
  const src = await (await fetch("/docs/design/preview/_audit.js", { cache: "reload" })).text();
  const pages = ["homepage", "offering-detail", "freight-advisory", "ecommerce-advisory", "pricing", "dashboard", "report", "allocation",
    "ingestion", "opportunities", "advisory", "auth", "account-settings", "error-400", "error-403", "error-404", "error-500", "home"];
  const parse = (c) => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const lum = ({ r, g, b }) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  function contrast(win) {
    const doc = win.document;
    const bgOf = (el) => { const layers = []; for (let e = el; e; e = e.parentElement) { const cs = win.getComputedStyle(e); if (cs.backgroundImage && cs.backgroundImage !== "none" && !e.classList.contains("bz-skeleton")) return "image"; const c = parse(cs.backgroundColor); if (c && c.a > 0) { layers.push(c); if (c.a >= 1) break; } } let base = { r: 255, g: 255, b: 255 }; for (const l of layers.reverse()) base = { r: l.r * l.a + base.r * (1 - l.a), g: l.g * l.a + base.g * (1 - l.a), b: l.b * l.a + base.b * (1 - l.a) }; return base; };
    const fails = new Set(); let checked = 0, skipped = 0;
    const walker = doc.createTreeWalker(doc.body, NodeFilter.SHOW_TEXT); let n;
    while ((n = walker.nextNode())) {
      if (!n.textContent.trim()) continue; const el = n.parentElement;
      if (!el || el.closest(".visually-hidden,.offcanvas:not(.show),svg,[aria-hidden=true]")) continue;
      const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
      const cs = win.getComputedStyle(el); if (cs.visibility === "hidden" || +cs.opacity === 0) continue;
      const bg = bgOf(el); if (bg === "image") { skipped++; continue; }
      let fg = parse(cs.color); if (!fg) continue; let op = 1; for (let e = el; e; e = e.parentElement) op *= +win.getComputedStyle(e).opacity;
      const a = fg.a * op; fg = { r: fg.r * a + bg.r * (1 - a), g: fg.g * a + bg.g * (1 - a), b: fg.b * a + bg.b * (1 - a) };
      const L1 = lum(fg), L2 = lum(bg); const ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
      const size = parseFloat(cs.fontSize), bold = +cs.fontWeight >= 700; const large = size >= 24 || (bold && size >= 18.66);
      const disabled = !!el.closest(":disabled,[aria-disabled=true],.disabled"); checked++;
      if (!disabled && ratio < (large ? 3 : 4.5)) fails.add(ratio.toFixed(2) + ' "' + n.textContent.trim().slice(0, 30) + '"');
    }
    return { fails: [...fails].slice(0, 8), checked, skipped };
  }
  let tc = 0, ts = 0; const h1 = [];
  for (const w of [375, 768, 1280]) for (const p of pages) {
    const f = document.createElement("iframe"); f.style.cssText = "position:absolute;left:-5000px;top:0;width:" + w + "px;height:900px;border:0"; document.body.appendChild(f);
    await new Promise((res) => { f.onload = res; f.src = "/docs/design/preview/" + p + ".html?r=" + Date.now(); });
    // Wait out the entrance motion: until every texts-reveal block is settled (up to 4 s, since
    // frames can be throttled in an unfocused window), then 600 ms for the report sheet's rise.
    for (let t = 0; t < 40 && f.contentDocument.querySelector(".t-stagger:not(.is-settled)"); t++) await new Promise((res) => setTimeout(res, 100));
    await new Promise((res) => setTimeout(res, 600));
    // Contrast is judged on the resting state. An unfocused window can stop producing frames, which
    // freezes CSS transitions mid-way, so jump every transition and animation to its end first.
    // (Motion itself is verified separately; see DESIGN_SYSTEM.md, Interaction and motion.)
    const settle = f.contentDocument.createElement("style");
    settle.textContent = "*,*::before,*::after{transition:none!important;animation-duration:0s!important;animation-delay:0s!important}";
    f.contentDocument.head.appendChild(settle);
    f.contentDocument.body.offsetHeight;
    const r = f.contentWindow.eval(src);
    const vh1 = [...f.contentDocument.querySelectorAll("h1")].filter((h) => !h.closest("[hidden]")).length; if (vh1 !== 1) h1.push(w + " " + p + ":" + vh1);
    const issues = Object.entries(r).filter(([k, v]) => (Array.isArray(v) && v.length) || (v === true && k === "overflowX") || ((k === "imgNoAlt" || k === "btnNoName") && v > 0) || (k === "main" && v !== 1) || (k === "skip" && !v) || (k === "lang" && !v));
    if (issues.length) window.__bzAudit.out.push(w + " " + p + ": " + JSON.stringify(Object.fromEntries(issues)));
    if (w !== 768) {
      const d = f.contentDocument; d.querySelectorAll("[data-bz-view-panel][hidden]").forEach((x) => { x.hidden = false; });
      d.querySelectorAll(".modal").forEach((m) => { m.classList.add("show"); m.style.display = "block"; m.style.position = "static"; });
      const c = contrast(f.contentWindow); tc += c.checked; ts += c.skipped; if (c.fails.length) window.__bzAudit.out.push("contrast@" + w + " " + p + ": " + c.fails.join(" | "));
    }
    f.remove(); window.__bzAudit.progress = w + " " + p;
  }
  window.__bzAudit.summary = "visible h1 != 1: " + (h1.join(", ") || "none") + "; text nodes checked (all states, 375+1280): " + tc + "; skipped on gradient bg: " + ts;
  window.__bzAudit.done = true;
})().catch((e) => { window.__bzAudit.error = String(e); window.__bzAudit.done = true; });
