// Theme switch, copy buttons and the place in the contents. The page reads fully without any of it.
(function () {
  "use strict";
  var root = document.documentElement, KEY = "paper-theme", saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) { /* storage is off */ }
  if (saved) root.dataset.theme = saved;
  var system = window.matchMedia("(prefers-color-scheme: dark)");
  document.querySelectorAll("button.theme").forEach(function (b) {
    function dark() { return root.dataset.theme ? root.dataset.theme === "dark" : system.matches; }
    function label() { b.textContent = dark() ? "Light" : "Dark"; b.setAttribute("aria-label", "Switch to the " + b.textContent.toLowerCase() + " theme"); }
    b.hidden = false; label(); system.addEventListener("change", label);
    b.addEventListener("click", function () {
      root.dataset.theme = dark() ? "light" : "dark"; label();
      try { localStorage.setItem(KEY, root.dataset.theme); } catch (e) { /* storage is off */ }
    });
  });

  if (navigator.clipboard) document.querySelectorAll("button.copy").forEach(function (b) {
    b.hidden = false;
    b.addEventListener("click", function () {
      navigator.clipboard.writeText(b.previousElementSibling.textContent.trim()).then(function () {
        b.textContent = "Copied"; setTimeout(function () { b.textContent = "Copy"; }, 1600);
      });
    });
  });

  var toc = document.querySelector("nav.toc");
  if (!toc) return;
  var details = toc.querySelector("details"), narrow = window.matchMedia("(max-width: 62rem)");
  function fold() { details.open = !narrow.matches; }
  fold(); narrow.addEventListener("change", fold);
  toc.addEventListener("click", function (e) { if (narrow.matches && e.target.closest("a")) details.open = false; });
  var links = {}, marks = [], current = null;
  toc.querySelectorAll("a").forEach(function (a) {
    var id = decodeURIComponent(a.hash.slice(1)), h = document.getElementById(id);
    if (h) { links[id] = a; marks.push(h); }
  });
  root.classList.add("tracks");
  function place() {
    var low = 0, high = marks.length - 1, at = 0;
    while (low <= high) {
      var mid = (low + high) >> 1;
      if (marks[mid].getBoundingClientRect().top < innerHeight / 4) { at = mid; low = mid + 1; } else high = mid - 1;
    }
    var a = links[marks[at].id];
    if (a === current) return;
    toc.querySelectorAll(".here").forEach(function (x) { x.classList.remove("here"); });
    if (current) current.removeAttribute("aria-current");
    current = a; a.setAttribute("aria-current", "true");
    for (var li = a.closest("li"); li && toc.contains(li); li = li.parentElement.closest("li")) li.classList.add("here");
    if (!narrow.matches) {
      var box = toc.getBoundingClientRect(), r = a.getBoundingClientRect();
      if (r.top < box.top + 40 || r.bottom > box.bottom - 40) toc.scrollTop += r.top - box.top - box.height / 3;
    }
  }
  var waiting = false;
  addEventListener("scroll", function () {
    if (!waiting) { waiting = true; requestAnimationFrame(function () { waiting = false; place(); }); }
  }, { passive: true });
  if (marks.length) place();
})();
