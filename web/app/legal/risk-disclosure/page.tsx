import type { Metadata } from "next";
import { site } from "@/lib/site-config";

export const metadata: Metadata = {
  title: "Risk Disclosure",
  description: "Risk disclosure for AlphaForge.",
};

export default function RiskDisclosurePage() {
  return (
    <section className="py-20">
      <div className="container-page max-w-3xl">
        <div className="prose-invert-custom">
          <h1>Risk Disclosure</h1>
          <p className="text-sm text-slate-500">Last updated: {new Date().getFullYear()}</p>

          <p>
            {site.name} provides educational software: a rule-based trading strategy
            (delivered as source code), documentation, and related tooling. This page
            explains the risks involved in using it. Read it fully before subscribing.
          </p>

          <h2>Not financial advice</h2>
          <p>
            Nothing on this site, in the strategy file, in our documentation, or in any
            support communication is a recommendation to buy, sell, or hold any security,
            derivative, or other financial instrument. {site.name} is not a registered
            investment adviser, broker-dealer, or futures commission merchant, and nothing
            here should be treated as personalized investment advice. Consult a licensed
            financial professional before making trading decisions.
          </p>

          <h2>Trading involves substantial risk of loss</h2>
          <p>
            Trading equities, futures, options, crypto assets, and other instruments
            carries a high level of risk and may not be suitable for everyone. You can
            lose some or all of your invested capital. Leverage, where used, amplifies
            both gains and losses. Only trade with capital you can afford to lose.
          </p>

          <h2>Backtested and simulated performance has inherent limitations</h2>
          <p>
            Any backtest run in TradingView&apos;s Strategy Tester, or any paper-trading
            result from the built-in Paper Trading broker, is hypothetical and simulated —
            it does not represent actual trading. Simulated results differ from real
            results in material ways, including that they benefit from hindsight and do
            not account fully for liquidity, slippage, order rejections, latency, or the
            emotional impact of trading with real capital. Past performance, whether
            actual, backtested, or simulated, is not indicative of future results.
          </p>

          <h2>No guarantee of profit</h2>
          <p>
            We do not guarantee that use of the strategy, in any configuration, will be
            profitable. Markets change; a rule set that performed well historically or in
            a backtest may underperform, or lose money, going forward.
          </p>

          <h2>You are responsible for your own trading</h2>
          <p>
            You are solely responsible for any trading decisions you make, any
            configuration changes to the strategy, any broker or automation bridge you
            connect, and any resulting gains or losses. Always validate behavior on paper
            trading before connecting any live broker or routing real orders.
          </p>

          <h2>Questions</h2>
          <p>
            If anything in this disclosure is unclear, contact us before subscribing.
            Subscribing constitutes acknowledgment that you have read and understood this
            Risk Disclosure and our <a href="/legal/terms">Terms</a>.
          </p>
        </div>
      </div>
    </section>
  );
}
