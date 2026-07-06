import Link from "next/link";
import HeroChart from "./HeroChart";

export default function Hero() {
  return (
    <section className="relative border-b border-white/10 bg-grid-fade bg-grid">
      <div className="container-page grid gap-12 py-20 lg:grid-cols-2 lg:items-center lg:py-28">
        <div>
          <div className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs font-medium text-slate-300">
            <span className="h-1.5 w-1.5 rounded-full bg-edge-emerald" />
            Built for TradingView &middot; Pine Script v6
          </div>

          <h1 className="mt-6 text-4xl font-bold tracking-tight text-white sm:text-5xl">
            Trade a system, not a feeling.
          </h1>
          <p className="mt-6 max-w-xl text-lg leading-8 text-slate-300">
            AlphaForge is a backtested intraday strategy that only trades when trend,
            momentum, and volatility line up — and rejects setups too small to beat
            commissions. Run it in your own TradingView account, paper trade it, then
            automate it when you&apos;re ready.
          </p>

          <div className="mt-10 flex flex-wrap items-center gap-4">
            <Link href="/pricing" className="btn-primary">
              See pricing
            </Link>
            <Link href="/docs" className="btn-secondary">
              Read the docs
            </Link>
          </div>

          <p className="mt-6 text-xs text-slate-500">
            No black box: it&apos;s an auditable Pine Script strategy. Educational software,
            not financial advice — see our{" "}
            <Link href="/legal/risk-disclosure" className="underline underline-offset-2 hover:text-slate-300">
              risk disclosure
            </Link>
            .
          </p>
        </div>

        <HeroChart />
      </div>
    </section>
  );
}
