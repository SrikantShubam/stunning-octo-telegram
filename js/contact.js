/* Contact page: desk board clock and the step-by-step request composer with its live ticket.
   Validation and the thank-you message come from the [data-contact-form] handler in main.js. */
(function () {
  /* ---------- desk board: Ranchi time and open/closed ---------- */
  var board = document.querySelector("[data-board]");
  if (board) {
    var open = JSON.parse(board.dataset.open);
    var clock = board.querySelector("[data-clock]");
    var state = board.querySelector("[data-state]");
    var fmt = function (h) { return (h % 12 || 12) + (h < 12 ? " am" : " pm"); };
    var tick = function () {
      var parts = {};
      new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Kolkata", hour: "2-digit", minute: "2-digit", weekday: "short", hour12: false })
        .formatToParts(new Date()).forEach(function (p) { parts[p.type] = p.value; });
      var h = +parts.hour % 24, m = +parts.minute;
      var day = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].indexOf(parts.weekday) + 1;
      clock.textContent = parts.hour + ":" + parts.minute;
      var isOpen = open.days.indexOf(day) > -1 && h >= open.from && h < open.to;
      state.classList.toggle("is-open", isOpen);
      state.querySelector("span").textContent = isOpen
        ? "Open now, until " + fmt(open.to) + ". Expect a call today."
        : "Closed now. Opens " + fmt(open.from) + ". Requests sent now are read first.";
    };
    tick();
    setInterval(tick, 20000);
  }

  /* ---------- one form, one send: name and phone required, details optional and folded away ---------- */
  var form = document.querySelector("[data-composer]");
  if (!form) return;
  var status = form.querySelector(".form-status");
  var ticket = document.querySelector("[data-ticket]");
  var toggle = form.querySelector("[data-more-open]"), body = form.querySelector("[data-more-body]");
  var KEYS = ["service", "name", "phone", "need", "urgency", "reply"];
  var slug = "any";

  // Shown to the visitor as a reference. TODO: when the backend exists, use the id it returns instead.
  ticket.querySelector("[data-ref]").textContent = "MMD-" + String(Math.floor(1000 + Math.random() * 9000));

  function val(name) {
    var el = form.elements[name];
    if (!el) return "";
    if (el.length !== undefined && !el.tagName) {
      for (var i = 0; i < el.length; i++) if (el[i].checked) return el[i].dataset.label || el[i].value;
      return "";
    }
    return el.value.trim();
  }

  function paint() {
    KEYS.forEach(function (k) {
      var v = val(k), dd = ticket.querySelector('[data-t="' + k + '"]');
      dd.textContent = v || "—";
      dd.classList.toggle("is-set", !!v);
    });
    var div = val("service");
    ticket.querySelector("[data-t-route]").textContent = div && div !== "Not sure yet" ? "the " + div + " desk" : "the right desk";
  }

  function showNeeds() {
    form.querySelectorAll("[data-needs]").forEach(function (g) { g.hidden = g.dataset.needs !== slug; });
    form.querySelector("[data-need-hint]").hidden = slug !== "any";
  }

  toggle.addEventListener("click", function () {
    var open = body.hidden;
    body.hidden = !open;
    toggle.setAttribute("aria-expanded", String(open));
  });

  form.addEventListener("change", function (e) {
    if (e.target.name === "service") {
      slug = e.target.dataset.div;
      form.querySelectorAll('[name="need"]').forEach(function (r) { r.checked = false; });
      showNeeds();
    }
    paint();
  });
  form.addEventListener("input", paint);

  // main.js validates, shows the thank-you and resets the form. If it went through, stamp the ticket.
  form.addEventListener("submit", function () {
    var keep = ticket.querySelector(".ct-ticket-rows").innerHTML;
    setTimeout(function () {
      if (status.classList.contains("is-error")) return;
      ticket.querySelector(".ct-ticket-rows").innerHTML = keep;
      ticket.classList.add("is-sent");
      form.querySelector("[data-quick]").hidden = true;
      form.querySelector("[data-done]").hidden = false;
    }, 0);
  });

  showNeeds();
  paint();
})();
