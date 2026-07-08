# FIFA World Cup 2026 Player Performance — Data Quality Audit & Modeling Report

Source file: `fifa_world_cup_2026_player_performance.csv` — 54,600 player-match
rows, 75 columns, 1,248 unique players, 1,050 matches. The data is clearly
**synthetically generated** (randomized name combinations like "Rodri Fati" /
"Ansu Le Normand", 1,050 matches for a 48-team World Cup that only plays 104
matches in reality, and several internally-inconsistent fields documented
below) rather than real tournament data, but the same cleaning + modeling
approach applies regardless of the data's origin.

## 1. Data quality issues found

| # | Issue | Scale | Fix applied |
|---|-------|-------|-------------|
| 1 | `pass_accuracy` disagrees with `successful_passes / total_passes` by more than 5 points | 3,865 / 31,504 rows with passes attempted (12.3%) | Recomputed from the raw counts |
| 2 | `goals > shots_on_target`, or a goal with `shots == 0` (logically impossible) | 2,254 rows over the limit; 851 rows with 0 shots | `shots_on_target = max(shots_on_target, goals)`, `shots = max(shots, shots_on_target)` |
| 3 | `total_goals_tournament` / `total_assists_tournament` / `total_minutes_tournament` don't match the sum of a player's own match rows in this file | Goals mismatched for 829 / 1,248 players; **minutes mismatched for all 1,248** (avg. off by ~1,316 minutes — these columns reference a much larger set of matches than the file contains) | Dropped and recomputed as real sums over the match rows actually present |
| 4 | 42.2% of rows are unused substitutes: `minutes_played == 0` and every single stat, including `player_rating`, is exactly 0 | 23,042 / 54,600 rows | Flagged with a `played` column; excluded from the rating-model training table (they're free 0→0 predictions, not signal) |
| 5 | `performance_score`, `tournament_rating`, and six `*_score` / `*_contribution` columns correlate 0.90–0.93 with `player_rating` (in fact `player_rating ≈ performance_score / 10 ± noise`, R²=0.86 on that single-variable fit) | 8 columns | Excluded from the feature set used to predict `player_rating` — using them would be predicting the target from a rescaled copy of itself, not from physical/technical inputs |
| 6 | GK `save_percentage` doesn't track `saves / (saves + goals_conceded)` well (r=0.49) | goalkeeper rows | Recomputed from the raw counts, same treatment as pass accuracy |

No missing values, no duplicate rows, and per-player static attributes (name,
age, height, weight, position, club, market value, …) are 100% consistent
across a player's own rows — those parts of the data are clean.

## 2. What was built

Everything — cleaning, feature engineering, and modeling — lives in a
single, commented script: **`pipeline.py`**. Run `python3 pipeline.py` and
it produces:

- **`fifa_player_match_cleaned_full.csv`** — every original row, all fixes
  from the table above applied, plus a `played` flag and engineered columns
  (efficiency ratios, per-90-minute rates).
- **`fifa_player_match_model_ready.csv`** — the same, filtered to
  `played == 1` (31,558 rows), just the columns used for modeling.
- **`fifa_player_level_aggregated.csv`** — one row per player (1,248 rows),
  aggregating each player's own match rows into real career-in-tournament
  totals and rates, joined to their static bio/market-value fields.
- **`model_results.json`** — the metrics table below, regenerated fresh
  each run.

Modeling is deliberately kept to one model family and one metric so the
before/after comparison is easy to present: **Ridge regression** (a
regularized linear model) evaluated by **Mean Absolute Error (MAE)**, in
the target's own units (rating points, or EUR). Same train/test split
(80/20, `random_state=42`) within each comparison so sample size never
confounds the result — only data quality changes. Lower MAE is better.

## 3. Results — predicting `player_rating` (match-level)

Trained only on rows where the player actually played, physical stats
(age, height, weight, distance covered, sprint distance, top speed,
accelerations/decelerations, stamina) + technical stats (goals, passes,
tackles, dribbles, …) + position/foot. The leakage columns from issue #5
above are never included.

| Run | MAE (rating points) | What changed |
|---|---|---|
| A — raw fields | 0.5232 | Exactly as shipped (buggy pass_accuracy, inconsistent shots/goals) |
| B — fixed fields | 0.5234 | Issue #1/#2/#6 fixes applied (barely moves the needle — only ~4-12% of rows were affected and the noise was small) |
| C — + engineered features | **0.5157** | + shot/dribble/cross/aerial efficiency ratios and per-90-minute rates |

Feature engineering (C vs A) cuts MAE by about 1.4% — a small but genuine
improvement. Consistency fixes alone (B) had essentially no effect on this
target because the corrupted rows were a small minority — but they still
matter for anyone reading individual rows or building other features from
them.

**Pitfall, not an improvement:** training the same raw features on the full
54,600-row file (i.e. including the 42.2% bench rows) drops MAE to
**0.3666**. That looks like a big win but isn't one — it's the model
trivially learning "0 minutes played → rating 0" on nearly half the data.
Any pipeline that reports a headline MAE without excluding those rows is
overstating how well it predicts actual performance.

## 4. Results — predicting `market_value_eur` (player-level)

Target modeled as `log1p(market_value_eur)` (values span €528K–€200M).

| Run | MAE (EUR) | What changed |
|---|---|---|
| A — original fabricated tournament totals | €18,221,757 | Bio + the `total_*` columns exactly as shipped |
| B — recomputed real totals (same fields, correct values) | €15,927,023 | Issue #3 fix applied — same feature names, correct values |
| C — B + engineered per-player performance features | **€10,937,387** | + avg rating, shot/dribble/aerial efficiency, top speed, matches played, goals/assists per 90 |

Recomputing the fabricated `total_*` columns already cuts MAE by about
€2.3M (12.6%). Adding engineered performance features on top of that cuts
it by a further €5M — a **40% reduction in mean absolute error overall**
(€18.2M → €10.9M), and it comes entirely from data quality and feature
engineering, not a fancier model — Ridge regression is the only model used
throughout.

## 5. Takeaways

1. **The composite score columns are leakage for rating prediction** — don't
   feed `performance_score` or the `*_score`/`*_contribution` fields into a
   model meant to predict `player_rating` from physical/technical stats.
2. **Don't train on unused-substitute rows** without a flag — they make MAE
   look far better than it really is, with zero real signal behind it.
3. **The provided tournament aggregate totals are unreliable**; recomputing
   them from the match-level rows already present is both more correct and,
   empirically, far more predictive.
4. **Efficiency ratios and per-90 rates beat raw counts** for both targets —
   they normalize away playing-time variance that raw counts don't.
5. All of the above improvement came from data quality and feature
   engineering alone — the model (Ridge regression) never changed.
