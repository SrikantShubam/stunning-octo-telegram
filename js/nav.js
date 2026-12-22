/* Services mega menu (desktop panel, phone accordions) and the division page filter */
(function () {
  /* Light/dark switch. A click saves the visitor's choice; until then the page follows the device,
     including when the device changes while the page is open. The first theme is set in the page head. */
  var root = document.documentElement;
  var themeBtns = document.querySelectorAll("[data-theme-toggle]");
  var device = window.matchMedia("(prefers-color-scheme: dark)");
  var forced = /[?&]theme=(dark|light)/.test(location.search);
  var saved = function () { try { return localStorage.mmdaiTheme; } catch (e) { return undefined; } };
  var setTheme = function (dark) {
    if (dark) root.setAttribute("data-theme", "dark"); else root.removeAttribute("data-theme");
    themeBtns.forEach(function (b) {
      var label = dark ? "Switch to light mode" : "Switch to dark mode";
      b.setAttribute("aria-label", label); b.title = label;
    });
  };
  setTheme(root.getAttribute("data-theme") === "dark");
  themeBtns.forEach(function (b) {
    b.addEventListener("click", function () {
      var dark = root.getAttribute("data-theme") !== "dark";
      root.classList.add("theme-fade");
      setTheme(dark);
      setTimeout(function () { root.classList.remove("theme-fade"); }, 350);
      try { localStorage.mmdaiTheme = dark ? "dark" : "light"; } catch (e) { /* private mode: lasts for this page */ }
    });
  });
  var follow = function () { if (!forced && !/^(dark|light)$/.test(saved() || "")) setTheme(device.matches); };
  if (device.addEventListener) device.addEventListener("change", follow); else device.addListener(follow);
  /* another open tab changed it */
  window.addEventListener("storage", function (e) { if (e.key === "mmdaiTheme" && !forced && e.newValue) setTheme(e.newValue === "dark"); });

  var trigger = document.querySelector(".mm-trigger");
  var panel = document.getElementById("mm-panel");
  if (trigger && panel) {
    var variant = panel.getAttribute("data-mm-variant");
    var phone = window.matchMedia("(max-width: 960px)");
    var tabs = function () { return !phone.matches && variant !== "b"; };

    var setOpen = function (open) {
      trigger.setAttribute("aria-expanded", String(open));
      panel.classList.toggle("is-open", open);
      document.body.classList.toggle("mm-is-open", open && !phone.matches);
    };
    trigger.addEventListener("click", function () {
      setOpen(trigger.getAttribute("aria-expanded") !== "true");
    });

    var divs = Array.prototype.slice.call(panel.querySelectorAll(".mm-div"));
    var select = function (div) {
      divs.forEach(function (d) {
        var on = d === div;
        d.classList.toggle("is-active", on);
        d.querySelector(".mm-pane").classList.toggle("is-active", on);
        d.querySelector(".mm-div-btn").setAttribute("aria-expanded", String(on));
      });
    };
    divs.forEach(function (div) {
      var btn = div.querySelector(".mm-div-btn");
      btn.addEventListener("click", function () {
        if (tabs()) return select(div);
        if (phone.matches) {
          /* accordion: one division open at a time; tap again to close */
          var open = btn.getAttribute("aria-expanded") === "true";
          select(open ? null : div);
        }
      });
      /* desktop tabs follow the pointer, with a short delay so a diagonal move does not switch */
      var timer;
      btn.addEventListener("mouseenter", function () {
        if (!tabs()) return;
        timer = setTimeout(function () { select(div); }, 90);
      });
      btn.addEventListener("mouseleave", function () { clearTimeout(timer); });
      btn.addEventListener("focus", function () { if (tabs()) select(div); });
    });
    /* the phone menu starts with every division closed */
    var reset = function () { if (phone.matches) select(null); else if (!panel.querySelector(".mm-div.is-active")) select(divs[0]); };
    reset();
    /* ?menu=open (and optionally &div=<slug>) opens the menu on load, for design review */
    var qs = new URLSearchParams(location.search);
    if (qs.get("menu") === "open") {
      setOpen(true);
      var pick = qs.get("div") && panel.querySelector('.mm-div[data-div="' + qs.get("div").replace(/[^a-z-]/g, "") + '"]');
      if (pick) select(pick);
      if (phone.matches) {
        var navToggle = document.querySelector(".nav-toggle");
        if (navToggle && navToggle.getAttribute("aria-expanded") !== "true") navToggle.click();
      }
    }
    (phone.addEventListener ? phone.addEventListener("change", reset) : phone.addListener(reset));

    document.addEventListener("click", function (e) {
      if (!phone.matches && trigger.getAttribute("aria-expanded") === "true" && !e.target.closest(".mm-item, .mm-search-item")) setOpen(false);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && trigger.getAttribute("aria-expanded") === "true") { setOpen(false); trigger.focus(); }
    });

    /* search across all services. Two boxes share one index: the one at the top of the dropdown / phone menu,
       and on desktop a header bar that takes the place of the nav links (search button or "/") */
    var indexEl = panel.querySelector("[data-mm-index]");
    if (indexEl) {
      var index = JSON.parse(indexEl.textContent);
      /* index links are relative to /services/; the "All services" link says where that is from this page */
      var foot = panel.querySelector(".mm-foot a");
      var base = foot ? foot.getAttribute("href").replace(/index\.html$/, "") : "";
      var bind = function (input, results) {
        var render = function () {
          var words = input.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
          results.textContent = "";
          if (!words.length) { results.hidden = true; return; }
          var hits = index.filter(function (r) {
            var text = (r[0] + " " + r[2] + " " + r[3] + " " + (r[4] || "")).toLowerCase();
            return words.every(function (w) { return text.indexOf(w) > -1; });
          }).sort(function (x, y) {
            return (x[0].toLowerCase().indexOf(words[0]) === 0 ? 0 : 1) - (y[0].toLowerCase().indexOf(words[0]) === 0 ? 0 : 1);
          }).slice(0, 8);
          if (!hits.length) {
            var li = document.createElement("li");
            li.className = "mm-noresult";
            li.textContent = "No service matches. Try another word, or ask us on WhatsApp.";
            results.appendChild(li);
          }
          hits.forEach(function (r) {
            var li = document.createElement("li");
            var a = document.createElement("a");
            a.href = base + r[1];
            var st = document.createElement("strong"); st.textContent = r[0];
            var em = document.createElement("em"); em.textContent = r[3] ? r[2] + " · " + r[3] : r[2];
            a.appendChild(st); a.appendChild(em); li.appendChild(a); results.appendChild(li);
          });
          results.hidden = false;
        };
        input.addEventListener("input", render);
        input.addEventListener("keydown", function (e) {
          var links = Array.prototype.slice.call(results.querySelectorAll("a"));
          if (e.key === "Enter" && links[0]) { e.preventDefault(); location.href = links[0].href; }
          if (e.key === "ArrowDown" && links[0]) { e.preventDefault(); links[0].focus(); }
        });
        results.addEventListener("keydown", function (e) {
          var links = Array.prototype.slice.call(results.querySelectorAll("a"));
          var i = links.indexOf(document.activeElement);
          if (e.key === "ArrowDown" && i < links.length - 1) { e.preventDefault(); links[i + 1].focus(); }
          if (e.key === "ArrowUp") { e.preventDefault(); (i > 0 ? links[i - 1] : input).focus(); }
        });
      };
      document.querySelectorAll(".mm-header .mm-search").forEach(function (box) {
        var input = box.querySelector("[data-mm-search]"), results = box.querySelector("[data-mm-results]");
        if (input && results) bind(input, results);
      });

      var bar = document.querySelector("[data-mm-hsearch]");
      var sbtn = document.querySelector(".mm-search-btn");
      var header = document.querySelector(".mm-header");
      if (bar && sbtn && header) {
        var barInput = bar.querySelector("[data-mm-search]");
        var barResults = bar.querySelector("[data-mm-results]");
        var setSearch = function (on) {
          if (on) setOpen(false);
          bar.hidden = !on;
          header.classList.toggle("is-searching", on);
          sbtn.setAttribute("aria-expanded", String(on));
          if (on) setTimeout(function () { barInput.focus(); }, 30);
          else { barInput.value = ""; barResults.hidden = true; barResults.textContent = ""; }
        };
        sbtn.addEventListener("click", function () { setSearch(true); });
        bar.querySelector(".mm-hsearch-close").addEventListener("click", function () { setSearch(false); sbtn.focus(); });
        document.addEventListener("keydown", function (e) {
          if (e.key === "Escape" && !bar.hidden) { setSearch(false); sbtn.focus(); }
          if (e.key === "/" && !phone.matches && bar.hidden && !/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) && !e.target.isContentEditable) {
            e.preventDefault(); setSearch(true);
          }
        });
        document.addEventListener("click", function (e) {
          if (!bar.hidden && !e.target.closest("[data-mm-hsearch], .mm-search-btn")) setSearch(false);
        });
        (phone.addEventListener ? phone.addEventListener("change", function () { setSearch(false); }) : null);
      }
    }
  }

  /* division page B: filter the service rows */
  var filter = document.querySelector("[data-dv-filter]");
  if (filter) {
    var rows = Array.prototype.slice.call(document.querySelectorAll("[data-dv-text]"));
    var empty = document.querySelector("[data-dv-empty]");
    filter.addEventListener("input", function () {
      var q = filter.value.trim().toLowerCase();
      var shown = 0;
      rows.forEach(function (r) {
        var on = !q || r.getAttribute("data-dv-text").indexOf(q) > -1;
        r.parentNode.hidden = !on;
        if (on) shown++;
      });
      document.querySelectorAll(".dv-rgroup").forEach(function (g) {
        g.hidden = !g.querySelector("li:not([hidden])");
      });
      if (empty) empty.hidden = shown > 0;
    });
  }
})();
