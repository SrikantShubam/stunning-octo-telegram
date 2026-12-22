/* Guide pages (guides/<slug>.html): reading progress, contents highlight, video, listen aloud, share. */
(function () {
  var body = document.querySelector('[data-read]');
  if (!body) return;

  // Reading progress
  var bar = document.querySelector('[data-progress]');
  function progress() {
    var r = body.getBoundingClientRect(), h = r.height - innerHeight * 0.6;
    bar.style.transform = 'scaleX(' + Math.min(1, Math.max(0, -r.top / (h > 0 ? h : 1))) + ')';
  }
  addEventListener('scroll', progress, { passive: true });
  progress();

  // Contents: closed on phones, highlight the section in view
  var toc = document.querySelector('.gd-toc');
  if (toc && matchMedia('(max-width: 960px)').matches) toc.open = false;
  var links = document.querySelectorAll('.gd-toc a'), map = {};
  links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting || !map[e.target.id]) return;
        links.forEach(function (a) { a.classList.remove('is-active'); });
        map[e.target.id].classList.add('is-active');
      });
    }, { rootMargin: '-20% 0px -70% 0px' });
    body.querySelectorAll('.gd-sec[id]').forEach(function (s) { io.observe(s); });
  }

  // Video: the YouTube player loads only when someone presses play
  function secs(t) { return t.split(':').reduce(function (a, b) { return a * 60 + +b; }, 0); }
  document.querySelectorAll('[data-video]').forEach(function (v) {
    var id = v.dataset.yt;
    function play(start) {
      if (!id) return;
      var old = v.querySelector('iframe'); if (old) old.remove();
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) + '?autoplay=1&rel=0&start=' + (start || 0);
      f.title = v.querySelector('.gd-video-meta strong').textContent;
      f.allow = 'autoplay; encrypted-media; picture-in-picture'; f.allowFullscreen = true;
      v.querySelector('.gd-video-poster').replaceWith(f);
    }
    var poster = v.querySelector('.gd-video-poster');
    poster.addEventListener('click', function () { play(0); });
    v.querySelectorAll('[data-t]').forEach(function (b) {
      if (!id) b.disabled = true;
      b.addEventListener('click', function () { play(secs(b.dataset.t)); });
    });
  });

  // Listen aloud with the browser's own voice (used when no audio file is set)
  var tts = document.querySelector('[data-tts]');
  if (tts && 'speechSynthesis' in window) {
    tts.hidden = false;
    var synth = speechSynthesis, rates = [1, 1.25, 1.5, 0.75], ri = 0, parts = [], i = 0, playing = false;
    var state = tts.querySelector('[data-tts-state]'), fill = tts.querySelector('[data-tts-bar]'), idle = state.textContent;
    body.querySelectorAll('.gd-take li, .gd-sec h2, .gd-sec p, .gd-sec li, .gd-callout').forEach(function (n) {
      var t = n.textContent.replace(/\s+/g, ' ').trim(); if (t) parts.push(t);
    });
    function voice() {
      var vs = synth.getVoices();
      return vs.filter(function (v) { return v.lang === 'en-IN'; })[0] || vs.filter(function (v) { return /^en/.test(v.lang); })[0];
    }
    function next() {
      if (i >= parts.length) { stop(); return; }
      var u = new SpeechSynthesisUtterance(parts[i]);
      u.rate = rates[ri]; u.voice = voice() || null;
      u.onend = function () { if (playing) { i++; fill.style.width = (100 * i / parts.length) + '%'; next(); } };
      synth.speak(u);
    }
    function stop() { playing = false; synth.cancel(); i = 0; fill.style.width = '0'; tts.classList.remove('is-playing'); state.textContent = idle; }
    tts.querySelector('[data-tts-play]').addEventListener('click', function () {
      if (!playing) { playing = true; tts.classList.add('is-playing'); state.textContent = 'Playing'; if (synth.paused) synth.resume(); else next(); }
      else { playing = false; synth.pause(); tts.classList.remove('is-playing'); state.textContent = 'Paused'; }
    });
    tts.querySelector('[data-tts-speed]').addEventListener('click', function (e) {
      ri = (ri + 1) % rates.length; e.currentTarget.textContent = rates[ri] + 'x';
      if (playing) { synth.cancel(); next(); }
    });
    addEventListener('pagehide', function () { synth.cancel(); });
  }

  // Share
  var url = location.href.split('#')[0], title = document.querySelector('h1').textContent;
  var to = {
    wa: 'https://wa.me/?text=' + encodeURIComponent(title + ' ' + url),
    li: 'https://www.linkedin.com/sharing/share-offsite/?url=' + encodeURIComponent(url),
    x: 'https://x.com/intent/post?text=' + encodeURIComponent(title) + '&url=' + encodeURIComponent(url)
  };
  document.querySelectorAll('[data-share]').forEach(function (a) {
    var k = a.dataset.share;
    if (to[k]) a.href = to[k];
    if (k === 'copy') a.addEventListener('click', function () {
      var s = a.querySelector('span');
      (navigator.clipboard ? navigator.clipboard.writeText(url) : Promise.reject()).then(function () { s.textContent = 'Copied'; }, function () { s.textContent = url; });
      setTimeout(function () { s.textContent = 'Copy link'; }, 2500);
    });
  });
})();
