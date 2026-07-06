export const site = {
  name: "AlphaForge",
  tagline: "Rule-based day-trading signals. No penny trades. No guesswork.",
  description:
    "AlphaForge turns a fully backtested intraday strategy into live TradingView alerts you can paper-trade or automate in minutes.",
  domain: "alphaforge.trading",
};

export const navLinks = [
  { href: "/#features", label: "Features" },
  { href: "/pricing", label: "Pricing" },
  { href: "/docs", label: "Docs" },
  { href: "/blog", label: "Insights" },
  { href: "/faq", label: "FAQ" },
];

export type Plan = {
  id: "starter" | "pro" | "elite";
  name: string;
  price: string;
  period: string;
  priceEnvVar: string;
  description: string;
  features: string[];
  cta: string;
  highlighted?: boolean;
};

export const plans: Plan[] = [
  {
    id: "starter",
    name: "Starter",
    price: "$0",
    period: "forever",
    priceEnvVar: "",
    description: "Try the full strategy on paper trading before you pay anything.",
    features: [
      "Full Pine Script strategy file",
      "Unlimited backtesting in TradingView Strategy Tester",
      "Paper trading alerts (1 symbol)",
      "Community setup guide & docs",
    ],
    cta: "Get started free",
  },
  {
    id: "pro",
    name: "Pro",
    price: "$49",
    period: "/month",
    priceEnvVar: "NEXT_PUBLIC_STRIPE_PRICE_PRO",
    description: "For traders ready to automate alerts across their watchlist.",
    features: [
      "Everything in Starter",
      "Live alert webhooks (up to 5 symbols)",
      "Broker/webhook automation guide",
      "Position-size & risk calculator",
      "Email support, next business day",
    ],
    cta: "Start Pro",
    highlighted: true,
  },
  {
    id: "elite",
    name: "Elite",
    price: "$149",
    period: "/month",
    priceEnvVar: "NEXT_PUBLIC_STRIPE_PRICE_ELITE",
    description: "For active desks running the strategy across many tickers.",
    features: [
      "Everything in Pro",
      "Unlimited symbols & alert webhooks",
      "Priority support (same business day)",
      "1:1 onboarding call to tune settings",
      "Early access to new filters & updates",
    ],
    cta: "Start Elite",
  },
];

export const features = [
  {
    title: "Trend + momentum + volatility confluence",
    body:
      "Entries only fire when EMA trend, RSI/MACD momentum, and ATR volatility all agree — filtering out low-quality chop.",
  },
  {
    title: "Anti-penny-trade filter",
    body:
      "Every setup must clear a minimum expected move before an order is allowed, so commissions and slippage never eat the edge.",
  },
  {
    title: "Risk-first position sizing",
    body:
      "Size is derived from a fixed % equity risk against the ATR stop distance — volatility scales the trade, not guesswork.",
  },
  {
    title: "Reward:risk targets & trailing stops",
    body:
      "Take-profit defaults to 2x the stop distance, and the stop trails once a trade is 1R in profit to lock in gains.",
  },
  {
    title: "True day trading, no overnight risk",
    body:
      "Entries are restricted to a session window and every position is force-flattened before the close.",
  },
  {
    title: "Transparent — run it yourself",
    body:
      "No black box. It's a Pine Script strategy you can open in TradingView's Strategy Tester and audit line by line.",
  },
];

export const howItWorks = [
  {
    step: "1",
    title: "Subscribe & get access",
    body: "Pick a plan and get the Pine Script strategy file plus setup docs immediately.",
  },
  {
    step: "2",
    title: "Backtest it yourself",
    body: "Paste it into TradingView's Pine Editor and open the Strategy Tester — full transparency, your own data.",
  },
  {
    step: "3",
    title: "Connect paper trading",
    body: "Wire up an alert with \"Order fills only\" to TradingView's built-in Paper Trading broker and watch simulated fills.",
  },
  {
    step: "4",
    title: "Automate when you're ready",
    body: "Point the alert webhook at your broker or automation bridge to route live orders — you're always in control of risk settings.",
  },
];

export const faqs = [
  {
    q: "Is this financial advice?",
    a: "No. AlphaForge provides educational software and rule-based tooling only. Nothing on this site is a recommendation to buy or sell any security or instrument. Trading involves substantial risk of loss — see our Risk Disclosure.",
  },
  {
    q: "Do you guarantee profits?",
    a: "No, and you should be skeptical of anyone who does. Backtested and paper-traded results do not guarantee future performance. Markets change, and past performance is not indicative of future results.",
  },
  {
    q: "What do I actually get when I subscribe?",
    a: "The Pine Script strategy source file (so you can run it in your own TradingView account), setup documentation, and — on paid plans — webhook automation guidance and support.",
  },
  {
    q: "What markets or instruments does it work on?",
    a: "The strategy is charting-platform agnostic in principle, but it's tuned and tested on 1-minute intraday charts for liquid stocks, futures, and crypto pairs. You should always re-validate on your specific instrument before trading it live.",
  },
  {
    q: "Do I need a specific broker?",
    a: "No. It runs on TradingView's built-in Paper Trading broker out of the box. For live automation, any broker or bridge that accepts TradingView webhook alerts will work.",
  },
  {
    q: "Can I cancel or get a refund?",
    a: "You can cancel anytime from your billing portal and you won't be charged again. Because access to the strategy file is delivered instantly, paid periods already started are non-refundable — see our Terms.",
  },
];
