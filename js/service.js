/* Service page samples: tabs, contents highlight, reading progress, plan buttons. */
(function () {
  "use strict";

  /* Tabs (How it works / Required documents) */
  document.querySelectorAll("[data-tabs]").forEach(function (box) {
    var tabs = Array.prototype.slice.call(box.querySelectorAll("[role=tab]"));
    var select = function (tab) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", on);
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
      });
    };
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { select(t); });
      t.addEventListener("keydown", function (e) {
        var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
        if (!d) return;
        var next = tabs[(i + d + tabs.length) % tabs.length];
        select(next);
        next.focus();
      });
    });
  });

  /* "On this page": highlight the section being read */
  var links = Array.prototype.slice.call(document.querySelectorAll(".toc a"));
  if (links.length && "IntersectionObserver" in window) {
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        links.forEach(function (a) {
          if (a.getAttribute("href") === "#" + en.target.id) a.setAttribute("aria-current", "true");
          else a.removeAttribute("aria-current");
        });
      });
    }, { rootMargin: "-25% 0px -65% 0px" });
    links.forEach(function (a) {
      var s = document.querySelector(a.getAttribute("href"));
      if (s) spy.observe(s);
    });
  }

  /* Contents drawer (layout C) closes after a pick */
  document.querySelectorAll(".c-contents a").forEach(function (a) {
    a.addEventListener("click", function (e) {
      var target = document.querySelector(a.getAttribute("href"));
      if (!target) return;
      e.preventDefault();
      a.closest("details").open = false;
      target.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
      history.replaceState(null, "", a.getAttribute("href"));
    });
  });

  /* Reading progress through the guide (layout C) */
  var bar = document.querySelector(".read-progress span");
  var guide = document.querySelector(".c-article");
  if (bar && guide) {
    var update = function () {
      var r = guide.getBoundingClientRect();
      var p = Math.min(1, Math.max(0, -r.top / Math.max(1, r.height - innerHeight)));
      bar.style.transform = "scaleX(" + p + ")";
    };
    addEventListener("scroll", update, { passive: true });
    update();
  }

  /* Eligibility check: three answers -> what applies */
  var check = document.querySelector("[data-gst-check]");
  var out = document.querySelector("[data-gst-result]");
  if (check && out) {
    var verdict = function (supply, turnover, reach) {
      var goods = supply !== "services";
      if (reach === "yes" && goods) return ["yes", "Yes, registration is compulsory.", "Selling goods to other states, or through an online marketplace, needs GST registration from the first sale, whatever your turnover."];
      if (turnover === "o40") return ["yes", "Yes, registration is compulsory.", "Your turnover is above the ₹40 lakh limit for goods and the ₹20 lakh limit for services. Apply within 30 days of crossing it."];
      if (turnover === "20-40" && supply !== "goods") return ["yes", "Yes, registration is compulsory.", "For services, the limit is ₹20 lakh a year, and your turnover is above it. Apply within 30 days of crossing it."];
      if (turnover === "20-40") return ["maybe", "Probably not yet, but check soon.", "For goods alone the general limit is ₹40 lakh, but a few states use a lower limit. We confirm Jharkhand's limit and when you will cross it."];
      if (reach === "yes") return ["maybe", "Not compulsory yet.", "Services across states under ₹20 lakh a year are exempt. Many businesses still register so that buyers can claim input tax credit."];
      return ["no", "Not compulsory yet.", "You are under the limit. You can still register voluntarily if your buyers want GST invoices or you want to claim input tax credit."];
    };
    /* Pages built from the service template carry their own questions and rules */
    var rulesEl = document.querySelector("[data-check-rules]");
    var cfg = rulesEl ? JSON.parse(rulesEl.textContent) : null;
    if (cfg) {
      var names = [];
      check.querySelectorAll("fieldset").forEach(function (fs) { var i = fs.querySelector("input"); if (i) names.push(i.name); });
      var answerLabel = function (n) { var i = check.querySelector("input[name=" + n + "]:checked"); return i ? i.nextElementSibling.textContent : ""; };
      check.addEventListener("change", function () {
        var ans = {};
        names.forEach(function (n) { ans[n] = check.elements[n].value; });
        if (names.some(function (n) { return !ans[n]; })) return;
        var rule = cfg.rules.filter(function (r) {
          return Object.keys(r.when).every(function (k) { return r.when[k].indexOf(ans[k]) > -1; });
        })[0];
        if (!rule) return;
        check.dataset.summary = rule.verdict + " (" + names.map(function (n) {
          return cfg.prefix[n] ? cfg.prefix[n] + ": " + answerLabel(n).toLowerCase() : answerLabel(n);
        }).join(", ") + ")";
        var yes = rule.result === "yes";
        out.className = "m-result is-" + rule.result;
        out.innerHTML = '<p class="m-result-verdict"></p><p></p><a class="btn ' + (yes ? "btn-green" : "btn-white") + '" href="#enquire"></a>';
        out.children[0].textContent = rule.verdict;
        out.children[1].textContent = rule.text;
        out.children[2].textContent = yes ? cfg.yes : cfg.other;
      });
    }
    if (!cfg) check.addEventListener("change", function () {
      var f = check.elements;
      var a = [f.supply.value, f.turnover.value, f.reach.value];
      if (a.indexOf("") > -1) return;
      var v = verdict(a[0], a[1], a[2]);
      var label = function (n) { var i = check.querySelector("input[name=" + n + "]:checked"); return i ? i.nextElementSibling.textContent : ""; };
      check.dataset.summary = v[1] + " (" + [label("supply"), label("turnover"), "other states or marketplaces: " + label("reach").toLowerCase()].join(", ") + ")";
      out.className = "m-result is-" + v[0];
      out.innerHTML = '<p class="m-result-verdict">' + v[1] + "</p><p>" + v[2] + "</p>" +
        '<a class="btn ' + (v[0] === "yes" ? "btn-green" : "btn-white") + '" href="#enquire">' + (v[0] === "yes" ? "Start registration" : "Get a free check") + "</a>";
    });
  }

  /* Documents by business type */
  var entity = document.querySelector("[data-entity-switch]");
  if (entity) {
    entity.addEventListener("change", function (e) {
      document.querySelectorAll("[data-entity]").forEach(function (ul) { ul.hidden = ul.dataset.entity !== e.target.value; });
    });
  }

  /* Video player for reels, the walkthrough and guide videos */
  var player = document.querySelector(".m-player");
  if (player && player.showModal) {
    document.addEventListener("click", function (e) {
      var b = e.target.closest("[data-play]");
      if (!b) return;
      player.classList.toggle("is-tall", b.dataset.shape === "tall");
      player.querySelector("#m-player-title").textContent = b.dataset.title + " · " + b.dataset.length;
      player.showModal();
    });
    player.querySelector("[data-player-close]").addEventListener("click", function () { player.close(); });
    player.addEventListener("click", function (e) { if (e.target === player) player.close(); });
  }

  /* ---------- v2: navigation, filters, apply drawer ---------- */
  var root = document.documentElement;
  var header = document.querySelector(".site-header");
  var setHdr = function () { if (header) document.body.style.setProperty("--hdr", header.offsetHeight + "px"); };
  setHdr();
  addEventListener("resize", setHdr);

  /* Which block and which guide chapter is being read */
  var spyLinks = Array.prototype.slice.call(document.querySelectorAll("[data-spy]"));
  var chapterLinks = Array.prototype.slice.call(document.querySelectorAll("[data-chapter]"));
  var blockIds = [];
  spyLinks.forEach(function (a) { if (blockIds.indexOf(a.dataset.spy) < 0) blockIds.push(a.dataset.spy); });
  var jumpTrack = document.querySelector(".m-jump-track");
  /* Phone section row: arrows that slide it, each shown only while there is more that way */
  if (jumpTrack) {
    var jumpNav = jumpTrack.parentNode;
    var jumpArrows = function () {
      var x = jumpTrack.scrollLeft;
      jumpNav.classList.toggle("has-prev", x > 4);
      jumpNav.classList.toggle("has-next", x < jumpTrack.scrollWidth - jumpTrack.clientWidth - 4);
    };
    [["prev", "Show earlier sections", "M12 4 6 10l6 6", -1], ["next", "Show more sections", "m8 4 6 6-6 6", 1]].forEach(function (d) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "m-jump-btn m-jump-" + d[0];
      b.setAttribute("aria-label", d[1]);
      b.innerHTML = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="' + d[2] + '"/></svg>';
      b.addEventListener("click", function () { jumpTrack.scrollBy({ left: d[3] * jumpTrack.clientWidth * 0.6, behavior: "smooth" }); });
      jumpNav.insertBefore(b, d[3] < 0 ? jumpTrack : null);
    });
    jumpTrack.addEventListener("scroll", jumpArrows, { passive: true });
    addEventListener("resize", jumpArrows);
    addEventListener("load", jumpArrows);
    jumpArrows();
  }
  var lastBlock = null, lastChapter = null, ticking = false;
  var rail = document.querySelector(".sn-rail");
  var pctEl = document.querySelector("[data-read-pct]");
  var mainEl = document.querySelector(".m-main");
  var spyUpdate = function () {
    ticking = false;
    var line = innerHeight * 0.3, block = null, chapter = null;
    blockIds.forEach(function (id) {
      var el = document.getElementById(id);
      if (el && el.getBoundingClientRect().top <= line) block = id;
    });
    document.querySelectorAll(".g-sec:not([hidden])").forEach(function (s) {
      if (s.getBoundingClientRect().top <= line) chapter = s.id;
    });
    if (block !== "guide") chapter = null;
    if (block !== lastBlock) {
      lastBlock = block;
      spyLinks.forEach(function (a) {
        if (a.dataset.spy === block) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
      });
      var guideLi = document.querySelector('.m-sidenav [data-spy="guide"]');
      if (guideLi) guideLi.parentNode.classList.toggle("is-open", block === "guide");
      var chip = jumpTrack && jumpTrack.querySelector('[data-spy="' + block + '"]');
      if (chip) jumpTrack.scrollTo({ left: chip.offsetLeft - 60, behavior: "smooth" });
      /* Progress rail: sections passed are filled, the line runs to the current one */
      if (rail) {
        var items = Array.prototype.slice.call(rail.children), idx = -1;
        items.forEach(function (li, n) { if (li.querySelector("[data-spy]").dataset.spy === block) idx = n; });
        items.forEach(function (li, n) { li.classList.toggle("is-done", n < idx); });
        /* On short screens the list scrolls: keep the current section in view */
        if (idx > -1 && rail.scrollHeight > rail.clientHeight + 2) {
          var cur = items[idx];
          rail.scrollTo({ top: Math.max(0, cur.offsetTop - rail.clientHeight / 2 + cur.offsetHeight / 2), behavior: "smooth" });
        }
        var cur = idx > -1 ? items[idx].querySelector("[data-spy]") : null;
        rail.style.setProperty("--fill", cur ? Math.max(0, cur.offsetTop + cur.offsetHeight / 2 - 16) + "px" : "0px");
      }
    }
    if (pctEl && mainEl) {
      var r = mainEl.getBoundingClientRect();
      var p = Math.round(Math.min(1, Math.max(0, (innerHeight * 0.3 - r.top) / r.height)) * 100);
      pctEl.textContent = p;
    }
    if (chapter !== lastChapter) {
      lastChapter = chapter;
      chapterLinks.forEach(function (a) {
        var on = a.dataset.chapter === chapter;
        if (on) {
          a.setAttribute("aria-current", "true");
          var list = a.closest(".sn-sub");
          if (list) list.scrollTop = a.offsetTop - list.clientHeight / 2;
        } else a.removeAttribute("aria-current");
      });
    }
  };
  if (spyLinks.length) {
    addEventListener("scroll", function () { if (!ticking) { ticking = true; setTimeout(spyUpdate, 60); } }, { passive: true });
    spyUpdate();
  }

  /* Watch-and-read filter */
  var grid = document.querySelector("[data-learn-grid]");
  var moreBtn = document.querySelector("[data-learn-more]");
  var setLearn = function (type) {
    document.querySelectorAll("[data-learn]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.learn === type)); });
    grid.querySelectorAll(".lc").forEach(function (c) { c.hidden = type !== "all" && c.dataset.type !== type; });
    grid.classList.toggle("show-all", type !== "all" || grid.dataset.expanded === "1");
    if (moreBtn) moreBtn.hidden = grid.classList.contains("show-all");
  };
  if (grid) {
    document.querySelectorAll("[data-learn]").forEach(function (b) { b.addEventListener("click", function () { setLearn(b.dataset.learn); }); });
    document.querySelectorAll("[data-learn-jump]").forEach(function (a) { a.addEventListener("click", function () { setLearn(a.dataset.learnJump); }); });
    if (moreBtn) moreBtn.addEventListener("click", function () { grid.dataset.expanded = "1"; setLearn("all"); });
  }

  /* Guide chapters that fold (improved layout): open one, all, or the ones a search finds */
  function openSec(sec, open) {
    var btn = sec.querySelector(".g-acc"), body = sec.querySelector(".g-body");
    if (!btn || !body) return;
    btn.setAttribute("aria-expanded", String(open));
    if (open) body.removeAttribute("hidden"); else body.setAttribute("hidden", "until-found");
  }
  document.querySelectorAll(".g-acc").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var sec = btn.closest(".g-sec");
      openSec(sec, btn.getAttribute("aria-expanded") !== "true");
      lastChapter = undefined;
      spyUpdate();
    });
  });
  /* Find-in-page (Ctrl+F) reaches folded text; open its chapter when found */
  document.querySelectorAll(".g-body").forEach(function (b) {
    b.addEventListener("beforematch", function () { openSec(b.closest(".g-sec"), true); });
  });
  var expandAll = document.querySelector("[data-guide-expand]");
  if (expandAll) expandAll.addEventListener("click", function () {
    var on = expandAll.getAttribute("aria-pressed") !== "true";
    expandAll.setAttribute("aria-pressed", String(on));
    expandAll.textContent = on ? "Close all chapters" : "Open all chapters";
    document.querySelectorAll(".g-sec.is-acc").forEach(function (sec) { openSec(sec, on); });
  });

  /* Guide: topic filter and search */
  var search = document.querySelector("[data-guide-search]");
  var count = document.querySelector("[data-guide-count]");
  var empty = document.querySelector("[data-guide-empty]");
  var topic = "all";
  var filterGuide = function () {
    var q = search ? search.value.trim().toLowerCase() : "";
    var secs = document.querySelectorAll(".g-sec[data-topic]"), shown = 0;
    secs.forEach(function (s) {
      var ok = (topic === "all" || s.dataset.topic === topic) && (!q || s.textContent.toLowerCase().indexOf(q) > -1);
      s.hidden = !ok;
      if (ok) shown++;
      if (ok && q) openSec(s, true);
      document.querySelectorAll('[data-chapter="' + s.id + '"], .c-toc a[href="#' + s.id + '"]').forEach(function (a) { a.classList.toggle("is-off", !ok); });
    });
    if (count) count.textContent = shown === secs.length ? "Showing all " + shown + " sections" : "Showing " + shown + " of " + secs.length + " sections";
    if (empty) empty.hidden = shown > 0;
    lastChapter = undefined;
    spyUpdate();
  };
  document.querySelectorAll("[data-topic-filter]").forEach(function (b) {
    b.addEventListener("click", function () {
      topic = b.dataset.topicFilter;
      document.querySelectorAll("[data-topic-filter]").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      filterGuide();
    });
  });
  if (search) search.addEventListener("input", filterGuide);
  /* A chapter link always shows its chapter, even if filtered out */
  document.addEventListener("click", function (e) {
    var a = e.target.closest('a[href^="#"]');
    if (!a) return;
    var t = document.querySelector(a.getAttribute("href"));
    if (t && t.classList.contains("g-sec")) openSec(t, true);
    if (t && t.classList.contains("g-sec") && t.hidden) {
      topic = "all";
      if (search) search.value = "";
      document.querySelectorAll("[data-topic-filter]").forEach(function (x) { x.setAttribute("aria-pressed", String(x.dataset.topicFilter === "all")); });
      filterGuide();
    }
  }, true);

  /* Apply drawer: every "Start" brings the form to the visitor */
  var drawer = document.querySelector(".m-apply");
  var formHome = document.querySelector("[data-form-home]");
  var theForm = formHome && formHome.querySelector("[data-contact-form]");
  if (drawer && drawer.showModal && theForm) {
    var slot = drawer.querySelector("[data-apply-slot]");
    var formTitle = theForm.querySelector(".svc-form-title");
    var defaultTitle = formTitle ? formTitle.textContent : "";
    var note = document.createElement("p");
    note.className = "m-check-note";
    document.addEventListener("click", function (e) {
      var a = e.target.closest('a[href="#enquire"]');
      if (!a || drawer.contains(a)) return;
      e.preventDefault();
      if (!a.dataset.package && formTitle) formTitle.textContent = defaultTitle;
      var summary = check && check.dataset.summary;
      if (summary) {
        note.textContent = "Your check: " + summary;
        var firstField = theForm.querySelector(".field");
        firstField.parentNode.insertBefore(note, firstField);
      } else if (note.parentNode) note.remove();
      slot.appendChild(theForm);
      drawer.showModal();
      setTimeout(function () { var n = theForm.elements.name; if (n) n.focus(); }, 60);
    });
    var closeDrawer = function () { drawer.close(); };
    drawer.querySelector("[data-apply-close]").addEventListener("click", closeDrawer);
    drawer.addEventListener("click", function (e) { if (e.target === drawer) closeDrawer(); });
    /* "close" also fires on Escape: put the form back where it lives */
    drawer.addEventListener("close", function () { if (theForm.parentNode !== formHome) formHome.appendChild(theForm); });
  }

  /* Hero checker that opens on demand (improved layout) */
  var checkOpen = document.querySelector("[data-check-open]");
  if (checkOpen) checkOpen.addEventListener("click", function () {
    var body = document.getElementById(checkOpen.getAttribute("aria-controls"));
    body.hidden = false;
    checkOpen.setAttribute("aria-expanded", "true");
    checkOpen.hidden = true;
    var first = body.querySelector("input");
    if (first) first.focus();
  });

  /* Two-step form (improved layout): name and phone first, then business details */
  var stepForm = document.querySelector("[data-steps]");
  if (stepForm) {
    var steps = stepForm.querySelectorAll("[data-step]");
    var label = stepForm.querySelector("[data-step-label]");
    var goStep = function (n) {
      steps.forEach(function (s) { s.hidden = s.dataset.step !== String(n); });
      stepForm.dataset.at = n;
      if (label) label.textContent = "Step " + n + " of 2";
    };
    goStep(1);
    stepForm.querySelector("[data-step-next]").addEventListener("click", function () {
      var ok = true;
      ["name", "phone"].forEach(function (n) {
        var input = stepForm.elements[n];
        var bad = !input.value.trim() || (n === "phone" && input.value.replace(/\D/g, "").length < 10);
        input.closest(".field").classList.toggle("has-error", bad);
        if (bad && ok) { input.focus(); ok = false; }
      });
      var status = stepForm.querySelector(".form-status");
      if (!ok) { status.textContent = "Please add your name and a valid phone number."; return; }
      status.textContent = "";
      goStep(2);
      var first = stepForm.querySelector("[data-step='2'] input");
      if (first) first.focus();
    });
    stepForm.querySelector("[data-step-back]").addEventListener("click", function () { goStep(1); stepForm.elements.name.focus(); });
    /* Enter in step 1 moves on instead of submitting */
    stepForm.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && stepForm.dataset.at === "1" && e.target.tagName === "INPUT") {
        e.preventDefault();
        stepForm.querySelector("[data-step-next]").click();
      }
    });
    /* After a successful send (main.js resets the form), show only the thanks */
    stepForm.addEventListener("submit", function () {
      setTimeout(function () {
        if (!stepForm.elements.name.value) { stepForm.dataset.done = "1"; steps.forEach(function (s) { s.hidden = true; }); if (label) label.textContent = "Sent"; }
      }, 0);
    });
    if (drawer) drawer.addEventListener("close", function () {
      if (stepForm.dataset.done) { delete stepForm.dataset.done; stepForm.querySelector(".form-status").textContent = ""; goStep(1); }
    });
  }

  /* Chat (improved layout): design preview with canned answers until a real assistant is connected */
  var chatOpen = document.querySelector("[data-chat-open]");
  var chatPanel = document.getElementById("chat-panel");
  if (chatOpen && chatPanel) {
    var chatLog = chatPanel.querySelector("[data-chat-log]");
    var chatInput = chatPanel.querySelector("#chat-input");
    var say = function (text, who) {
      var p = document.createElement("p");
      p.className = "chat-msg is-" + who;
      p.textContent = text;
      chatLog.appendChild(p);
      chatLog.scrollTop = chatLog.scrollHeight;
    };
    var setChat = function (open) {
      chatPanel.hidden = !open;
      chatOpen.setAttribute("aria-expanded", String(open));
      if (open) chatInput.focus(); else chatOpen.focus();
    };
    chatOpen.addEventListener("click", function () { setChat(true); });
    chatPanel.querySelector("[data-chat-close]").addEventListener("click", function () { setChat(false); });
    chatPanel.addEventListener("keydown", function (e) { if (e.key === "Escape") setChat(false); });
    chatPanel.querySelectorAll("[data-chat-q]").forEach(function (b) {
      b.addEventListener("click", function () {
        var a = chatPanel.querySelector('[data-chat-a="' + b.dataset.chatQ + '"]');
        say(b.textContent, "me");
        setTimeout(function () { say(a.innerHTML.replace(/&amp;/g, "&"), "bot"); }, 350);
        b.closest("li").remove();
      });
    });
    chatPanel.querySelector("[data-chat-form]").addEventListener("submit", function (e) {
      e.preventDefault();
      var q = chatInput.value.trim();
      if (!q) return;
      say(q, "me");
      chatInput.value = "";
      setTimeout(function () { say("This is a design preview, so I can't answer typed questions yet. Pick a question above, or WhatsApp us and a person will reply.", "bot"); }, 350);
    });
    /* Keep the chat out of the way while the apply drawer is open */
    if (drawer) drawer.addEventListener("close", function () { chatOpen.hidden = false; });
    document.addEventListener("click", function (e) { if (e.target.closest('a[href="#enquire"]') && drawer && drawer.open) { chatOpen.hidden = true; setChat(false); chatOpen.blur(); } });
  }

  /* Plan buttons: name the chosen plan in the form */
  var form = document.querySelector("[data-contact-form]");
  document.querySelectorAll("[data-package]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (!form) return;
      var title = form.querySelector(".svc-form-title");
      if (title) title.textContent = "Plan: " + btn.dataset.package;
      setTimeout(function () { var n = form.elements.name; if (n) n.focus({ preventScroll: true }); }, 450);
    });
  });
})();
