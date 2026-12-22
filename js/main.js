/* MMDAI static site: small, dependency-free interactions. */
(function () {
  "use strict";

  document.documentElement.classList.add("js");
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- Header: shrink on scroll + mobile menu ---------- */
  var header = document.querySelector(".site-header");
  var onScroll = function () {
    header.classList.toggle("is-scrolled", window.scrollY > 40);
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  var setMenu = function (open) {
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    nav.classList.toggle("is-open", open);
  };
  toggle.addEventListener("click", function () {
    setMenu(toggle.getAttribute("aria-expanded") !== "true");
  });
  nav.addEventListener("click", function (e) {
    if (e.target.closest("a")) setMenu(false);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") setMenu(false);
  });

  /* ---------- Hero: division slideshow ---------- */
  var slides = [
    {
      name: "Taxation",
      title: "Income Tax And GST Filing, Done Right And On Time",
      text: "ITR filing for salaried individuals, professionals and businesses, GST registration and monthly returns, and TDS compliance, prepared and filed by our tax team in Ranchi.",
      cta: "Explore Taxation",
      href: "#division-taxation",
      image: "assets/img/hero-image.webp"
    },
    {
      name: "Software and Web",
      title: "Websites And Software Built For How You Work",
      text: "Business websites, web applications and custom software, designed, built and maintained by our in-house development team.",
      cta: "Explore Software and Web",
      href: "#division-software",
      image: "assets/img/divisions/software-and-web.webp"
    },
    {
      name: "Coal Trading",
      title: "Reliable Industrial Coal Supply From Jharkhand",
      text: "Coal sourcing for plants and manufacturers, with quality checks and dispatch coordinated by our trading team.",
      cta: "Explore Coal Trading",
      href: "#division-coal",
      image: "assets/img/divisions/coal-trading.webp"
    },
    {
      name: "Business Consulting",
      title: "Register Your Business And Get Ready To Operate",
      text: "Company incorporation, registrations and licences, and the compliance work that keeps a new business on track.",
      cta: "Explore Business Consulting",
      href: "#division-consulting",
      image: "assets/img/divisions/business-consulting.webp"
    },
    {
      name: "Financial Services",
      title: "Plan Your Finances Around Your Goals",
      text: "Mutual funds, PMS and AIF guidance, and financial planning that starts with understanding your goals and risk appetite.",
      cta: "Explore Financial Services",
      href: "#division-financial",
      image: "assets/img/divisions/financial-services.webp"
    },
    {
      name: "Broking",
      title: "Open Your Demat And Trading Account",
      text: "As an authorised partner of Bajaj Broking, we help you choose an account, prepare documents and complete the application.",
      cta: "Explore Broking",
      href: "#broking",
      image: "assets/img/divisions/broking.webp"
    }
  ];

  var hero = document.querySelector(".hero");
  if (hero) {
    var media = hero.querySelector(".hero-media");
    var copy = hero.querySelector(".hero-copy");
    var tabs = Array.prototype.slice.call(hero.querySelectorAll("[data-slide]"));
    var field = function (k) { return hero.querySelector('[data-hero="' + k + '"]'); };
    var pad = function (n) { return (n < 10 ? "0" : "") + n; };
    var current = 0;
    var timer = null;
    var DELAY = 7000;

    // Build one background image per slide (first one is already in the markup).
    var bgs = [media.querySelector(".hero-bg")];
    slides.slice(1).forEach(function (s, i) {
      var img = document.createElement("img");
      img.className = "hero-bg";
      img.alt = "";
      img.loading = "lazy";
      img.decoding = "async";
      img.src = s.image;
      img.setAttribute("data-slide-bg", String(i + 1));
      media.appendChild(img);
      bgs.push(img);
    });

    var show = function (index) {
      index = (index + slides.length) % slides.length;
      if (index === current) return;
      var s = slides[index];
      bgs[current].classList.remove("is-active");
      bgs[index].classList.add("is-active");
      tabs.forEach(function (t, i) { t.setAttribute("aria-selected", String(i === index)); });
      // On narrow screens the tab strip scrolls sideways: keep the active tab visible.
      var strip = tabs[index].closest(".hero-tabs");
      if (strip.scrollWidth > strip.clientWidth) {
        var li = tabs[index].parentElement;
        strip.scrollTo({ left: li.offsetLeft - strip.offsetLeft - 8, behavior: reduceMotion ? "auto" : "smooth" });
      }

      copy.classList.add("is-changing");
      setTimeout(function () {
        field("kicker").textContent = pad(index + 1) + " · " + s.name;
        field("title").textContent = s.title;
        field("text").textContent = s.text;
        field("cta-label").textContent = s.cta;
        field("cta").setAttribute("href", s.href);
        field("count").textContent = pad(index + 1) + "/" + pad(slides.length);
        copy.classList.remove("is-changing");
      }, reduceMotion ? 0 : 280);
      current = index;
    };

    // Autoplay on every screen size. Pausing only happens while a real mouse
    // hovers or the keyboard is inside the hero, so taps never stop it.
    var canHover = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
    // The green line under the header fills while a slide shows, and starts again when the next one comes in.
    var bar = reduceMotion ? null : document.querySelector(".site-header");
    if (bar) { bar.classList.add("hero-progress"); bar.style.setProperty("--hero-delay", DELAY + "ms"); }
    var pause = function () { clearInterval(timer); if (bar) bar.classList.add("is-paused"); };
    var restart = function () {
      clearInterval(timer);
      timer = setInterval(function () { show(current + 1); runBar(); }, DELAY);
      runBar();
    };
    var runBar = function () {
      if (!bar) return;
      bar.classList.remove("is-running", "is-paused");
      void bar.offsetWidth;
      bar.classList.add("is-running");
    };

    tabs.forEach(function (t) {
      t.addEventListener("click", function () { show(Number(t.dataset.slide)); restart(); });
    });
    hero.querySelector("[data-hero-prev]").addEventListener("click", function () { show(current - 1); restart(); });
    hero.querySelector("[data-hero-next]").addEventListener("click", function () { show(current + 1); restart(); });
    hero.addEventListener("keydown", function (e) {
      if (!e.target.closest("[role=tab]")) return;
      if (e.key === "ArrowRight") { show(current + 1); tabs[current].focus(); restart(); }
      if (e.key === "ArrowLeft") { show(current - 1); tabs[current].focus(); restart(); }
    });
    if (canHover) {
      hero.addEventListener("mouseenter", pause);
      hero.addEventListener("mouseleave", restart);
    }
    hero.addEventListener("focusin", function (e) {
      if (e.target.matches(":focus-visible")) pause();
    });
    hero.addEventListener("focusout", function (e) {
      if (!hero.contains(e.relatedTarget)) restart();
    });
    restart();
  }

  /* ---------- Accordion (one open at a time) ---------- */
  var accordion = document.querySelector("[data-accordion]");
  var openItem = function (item, open) {
    var btn = item.querySelector(".acc-trigger");
    var panel = item.querySelector(".acc-panel");
    btn.setAttribute("aria-expanded", String(open));
    item.classList.toggle("is-open", open);
    if (open) {
      panel.hidden = false;
      if (!reduceMotion && panel.animate) {
        panel.animate([{ height: "0px", opacity: 0 }, { height: panel.scrollHeight + "px", opacity: 1 }], { duration: 380, easing: "cubic-bezier(.2,.7,.2,1)" });
      }
    } else {
      panel.hidden = true;
    }
  };
  if (accordion) {
    accordion.addEventListener("click", function (e) {
      var btn = e.target.closest(".acc-trigger");
      if (!btn) return;
      var item = btn.closest(".acc-item");
      var willOpen = btn.getAttribute("aria-expanded") !== "true";
      accordion.querySelectorAll(".acc-item.is-open").forEach(function (other) {
        if (other !== item) openItem(other, false);
      });
      openItem(item, willOpen);
    });
  }

  // Links to #division-* open that division in the accordion.
  document.addEventListener("click", function (e) {
    var a = e.target.closest('a[href^="#division-"]');
    if (!a || !accordion) return;
    var item = document.querySelector(a.getAttribute("href"));
    if (item && !item.classList.contains("is-open")) {
      accordion.querySelectorAll(".acc-item.is-open").forEach(function (o) { openItem(o, false); });
      openItem(item, true);
    }
  });

  /* ---------- Service buttons preselect the contact form ---------- */
  var serviceSelect = document.getElementById("cf-service");
  document.addEventListener("click", function (e) {
    var el = e.target.closest("[data-service]");
    if (el && serviceSelect) serviceSelect.value = el.dataset.service;
  });

  /* ---------- Instagram reels: gentle auto-scroll with pause ---------- */
  var reels = document.querySelector("[data-reels]");
  var reelToggle = document.querySelector("[data-reels-toggle]");
  if (reels && reelToggle) {
    var paused = reduceMotion;
    var reelTimer = null;
    var step = function () {
      var card = reels.querySelector(".reel");
      var by = card ? card.getBoundingClientRect().width + 16 : 300;
      var atEnd = reels.scrollLeft + reels.clientWidth >= reels.scrollWidth - 4;
      reels.scrollTo({ left: atEnd ? 0 : reels.scrollLeft + by, behavior: "smooth" });
    };
    var sync = function () {
      clearInterval(reelTimer);
      if (!paused) reelTimer = setInterval(step, 3500);
      reelToggle.textContent = paused ? "Play reel preview" : "Pause reel preview";
      reelToggle.setAttribute("aria-pressed", String(paused));
    };
    reelToggle.addEventListener("click", function () { paused = !paused; sync(); });
    reels.addEventListener("mouseenter", function () { clearInterval(reelTimer); });
    reels.addEventListener("mouseleave", sync);
    sync();
  }

  /* ---------- Reviews: one-at-a-time slider on small screens ---------- */
  var track = document.querySelector(".testimonials");
  var dotsWrap = document.querySelector(".t-dots");
  if (track && dotsWrap) {
    var cards = Array.prototype.slice.call(track.querySelectorAll(".t-card"));
    var active = 0;
    var tTimer = null;
    var dots = cards.map(function (_, i) {
      var d = document.createElement("button");
      d.type = "button";
      d.setAttribute("aria-label", "Show review " + (i + 1));
      d.addEventListener("click", function () { goTo(i); restartReviews(); });
      dotsWrap.appendChild(d);
      return d;
    });
    var isSlider = function () { return track.scrollWidth > track.clientWidth + 4; };
    var mark = function (i) {
      active = i;
      dots.forEach(function (d, k) { d.setAttribute("aria-current", String(k === i)); });
    };
    var goTo = function (i) {
      i = (i + cards.length) % cards.length;
      track.scrollTo({ left: cards[i].offsetLeft - track.offsetLeft, behavior: reduceMotion ? "auto" : "smooth" });
      mark(i);
    };
    var restartReviews = function () {
      clearInterval(tTimer);
      if (!reduceMotion && isSlider()) tTimer = setInterval(function () { goTo(active + 1); }, 5000);
    };
    var scrollIdle = null;
    track.addEventListener("scroll", function () {
      clearTimeout(scrollIdle);
      scrollIdle = setTimeout(function () {
        var w = cards[0].getBoundingClientRect().width + 16;
        mark(Math.round(track.scrollLeft / w));
      }, 80);
    }, { passive: true });
    track.addEventListener("touchstart", function () { clearInterval(tTimer); }, { passive: true });
    track.addEventListener("touchend", restartReviews, { passive: true });
    window.addEventListener("resize", restartReviews);
    mark(0);
    restartReviews();
  }

  /* ---------- Contact form ---------- */
  // TODO: wire to the consultation endpoint (functions/api/consultation.js in the
  // current site) when the backend is decided. For now it validates and confirms.
  var form = document.querySelector("[data-contact-form]");
  if (form) {
    var status = form.querySelector(".form-status");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var ok = true;
      ["name", "phone"].forEach(function (n) {
        var input = form.elements[n];
        var bad = !input.value.trim() || (n === "phone" && input.value.replace(/\D/g, "").length < 10);
        input.closest(".field").classList.toggle("has-error", bad);
        if (bad && ok) { input.focus(); ok = false; }
      });
      var email = form.elements.email;
      if (ok && email.value && !email.checkValidity()) {
        email.closest(".field").classList.add("has-error");
        email.focus();
        ok = false;
      }
      status.classList.toggle("is-error", !ok);
      if (!ok) {
        status.textContent = "Please add your name and a valid phone number.";
        return;
      }
      status.textContent = "Thanks, " + form.elements.name.value.trim().split(" ")[0] + ". The right team will reach out shortly.";
      form.reset();
    });
    form.addEventListener("input", function (e) {
      var f = e.target.closest(".field");
      if (f) f.classList.remove("has-error");
    });
  }

  /* ---------- Active nav link ---------- */
  var navLinks = Array.prototype.slice.call(document.querySelectorAll('.site-nav ul a[href^="#"]'));
  if ("IntersectionObserver" in window) {
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        navLinks.forEach(function (l) {
          l.toggleAttribute("aria-current", l.getAttribute("href") === "#" + en.target.id);
          if (l.hasAttribute("aria-current")) l.setAttribute("aria-current", "true");
        });
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    navLinks.forEach(function (l) {
      var s = document.querySelector(l.getAttribute("href"));
      if (s) spy.observe(s);
    });

    /* ---------- Scroll reveal ---------- */
    if (!reduceMotion) {
      var revealTargets = document.querySelectorAll(
        ".trusted, .statement, .intro-card, .know-more, .what-we-do, .partner-panel, #broking .h1, .mission-card, .why-content, .t-card, .press-card, .insta-copy, .reels-wrap, .contact, .section-head"
      );
      var rev = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          // Reveal on entry, and also anything already scrolled past (e.g. after an anchor jump).
          if (en.isIntersecting || en.boundingClientRect.top < 0) { en.target.classList.add("is-visible"); rev.unobserve(en.target); }
        });
      }, { rootMargin: "0px 0px -8% 0px" });
      revealTargets.forEach(function (el, i) {
        el.classList.add("reveal");
        if (el.classList.contains("t-card")) el.style.transitionDelay = (i % 3) * 90 + "ms";
        rev.observe(el);
      });
    }
  }

  /* ---------- Footer year ---------- */
  var year = document.querySelector("[data-year]");
  if (year) year.textContent = new Date().getFullYear();
})();
