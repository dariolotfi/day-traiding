# Profit-Maximizer Day Trading Strategy (TradingView / Pine Script v6)

A calculated, rule-based **intraday strategy** for TradingView that places
buy/sell orders and manages exits automatically. It is built to capture
**meaningful moves, not penny/scalp trades** — every setup must clear a minimum
volatility *and* a minimum target size before an order is allowed.

It runs in TradingView's **Strategy Tester** (backtest) and on the built-in
**Paper Trading** broker (forward-test with simulated fills), and it emits alert
messages you can route to a webhook/broker for live automation.

> **Timeframe: tuned for the 1-minute chart.** All defaults assume a 1m bar
> (faster EMAs, and anti-penny filters scaled to per-minute volatility). Run it
> on a 1m chart for the intended behavior.

---

## Website

[`web/`](web/) contains **AlphaForge**, a Next.js marketing/subscription site
that productizes this strategy (tiered plans, Stripe checkout, setup docs,
FAQ, blog, and legal pages). See [`web/README.md`](web/README.md) to run or
deploy it.

---

## What it does

- **Trades only high-quality setups** — requires trend + momentum + volatility
  to all agree before entering:
  - Trend: Fast EMA vs Slow EMA, filtered by a 200-EMA regime filter.
  - Momentum: RSI threshold + (optional) MACD agreement.
  - Volatility: ATR must be a minimum % of price (a quiet market is skipped).
- **Anti-penny-trade filter** — a setup is rejected unless its take-profit
  distance clears a configurable minimum (`Min expected move %`). This is the
  core "no penny trading" rule: small moves that wouldn't beat commission +
  slippage never get an order.
- **Risk-first position sizing** — each trade risks a fixed % of equity based on
  the ATR stop distance, so size scales with volatility instead of being fixed.
- **Reward:Risk > 1 targets** — take-profit defaults to 2× the stop distance to
  keep winners larger than losers (positive expectancy).
- **Trailing stop after 1R** — once a trade is 1R in profit, the stop trails to
  lock gains and let winners run.
- **True day trading** — entries are restricted to a session window and all
  positions are force-flattened before the close (no overnight risk).

---

## Install & backtest

1. Open TradingView → **Pine Editor**.
2. Paste the contents of [`day_trading_strategy.pine`](day_trading_strategy.pine).
3. Click **Add to chart**.
4. Set the chart to the **1-minute** timeframe (the strategy is tuned for 1m).
5. Open the **Strategy Tester** tab to see the backtest (net profit, win rate,
   profit factor, drawdown, trade list).

> Adjust `initial_capital`, `commission_value`, and `slippage` in the
> `strategy(...)` header to match your account/broker for a realistic backtest.

---

## Paper trading (simulated execution)

1. Add the strategy to your chart (above).
2. Open the bottom **Trading Panel** → select **Paper Trading by TradingView** →
   **Connect**.
3. Create an alert: right-click the chart → **Add alert**, or the alarm icon.
   - **Condition:** select this strategy.
   - **Options:** *Order fills only*.
   - **Message:** `{{strategy.order.alert_message}}`
4. The Paper Trading broker executes the strategy's buy/sell/exit orders with
   simulated money. Watch fills and P&L in the Trading Panel.

For live/automated execution, point the alert's **Webhook URL** at your broker
or bridge (e.g. a broker that accepts TradingView webhooks). The alert message
already carries ticker, side, quantity and price.

---

## Key settings (tune these)

| Setting | Default | What it controls |
|---|---|---|
| Fast / Slow / Trend EMA | 9 / 21 / 100 | Trend detection & regime filter (1m-tuned) |
| RSI Length / thresholds | 14 / 50 / 50 | Momentum confirmation |
| Require MACD agreement | on | Extra momentum filter |
| **Min expected move (%)** | 0.25 | **Anti-penny-trade**: reject small targets |
| **Min ATR (% of price)** | 0.06 | **Anti-penny-trade**: reject quiet markets (1m scale) |
| Risk per trade (%) | 1.0 | Equity risked per trade → position size |
| Stop = ATR × | 1.5 | Stop distance |
| Reward:Risk target | 2.0 | Take-profit = stop × this |
| Trail stop after 1R | on | Lock profit, let winners run |
| Trading window | 0930-1545 | When entries are allowed (exchange time) |
| Force-flat window | 1550-1600 | When all positions are closed |
| Allow Longs / Shorts | on / on | Trade direction |

**To make it stricter (fewer, bigger trades):** raise *Min expected move %*,
*Min ATR %*, and *Reward:Risk target*. **To trade more often:** lower them.

---

## ⚠️ Disclaimer

This is educational software, **not financial advice**. Backtested results do
not guarantee future performance. Always validate on paper trading before
risking real capital, and size positions according to your own risk tolerance.
