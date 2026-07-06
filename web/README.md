# AlphaForge — website

A subscription marketing site that productizes the `day_trading_strategy.pine`
strategy in the repo root: tiered plans, Stripe checkout, setup docs, an FAQ,
two SEO-oriented blog posts, and the legal pages a trading-adjacent product
needs (risk disclosure, terms, privacy).

Built with Next.js 16 (App Router, TypeScript, Tailwind CSS).

## Local development

```bash
npm install
npm run dev
```

Visit `http://localhost:3000`.

## Configuration

Copy `.env.example` to `.env.local` and fill in what you need:

- **Stripe checkout** (`/pricing` → "Start Pro" / "Start Elite"): set
  `STRIPE_SECRET_KEY` and the two `NEXT_PUBLIC_STRIPE_PRICE_*` price IDs from
  your Stripe dashboard. Until these are set, the buttons show an inline
  "payments aren't configured yet" message instead of failing silently.
- **Waitlist capture** (footer email form): set `WAITLIST_WEBHOOK_URL` to a
  Zapier/Make/n8n (or custom) endpoint that will receive each signup as JSON.
  Without it, submissions are appended to `web/data/waitlist.jsonl` for local
  testing only — that file won't persist on most serverless hosts, so set the
  webhook before a real launch.

Neither the strategy delivery (emailing/hosting the actual Pine Script file to
paying subscribers) nor a customer database is wired up — this repo ships the
storefront and docs, not a fulfillment backend. The simplest real launch path
is a Stripe webhook on `checkout.session.completed` that emails the file via
your provider of choice (Resend, Postmark, etc.).

## Deploying

The app is a standard Next.js project — deploys as-is to Vercel, Netlify, or
any Node host:

```bash
npm run build
npm run start
```

On Vercel: import the repo, set the **root directory** to `web/`, add the
environment variables above, and deploy.

## Before taking real payments

- Have a lawyer review `/legal/terms`, `/legal/privacy`, and
  `/legal/risk-disclosure` — they're solid boilerplate but were not drafted or
  reviewed by counsel, and requirements vary by jurisdiction and by whether you
  register as any kind of financial entity.
- Set a real domain in `lib/site-config.ts` (`site.domain`) so metadata,
  `sitemap.ts`, and `robots.ts` point at the right URL.
- Swap the placeholder brand name/colors in `lib/site-config.ts` and
  `tailwind.config.ts` if you want different branding.

## Known, accepted dependency advisory

`npm audit` reports a moderate PostCSS advisory nested under
`next/node_modules/postcss` (Next.js's own bundled build-time copy, pinned by
Next itself — not a dependency this project controls or can bump directly).
It concerns unescaped `</style>` output when stringifying attacker-supplied
CSS, which doesn't apply to this site's build (no user-supplied CSS is ever
compiled). Not present in our own top-level `postcss` dependency, which is
already patched.

## Project structure

```
app/
  page.tsx                 Landing page
  pricing/                 Pricing + Stripe checkout entry point
  docs/                    Setup guide (install, backtest, paper trade, automate)
  faq/
  blog/                    Two posts + index
  legal/                   Risk disclosure, terms, privacy
  api/checkout/route.ts    Creates a Stripe Checkout session
  api/waitlist/route.ts    Handles the footer email capture form
components/                Navbar, Footer, Hero, pricing cards, etc.
lib/site-config.ts         Copy, nav links, and plan definitions in one place
lib/posts.ts                Blog post index metadata
```
