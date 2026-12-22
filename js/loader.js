/* Page loader: shows until the page has loaded (and at least MIN ms, so it never just flickers),
   then plays its exit and removes itself. Exposes MMDAILoader.run(el) for the review page. */
(function () {
  var MIN = { a: 1500, b: 1500, c: 2100 };
  function kind(el) { return el.classList.contains('ld-c') ? 'c' : el.classList.contains('ld-b') ? 'b' : 'a'; }
  function counter(el, ms) {
    var n = el.querySelector('[data-count]'); if (!n) return;
    var t0 = performance.now();
    (function step(t) {
      var p = Math.min(1, (t - t0) / ms), e = 1 - Math.pow(1 - p, 2.2);
      n.textContent = Math.round(e * 100);
      if (p < 1) requestAnimationFrame(step);
    })(t0);
  }
  function run(el, ready) {
    var k = kind(el), t0 = Date.now();
    if (k === 'c') counter(el, MIN.c);
    (ready || Promise.resolve()).then(function () {
      setTimeout(function () {
        el.classList.add('is-done');
        setTimeout(function () { if (!el.closest('.ld-stage')) el.remove(); }, 900);
      }, Math.max(0, MIN[k] - (Date.now() - t0)));
    });
  }
  window.MMDAILoader = { run: run };
  var el = document.querySelector('body > .ld');
  if (el && document.documentElement.classList.contains('ld-seen')) { el.remove(); el = null; }
  if (el) run(el, new Promise(function (r) { document.readyState === 'complete' ? r() : addEventListener('load', r); }));
})();
