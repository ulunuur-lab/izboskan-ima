// Menus, search, hero pause, reviews slider, scroll reveal, photo viewer. No libraries.
(function () {
  var doc = document.documentElement, body = document.body;
  doc.classList.add("js");

  // ---------------------------------------------------------------- main menu panels
  var cols = Array.prototype.slice.call(document.querySelectorAll(".nav-col"));
  var desktop = window.matchMedia("(min-width: 1061px)");
  var hoverTimer;
  function closeCols(except) {
    cols.forEach(function (c) {
      if (c !== except) { c.classList.remove("open"); c.querySelector(".nav-btn").setAttribute("aria-expanded", "false"); }
    });
  }
  function openCol(c) {
    closeCols(c);
    c.classList.add("open");
    c.querySelector(".nav-btn").setAttribute("aria-expanded", "true");
  }
  cols.forEach(function (c) {
    var btn = c.querySelector(".nav-btn");
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      if (c.classList.contains("open")) closeCols(null); else openCol(c);
    });
    c.addEventListener("mouseenter", function () {
      if (!desktop.matches) return;
      clearTimeout(hoverTimer);
      hoverTimer = setTimeout(function () { openCol(c); }, 120);
    });
    c.addEventListener("mouseleave", function () {
      if (!desktop.matches) return;
      clearTimeout(hoverTimer);
      hoverTimer = setTimeout(function () { c.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); }, 220);
    });
  });

  // language drop-down
  var drops = document.querySelectorAll(".util-drop");
  drops.forEach(function (d) {
    var b = d.querySelector(".util-toggle");
    b.addEventListener("click", function (e) {
      e.stopPropagation();
      var open = d.classList.toggle("open");
      b.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });

  document.addEventListener("click", function (e) {
    if (desktop.matches && !e.target.closest(".nav-col")) closeCols(null);
    if (!e.target.closest(".util-drop")) drops.forEach(function (d) { d.classList.remove("open"); });
    if (!e.target.closest("[data-search]")) hideResults();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { closeCols(null); hideResults(); body.classList.remove("menu-open"); }
  });

  // phone menu
  var burger = document.getElementById("burger");
  var header = document.getElementById("header");
  if (burger) burger.addEventListener("click", function () {
    var top = header.querySelector(".mast-top").getBoundingClientRect().bottom;
    doc.style.setProperty("--nav-top", Math.max(0, top) + "px");
    var open = body.classList.toggle("menu-open");
    burger.setAttribute("aria-expanded", open ? "true" : "false");
  });

  // ---------------------------------------------------------------- search
  var form = document.querySelector("[data-search]");
  var input = form && form.querySelector("input");
  var box = form && form.querySelector(".search-results");
  var data = [];
  try { data = JSON.parse(document.getElementById("search-data").textContent); } catch (e) {}
  var noResults = { uz: "Hech narsa topilmadi", ru: "Ничего не найдено", en: "Nothing found" }[doc.lang] || "—";
  function norm(s) { return (s || "").toLowerCase().replace(/[‘’ʻʼ'`]/g, "").replace(/ё/g, "е"); }
  function hideResults() { if (box) box.hidden = true; }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  if (input) {
    input.addEventListener("input", function () {
      var q = norm(input.value.trim());
      if (q.length < 2) { hideResults(); return; }
      var hits = data.filter(function (d) { return norm(d.t).indexOf(q) !== -1; }).slice(0, 8);
      box.innerHTML = hits.length
        ? hits.map(function (d, i) { return '<a href="' + esc(d.u) + '"' + (i === 0 ? ' class="on"' : "") + ">" + esc(d.t) + "</a>"; }).join("")
        : "<p>" + esc(noResults) + "</p>";
      box.hidden = false;
    });
    input.addEventListener("keydown", function (e) {
      if (e.key === "Enter") { var first = box.querySelector("a"); if (first) location.href = first.getAttribute("href"); }
    });
  }

  // ---------------------------------------------------------------- hero pause / play
  var hero = document.querySelector("[data-hero]");
  var pause = hero && hero.querySelector("[data-pause]");
  // people who ask for less motion get a still first frame
  if (hero && pause && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    var rv = hero.querySelector("video");
    if (rv) { rv.removeAttribute("autoplay"); rv.pause(); hero.classList.add("paused"); pause.setAttribute("aria-pressed", "true"); }
  }
  if (pause) pause.addEventListener("click", function () {
    var paused = hero.classList.toggle("paused");
    pause.setAttribute("aria-pressed", paused ? "true" : "false");
    pause.setAttribute("aria-label", paused ? pause.dataset.labelPlay : pause.dataset.labelPause);
    var v = hero.querySelector("video");
    if (v) { if (paused) v.pause(); else v.play(); }
  });

  // ---------------------------------------------------------------- reviews slider
  document.querySelectorAll("[data-slider]").forEach(function (s) {
    var slides = s.querySelectorAll(".slide"), dots = s.querySelectorAll(".sdot"), i = 0, timer;
    if (slides.length < 2) return;
    function go(n) {
      i = (n + slides.length) % slides.length;
      slides.forEach(function (el, k) { el.classList.toggle("on", k === i); });
      dots.forEach(function (el, k) { el.classList.toggle("on", k === i); });
    }
    function auto() { clearInterval(timer); timer = setInterval(function () { go(i + 1); }, 7000); }
    s.querySelector(".sl-prev").addEventListener("click", function () { go(i - 1); auto(); });
    s.querySelector(".sl-next").addEventListener("click", function () { go(i + 1); auto(); });
    dots.forEach(function (d, k) { d.addEventListener("click", function () { go(k); auto(); }); });
    if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) auto();
  });

  // ---------------------------------------------------------------- filters (news, results)
  var filters = document.querySelector("[data-filters]");
  var list = document.querySelector("[data-filter-list]");
  if (filters && list) filters.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-cat]");
    if (!btn) return;
    filters.querySelectorAll("[data-cat]").forEach(function (b) { b.classList.toggle("on", b === btn); });
    list.querySelectorAll("[data-cat]").forEach(function (card) {
      card.hidden = !!btn.dataset.cat && card.dataset.cat !== btn.dataset.cat;
      card.classList.add("in");
    });
  });

  // ---------------------------------------------------------------- scroll reveal + counters
  var reveals = document.querySelectorAll(".reveal");
  function countUp(el) {
    var end = parseInt(el.dataset.count, 10);
    if (!end || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    var t0 = null;
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min(1, (t - t0) / 1400);
      el.textContent = Math.round(end * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add("in");
        en.target.querySelectorAll("[data-count]").forEach(countUp);
        io.unobserve(en.target);
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    reveals.forEach(function (el, k) {
      el.style.transitionDelay = (k % 4) * 90 + "ms";
      io.observe(el);
    });
  } else {
    reveals.forEach(function (el) { el.classList.add("in"); });
  }
  // safety: never leave content hidden
  setTimeout(function () { reveals.forEach(function (el) {
    if (el.getBoundingClientRect().top < window.innerHeight) el.classList.add("in");
  }); }, 1600);

  // ---------------------------------------------------------------- nav bar turns solid after the hero
  var firstBand = document.querySelector("main > .hero, main > .page-hero");
  function onScroll() {
    var limit = firstBand ? firstBand.offsetHeight - 140 : 80;
    body.classList.toggle("scrolled", window.scrollY > limit);
  }
  window.addEventListener("scroll", onScroll, { passive: true }); onScroll();

  // ---------------------------------------------------------------- universities carousel along the curve
  document.querySelectorAll("[data-unis]").forEach(function (band) {
    var track = band.querySelector(".unis-track");
    var items = Array.prototype.slice.call(track.querySelectorAll(".uni"));
    if (!items.length) return;
    var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var W, H, gap, total, offset = 0, last = null, paused = false;
    function layout() {
      W = track.clientWidth; H = track.clientHeight;
      gap = W < 700 ? 150 : 230;
      total = Math.max(items.length * gap, W + gap * 2);
    }
    function place() {
      // The band is pinched in the middle (top edge dips, bottom edge rises) and wide at the sides,
      // like the inside of a curved wall: logos are smaller in the middle, bigger at the sides,
      // stay centred between the two curves and turn inward at the edges.
      items.forEach(function (el, i) {
        var x = ((i * gap - offset) % total + total) % total - gap;   // wraps around
        var u = Math.max(-1, Math.min(1, (x / W) * 2 - 1));            // -1 left edge .. 1 right edge
        var k = u * u;                                                  // 0 in the middle, 1 at the edges
        var sc = 0.74 + 0.42 * k;                                       // grows with the band's height
        var turn = u * 38;                                              // faces the middle, like a concave wall
        el.style.transform = "translate(" + x + "px," + (H / 2) + "px) translateY(-50%) perspective(700px) rotateY(" + turn + "deg) scale(" + sc + ")";
        el.style.opacity = Math.max(0, 1 - Math.pow(Math.abs(u), 7));
        el.style.zIndex = Math.round(k * 10);
      });
    }
    function tick(t) {
      if (last !== null && !paused) offset += (t - last) * (W < 700 ? 0.035 : 0.05);
      last = t; place(); requestAnimationFrame(tick);
    }
    layout(); place();
    window.addEventListener("resize", function () { layout(); place(); });
    band.addEventListener("mouseenter", function () { paused = true; });
    band.addEventListener("mouseleave", function () { paused = false; });
    if (!reduce) requestAnimationFrame(tick);
  });

  // ---------------------------------------------------------------- back to top
  var topBtn = document.getElementById("toTop");
  if (topBtn) {
    window.addEventListener("scroll", function () { topBtn.classList.toggle("show", window.scrollY > 700); }, { passive: true });
    topBtn.addEventListener("click", function () { window.scrollTo({ top: 0 }); });
  }

  // ---------------------------------------------------------------- photo viewer
  var grid = document.querySelector("[data-lightbox]");
  var lb = document.getElementById("lightbox");
  if (grid && lb) {
    var links = Array.prototype.slice.call(grid.querySelectorAll("a.photo"));
    var img = lb.querySelector("img"), cap = lb.querySelector("figcaption"), j = 0;
    function show(n) {
      j = (n + links.length) % links.length;
      img.src = links[j].href; img.alt = links[j].dataset.caption || "";
      cap.textContent = links[j].dataset.caption || "";
      lb.hidden = false; body.style.overflow = "hidden";
    }
    function hide() { lb.hidden = true; body.style.overflow = ""; }
    links.forEach(function (a, n) { a.addEventListener("click", function (e) { e.preventDefault(); show(n); }); });
    lb.querySelector(".lb-close").addEventListener("click", hide);
    lb.querySelector(".lb-prev").addEventListener("click", function () { show(j - 1); });
    lb.querySelector(".lb-next").addEventListener("click", function () { show(j + 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb) hide(); });
    document.addEventListener("keydown", function (e) {
      if (lb.hidden) return;
      if (e.key === "Escape") hide();
      if (e.key === "ArrowLeft") show(j - 1);
      if (e.key === "ArrowRight") show(j + 1);
    });
  }
})();
