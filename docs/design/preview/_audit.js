// Lightweight structural audit used during P3 browser verification (not a WCAG certification).
(function () {
  var r = { page: location.pathname.split("/").pop(), w: innerWidth };
  r.overflowX = document.documentElement.scrollWidth > innerWidth + 1;
  var ids = {}; r.dupIds = [];
  document.querySelectorAll("[id]").forEach(function (e) { if (ids[e.id]) r.dupIds.push(e.id); ids[e.id] = 1; });
  r.unlabeled = [].slice.call(document.querySelectorAll("input:not([type=hidden]),select,textarea"))
    .filter(function (i) { return !(i.labels && i.labels.length) && !i.getAttribute("aria-label") && !i.getAttribute("aria-labelledby"); })
    .map(function (i) { return i.name || i.id || i.type; });
  r.imgNoAlt = [].slice.call(document.querySelectorAll("img:not([alt])")).length;
  r.btnNoName = [].slice.call(document.querySelectorAll("button,a[href]"))
    .filter(function (b) { return !(b.textContent.trim() || b.getAttribute("aria-label") || b.querySelector("img[alt]:not([alt=''])")); }).length;
  var hs = [].slice.call(document.querySelectorAll("h1,h2,h3,h4,h5,h6")).filter(function (h) { return h.offsetParent !== null || h.closest(".modal,.offcanvas"); });
  r.h1 = document.querySelectorAll("h1").length;
  r.headingSkips = [];
  var prev = 0;
  hs.forEach(function (h) { var l = +h.tagName[1]; if (prev && l > prev + 1) r.headingSkips.push(h.tagName + ":" + h.textContent.trim().slice(0, 30)); prev = l; });
  r.main = document.querySelectorAll("main").length;
  r.skip = !!document.querySelector(".bz-skip-link");
  r.lang = document.documentElement.lang;
  r.smallTargets = [].slice.call(document.querySelectorAll("button,a.btn,.form-select,.form-control"))
    .filter(function (b) { var x = b.getBoundingClientRect(); return x.width && x.height && (x.height < 24 || x.width < 24); })
    .map(function (b) { return (b.getAttribute("aria-label") || b.textContent.trim()).slice(0, 20); });
  return r;
})();
