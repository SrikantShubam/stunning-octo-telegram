/* MMDAI chat widget: the bottom-right assistant button, with WhatsApp, quick FAQs and services.
   Four designs for review (variant 1-4). Everything it shows comes from CONFIG, so the later
   build can feed it from the CMS and swap the canned replies for the AI agent (see reply()).

   MMDAIChat.mount(el, { variant: 1, open: true, root: "../" })   root = path to the site root */
(function () {
  var WA_NUMBER = "916204958442";
  var CONFIG = {
    name: "MMDAI assistant",
    status: "Or talk to a person on WhatsApp",
    hello: "Hi, I'm the MMDAI assistant. Ask about any service, or pick one below.",
    faqs: [
      { q: "What does MMDAI do?", a: "MMDAI has six divisions: taxation, business consulting, software and web, coal trading, financial services and broking. One team handles them from our office in Ranchi, for clients across India.", k: "what do services divisions about" },
      { q: "Where is your office?", a: "202, Sulakshana by Maurya Homes, Argora-Kathal More Road, Ranchi 835303, Jharkhand. Call or WhatsApp +91 62049 58442.", k: "office address location ranchi visit where" },
      { q: "How do I open a demat account?", a: "MMDAI is an authorised person of Bajaj Broking (NSE registration AP3054006333). We help you open the account with Bajaj Broking, and they hold it. Keep your PAN, Aadhaar and bank details ready.", k: "demat trading account open broking bajaj" },
      { q: "Can you file my income tax return?", a: "Yes. Our tax team prepares and files ITRs for salaried people, professionals and businesses, and handles GST and TDS too.", k: "itr income tax return file filing gst tds" },
      { q: "Do you supply coal outside Jharkhand?", a: "It depends on the grade, quantity and route. Send us your grade, quantity and location on WhatsApp and we will tell you what we can do.", k: "coal supply outside state delivery" },
      { q: "What are your fees?", a: "Each service page shows its plans and fees. For a quote for your case, send us a WhatsApp message.", k: "fee fees price cost charges how much" }
    ],
    services: [
      { name: "Taxation", href: "services/taxation.html", ico: '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6M9 16h3"/>' },
      { name: "Business Consulting", href: "services/business-consulting.html", ico: '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2M3 13h18"/>' },
      { name: "Software and Web", href: "services/software-web.html", ico: '<path d="m8 8-4 4 4 4M16 8l4 4-4 4M13.5 5l-3 14"/>' },
      { name: "Coal Trading", href: "services/coal-trading.html", ico: '<path d="M3 17h18l-2-6H5z"/><path d="M8 11l2-4 3 2 2-3 2 5"/><circle cx="7" cy="19.5" r="1.5"/><circle cx="17" cy="19.5" r="1.5"/>' },
      { name: "Financial Services", href: "services/financial-services.html", ico: '<path d="M3 20h18"/><path d="m4 15 5-5 4 3 7-7"/><path d="M15 6h5v5"/>' },
      { name: "Broking", href: "services/broking.html", ico: '<path d="M7 3v18M17 3v18"/><rect x="5" y="7" width="4" height="8" rx="1"/><rect x="15" y="9" width="4" height="6" rx="1"/>' }
    ]
  };

  var ICON = {
    chat: '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 10h8M8 13h5"/>',
    wa: '<path d="M4 20l1.3-4A8 8 0 1 1 8 18.7z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5l1-1.5-2-1-1 .8a4 4 0 0 1-2-2l.8-1-1-2z"/>',
    close: '<path d="M6 6l12 12M18 6 6 18"/>',
    send: '<path d="M4 12 20 4l-6 16-3-7z"/>',
    back: '<path d="m15 6-6 6 6 6"/>',
    faq: '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .8-1 1.5v.7M12 17v.01"/>',
    grid: '<rect x="4" y="4" width="7" height="7" rx="2"/><rect x="13" y="4" width="7" height="7" rx="2"/><rect x="4" y="13" width="7" height="7" rx="2"/><rect x="13" y="13" width="7" height="7" rx="2"/>',
    arrow: '<path d="M7 17 17 7M9 7h8v8"/>',
    call: '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a1 1 0 0 1-1 1A16 16 0 0 1 4 5a1 1 0 0 1 1-1z"/>'
  };
  var svg = function (k, cls) { return '<svg class="' + (cls || "cw-i") + '" viewBox="0 0 24 24" aria-hidden="true">' + (ICON[k] || k) + "</svg>"; };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var wa = function (text) { return "https://wa.me/" + WA_NUMBER + "?text=" + encodeURIComponent(text || "Hi MMDAI, I have a question."); };

  /* The reply for a typed question. For now: the closest FAQ, else a hand-off to WhatsApp.
     The AI agent replaces this function later (same input, returns a promise of { text, wa }). */
  function reply(q) {
    var words = q.toLowerCase().split(/\W+/).filter(function (w) { return w.length > 2; });
    var best = null, score = 0;
    CONFIG.faqs.forEach(function (f) {
      var hay = (f.q + " " + f.k).toLowerCase();
      var s = words.filter(function (w) { return hay.indexOf(w) > -1; }).length;
      if (s > score) { score = s; best = f; }
    });
    return Promise.resolve(best
      ? { text: best.a, wa: q }
      : { text: "I can't answer that one yet. Ask a person on our team on WhatsApp.", wa: q });
  }

  function mount(host, opts) {
    opts = opts || {};
    var v = opts.variant || 1, root = opts.root || "";
    var el = document.createElement("div");
    el.className = "cw cw-v" + v;
    var faqs = CONFIG.faqs.map(function (f, i) {
      return '<li><button type="button" class="cw-faq" data-q="' + i + '">' + esc(f.q) + svg("arrow", "cw-i cw-go") + "</button></li>";
    }).join("");
    var services = CONFIG.services.map(function (s) {
      return '<li><a class="cw-svc" href="' + root + s.href + '">' + svg(s.ico) + "<span>" + esc(s.name) + "</span></a></li>";
    }).join("");
    var waBtn = '<a class="cw-wa" href="' + wa() + '" target="_blank" rel="noopener">' + svg("wa") + "<span>Chat on WhatsApp</span></a>";

    var head = '<header class="cw-head">' +
      '<button type="button" class="cw-back" data-view="home" aria-label="Back">' + svg("back") + "</button>" +
      '<span class="cw-avatar"><img src="' + root + 'assets/img/mmdai-footer-mark.png" alt=""></span>' +
      '<div class="cw-who"><strong>' + esc(CONFIG.name) + '</strong><span><i class="cw-dot"></i>' + esc(CONFIG.status) + "</span></div>" +
      '<button type="button" class="cw-x" data-close aria-label="Close">' + svg("close") + "</button></header>";
    var tabs = '<nav class="cw-tabs" aria-label="Assistant sections">' +
      '<button type="button" data-view="chat">' + svg("chat") + "Chat</button>" +
      '<button type="button" data-view="faqs">' + svg("faq") + "FAQs</button>" +
      '<button type="button" data-view="services">' + svg("grid") + "Services</button></nav>";
    var home = '<section class="cw-view cw-home" data-v="home">' +
      '<p class="cw-hello">' + esc(CONFIG.hello) + "</p>" +
      '<div class="cw-actions">' +
        '<button type="button" class="cw-act" data-view="chat">' + svg("chat") + "<span><strong>Ask a question</strong><em>Get an answer here</em></span></button>" +
        '<a class="cw-act cw-act-wa" href="' + wa() + '" target="_blank" rel="noopener">' + svg("wa") + "<span><strong>WhatsApp us</strong><em>Talk to a person</em></span></a>" +
        '<button type="button" class="cw-act" data-view="faqs">' + svg("faq") + "<span><strong>Common questions</strong><em>Quick answers</em></span></button>" +
        '<button type="button" class="cw-act" data-view="services">' + svg("grid") + "<span><strong>Our services</strong><em>Six divisions</em></span></button>" +
      "</div>" +
      '<p class="cw-label">Popular questions</p><ul class="cw-faqs cw-faqs-top">' + CONFIG.faqs.slice(0, 3).map(function (f, i) {
        return '<li><button type="button" class="cw-faq" data-q="' + i + '">' + esc(f.q) + svg("arrow", "cw-i cw-go") + "</button></li>";
      }).join("") + "</ul></section>";
    var chat = '<section class="cw-view cw-chat" data-v="chat"><div class="cw-log" aria-live="polite">' +
      '<p class="cw-msg is-bot">' + esc(CONFIG.hello) + "</p>" +
      '<ul class="cw-chips">' + CONFIG.faqs.slice(0, 4).map(function (f, i) {
        return '<li><button type="button" data-ask="' + i + '">' + esc(f.q) + "</button></li>";
      }).join("") + "</ul></div>" +
      '<form class="cw-form"><label class="cw-sr" for="cw-in-' + v + '">Your question</label>' +
      '<input id="cw-in-' + v + '" autocomplete="off" placeholder="Type your question">' +
      '<button type="submit" aria-label="Send">' + svg("send") + "</button></form></section>";
    var faqView = '<section class="cw-view" data-v="faqs"><p class="cw-label">Common questions</p><ul class="cw-faqs">' + faqs + "</ul></section>";
    var svcView = '<section class="cw-view" data-v="services"><p class="cw-label">Our services</p><ul class="cw-svcs">' + services + "</ul></section>";
    var panel = '<div class="cw-panel" role="dialog" aria-label="' + esc(CONFIG.name) + '" hidden>' + head + (v === 3 ? tabs : "") +
      '<div class="cw-body">' + home + chat + faqView + svcView + "</div>" +
      '<footer class="cw-foot">' + waBtn + '<a class="cw-call" href="tel:+916204958442" aria-label="Call MMDAI">' + svg("call") + "</a></footer></div>";

    var launcher;
    if (v === 2) launcher = '<button type="button" class="cw-launch" data-toggle aria-expanded="false"><span class="cw-avatar"><img src="' + root + 'assets/img/mmdai-footer-mark.png" alt=""></span><span class="cw-pill"><strong>Need help?</strong><em>Ask MMDAI</em></span>' + svg("close", "cw-i cw-shut") + "</button>";
    else if (v === 4) launcher = '<div class="cw-dial" hidden>' +
      '<a class="cw-dial-item cw-dial-wa" href="' + wa() + '" target="_blank" rel="noopener"><span>WhatsApp us</span>' + svg("wa") + "</a>" +
      '<button type="button" class="cw-dial-item" data-open-view="faqs"><span>Common questions</span>' + svg("faq") + "</button>" +
      '<button type="button" class="cw-dial-item" data-open-view="services"><span>Our services</span>' + svg("grid") + "</button>" +
      '<button type="button" class="cw-dial-item" data-open-view="chat"><span>Ask a question</span>' + svg("chat") + "</button></div>" +
      '<button type="button" class="cw-launch" data-dial aria-expanded="false" aria-label="Help options">' + svg("chat", "cw-i cw-open") + svg("close", "cw-i cw-shut") + "</button>";
    else launcher = (v === 1 ? '<a class="cw-mini-wa" href="' + wa() + '" target="_blank" rel="noopener" aria-label="WhatsApp MMDAI">' + svg("wa") + "</a>" : "") +
      '<button type="button" class="cw-launch" data-toggle aria-expanded="false" aria-label="Open the MMDAI assistant">' + svg("chat", "cw-i cw-open") + svg("close", "cw-i cw-shut") + (v === 3 ? "<span>Ask MMDAI</span>" : "") + "</button>" +
      (v === 1 ? '<p class="cw-teaser">Questions? Ask us.</p>' : "");
    el.innerHTML = panel + launcher;
    host.appendChild(el);

    var $ = function (s) { return el.querySelector(s); };
    var p = $(".cw-panel"), log = $(".cw-log"), input = $(".cw-form input");
    var show = function (view) {
      el.querySelectorAll(".cw-view").forEach(function (s) { s.hidden = s.getAttribute("data-v") !== view; });
      el.querySelectorAll(".cw-tabs [data-view]").forEach(function (t) { t.setAttribute("aria-current", String(t.getAttribute("data-view") === view)); });
      el.setAttribute("data-view", view);
      if (view === "chat") setTimeout(function () { input.focus({ preventScroll: true }); }, 50);
    };
    var setOpen = function (on, view) {
      p.hidden = !on;
      el.classList.toggle("is-open", on);
      el.querySelectorAll("[data-toggle],[data-dial]").forEach(function (b) { b.setAttribute("aria-expanded", String(on)); });
      var dial = $(".cw-dial"); if (dial && on) dial.hidden = true;
      if (on) show(view || (v === 3 ? "chat" : "home"));
    };
    var say = function (text, who, waText) {
      var m = document.createElement("div");
      m.className = "cw-msg is-" + who;
      m.textContent = text;
      if (waText) {
        var a = document.createElement("a");
        a.className = "cw-msg-wa"; a.href = wa(waText); a.target = "_blank"; a.rel = "noopener";
        a.innerHTML = svg("wa") + "<span>Ask a person on WhatsApp</span>";
        m.appendChild(a);
      }
      log.appendChild(m);
      log.scrollTop = log.scrollHeight;
    };
    var ask = function (q) {
      say(q, "me");
      var typing = document.createElement("div"); typing.className = "cw-msg is-bot is-typing"; typing.innerHTML = "<i></i><i></i><i></i>";
      log.appendChild(typing); log.scrollTop = log.scrollHeight;
      reply(q).then(function (r) { setTimeout(function () { typing.remove(); say(r.text, "bot", r.wa); }, 500); });
    };

    el.addEventListener("click", function (e) {
      var t = e.target.closest("button, a"); if (!t || !el.contains(t)) return;
      if (t.hasAttribute("data-toggle")) setOpen(p.hidden);
      else if (t.hasAttribute("data-dial")) {
        var dial = $(".cw-dial");
        if (!p.hidden) { setOpen(false); return; }
        dial.hidden = !dial.hidden; el.classList.toggle("is-dial", !dial.hidden);
        t.setAttribute("aria-expanded", String(!dial.hidden));
      }
      else if (t.hasAttribute("data-open-view")) { el.classList.remove("is-dial"); setOpen(true, t.getAttribute("data-open-view")); }
      else if (t.hasAttribute("data-close")) { setOpen(false); el.classList.remove("is-dial"); }
      else if (t.hasAttribute("data-view")) show(t.getAttribute("data-view"));
      else if (t.hasAttribute("data-q")) { show("chat"); ask(CONFIG.faqs[+t.getAttribute("data-q")].q); }
      else if (t.hasAttribute("data-ask")) { t.closest(".cw-chips").remove(); ask(CONFIG.faqs[+t.getAttribute("data-ask")].q); }
    });
    $(".cw-form").addEventListener("submit", function (e) {
      e.preventDefault();
      var q = input.value.trim(); if (!q) return;
      input.value = ""; var chips = $(".cw-chips"); if (chips) chips.remove();
      ask(q);
    });
    el.addEventListener("keydown", function (e) { if (e.key === "Escape" && !p.hidden) setOpen(false); });

    if (opts.open) setOpen(true, opts.view);
    if (opts.dial && v === 4) { $(".cw-dial").hidden = false; el.classList.add("is-dial"); }
    if (opts.ask) { setOpen(true, "chat"); ask(opts.ask); }
    return el;
  }

  window.MMDAIChat = { mount: mount, config: CONFIG };

  /* On the site, the script tag carries data-cw-variant and data-root, and the widget mounts itself. */
  var tag = document.currentScript;
  if (tag && tag.hasAttribute("data-cw-variant")) {
    mount(document.body, { variant: +tag.getAttribute("data-cw-variant"), root: tag.getAttribute("data-root") || "" });
  }
})();
