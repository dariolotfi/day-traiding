# CoverTail — pet insurance comparison site

A static, dependency-free affiliate comparison site: compares 8 real pet
insurance providers (Trupanion, Pumpkin, ASPCA, Healthy Paws, Embrace, Fetch,
Lemonade, Nationwide) on sourced, verifiable plan features, plus a rule-based
"find my match" quiz. Monetizes via affiliate/referral commissions when
visitors click through to get a quote.

**Why this niche:** pet insurance is a broad, relatable "common people" topic
(most U.S. households have a dog or cat) with real, growing demand — only
about **3.9% of U.S. pets are currently insured**, the category has grown
**~20%/year over the last 5 years**, and providers pay real affiliate/referral
commissions for qualified leads. Sources are cited on the page itself
(Forbes Advisor, Pawlicy Advisor, U.S. News, and each provider's own site).

No build step, no framework — plain HTML/CSS/JS, deploys anywhere in minutes.

## Preview locally

```bash
cd website
python3 -m http.server 8080
# open http://localhost:8080
```

## What's inside

```
website/
├── index.html                      # the landing page (hero, comparison table, quiz, guides, FAQ)
├── css/styles.css                  # design system + all styles (light/dark theme)
├── js/main.js                      # PROVIDERS data, table render, quiz logic, nav/theme/FAQ
├── legal/
│   ├── affiliate-disclosure.html   # FTC-required affiliate disclosure — do not skip this one
│   ├── terms.html                  # Terms of Service (template — needs legal review)
│   └── privacy.html                # Privacy Policy (template — needs legal review)
├── assets/favicon.svg
├── robots.txt
└── sitemap.xml
```

## Before you launch: 5 things to do

This site is intentionally honest: it does **not** publish fabricated star
ratings, fake customer reviews, or made-up exact premium quotes for named
companies — that's both a compliance risk (FTC endorsement rules, state
insurance-marketing regulations) and a fast way to get an affiliate program
or ad account terminated. The comparison table only states plan *features*
that were verifiable from public sources at the time this was built (2026);
the "Varies" cells are deliberate, not an oversight.

1. **Verify and refresh the provider data before launch.**
   Insurance plans change. Before going live, re-check every claim in
   `PROVIDERS` (in `js/main.js`) against each provider's current policy page.
   The sources used to build this version are cited in the page's
   "source-note" and in the comparison table section of `index.html`.

2. **Join affiliate programs, then swap in real tracking links.**
   Each provider's `link` in `js/main.js` currently points to their real
   public homepage (a safe, honest default). Once you're approved for an
   affiliate program, replace that URL with your tracking link. Starting
   points found during research:
   - [Fetch](https://www.fetchpet.com/partner-with-us/affiliates) — has a
     direct affiliate program page.
   - Embrace, ASPCA, Healthy Paws, Trupanion, and others are commonly
     available through affiliate networks like **Impact**, **CJ Affiliate**,
     **ShareASale**, and **PartnerStack** — search each network for the
     provider's program.
   - Some pet-insurance-focused aggregators (e.g., Pawlicy Advisor) also run
     their own partner/referral programs worth checking as an alternative
     monetization path.

3. **Get the Affiliate Disclosure right.**
   `legal/affiliate-disclosure.html` and the top-of-page disclosure bar in
   `index.html` are required by FTC guidance whenever a site earns money
   from the links it recommends. Keep the disclosure clear, close to the
   links themselves (not just buried in a footer), and have it reviewed
   before accepting real commissions.

4. **Lead capture form.**
   Create a free form at [Formspree](https://formspree.io) (or swap in
   ConvertKit/Mailchimp) and replace `YOUR_FORM_ID` in `index.html`
   (`#leadForm` `action="..."`). Then actually create the "10 questions to
   ask" checklist PDF referenced in that section.

5. **Domain, hosting, and legal placeholders.**
   Deploy to Vercel, Netlify, Cloudflare Pages, or GitHub Pages — all
   support static sites with zero config. Update `robots.txt` and
   `sitemap.xml` with your real domain, fill in `[INSERT LEGAL ENTITY NAME]`
   / `[INSERT SUPPORT EMAIL]` / `[INSERT DATE]` placeholders in
   `legal/*.html`, and update the footer contact email.

## Extending it

- Add more providers by adding entries to the `PROVIDERS` array in
  `js/main.js` — the comparison table and quiz both read from that single
  array, so there's no HTML to duplicate.
- The quiz (`#quiz-widget` in `index.html`) is a plain rule-based scorer in
  `js/main.js` (`computeMatches`) — extend the question set or scoring rules
  there rather than hardcoding recommendations.
- Consider adding long-form guide pages (e.g. `/guides/waiting-periods.html`)
  once you want to invest in SEO content beyond the on-page summaries in the
  "Guides" section — this is usually where affiliate comparison sites earn
  most of their organic search traffic over time.
