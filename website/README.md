# Ironclad — marketing & sales site

A static, dependency-free landing page that sells access to the
`day_trading_strategy.pine` strategy in this repo as a productized offer
("Ironclad") with three pricing tiers (Starter / Pro / Lifetime).

No build step, no framework, no npm install required — it's plain HTML/CSS/JS,
so it deploys anywhere in minutes.

## Preview locally

```bash
cd website
python3 -m http.server 8080
# open http://localhost:8080
```

(or `npx serve .`, or just open `index.html` directly in a browser)

## What's inside

```
website/
├── index.html              # the landing page
├── css/styles.css          # design system + all styles (dark/light theme)
├── js/main.js               # nav, theme toggle, FAQ accordion, pricing toggle,
│                            #   Stripe link wiring, lead-form submit
├── legal/
│   ├── terms.html           # Terms of Service (template — needs legal review)
│   ├── privacy.html         # Privacy Policy (template — needs legal review)
│   └── risk-disclosure.html # Trading risk disclosure (template — needs legal review)
├── assets/favicon.svg
├── robots.txt
└── sitemap.xml
```

## Before you launch: 4 things to wire up

This site is intentionally honest — it does **not** publish fabricated
performance numbers or fake testimonials (both are a fast way to get a
payment processor or ad account banned, and are illegal in several
jurisdictions). Instead it drives people to verify the strategy themselves
in TradingView's Strategy Tester. Once you've run your own backtests, you're
free to add real, verifiable numbers.

1. **Stripe Payment Links** (~10 minutes, no code)
   - In the [Stripe Dashboard](https://dashboard.stripe.com) → Payment Links,
     create 3 links: Starter ($47/mo or your price), Pro ($97/mo), Lifetime
     ($997 one-time). Enable a free trial or 7-day guarantee if desired.
   - Paste the 3 URLs into `js/main.js` → `STRIPE_LINKS` at the top of the file.
   - Set each Payment Link's after-payment redirect to a `thank-you` page you
     create (or back to `index.html#faq`).

2. **Lead capture form**
   - Create a free form at [Formspree](https://formspree.io) (or swap in
     ConvertKit/Mailchimp/Beehiiv's own form action URL).
   - Replace `YOUR_FORM_ID` in `index.html` (`#leadForm` `action="..."`).
   - Actually create the "free setup checklist" PDF referenced in that
     section, and set up an autoresponder to send it.

3. **Domain, hosting, and legal placeholders**
   - Deploy to Vercel, Netlify, Cloudflare Pages, or GitHub Pages — all support
     static sites with zero config; just point them at the `website/` folder.
   - Update `robots.txt` and `sitemap.xml` with your real domain.
   - Fill in `[INSERT LEGAL ENTITY NAME]`, `[INSERT SUPPORT EMAIL]`, and
     `[INSERT DATE]` placeholders in `legal/*.html`, and have the three legal
     pages reviewed by a licensed attorney before accepting real payments —
     they're solid starting templates, not a substitute for legal advice.
   - Update `support@ironclad.example` in the footer to your real inbox.

4. **Delivering the product after purchase**
   - Decide how buyers actually receive the Pine Script after paying: a
     private invite-only TradingView script (TradingView supports
     invite-only Pine publications tied to a username), a gated download
     page, or an automated email. Stripe Payment Links can trigger a
     Zapier/Make automation on `checkout.session.completed` to handle this
     without custom backend code.

## Rebranding

"Ironclad" is a placeholder brand built around the strategy's real
differentiator (its anti-penny-trade / anti-overtrading filter). To rename:
search/replace "Ironclad" across `index.html`, `legal/*.html`, and update
`assets/favicon.svg`'s "IC" monogram.
