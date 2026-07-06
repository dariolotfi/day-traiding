(function () {
  "use strict";

  /* ============================================================
     Provider data — sourced from each provider's public policy
     pages and independent 2026 coverage (see source-note in HTML).
     Swap `link` for a real affiliate/tracking URL once you're
     approved for that provider's affiliate program (see README).
     ============================================================ */
  var PROVIDERS = [
    {
      id: "trupanion",
      name: "Trupanion",
      tagline: "Unlimited-only, no wellness",
      unlimited: "yes",
      wellness: "no",
      standout: "Only offers unlimited annual coverage — there's no lower, capped tier to choose from.",
      link: "https://www.trupanion.com"
    },
    {
      id: "pumpkin",
      name: "Pumpkin",
      tagline: "Unlimited + wellness available",
      unlimited: "yes",
      wellness: "yes",
      standout: "Optional unlimited annual limit, plus an optional wellness add-on or standalone wellness plan.",
      link: "https://www.pumpkin.care"
    },
    {
      id: "aspca",
      name: "ASPCA Pet Health Insurance",
      tagline: "Capped, budget-friendly",
      unlimited: "no",
      wellness: "yes",
      standout: "Annual limit capped at up to $10,000, with an optional wellness add-on.",
      link: "https://www.aspcapetinsurance.com"
    },
    {
      id: "healthypaws",
      name: "Healthy Paws",
      tagline: "Simple, no add-ons",
      unlimited: "yes",
      wellness: "no",
      standout: "Choose $5,000, $7,000, or unlimited annual coverage — but no wellness plan option, and a 12-month orthopedic waiting period.",
      link: "https://www.healthypawspetinsurance.com"
    },
    {
      id: "embrace",
      name: "Embrace",
      tagline: "Rewards claim-free years",
      unlimited: "info",
      wellness: "info",
      standout: "Diminishing deductible drops $50 for every claim-free year (moving to a premium-discount model on new policies).",
      link: "https://www.embracepetinsurance.com"
    },
    {
      id: "fetch",
      name: "Fetch",
      tagline: "Covers the exam fee",
      unlimited: "info",
      wellness: "info",
      standout: "Covers the full sick-visit exam fee (up to $250) that many competitors exclude, plus virtual vet visits.",
      link: "https://www.fetchpet.com"
    },
    {
      id: "lemonade",
      name: "Lemonade",
      tagline: "Best for bundling",
      unlimited: "info",
      wellness: "info",
      standout: "Multi-pet, bundle, and annual-payment discounts all stack — available in 42 states + D.C.",
      link: "https://www.lemonade.com/pet"
    },
    {
      id: "nationwide",
      name: "Nationwide",
      tagline: "Exotic pets welcome",
      unlimited: "info",
      wellness: "no",
      standout: "One of the only major insurers covering birds, reptiles and small mammals — up to 90% reimbursement, plans starting under $21/mo.",
      link: "https://www.petinsurance.com/exotics/"
    }
  ];

  function chip(value) {
    if (value === "yes") return '<span class="yes-chip">✓ Yes</span>';
    if (value === "no") return '<span class="no-chip">✕ No</span>';
    return '<span class="info-chip">Varies</span>';
  }

  function renderTable() {
    var body = document.getElementById("compareBody");
    if (!body) return;
    body.innerHTML = PROVIDERS.map(function (p) {
      return (
        "<tr>" +
        '<td><div class="provider-name">' + p.name + '</div><div class="provider-tag">' + p.tagline + "</div></td>" +
        "<td>" + chip(p.unlimited) + "</td>" +
        "<td>" + chip(p.wellness) + "</td>" +
        "<td>" + p.standout + "</td>" +
        '<td><a href="' + p.link + '" target="_blank" rel="noopener sponsored" class="btn btn-teal btn-sm">Get a quote →</a></td>' +
        "</tr>"
      );
    }).join("");
  }

  /* ---- Year ---- */
  var yearEl = document.getElementById("year");
  if (yearEl) yearEl.textContent = new Date().getFullYear();

  /* ---- Sticky nav shadow ---- */
  var nav = document.getElementById("nav");
  function onScroll() {
    if (!nav) return;
    if (window.scrollY > 8) nav.classList.add("scrolled");
    else nav.classList.remove("scrolled");
  }
  document.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---- Mobile nav ---- */
  var navToggle = document.getElementById("navToggle");
  var navClose = document.getElementById("navClose");
  var mobileNav = document.getElementById("mobileNav");
  function toggleMobileNav(open) {
    if (!mobileNav) return;
    mobileNav.classList.toggle("open", open);
    document.body.style.overflow = open ? "hidden" : "";
  }
  if (navToggle) navToggle.addEventListener("click", function () { toggleMobileNav(true); });
  if (navClose) navClose.addEventListener("click", function () { toggleMobileNav(false); });
  if (mobileNav) {
    mobileNav.querySelectorAll("a").forEach(function (a) {
      a.addEventListener("click", function () { toggleMobileNav(false); });
    });
  }

  /* ---- Theme toggle (persisted) ---- */
  var themeToggle = document.getElementById("themeToggle");
  var root = document.documentElement;
  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    try { localStorage.setItem("covertail-theme", theme); } catch (e) {}
  }
  (function initTheme() {
    var saved = null;
    try { saved = localStorage.getItem("covertail-theme"); } catch (e) {}
    if (saved) { applyTheme(saved); return; }
    var prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
    applyTheme(prefersDark ? "dark" : "light");
  })();
  if (themeToggle) {
    themeToggle.addEventListener("click", function () {
      var current = root.getAttribute("data-theme") === "dark" ? "dark" : "light";
      applyTheme(current === "dark" ? "light" : "dark");
    });
  }

  /* ---- FAQ accordion ---- */
  document.querySelectorAll(".faq-item").forEach(function (item) {
    var q = item.querySelector(".faq-q");
    var a = item.querySelector(".faq-a");
    if (!q || !a) return;
    q.addEventListener("click", function () {
      var isOpen = item.classList.contains("open");
      document.querySelectorAll(".faq-item.open").forEach(function (openItem) {
        openItem.classList.remove("open");
        openItem.querySelector(".faq-a").style.maxHeight = null;
      });
      if (!isOpen) {
        item.classList.add("open");
        a.style.maxHeight = a.scrollHeight + "px";
      }
    });
  });

  /* ---- Lead capture form (Formspree-compatible, no page reload) ---- */
  var leadForm = document.getElementById("leadForm");
  var formSuccess = document.getElementById("formSuccess");
  if (leadForm) {
    leadForm.addEventListener("submit", function (e) {
      var action = leadForm.getAttribute("action") || "";
      if (action.indexOf("YOUR_FORM_ID") !== -1) {
        e.preventDefault();
        console.warn("Lead form endpoint not configured yet. Set a real Formspree/ConvertKit endpoint in index.html (#leadForm action=...).");
        if (formSuccess) {
          formSuccess.textContent = "Form not connected yet — see js/main.js / README for setup.";
          formSuccess.style.display = "block";
        }
        return;
      }
      e.preventDefault();
      fetch(action, {
        method: "POST",
        headers: { Accept: "application/json" },
        body: new FormData(leadForm)
      })
        .then(function (res) {
          if (res.ok) {
            leadForm.reset();
            if (formSuccess) formSuccess.style.display = "block";
          }
        })
        .catch(function () {});
    });
  }

  /* ---- Scroll reveal ---- */
  var revealEls = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("in");
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12 }
    );
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("in"); });
  }

  /* ============================================================
     Quiz — rule-based matching against the same PROVIDERS data
     used in the comparison table. No fabricated recommendations.
     ============================================================ */
  var quizEl = document.getElementById("quiz-widget");
  if (quizEl) {
    var steps = quizEl.querySelectorAll(".quiz-step");
    var dots = quizEl.querySelectorAll(".q-step-dot");
    var stepLabel = document.getElementById("quizStepLabel");
    var backBtn = document.getElementById("quizBack");
    var quizNav = document.getElementById("quizNav");
    var resultEl = document.getElementById("quizResult");
    var matchListEl = document.getElementById("matchList");
    var restartBtn = document.getElementById("quizRestart");
    var currentStep = 0;
    var answers = {};

    function showStep(i) {
      steps.forEach(function (s, idx) { s.classList.toggle("active", idx === i); });
      dots.forEach(function (d, idx) { d.classList.toggle("done", idx < i); });
      if (stepLabel) stepLabel.textContent = "Step " + (i + 1) + " of " + steps.length;
      if (backBtn) backBtn.style.visibility = i === 0 ? "hidden" : "visible";
      if (resultEl) resultEl.classList.remove("active");
      if (quizNav) quizNav.style.display = "flex";
    }

    function computeMatches(a) {
      var scores = {};
      var reasons = {};
      PROVIDERS.forEach(function (p) { scores[p.id] = 0; reasons[p.id] = []; });
      function add(id, pts, reason) {
        scores[id] += pts;
        if (reason) reasons[id].push(reason);
      }

      if (a.species === "exotic") {
        add("nationwide", 10, "Covers birds, reptiles, and small mammals — most providers on this page only cover dogs and cats.");
        var np = PROVIDERS.filter(function (p) { return p.id === "nationwide"; })[0];
        return [Object.assign({}, np, { reasons: reasons.nationwide })];
      }

      if (a.limit === "unlimited") {
        add("trupanion", 3, "Offers unlimited annual coverage.");
        add("pumpkin", 3, "Offers an optional unlimited annual limit.");
        add("healthypaws", 3, "Lets you choose unlimited annual coverage.");
      } else {
        add("aspca", 3, "Capped annual limit (up to $10,000) typically means a lower premium.");
      }

      if (a.wellness === "yes") {
        add("pumpkin", 3, "Offers an optional wellness add-on or standalone wellness plan.");
        add("aspca", 3, "Offers an optional wellness add-on.");
      } else {
        add("trupanion", 1, "Keeps it simple with accident & illness only — no add-ons to manage.");
        add("healthypaws", 1, "Keeps it simple with accident & illness only — no add-ons to manage.");
      }

      if (a.priority === "deductible") add("embrace", 6, "Its diminishing deductible rewards every claim-free year.");
      if (a.priority === "examfee") add("fetch", 6, "Covers the full vet exam fee (up to $250) on sick visits — many competitors exclude this.");
      if (a.priority === "bundle") add("lemonade", 6, "Multi-pet, bundle, and annual-payment discounts all stack.");

      return PROVIDERS
        .filter(function (p) { return p.id !== "nationwide"; })
        .map(function (p) { return Object.assign({}, p, { score: scores[p.id], reasons: reasons[p.id] }); })
        .sort(function (x, y) { return y.score - x.score; })
        .slice(0, 2);
    }

    function showResult() {
      steps.forEach(function (s) { s.classList.remove("active"); });
      if (quizNav) quizNav.style.display = "none";
      if (resultEl) resultEl.classList.add("active");
      dots.forEach(function (d) { d.classList.add("done"); });

      var matches = computeMatches(answers);
      var labels = ["Best match", "Runner-up"];
      if (matchListEl) {
        matchListEl.innerHTML = matches.map(function (m, i) {
          var reasonList = (m.reasons && m.reasons.length)
            ? "<ul>" + m.reasons.map(function (r) { return "<li>" + r + "</li>"; }).join("") + "</ul>"
            : "";
          return (
            '<div class="match-card">' +
            '<div class="match-rank">' + (labels[i] || "Match") + "</div>" +
            "<h4>" + m.name + "</h4>" +
            '<p style="margin-bottom:8px; font-size:13.5px;">' + m.standout + "</p>" +
            reasonList +
            '<a href="' + m.link + '" target="_blank" rel="noopener sponsored" class="btn btn-teal btn-sm">Get a quote from ' + m.name + " →</a>" +
            "</div>"
          );
        }).join("");
      }
    }

    quizEl.querySelectorAll(".quiz-option").forEach(function (btn) {
      btn.addEventListener("click", function () {
        answers[btn.getAttribute("data-q")] = btn.getAttribute("data-a");
        if (currentStep < steps.length - 1) {
          currentStep++;
          showStep(currentStep);
        } else {
          showResult();
        }
      });
    });

    if (backBtn) {
      backBtn.addEventListener("click", function () {
        if (currentStep > 0) {
          currentStep--;
          showStep(currentStep);
        }
      });
    }

    if (restartBtn) {
      restartBtn.addEventListener("click", function () {
        currentStep = 0;
        answers = {};
        showStep(0);
      });
    }

    showStep(0);
  }

  renderTable();
})();
