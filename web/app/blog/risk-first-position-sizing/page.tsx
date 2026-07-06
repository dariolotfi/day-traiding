import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Risk-first position sizing, explained",
  description:
    "Sizing every trade off a fixed percentage of equity and the stop distance, instead of a flat share count.",
};

export default function Post() {
  return (
    <article className="py-20">
      <div className="container-page max-w-2xl">
        <div className="prose-invert-custom">
          <p className="!mt-0 text-xs uppercase tracking-wide text-slate-500">
            June 2, 2026 &middot; 4 min read
          </p>
          <h1>Risk-first position sizing, explained</h1>

          <p>
            A common beginner mistake is trading a fixed number of shares or contracts
            regardless of how volatile the setup is. Ten shares of a quiet, tight-range
            stock and ten shares of one gapping around on news carry wildly different
            amounts of real risk — even though the &quot;size&quot; looks identical on paper.
          </p>

          <h2>Size from the stop, not the ticker</h2>
          <p>
            A risk-first approach flips the order of operations. Instead of picking a
            quantity and then seeing what happens, you start by deciding how much equity
            you&apos;re willing to lose on any single trade — commonly a fixed percentage,
            such as 1% — and then size backward from the stop distance:
          </p>
          <pre><code>{`risk_capital = equity * (risk_percent / 100)
quantity     = risk_capital / stop_distance`}</code></pre>
          <p>
            The stop distance itself is usually derived from volatility (an ATR multiple)
            rather than a fixed price move, so a wider stop on a more volatile symbol
            automatically results in a smaller position — and a tighter stop on a calmer
            one allows a larger one. The dollar risk stays constant either way.
          </p>

          <h2>Why reward:risk multiples matter more once sizing is fixed</h2>
          <p>
            Once every trade risks roughly the same amount, the strategy&apos;s expectancy
            comes down to win rate and average reward:risk. A system that targets 2x the
            stop distance as its take-profit only needs to win roughly a third of its
            trades to break even before costs — which is one reason trailing the stop
            after the trade is already in profit (locking in at least breakeven) matters
            so much for the average winner.
          </p>

          <h2>The part that doesn&apos;t change: discipline</h2>
          <p>
            None of this removes risk — it standardizes it. Position sizing rules only
            work if they&apos;re followed on every trade, including the ones that feel
            &quot;too good to size small.&quot; Backtest and paper trade any sizing rule on your
            own account before committing real capital, and never risk money you can&apos;t
            afford to lose.
          </p>
        </div>
      </div>
    </article>
  );
}
