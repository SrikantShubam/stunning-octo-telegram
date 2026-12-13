/* Side-by-side comparison of two versions of a page.
   Desktop mode renders each page at 1440px wide and scales it to fit its column;
   phone mode renders each at 375px. "Scroll together" keeps both on the same section. */
(function () {
  "use strict";
  var frames = Array.prototype.slice.call(document.querySelectorAll(".cmp-frame iframe"));
  var boxes = frames.map(function (f) { return f.parentNode; });
  var sync = document.querySelector("[data-cmp-sync]");
  var mode = "desktop";
  var SIZE = { desktop: 1440, phone: 375 };
  var SECTIONS = ["check", "video", "need", "how", "included", "plans", "learn", "guide", "faqs", "enquire"];

  var layout = function () {
    boxes.forEach(function (box, i) {
      var w = SIZE[mode], avail = box.clientWidth, h = box.clientHeight;
      var scale = Math.min(1, avail / w);
      var f = frames[i];
      f.style.width = w + "px";
      f.style.height = Math.round(h / scale) + "px";
      f.style.transform = "scale(" + scale + ")";
      f.style.left = Math.max(0, Math.round((avail - w * scale) / 2)) + "px";
    });
  };
  addEventListener("resize", layout);
  if ("ResizeObserver" in window) boxes.forEach(function (b) { new ResizeObserver(layout).observe(b); });

  document.querySelectorAll("[data-cmp-mode]").forEach(function (b) {
    b.addEventListener("click", function () {
      mode = b.dataset.cmpMode;
      document.querySelectorAll("[data-cmp-mode]").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      document.body.dataset.mode = mode;
      layout();
    });
  });

  /* Scroll together: match the section, not the pixel, because the pages differ in length */
  var lock = false;
  var hook = function (src, dst) {
    var win = src.contentWindow;
    win.addEventListener("scroll", function () {
      if (lock || !sync.checked) return;
      var sd = src.contentDocument, dd = dst.contentDocument, dw = dst.contentWindow;
      var cur = null, offset = 0;
      SECTIONS.forEach(function (id) {
        var el = sd.getElementById(id);
        if (el && el.getBoundingClientRect().top <= 120) { cur = id; offset = el.getBoundingClientRect().top; }
      });
      var target = cur && dd.getElementById(cur);
      var y = target ? target.getBoundingClientRect().top + dw.scrollY - offset : win.scrollY;
      lock = true;
      dw.scrollTo(0, y);
      setTimeout(function () { lock = false; }, 60);
    }, { passive: true });
  };
  var ready = 0;
  frames.forEach(function (f) {
    f.addEventListener("load", function () {
      ready++;
      layout();
      if (ready === frames.length) { hook(frames[0], frames[1]); hook(frames[1], frames[0]); }
    });
  });
  layout();
})();
