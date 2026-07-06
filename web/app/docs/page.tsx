import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Docs",
  description: "How to install, backtest, paper trade, and automate the AlphaForge strategy.",
};

export default function DocsPage() {
  return (
    <section className="py-20">
      <div className="container-page max-w-3xl">
        <div className="prose-invert-custom">
          <h1>Setup guide</h1>
          <p>
            AlphaForge ships as a single Pine Script v6 strategy file. Everything below
            works entirely inside your own TradingView account — nothing runs on our
            servers, and you&apos;re never sending your broker credentials to us.
          </p>

          <h2>1. Install &amp; backtest</h2>
          <ol>
            <li>Open TradingView and go to the <strong>Pine Editor</strong> tab.</li>
            <li>Paste in the contents of the strategy file you received after signing up.</li>
            <li>Click <strong>Add to chart</strong>.</li>
            <li>
              Set the chart timeframe to <strong>1 minute</strong> — the default inputs
              (EMA lengths, ATR filters) are tuned for 1m bars.
            </li>
            <li>
              Open the <strong>Strategy Tester</strong> tab to see the backtest: net
              profit, win rate, profit factor, drawdown, and the full trade list.
            </li>
          </ol>
          <p>
            Adjust <code>initial_capital</code>, <code>commission_value</code>, and{" "}
            <code>slippage</code> in the strategy settings to match your own broker for a
            realistic backtest.
          </p>

          <h2>2. Paper trade it</h2>
          <ol>
            <li>With the strategy on your chart, open the bottom <strong>Trading Panel</strong>.</li>
            <li>
              Select <strong>Paper Trading by TradingView</strong> and click{" "}
              <strong>Connect</strong>.
            </li>
            <li>
              Right-click the chart → <strong>Add alert</strong>. Set the condition to
              this strategy, choose <strong>Order fills only</strong>, and set the message
              to <code>{"{{strategy.order.alert_message}}"}</code>.
            </li>
            <li>
              The Paper Trading broker will execute simulated buy/sell/exit orders as the
              strategy fires. Watch fills and P&amp;L directly in the Trading Panel.
            </li>
          </ol>

          <h2>3. Automate with a real broker (Pro &amp; Elite)</h2>
          <p>
            For live execution, point the alert&apos;s <strong>Webhook URL</strong> at your
            broker or an automation bridge that accepts TradingView webhooks. The alert
            message already carries the ticker, side, quantity, and price — no extra
            templating required.
          </p>
          <pre><code>{`BUY {{ticker}} qty={{strategy.order.contracts}} @ {{close}}
CLOSE LONG {{ticker}} @ {{close}}
FLATTEN {{ticker}} @ {{close}}`}</code></pre>
          <p>
            Pro and Elite plans include a walkthrough for wiring these alerts into common
            webhook bridges, plus a risk calculator to size positions consistently across
            symbols.
          </p>

          <h2>4. Key settings to tune</h2>
          <ul>
            <li><strong>Min expected move (%)</strong> — anti-penny-trade filter; raise it for fewer, bigger trades.</li>
            <li><strong>Min ATR (% of price)</strong> — rejects quiet, low-volatility markets.</li>
            <li><strong>Risk per trade (%)</strong> — equity risked per trade, drives position size.</li>
            <li><strong>Reward:Risk target</strong> — take-profit distance as a multiple of the stop.</li>
            <li><strong>Trading window / force-flat window</strong> — when entries are allowed and when all positions are closed.</li>
          </ul>

          <h2>Need help?</h2>
          <p>
            Pro and Elite subscribers get email support — reply to your receipt email or
            use the contact link in your billing portal. See the{" "}
            <a href="/faq">FAQ</a> for common questions first.
          </p>
        </div>
      </div>
    </section>
  );
}
