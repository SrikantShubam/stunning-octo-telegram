/* Services mega menu (desktop panel, phone accordions) and the division page filter */
(function () {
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
      if (!phone.matches && trigger.getAttribute("aria-expanded") === "true" && !e.target.closest(".mm-item")) setOpen(false);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && trigger.getAttribute("aria-expanded") === "true") { setOpen(false); trigger.focus(); }
    });

    /* search across all services (variant C) */
    var input = panel.querySelector("[data-mm-search]");
    var results = panel.querySelector("[data-mm-results]");
    var indexEl = panel.querySelector("[data-mm-index]");
    if (input && results && indexEl) {
      var index = JSON.parse(indexEl.textContent);
      input.addEventListener("input", function () {
        var q = input.value.trim().toLowerCase();
        results.textContent = "";
        if (!q) { results.hidden = true; return; }
        var hits = index.filter(function (r) { return (r[0] + " " + r[2]).toLowerCase().indexOf(q) > -1; }).slice(0, 8);
        if (!hits.length) {
          var li = document.createElement("li");
          li.className = "mm-noresult";
          li.textContent = "No service matches. Try another word, or ask us on WhatsApp.";
          results.appendChild(li);
        }
        hits.forEach(function (r) {
          var li = document.createElement("li");
          var a = document.createElement("a");
          a.href = r[1];
          var s = document.createElement("strong"); s.textContent = r[0];
          var em = document.createElement("em"); em.textContent = r[2];
          a.appendChild(s); a.appendChild(em); li.appendChild(a); results.appendChild(li);
        });
        results.hidden = false;
      });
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
