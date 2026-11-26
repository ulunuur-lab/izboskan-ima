// Menu, dropdowns, photo viewer, back-to-top. No libraries.
(function () {
  var body = document.body;

  // Mobile menu
  var burger = document.getElementById("burger");
  if (burger) {
    burger.addEventListener("click", function () {
      var header = document.getElementById("header");
      body.style.setProperty("--nav-top", header.getBoundingClientRect().bottom + "px");
      var open = body.classList.toggle("menu-open");
      burger.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  // Dropdowns (menu groups and language)
  var toggles = document.querySelectorAll(".nav-toggle");
  function closeAll(except) {
    toggles.forEach(function (b) {
      var box = b.parentElement;
      if (box !== except) { box.classList.remove("open"); b.setAttribute("aria-expanded", "false"); }
    });
  }
  toggles.forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      var box = btn.parentElement;
      closeAll(box);
      var open = box.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });
  document.addEventListener("click", function (e) {
    if (!e.target.closest(".nav-group, .lang")) closeAll(null);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { closeAll(null); body.classList.remove("menu-open"); }
  });

  // Back to top
  var top = document.getElementById("toTop");
  if (top) {
    window.addEventListener("scroll", function () {
      top.classList.toggle("show", window.scrollY > 600);
    }, { passive: true });
    top.addEventListener("click", function () { window.scrollTo({ top: 0 }); });
  }

  // News category filter
  var filters = document.querySelector("[data-filters]");
  var list = document.querySelector("[data-filter-list]");
  if (filters && list) {
    filters.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-cat]");
      if (!btn) return;
      filters.querySelectorAll("[data-cat]").forEach(function (b) { b.classList.toggle("on", b === btn); });
      list.querySelectorAll("[data-cat]").forEach(function (card) {
        card.hidden = !!btn.dataset.cat && card.dataset.cat !== btn.dataset.cat;
      });
    });
  }

  // Photo viewer for albums
  var grid = document.querySelector("[data-lightbox]");
  var lb = document.getElementById("lightbox");
  if (grid && lb) {
    var links = Array.prototype.slice.call(grid.querySelectorAll("a.photo"));
    var img = lb.querySelector("img"), cap = lb.querySelector("figcaption"), i = 0;
    function show(n) {
      i = (n + links.length) % links.length;
      img.src = links[i].href;
      img.alt = links[i].dataset.caption || "";
      cap.textContent = links[i].dataset.caption || "";
      lb.hidden = false;
      body.style.overflow = "hidden";
    }
    function hide() { lb.hidden = true; body.style.overflow = ""; }
    links.forEach(function (a, n) {
      a.addEventListener("click", function (e) { e.preventDefault(); show(n); });
    });
    lb.querySelector(".lb-close").addEventListener("click", hide);
    lb.querySelector(".lb-prev").addEventListener("click", function () { show(i - 1); });
    lb.querySelector(".lb-next").addEventListener("click", function () { show(i + 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb) hide(); });
    document.addEventListener("keydown", function (e) {
      if (lb.hidden) return;
      if (e.key === "Escape") hide();
      if (e.key === "ArrowLeft") show(i - 1);
      if (e.key === "ArrowRight") show(i + 1);
    });
  }
})();
