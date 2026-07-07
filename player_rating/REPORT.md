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

`clean_data.py` produces three files from the raw CSV:

- **`fifa_player_match_cleaned_full.csv`** — every original row, all fixes
  from the table above applied, plus a `played` flag and engineered columns
  (efficiency ratios, per-90-minute rates).
- **`fifa_player_match_model_ready.csv`** — the same, filtered to
  `played == 1` (31,558 rows), just the columns used for modeling.
- **`fifa_player_level_aggregated.csv`** — one row per player (1,248 rows),
  aggregating each player's own match rows into real career-in-tournament
  totals and rates, joined to their static bio/market-value fields.

`train_models.py` trains three model families — Ridge (linear),
HistGradientBoostingRegressor (nonlinear tree ensemble), and a small
feedforward neural network (PyTorch: Linear→ReLU→Dropout ×2, Adam
optimizer, early-stopped on an internal validation split) — on
progressively cleaner feature sets, same train/test split (80/20,
`random_state=42`) within each comparison so sample size never confounds
the result — only data quality changes.

## 3. Results — predicting `player_rating` (match-level)

Trained only on rows where the player actually played, physical stats
(age, height, weight, distance covered, sprint distance, top speed,
accelerations/decelerations, stamina) + technical stats (goals, passes,
tackles, dribbles, …) + position/foot. The leakage columns from issue #5
above are never included.

| Run | Ridge R² | HistGBM R² | NeuralNet R² | What changed |
|---|---|---|---|---|
| A — raw fields | 0.203 | 0.212 | 0.207 | Exactly as shipped (buggy pass_accuracy, inconsistent shots/goals) |
| B — fixed fields | 0.203 | 0.211 | 0.208 | Issue #1/#2/#6 fixes applied (barely moves the needle — only ~4-12% of rows were affected and the noise was small) |
| C — + engineered features | **0.227** | **0.230** | **0.225** | + shot/dribble/cross/aerial efficiency ratios and per-90-minute rates |

Feature engineering (C vs A) is a genuine ~8-13% relative improvement in
explained variance across all three model families. Consistency fixes alone
(B) had negligible effect on this target because the corrupted rows were a
small minority — but they still matter for anyone reading individual rows or
building other features from them. On 31,558 rows all three model families
land within ~0.01 R² of each other — there's enough data here that model
choice barely matters; the ceiling is set by how noisy the synthetic target
is relative to the inputs, not by model capacity.

**Pitfall, not an improvement:** training the same raw features on the full
54,600-row file (i.e. including the 42.2% bench rows) pushes R² to
**0.967 (Ridge) / 0.976 (HistGBM) / 0.974 (NeuralNet)**. That is not a better
model — it is the model trivially learning "0 minutes played → rating 0" on
nearly half the data. Any pipeline that reports headline accuracy without
excluding those rows is overstating how well it predicts actual performance.

## 4. Results — predicting `market_value_eur` (player-level)

Target modeled as `log1p(market_value_eur)` (values span €528K–€200M).

| Run | Ridge R² (log) | HistGBM R² (log) | NeuralNet R² (log) | MAE (EUR, best model) |
|---|---|---|---|---|
| A — original fabricated tournament totals | 0.096 | -0.061 | -0.305 | €18.2M |
| B — recomputed real totals (same fields, correct values) | 0.315 | 0.209 | 0.207 | €15.9M |
| C — B + engineered per-player performance features | **0.726** | 0.671 | 0.410 | **€10.9M** |

The original `total_*` columns are actively harmful — a model trained on
them does *worse than predicting the mean* (negative R² in EUR space for
Ridge and HistGBM). Recomputing them from real match data already roughly
triples R². Adding engineered features (average rating, shot/dribble/aerial
efficiency, top speed, matches played, goals/assists per 90) built from the
cleaned match-level table brings Ridge's R² from 0.10 to 0.73 and cuts mean
absolute error from €18.2M to €10.9M — the single biggest accuracy gain in
this whole exercise, and it comes entirely from data quality and feature
engineering, not a fancier model.

**The neural network underperforms here, and it's instructive why.** In log
space it's competitive at 1,248 rows but never wins; in raw EUR terms it's
far worse than Ridge/HistGBM at every stage — R²(EUR) is **-109** on run A
and **-1.09** even on the best feature set (C), against Ridge's +0.65.
`expm1()` on the log-scale prediction amplifies any residual log-space error
multiplicatively, and with only ~1,000 training rows and no early-stopping
safety net beyond the small internal validation split, the network
occasionally produces a wild outlier prediction for a high-value player that
dominates the EUR-space error. Neural nets are data-hungry; ~1,248 players
with ~20 features is exactly the regime where a regularized linear model or
a shallow tree ensemble out-generalizes one. (On the 31,558-row match-level
rating task above, with ~30x more training data, the same network is
competitive with the other two.)

## 5. Takeaways

1. **The composite score columns are leakage for rating prediction** — don't
   feed `performance_score` or the `*_score`/`*_contribution` fields into a
   model meant to predict `player_rating` from physical/technical stats.
2. **Don't train on unused-substitute rows** without a flag — they inflate
   accuracy metrics with zero real signal.
3. **The provided tournament aggregate totals are unreliable**; recomputing
   them from the match-level rows already present is both more correct and,
   empirically, far more predictive.
4. **Efficiency ratios and per-90 rates beat raw counts** for both targets —
   they normalize away playing-time variance that raw counts don't.
5. A linear model (Ridge) matched or beat gradient boosting and a neural
   network on the smaller, more curated market-value table (1,248 rows,
   ~20 features) — more data quality and better features mattered more than
   model complexity here.
6. **Match model capacity to data size.** The neural network ties
   Ridge/HistGBM on the 31,558-row rating task but is clearly the worst
   choice on the 1,248-row market-value task (catastrophically so once
   converted back to EUR) — with this little data a simpler, more
   regularized model generalizes better than a deep-learning approach.
