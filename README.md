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

## What it does

- **Trades only high-quality setups** — requires trend + momentum + volatility
  + trend-strength + higher-timeframe direction + participation to all agree
  before entering:
  - Trend: Fast EMA vs Slow EMA, filtered by a 100-EMA regime filter.
  - Momentum: RSI threshold + (optional) MACD agreement.
  - Trend strength: minimum ADX, to reject choppy/range-bound conditions where
    crossover systems whipsaw most.
  - Higher-timeframe agreement: price must be on the correct side of its EMA
    on a slower timeframe too (default 15m), cutting counter-trend entries.
  - Volatility: ATR must clear a minimum % of price (quiet market skipped)
    *and* stay under a maximum (news-spike / unreliable-fill conditions
    skipped).
  - Participation: current volume must be above a relative-volume threshold,
    so moves without real volume behind them are ignored.
- **Anti-penny-trade filter** — a setup is rejected unless its take-profit
  distance clears a configurable minimum (`Min expected move %`). This is the
  core "no penny trading" rule: small moves that wouldn't beat commission +
  slippage never get an order.
- **Risk-first position sizing** — each trade risks a fixed % of equity based on
  the ATR stop distance, so size scales with volatility instead of being fixed.
- **Reward:Risk > 1 targets** — take-profit defaults to 2× the stop distance to
  keep winners larger than losers (positive expectancy).
- **Ratcheting chandelier trail after 1R** — once a trade is 1R in profit, the
  stop locks to breakeven and then trails using the highest high / lowest low
  *since entry* (not just the current bar), and only ever tightens — it can
  never retreat and give back locked-in profit.
- **Loss discipline** — a bar cooldown after any exit, a consecutive-loss pause,
  and a daily-loss circuit breaker all reduce revenge-trading and tilt-driven
  drawdowns. All three reset at the start of each new session day.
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
| RSI Length / thresholds | 14 / 55 / 45 | Momentum confirmation |
| Require MACD agreement | on | Extra momentum filter |
| **Require min ADX** | on / 20 | **Trend strength**: reject choppy/range-bound markets |
| **Require higher-TF agreement** | on / 15m | Price must agree with its EMA on a slower timeframe |
| **Min expected move (%)** | 0.25 | **Anti-penny-trade**: reject small targets |
| **Min / Max ATR (% of price)** | 0.06 / 0.60 | **Anti-penny-trade**: reject quiet *and* abnormally volatile (news-spike) markets |
| **Require above-average volume** | on / 1.0× | Reject moves without real participation behind them |
| Risk per trade (%) | 1.0 | Equity risked per trade → position size |
| Stop = ATR × | 1.5 | Stop distance |
| Reward:Risk target | 2.0 | Take-profit = stop × this |
| Trail stop after 1R | on | Breakeven + ratcheting chandelier trail, never loosens |
| **Cooldown bars after exit** | 5 | Bars to wait before the next entry (anti-overtrading) |
| **Max consecutive losses** | 3 | Pause new entries for the rest of the day after N losses in a row |
| **Daily loss limit (%)** | 3.0 | Pause new entries for the rest of the day after this much equity is lost |
| Trading window | 0930-1545 | When entries are allowed (exchange time) |
| Force-flat window | 1550-1600 | When all positions are closed |
| Allow Longs / Shorts | on / on | Trade direction |

**To make it stricter (fewer, bigger trades):** raise *Min expected move %*,
*Min ATR %*, *Min ADX*, and *Reward:Risk target*. **To trade more often:**
lower them, or turn off the ADX / higher-timeframe / volume filters.

A purple chart background means new entries are paused by the loss-discipline
circuit breaker (consecutive-loss or daily-loss limit hit) — existing
positions are still managed normally until they exit or are force-flattened.

---

## ⚠️ Disclaimer

This is educational software, **not financial advice**. Backtested results do
not guarantee future performance. Always validate on paper trading before
risking real capital, and size positions according to your own risk tolerance.
