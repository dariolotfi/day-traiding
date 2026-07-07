"""
Data cleaning & feature engineering for the FIFA World Cup 2026 player
performance dataset.

Audit findings that motivate every step below are written up in
REPORT.md. Summary of what's wrong with the raw file and what this
script does about it:

1. `pass_accuracy` disagrees with `successful_passes / total_passes` for
   ~12% of rows that actually attempted a pass -> recomputed from the
   raw counts so the feature is internally consistent.
2. `goals > shots_on_target` (2,254 rows) and `goals > 0` with `shots == 0`
   (851 rows) are logically impossible -> shot counts are lifted to be
   at least consistent with goals scored.
3. `total_goals_tournament`, `total_assists_tournament` and
   `total_minutes_tournament` do not match the sum of each player's own
   match rows (mismatched for 829/1248, 1248/1248 players respectively) ->
   dropped and replaced with real aggregates computed from the match rows.
4. 42.2% of rows are unused-substitute rows (`minutes_played == 0`, every
   stat is 0, `player_rating == 0`). They are trivially "predictable" and
   dilute the signal for a rating model, so they are split into their own
   flag and excluded from the match-level modeling table (kept in the
   full cleaned table for completeness).
5. `performance_score`, `tournament_rating` and the *_contribution /
   *_score composite columns correlate at 0.9+ with `player_rating`
   (in fact `player_rating` ~= `performance_score` / 10 plus noise) ->
   these are downstream derivatives of the rating itself, not physical or
   technical inputs, so they are excluded from the model feature set to
   avoid leakage. They're kept in the cleaned CSV for reference, just
   flagged.
6. Efficiency ratios (shot accuracy, dribble success rate, cross accuracy,
   aerial duel win rate, goal conversion) and per-90-minute rates are
   engineered from the raw counts, which gives the model normalized,
   less-noisy signal instead of raw counts that scale with minutes played.
"""
import numpy as np
import pandas as pd

RAW_PATH = "fifa_world_cup_2026_player_performance.csv"
OUT_MATCH_LEVEL_FULL = "fifa_player_match_cleaned_full.csv"
OUT_MATCH_LEVEL_MODEL = "fifa_player_match_model_ready.csv"
OUT_PLAYER_LEVEL = "fifa_player_level_aggregated.csv"

LEAKAGE_COLS = [
    "performance_score", "tournament_rating", "offensive_contribution",
    "defensive_contribution", "possession_impact", "pressure_resistance",
    "creativity_score", "consistency_score", "clutch_performance_score",
]

PHYSICAL_COLS = [
    "age", "height_cm", "weight_kg", "distance_covered_km",
    "sprint_distance_km", "top_speed_kmh", "accelerations",
    "decelerations", "stamina_score",
]

TECHNICAL_COUNT_COLS = [
    "goals", "assists", "shots", "shots_on_target", "expected_goals_xg",
    "expected_assists_xa", "key_passes", "successful_passes", "total_passes",
    "dribbles_attempted", "successful_dribbles", "crosses",
    "successful_crosses", "tackles", "interceptions", "clearances",
    "blocks", "aerial_duels_won", "aerial_duels_lost", "recoveries",
    "defensive_actions", "fouls_committed", "fouls_suffered",
    "yellow_cards", "red_cards", "offsides", "saves", "save_percentage", "punches",
    "clean_sheet", "goals_conceded", "penalty_saves",
]

RATE_BASE_COLS = [
    "goals", "assists", "shots", "key_passes", "successful_passes",
    "total_passes", "tackles", "interceptions", "recoveries",
]


def fix_internal_consistency(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # (1) pass_accuracy must equal successful/total passes.
    has_passes = df["total_passes"] > 0
    df["pass_accuracy"] = np.where(
        has_passes, df["successful_passes"] / df["total_passes"], 0.0
    )

    # (2) a goal cannot happen without a shot, nor exceed shots on target.
    df["shots_on_target"] = np.maximum(df["shots_on_target"], df["goals"])
    df["shots"] = np.maximum(df["shots"], df["shots_on_target"])

    # Same containment fixes for the other attempted/successful pairs,
    # defensive programming in case future data drops violate it too.
    df["dribbles_attempted"] = np.maximum(df["dribbles_attempted"], df["successful_dribbles"])
    df["crosses"] = np.maximum(df["crosses"], df["successful_crosses"])
    df["total_passes"] = np.maximum(df["total_passes"], df["successful_passes"])

    # Goalkeeper save percentage should reflect shots faced (saves + goals conceded).
    shots_faced = df["saves"] + df["goals_conceded"]
    df["save_percentage"] = np.where(shots_faced > 0, df["saves"] / shots_faced, 0.0)

    return df


def recompute_tournament_aggregates(df: pd.DataFrame) -> pd.DataFrame:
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
    df = df.rename(columns={
        "real_total_goals_tournament": "total_goals_tournament",
        "real_total_assists_tournament": "total_assists_tournament",
        "real_total_minutes_tournament": "total_minutes_tournament",
        "real_matches_played": "matches_played_tournament",
    })
    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    played = df["minutes_played"] > 0
    minutes = df["minutes_played"].clip(lower=1)  # guard div/0, only matters when played==False

    # Efficiency ratios (0 when the attempt count is 0, i.e. no info).
    df["shot_accuracy"] = np.where(df["shots"] > 0, df["shots_on_target"] / df["shots"], 0.0)
    df["goal_conversion"] = np.where(df["shots"] > 0, df["goals"] / df["shots"], 0.0)
    df["dribble_success_rate"] = np.where(
        df["dribbles_attempted"] > 0, df["successful_dribbles"] / df["dribbles_attempted"], 0.0
    )
    df["cross_accuracy"] = np.where(df["crosses"] > 0, df["successful_crosses"] / df["crosses"], 0.0)
    aerial_total = df["aerial_duels_won"] + df["aerial_duels_lost"]
    df["aerial_win_rate"] = np.where(aerial_total > 0, df["aerial_duels_won"] / aerial_total, 0.0)

    # Per-90-minute rates, winsorized at the 99th percentile among played
    # rows so a 5-minute cameo goal doesn't blow up the scale.
    for col in RATE_BASE_COLS:
        per90 = np.where(played, df[col] * 90.0 / minutes, 0.0)
        cap = np.quantile(per90[played], 0.99) if played.any() else 0.0
        df[f"{col}_per90"] = np.clip(per90, 0, cap)

    return df


def build_match_level_tables(df: pd.DataFrame):
    df = fix_internal_consistency(df)
    df = recompute_tournament_aggregates(df)
    df = engineer_features(df)
    df["played"] = (df["minutes_played"] > 0).astype(int)

    full = df.copy()

    model_cols = (
        ["player_id", "player_name", "position", "preferred_foot", "played", "player_rating"]
        + PHYSICAL_COLS
        + TECHNICAL_COUNT_COLS
        + ["pass_accuracy", "shot_accuracy", "goal_conversion", "dribble_success_rate",
           "cross_accuracy", "aerial_win_rate"]
        + [f"{c}_per90" for c in RATE_BASE_COLS]
    )
    model_ready = full.loc[full["played"] == 1, model_cols].reset_index(drop=True)
    return full, model_ready


def build_player_level_table(full: pd.DataFrame) -> pd.DataFrame:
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
    # Players who never took the pitch have no "played" rows to aggregate.
    perf_cols = perf.columns
    player_df[perf_cols] = player_df[perf_cols].fillna(0.0)
    return player_df


def main():
    raw = pd.read_csv(RAW_PATH)
    full, model_ready = build_match_level_tables(raw)
    player_level = build_player_level_table(full)

    full.to_csv(OUT_MATCH_LEVEL_FULL, index=False)
    model_ready.to_csv(OUT_MATCH_LEVEL_MODEL, index=False)
    player_level.to_csv(OUT_PLAYER_LEVEL, index=False)

    print(f"Raw rows: {len(raw)}")
    print(f"Cleaned full match-level rows: {len(full)} -> {OUT_MATCH_LEVEL_FULL}")
    print(f"Model-ready match-level rows (played==1): {len(model_ready)} -> {OUT_MATCH_LEVEL_MODEL}")
    print(f"Player-level aggregated rows: {len(player_level)} -> {OUT_PLAYER_LEVEL}")


if __name__ == "__main__":
    main()
