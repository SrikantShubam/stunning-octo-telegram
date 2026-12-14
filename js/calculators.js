/* Tax calculators: income tax (new vs old regime, FY 2025-26) and GST.
   Estimates only. Rules:
   - New regime slabs: 0-4L nil, 4-8L 5%, 8-12L 10%, 12-16L 15%, 16-20L 20%, 20-24L 25%, above 24L 30%.
     Standard deduction 75,000 for salary. Rebate makes tax nil up to 12L taxable, with marginal relief just above.
   - Old regime slabs: 0-2.5L nil (3L at 60-79, 5L at 80+), up to 5L 5%, 5-10L 20%, above 10L 30%.
     Standard deduction 50,000 for salary. Rebate up to 12,500 when taxable income is 5L or less.
   - Surcharge: 10% above 50L, 15% above 1Cr, 25% above 2Cr, 37% above 5Cr (old regime only; new regime caps at 25%).
     Marginal relief on surcharge is not applied.
   - Health and education cess 4% on tax plus surcharge. */
(function () {
  "use strict";
  var inr = function (n) { return "₹" + Math.round(n).toLocaleString("en-IN"); };
  var num = function (el) { var v = parseFloat(String(el.value).replace(/[^0-9.]/g, "")); return isFinite(v) && v > 0 ? v : 0; };

  function slabs(income, bands) {
    var tax = 0, prev = 0;
    for (var i = 0; i < bands.length; i++) {
      var top = bands[i][0], rate = bands[i][1];
      if (income > prev) tax += (Math.min(income, top) - prev) * rate;
      prev = top;
    }
    return tax;
  }

  function surcharge(taxable, tax, isNew) {
    var r = 0;
    if (taxable > 50000000 && !isNew) r = 0.37;
    else if (taxable > 20000000) r = 0.25;
    else if (taxable > 10000000) r = 0.15;
    else if (taxable > 5000000) r = 0.10;
    return tax * r;
  }

  function newRegime(gross, salaried) {
    var taxable = Math.max(0, gross - (salaried ? 75000 : 0));
    var tax = slabs(taxable, [[400000, 0], [800000, 0.05], [1200000, 0.10], [1600000, 0.15], [2000000, 0.20], [2400000, 0.25], [Infinity, 0.30]]);
    if (taxable <= 1200000) tax = 0;
    else tax = Math.min(tax, taxable - 1200000); /* marginal relief on the rebate */
    tax += surcharge(taxable, tax, true);
    return { taxable: taxable, tax: tax * 1.04 };
  }

  function oldRegime(gross, salaried, deductions, age) {
    var taxable = Math.max(0, gross - (salaried ? 50000 : 0) - deductions);
    var basic = age === "80" ? 500000 : age === "60" ? 300000 : 250000;
    var bands = [[basic, 0]];
    if (basic < 500000) bands.push([500000, 0.05]);
    bands.push([1000000, 0.20], [Infinity, 0.30]);
    var tax = slabs(taxable, bands);
    if (taxable <= 500000) tax = Math.max(0, tax - 12500);
    tax += surcharge(taxable, tax, false);
    return { taxable: taxable, tax: tax * 1.04 };
  }

  /* ---------- income tax ---------- */
  var it = document.querySelector("[data-calc-it]");
  if (it) {
    var f = function (n) { return it.querySelector('[name="' + n + '"]'); };
    var out = it.querySelector("[data-calc-it-out]") || it;
    var run = function () {
      var gross = num(f("income"));
      var salaried = f("salaried").checked;
      var ded = num(f("deductions"));
      var age = it.querySelector('[name="age"]:checked').value;
      var n = newRegime(gross, salaried), o = oldRegime(gross, salaried, ded, age);
      var diff = Math.abs(n.tax - o.tax);
      var verdict = !gross ? "Enter your yearly income to compare."
        : diff < 1 ? "Both regimes give the same tax."
        : (n.tax < o.tax ? "The new regime saves you " : "The old regime saves you ") + inr(diff) + " a year.";
      out.querySelector("[data-new]").textContent = inr(n.tax);
      out.querySelector("[data-new-taxable]").textContent = "Taxable income " + inr(n.taxable);
      out.querySelector("[data-old]").textContent = inr(o.tax);
      out.querySelector("[data-old-taxable]").textContent = "Taxable income " + inr(o.taxable);
      out.querySelector("[data-verdict]").textContent = verdict;
      out.querySelectorAll(".calc-col").forEach(function (c) { c.classList.remove("is-best"); });
      if (gross && diff >= 1) out.querySelector(n.tax < o.tax ? "[data-col-new]" : "[data-col-old]").classList.add("is-best");
    };
    it.addEventListener("input", run);
    it.addEventListener("change", run);
    run();
  }

  /* ---------- GST ---------- */
  var g = document.querySelector("[data-calc-gst]");
  if (g) {
    var q = function (n) { return g.querySelector('[name="' + n + '"]'); };
    var gout = g.querySelector("[data-calc-gst-out]") || g;
    var grun = function () {
      var amt = num(q("amount"));
      var rate = parseFloat(g.querySelector('[name="rate"]:checked').value) / 100;
      var mode = g.querySelector('[name="mode"]:checked').value;
      var inter = g.querySelector('[name="supply"]:checked').value === "inter";
      var base = mode === "add" ? amt : amt / (1 + rate);
      var gst = base * rate;
      gout.querySelector("[data-base]").textContent = inr(base);
      gout.querySelector("[data-gst]").textContent = inr(gst);
      gout.querySelector("[data-total]").textContent = inr(base + gst);
      gout.querySelector("[data-split]").textContent = inter
        ? "IGST " + inr(gst)
        : "CGST " + inr(gst / 2) + " + SGST " + inr(gst / 2);
    };
    g.addEventListener("input", grun);
    g.addEventListener("change", grun);
    grun();
  }
  /* ---------- SIP and lump sum (assumed return, compounded monthly for SIP, yearly for lump sum) ---------- */
  function growth(hook, sip) {
    var el = document.querySelector(hook);
    if (!el) return;
    var q = function (n) { return el.querySelector('[name="' + n + '"]'); };
    var run = function () {
      var amt = num(q(sip ? "monthly" : "amount")), yrs = num(q("years")), r = num(q("rate")) / 100;
      var invested, value;
      if (sip) {
        var n = Math.round(yrs * 12), i = r / 12;
        invested = amt * n;
        value = i ? amt * ((Math.pow(1 + i, n) - 1) / i) * (1 + i) : invested;
      } else {
        invested = amt;
        value = amt * Math.pow(1 + r, yrs);
      }
      el.querySelector("[data-invested]").textContent = inr(invested);
      el.querySelector("[data-gain]").textContent = inr(value - invested);
      el.querySelector("[data-value]").textContent = inr(value);
    };
    el.addEventListener("input", run);
    run();
  }
  growth("[data-calc-sip]", true);
  growth("[data-calc-lump]", false);

  /* ---------- coal: cost per 1,000 kcal = price per tonne / GCV (kcal/kg) ---------- */
  var h = document.querySelector("[data-calc-heat]");
  if (h) {
    var hq = function (n) { return h.querySelector('[name="' + n + '"]'); };
    var hrun = function () {
      var offers = [];
      ["A", "B", "C"].forEach(function (k, i) {
        var p = num(hq("p" + (i + 1))), g = num(hq("g" + (i + 1)));
        if (p && g) offers.push({ k: k, cost: p / g });
      });
      var best = offers.slice().sort(function (a, b) { return a.cost - b.cost; })[0];
      h.querySelector("[data-heat-list]").innerHTML = offers.map(function (o) {
        return '<li class="' + (o === best && offers.length > 1 ? "is-best" : "") + '"><span>Offer ' + o.k + '</span><strong>₹' + o.cost.toFixed(2) + '</strong><em>per 1,000 kcal</em></li>';
      }).join("");
      var v = h.querySelector("[data-heat-verdict]");
      if (offers.length < 2) v.textContent = "Enter at least two offers to compare.";
      else {
        var worst = offers.slice().sort(function (a, b) { return b.cost - a.cost; })[0];
        var pct = (worst.cost - best.cost) / worst.cost * 100;
        v.textContent = pct < 0.5 ? "These offers cost the same per unit of heat." : "Offer " + best.k + " gives you heat " + pct.toFixed(0) + "% cheaper than offer " + worst.k + ".";
      }
    };
    h.addEventListener("input", hrun);
    hrun();
  }
})();
