(function () {
  "use strict";

  /* ---- Config: swap these for your real payment links ---- */
  var STRIPE_LINKS = {
    starter: "https://buy.stripe.com/REPLACE_WITH_STARTER_LINK",
    pro: "https://buy.stripe.com/REPLACE_WITH_PRO_LINK",
    lifetime: "https://buy.stripe.com/REPLACE_WITH_LIFETIME_LINK"
  };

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
    try { localStorage.setItem("ironclad-theme", theme); } catch (e) {}
  }
  (function initTheme() {
    var saved = null;
    try { saved = localStorage.getItem("ironclad-theme"); } catch (e) {}
    if (saved) { applyTheme(saved); return; }
    var prefersLight = window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches;
    applyTheme(prefersLight ? "light" : "dark");
  })();
  if (themeToggle) {
    themeToggle.addEventListener("click", function () {
      var current = root.getAttribute("data-theme") === "light" ? "light" : "dark";
      applyTheme(current === "light" ? "dark" : "light");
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

  /* ---- Pricing billing toggle (monthly / annual) ---- */
  var billingSwitch = document.getElementById("billingSwitch");
  var monthlyLabel = document.getElementById("monthlyLabel");
  var annualLabel = document.getElementById("annualLabel");
  var priceValues = document.querySelectorAll(".price-value");
  function setBilling(annual) {
    if (billingSwitch) billingSwitch.classList.toggle("on", annual);
    if (monthlyLabel) monthlyLabel.style.color = annual ? "var(--text-faint)" : "var(--text)";
    if (annualLabel) annualLabel.style.color = annual ? "var(--text)" : "var(--text-faint)";
    priceValues.forEach(function (el) {
      var key = annual ? "annual" : "monthly";
      el.textContent = el.getAttribute("data-" + key);
    });
    document.querySelectorAll(".price-amount .per").forEach(function (el) {
      if (el) el.textContent = "/ mo";
    });
  }
  if (billingSwitch) {
    billingSwitch.addEventListener("click", function () {
      setBilling(!billingSwitch.classList.contains("on"));
    });
  }

  /* ---- Pricing CTA -> Stripe Payment Links ---- */
  document.querySelectorAll("[data-plan]").forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      var plan = btn.getAttribute("data-plan");
      var link = STRIPE_LINKS[plan];
      if (!link || link.indexOf("REPLACE_WITH") !== -1) {
        e.preventDefault();
        document.getElementById("pricing").scrollIntoView({ behavior: "smooth" });
        // eslint-disable-next-line no-console
        console.warn("Stripe Payment Link not configured for plan: " + plan + ". Set it in js/main.js -> STRIPE_LINKS.");
        return;
      }
      btn.setAttribute("href", link);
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

  /* ---- Ticker marquee: duplicate content for seamless loop ---- */
  var track = document.getElementById("tickerTrack");
  if (track) track.innerHTML += track.innerHTML;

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
      { threshold: 0.15 }
    );
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("in"); });
  }
})();
