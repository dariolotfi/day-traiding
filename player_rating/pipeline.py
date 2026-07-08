"""
FIFA World Cup 2026 player performance - data cleaning + Ridge regression.

ONE FILE, TWO JOBS:
  1. Clean the raw CSV (fix internal inconsistencies, drop leakage columns,
     engineer better features) and write the cleaned tables back out.
  2. Train Ridge regression on both a target player rating (per match) and
     market value (per player), comparing "raw" vs "cleaned" data with a
     single metric: Mean Absolute Error (MAE). Lower MAE = better.

Everything below is one script on purpose (for presenting end to end), split
into clearly-labeled sections you can walk through in order.

Run it with:  python3 pipeline.py
"""

import json

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RANDOM_STATE = 42  # fixed seed everywhere so every run/demo reproduces exactly

RAW_PATH = "fifa_world_cup_2026_player_performance.csv"
OUT_MATCH_LEVEL_FULL = "fifa_player_match_cleaned_full.csv"
OUT_MATCH_LEVEL_MODEL = "fifa_player_match_model_ready.csv"
OUT_PLAYER_LEVEL = "fifa_player_level_aggregated.csv"


# ======================================================================
# SECTION 1 - COLUMN GROUPS
# ======================================================================
# Composite "score" columns that turned out to be near-duplicates of the
# rating we're trying to predict (see SECTION 2, issue #5). They must never
# be fed into the model - that would be cheating, not predicting.
LEAKAGE_COLS = [
    "performance_score", "tournament_rating", "offensive_contribution",
    "defensive_contribution", "possession_impact", "pressure_resistance",
    "creativity_score", "consistency_score", "clutch_performance_score",
]

# Physical attributes: body + movement/fitness stats for that match.
PHYSICAL_COLS = [
    "age", "height_cm", "weight_kg", "distance_covered_km",
    "sprint_distance_km", "top_speed_kmh", "accelerations",
    "decelerations", "stamina_score",
]

# Technical stats: what the player actually did on the ball / in the game.
TECHNICAL_RAW_COLS = [
    "goals", "assists", "shots", "shots_on_target", "expected_goals_xg",
    "expected_assists_xa", "key_passes", "successful_passes", "total_passes",
    "pass_accuracy", "dribbles_attempted", "successful_dribbles", "crosses",
    "successful_crosses", "tackles", "interceptions", "clearances", "blocks",
    "aerial_duels_won", "aerial_duels_lost", "recoveries", "defensive_actions",
    "fouls_committed", "fouls_suffered", "yellow_cards", "red_cards",
    "offsides", "saves", "save_percentage", "punches", "clean_sheet",
    "goals_conceded", "penalty_saves",
]

# Rate stats we engineer per 90 minutes, so a 90-minute starter and a
# 20-minute substitute are compared fairly instead of by raw counts.
RATE_BASE_COLS = [
    "goals", "assists", "shots", "key_passes", "successful_passes",
    "total_passes", "tackles", "interceptions", "recoveries",
]

ENGINEERED_COLS = [
    "shot_accuracy", "goal_conversion", "dribble_success_rate",
    "cross_accuracy", "aerial_win_rate",
] + [f"{c}_per90" for c in RATE_BASE_COLS]

CAT_COLS = ["position", "preferred_foot"]


# ======================================================================
# SECTION 2 - DATA CLEANING
# ======================================================================
# The raw CSV has several internally-inconsistent fields. Each fix below
# is paired with the audit finding that justified it:
#
#   1. `pass_accuracy` disagreed with successful_passes/total_passes for
#      ~12% of rows that attempted a pass -> recompute it directly.
#   2. `goals` could exceed `shots_on_target`, or be > 0 with `shots == 0`
#      (2,254 and 851 rows respectively - logically impossible) -> lift
#      shot counts so they stay consistent with goals scored.
#   3. `total_goals/assists/minutes_tournament` didn't match the sum of a
#      player's own match rows in this file (minutes were off for ALL
#      1,248 players) -> drop them and recompute real sums.
#   4. GK `save_percentage` barely tracked saves/(saves+goals_conceded)
#      (r=0.49) -> recompute it the same way as pass accuracy.
#
# See REPORT.md for the full audit with row counts.

def fix_internal_consistency(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Fix 1: pass accuracy must equal successful / total passes.
    has_passes = df["total_passes"] > 0
    df["pass_accuracy"] = np.where(
        has_passes, df["successful_passes"] / df["total_passes"], 0.0
    )

    # Fix 2: a goal cannot happen without a shot, nor exceed shots on target.
    df["shots_on_target"] = np.maximum(df["shots_on_target"], df["goals"])
    df["shots"] = np.maximum(df["shots"], df["shots_on_target"])
    # Same containment logic applied to the other attempted/successful pairs.
    df["dribbles_attempted"] = np.maximum(df["dribbles_attempted"], df["successful_dribbles"])
    df["crosses"] = np.maximum(df["crosses"], df["successful_crosses"])
    df["total_passes"] = np.maximum(df["total_passes"], df["successful_passes"])

    # Fix 4: goalkeeper save percentage should reflect shots actually faced.
    shots_faced = df["saves"] + df["goals_conceded"]
    df["save_percentage"] = np.where(shots_faced > 0, df["saves"] / shots_faced, 0.0)

    return df


def recompute_tournament_aggregates(df: pd.DataFrame) -> pd.DataFrame:
    """Fix 3: replace the fabricated total_* columns with real sums over
    the match rows that are actually present for each player."""
    df = df.copy()
    real_agg = df.groupby("player_id").agg(
        real_total_goals_tournament=("goals", "sum"),
        real_total_assists_tournament=("assists", "sum"),
        real_total_minutes_tournament=("minutes_played", "sum"),
        real_matches_played=("minutes_played", lambda s: int((s > 0).sum())),
    )
    df = df.drop(
        columns=["total_goals_tournament", "total_assists_tournament", "total_minutes_tournament"]
    ).merge(real_agg, left_on="player_id", right_index=True, how="left")
    return df.rename(columns={
        "real_total_goals_tournament": "total_goals_tournament",
        "real_total_assists_tournament": "total_assists_tournament",
        "real_total_minutes_tournament": "total_minutes_tournament",
        "real_matches_played": "matches_played_tournament",
    })


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Turn raw counts into efficiency ratios and per-90-minute rates,
    which carry more signal than raw counts that just scale with minutes
    played."""
    df = df.copy()
    played = df["minutes_played"] > 0
    minutes = df["minutes_played"].clip(lower=1)  # guard divide-by-zero

    df["shot_accuracy"] = np.where(df["shots"] > 0, df["shots_on_target"] / df["shots"], 0.0)
    df["goal_conversion"] = np.where(df["shots"] > 0, df["goals"] / df["shots"], 0.0)
    df["dribble_success_rate"] = np.where(
        df["dribbles_attempted"] > 0, df["successful_dribbles"] / df["dribbles_attempted"], 0.0
    )
    df["cross_accuracy"] = np.where(df["crosses"] > 0, df["successful_crosses"] / df["crosses"], 0.0)
    aerial_total = df["aerial_duels_won"] + df["aerial_duels_lost"]
    df["aerial_win_rate"] = np.where(aerial_total > 0, df["aerial_duels_won"] / aerial_total, 0.0)

    # Per-90 rates, winsorized at the 99th percentile among played rows so a
    # 5-minute cameo goal doesn't produce an absurd rate.
    for col in RATE_BASE_COLS:
        per90 = np.where(played, df[col] * 90.0 / minutes, 0.0)
        cap = np.quantile(per90[played], 0.99) if played.any() else 0.0
        df[f"{col}_per90"] = np.clip(per90, 0, cap)

    return df


def build_match_level_tables(df: pd.DataFrame):
    """Returns (full cleaned table, model-ready table with only played rows)."""
    df = fix_internal_consistency(df)
    df = recompute_tournament_aggregates(df)
    df = engineer_features(df)
    # Fix (data pitfall): 42.2% of rows are unused substitutes - minutes
    # played is 0 and every stat, including the rating, is trivially 0.
    # Flag them and exclude from model training (see run D in SECTION 3).
    df["played"] = (df["minutes_played"] > 0).astype(int)

    full = df.copy()
    model_cols = (
        ["player_id", "player_name", "position", "preferred_foot", "played", "player_rating"]
        + PHYSICAL_COLS + TECHNICAL_RAW_COLS + ENGINEERED_COLS
    )
    model_ready = full.loc[full["played"] == 1, model_cols].reset_index(drop=True)
    return full, model_ready


def build_player_level_table(full: pd.DataFrame) -> pd.DataFrame:
    """One row per player: bio + market value + real aggregated performance,
    used for the market-value model in SECTION 3."""
    static = full.drop_duplicates("player_id").set_index("player_id")[
        ["player_name", "age", "nationality", "position", "height_cm", "weight_kg",
         "preferred_foot", "club_name", "market_value_eur",
         "total_goals_tournament", "total_assists_tournament",
         "total_minutes_tournament", "matches_played_tournament"]
    ]

    played = full[full["played"] == 1]
    perf = played.groupby("player_id").agg(
        avg_player_rating=("player_rating", "mean"),
        best_player_rating=("player_rating", "max"),
        avg_pass_accuracy=("pass_accuracy", "mean"),
        avg_shot_accuracy=("shot_accuracy", "mean"),
        avg_dribble_success_rate=("dribble_success_rate", "mean"),
        avg_aerial_win_rate=("aerial_win_rate", "mean"),
        avg_distance_covered_km=("distance_covered_km", "mean"),
        avg_top_speed_kmh=("top_speed_kmh", "mean"),
        avg_stamina_score=("stamina_score", "mean"),
        total_shots=("shots", "sum"),
        total_key_passes=("key_passes", "sum"),
        total_tackles=("tackles", "sum"),
        total_interceptions=("interceptions", "sum"),
        total_recoveries=("recoveries", "sum"),
        total_yellow_cards=("yellow_cards", "sum"),
        total_red_cards=("red_cards", "sum"),
        player_of_match_awards=("player_of_match_awards", "max"),
    )

    player_df = static.join(perf).reset_index()
    player_df["goals_per90"] = np.where(
        player_df["total_minutes_tournament"] > 0,
        90 * player_df["total_goals_tournament"] / player_df["total_minutes_tournament"], 0.0,
    )
    player_df["assists_per90"] = np.where(
        player_df["total_minutes_tournament"] > 0,
        90 * player_df["total_assists_tournament"] / player_df["total_minutes_tournament"], 0.0,
    )
    player_df[perf.columns] = player_df[perf.columns].fillna(0.0)
    return player_df


# ======================================================================
# SECTION 3 - RIDGE REGRESSION + MAE
# ======================================================================
# One model family (Ridge, a regularized linear regression) and one metric
# (Mean Absolute Error, in the target's own units) - kept deliberately
# simple for presenting. Every comparison below trains on the *same* rows
# and the *same* train/test split, so the only thing that changes is data
# quality / feature engineering, not sample size or randomness.

def make_ridge_pipeline(num_cols, cat_cols):
    """StandardScaler for numeric columns + one-hot for categoricals, feeding
    into Ridge regression. Wrapped in a Pipeline so preprocessing is always
    fit on train data only (no leakage from the test set)."""
    pre = ColumnTransformer([
        ("num", StandardScaler(), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
    ])
    return Pipeline([("pre", pre), ("model", Ridge(alpha=1.0, random_state=RANDOM_STATE))])


def evaluate(name, X_train, X_test, y_train, y_test, num_cols, cat_cols, results, target):
    pipe = make_ridge_pipeline(num_cols, cat_cols)
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    mae = mean_absolute_error(y_test, pred)
    print(f"[{name:28s}] MAE = {mae:8.4f}  (n_test={len(y_test)})")
    results.append({"target": target, "run": name, "model": "Ridge", "mae": mae, "n_test": len(y_test)})
    return mae


def run_player_rating_experiments(model_ready: pd.DataFrame, raw: pd.DataFrame, results):
    print("\n=== player_rating: raw vs fixed vs engineered (same played rows) ===")
    y = model_ready["player_rating"]
    train_idx, test_idx = train_test_split(model_ready.index, test_size=0.2, random_state=RANDOM_STATE)

    # A. raw physical/technical columns exactly as they appear in the
    #    original CSV (buggy pass_accuracy, inconsistent shots/goals).
    raw_played = raw[raw.minutes_played > 0].reset_index(drop=True)
    assert len(raw_played) == len(model_ready)  # same rows, same order
    Xa = raw_played[PHYSICAL_COLS + TECHNICAL_RAW_COLS + CAT_COLS]
    evaluate("A raw fields", Xa.loc[train_idx], Xa.loc[test_idx], y.loc[train_idx], y.loc[test_idx],
              PHYSICAL_COLS + TECHNICAL_RAW_COLS, CAT_COLS, results, "player_rating")

    # B. same feature set, internal-consistency bugs fixed.
    Xb = model_ready[PHYSICAL_COLS + TECHNICAL_RAW_COLS + CAT_COLS]
    evaluate("B fixed fields", Xb.loc[train_idx], Xb.loc[test_idx], y.loc[train_idx], y.loc[test_idx],
              PHYSICAL_COLS + TECHNICAL_RAW_COLS, CAT_COLS, results, "player_rating")

    # C. fixed fields + engineered efficiency ratios / per-90 rates.
    Xc = model_ready[PHYSICAL_COLS + TECHNICAL_RAW_COLS + ENGINEERED_COLS + CAT_COLS]
    evaluate("C engineered", Xc.loc[train_idx], Xc.loc[test_idx], y.loc[train_idx], y.loc[test_idx],
              PHYSICAL_COLS + TECHNICAL_RAW_COLS + ENGINEERED_COLS, CAT_COLS, results, "player_rating")

    # D. pitfall: train on the full raw file INCLUDING the 42.2% bench rows
    #    (minutes_played == 0, every stat and the rating itself are 0).
    #    This isn't a better model - it's the model trivially learning
    #    "0 minutes -> 0 rating" on nearly half the data.
    print("\n=== player_rating: pitfall of keeping unused-substitute rows ===")
    yd = raw["player_rating"]
    Xd = raw[PHYSICAL_COLS + TECHNICAL_RAW_COLS + CAT_COLS]
    train_idx_d, test_idx_d = train_test_split(raw.index, test_size=0.2, random_state=RANDOM_STATE)
    evaluate("D raw incl. bench rows (pitfall)", Xd.loc[train_idx_d], Xd.loc[test_idx_d], yd.loc[train_idx_d], yd.loc[test_idx_d],
              PHYSICAL_COLS + TECHNICAL_RAW_COLS, CAT_COLS, results, "player_rating")


def run_market_value_experiments(player_level: pd.DataFrame, raw: pd.DataFrame, results):
    print("\n=== market_value_eur: fabricated totals vs recomputed real totals ===")
    raw_static = raw.drop_duplicates("player_id").set_index("player_id")[
        ["age", "height_cm", "weight_kg", "position", "preferred_foot",
         "total_goals_tournament", "total_assists_tournament",
         "total_minutes_tournament", "player_of_match_awards"]
    ].reset_index()

    # Market value spans EUR 528K-200M, so we model log1p(value) and convert
    # predictions back with expm1() before computing MAE in real EUR.
    y_log = np.log1p(player_level["market_value_eur"])
    y_eur = player_level["market_value_eur"]
    train_idx, test_idx = train_test_split(player_level.index, test_size=0.2, random_state=RANDOM_STATE)

    bio_cols = ["age", "height_cm", "weight_kg"]
    cat_cols = ["position", "preferred_foot"]
    fab_cols = ["total_goals_tournament", "total_assists_tournament", "total_minutes_tournament", "player_of_match_awards"]

    # A. bio + the original fabricated tournament totals.
    Xa = raw_static[bio_cols + fab_cols + cat_cols]
    evaluate_market_value("A fabricated totals", Xa, y_log, y_eur, train_idx, test_idx, bio_cols + fab_cols, cat_cols, results)

    # B. bio + recomputed real totals (same field names, correct values).
    Xb = player_level[bio_cols + fab_cols + cat_cols]
    evaluate_market_value("B real totals", Xb, y_log, y_eur, train_idx, test_idx, bio_cols + fab_cols, cat_cols, results)

    # C. bio + real totals + engineered per-player performance features.
    perf_cols = [
        "avg_player_rating", "best_player_rating", "avg_pass_accuracy",
        "avg_shot_accuracy", "avg_dribble_success_rate", "avg_aerial_win_rate",
        "avg_distance_covered_km", "avg_top_speed_kmh", "avg_stamina_score",
        "total_shots", "total_key_passes", "total_tackles", "total_interceptions",
        "total_recoveries", "matches_played_tournament", "goals_per90", "assists_per90",
    ]
    Xc = player_level[bio_cols + fab_cols + perf_cols + cat_cols]
    evaluate_market_value("C real + engineered", Xc, y_log, y_eur, train_idx, test_idx,
                           bio_cols + fab_cols + perf_cols, cat_cols, results)


def evaluate_market_value(name, X, y_log, y_eur, train_idx, test_idx, num_cols, cat_cols, results):
    pipe = make_ridge_pipeline(num_cols, cat_cols)
    pipe.fit(X.loc[train_idx], y_log.loc[train_idx])
    pred_log = pipe.predict(X.loc[test_idx])
    pred_eur = np.expm1(pred_log)
    mae_eur = mean_absolute_error(y_eur.loc[test_idx], pred_eur)
    print(f"[{name:28s}] MAE = EUR {mae_eur:>13,.0f}  (n_test={len(test_idx)})")
    results.append({"target": "market_value_eur", "run": name, "model": "Ridge", "mae_eur": mae_eur, "n_test": len(test_idx)})
    return mae_eur


# ======================================================================
# MAIN
# ======================================================================

def main():
    raw = pd.read_csv(RAW_PATH)

    # --- clean + save the three output tables ---
    full, model_ready = build_match_level_tables(raw)
    player_level = build_player_level_table(full)
    full.to_csv(OUT_MATCH_LEVEL_FULL, index=False)
    model_ready.to_csv(OUT_MATCH_LEVEL_MODEL, index=False)
    player_level.to_csv(OUT_PLAYER_LEVEL, index=False)
    print(f"Raw rows: {len(raw)}")
    print(f"Cleaned full match-level rows: {len(full)} -> {OUT_MATCH_LEVEL_FULL}")
    print(f"Model-ready match-level rows (played==1): {len(model_ready)} -> {OUT_MATCH_LEVEL_MODEL}")
    print(f"Player-level aggregated rows: {len(player_level)} -> {OUT_PLAYER_LEVEL}")

    # --- train Ridge regression, compare MAE before/after cleaning ---
    results = []
    run_player_rating_experiments(model_ready, raw, results)
    run_market_value_experiments(player_level, raw, results)
    with open("model_results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\nSaved metrics -> model_results.json")


if __name__ == "__main__":
    main()
