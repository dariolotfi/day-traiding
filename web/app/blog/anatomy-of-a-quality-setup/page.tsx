import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "The anatomy of a quality intraday setup",
  description:
    "Why trend, momentum, and volatility all need to agree before a trade is worth taking.",
};

export default function Post() {
  return (
    <article className="py-20">
      <div className="container-page max-w-2xl">
        <div className="prose-invert-custom">
          <p className="!mt-0 text-xs uppercase tracking-wide text-slate-500">
            May 12, 2026 &middot; 5 min read
          </p>
          <h1>The anatomy of a quality intraday setup</h1>

          <p>
            Most discretionary day traders lose money not because they lack a good idea,
            but because they take too many mediocre ones. A rule-based system&apos;s real edge
            usually isn&apos;t some exotic indicator — it&apos;s discipline about which setups
            get skipped.
          </p>

          <h2>Three conditions, one vote each</h2>
          <p>
            A quality intraday long, for example, needs three independent signals to
            agree:
          </p>
          <ul>
            <li>
              <strong>Trend</strong> — a fast EMA above a slow EMA, confirmed by price
              trading above a longer-term regime filter (so you&apos;re not fighting the
              higher-timeframe direction).
            </li>
            <li>
              <strong>Momentum</strong> — RSI above its midpoint and, optionally, MACD
              agreeing, so the move already has some follow-through behind it.
            </li>
            <li>
              <strong>Volatility</strong> — enough average true range, as a percentage of
              price, that a real move is even possible in the time you&apos;re willing to
              hold the trade.
            </li>
          </ul>
          <p>
            Drop any one of the three and win rate typically degrades — trend without
            momentum gets you in too early, momentum without volatility gets you a
            correct-but-tiny move, and volatility without trend gets you chop.
          </p>

          <h2>The anti-penny-trade filter</h2>
          <p>
            Confluence alone doesn&apos;t guarantee a setup is worth trading — it has to
            clear commissions and slippage, too. That means computing the actual
            take-profit distance in advance and rejecting the trade outright if it&apos;s
            smaller than a configured minimum. It sounds obvious, but it&apos;s the single
            biggest source of &quot;death by a thousand cuts&quot; in intraday systems: dozens of
            technically-correct trades that were never big enough to matter.
          </p>

          <h2>Why this isn&apos;t a performance guarantee</h2>
          <p>
            None of this is a promise about future returns. Markets regime-shift, and a
            filter set that worked well in a trending, volatile stretch can underperform
            in a quiet one. Treat confluence rules as a way to filter out obviously bad
            trades — not as a reason to skip your own backtesting and paper trading before
            risking capital.
          </p>
        </div>
      </div>
    </article>
  );
}
