"""
Trains and compares models for the two targets requested:

  1. player_rating   (match-level "overall rating" for that appearance)
  2. market_value_eur (player-level market value)

For player_rating we run three progressively-cleaner feature sets on the
*same* rows and the *same* train/test split, so the only thing that
changes between runs is data quality / feature engineering, not sample
size:

  A. raw       - physical/technical columns exactly as shipped in the
                 original CSV (buggy pass_accuracy, goals/shots that can
                 violate goals <= shots_on_target <= shots).
  B. fixed     - same columns, internal-consistency bugs corrected.
  C. engineered- B plus efficiency ratios (shot accuracy, dribble success
                 rate, ...) and per-90-minute rates.

A fourth run (D) trains on the *raw, uncleaned* file including the 42% of
rows where the player never left the bench (all stats 0, rating 0), to show
how those trivial rows inflate R^2 without teaching the model anything
about real performance - i.e. why they were excluded from A-C.

For market_value_eur we compare the player-level aggregate table built
from the fabricated `total_*` columns in the original file against the
one rebuilt from real per-player sums over their match rows (see
clean_data.py for why the originals don't add up).

Every run uses the same three model families: Ridge (linear baseline),
HistGradientBoostingRegressor (nonlinear tree ensemble), and a small
feedforward neural network (PyTorch, trained with Adam + dropout + early
stopping) - 80/20 train/test split, random_state=42 throughout for
reproducibility.
"""
import json

import numpy as np
import pandas as pd
import torch
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from torch import nn

RANDOM_STATE = 42
torch.manual_seed(RANDOM_STATE)


class TorchMLPRegressor(BaseEstimator, RegressorMixin):
    """Small feedforward neural network wrapped to fit sklearn's Pipeline API.

    Architecture: Linear -> ReLU -> Dropout, repeated per hidden layer, then a
    single linear output unit. Trained with Adam + MSE loss and early-stopped
    on an internal validation split so it doesn't just memorize the (small)
    market-value training set.
    """

    def __init__(self, hidden_dims=(128, 64), dropout=0.2, lr=1e-3,
                 weight_decay=1e-5, epochs=300, batch_size=256, patience=20,
                 random_state=RANDOM_STATE):
        self.hidden_dims = hidden_dims
        self.dropout = dropout
        self.lr = lr
        self.weight_decay = weight_decay
        self.epochs = epochs
        self.batch_size = batch_size
        self.patience = patience
        self.random_state = random_state

    def _build_model(self, in_dim):
        layers = []
        prev = in_dim
        for h in self.hidden_dims:
            layers += [nn.Linear(prev, h), nn.ReLU(), nn.Dropout(self.dropout)]
            prev = h
        layers.append(nn.Linear(prev, 1))
        return nn.Sequential(*layers)

    def fit(self, X, y):
        torch.manual_seed(self.random_state)
        X = np.asarray(X, dtype=np.float32)
        y = np.asarray(y, dtype=np.float32).reshape(-1, 1)
        X_tr, X_val, y_tr, y_val = train_test_split(
            X, y, test_size=0.1, random_state=self.random_state
        )

        self.model_ = self._build_model(X.shape[1])
        opt = torch.optim.Adam(self.model_.parameters(), lr=self.lr, weight_decay=self.weight_decay)
        loss_fn = nn.MSELoss()

        X_tr_t, y_tr_t = torch.from_numpy(X_tr), torch.from_numpy(y_tr)
        X_val_t, y_val_t = torch.from_numpy(X_val), torch.from_numpy(y_val)

        best_val, best_state, patience_left = float("inf"), None, self.patience
        n = X_tr_t.shape[0]
        for _ in range(self.epochs):
            self.model_.train()
            perm = torch.randperm(n)
            for start in range(0, n, self.batch_size):
                idx = perm[start:start + self.batch_size]
                opt.zero_grad()
                loss = loss_fn(self.model_(X_tr_t[idx]), y_tr_t[idx])
                loss.backward()
                opt.step()

            self.model_.eval()
            with torch.no_grad():
                val_loss = loss_fn(self.model_(X_val_t), y_val_t).item()
            if val_loss < best_val - 1e-6:
                best_val = val_loss
                best_state = {k: v.clone() for k, v in self.model_.state_dict().items()}
                patience_left = self.patience
            else:
                patience_left -= 1
                if patience_left <= 0:
                    break

        if best_state is not None:
            self.model_.load_state_dict(best_state)
        return self

    def predict(self, X):
        X = np.asarray(X, dtype=np.float32)
        self.model_.eval()
        with torch.no_grad():
            return self.model_(torch.from_numpy(X)).numpy().reshape(-1)

RAW_PATH = "fifa_world_cup_2026_player_performance.csv"
MODEL_READY_PATH = "fifa_player_match_model_ready.csv"
PLAYER_LEVEL_PATH = "fifa_player_level_aggregated.csv"

PHYSICAL_COLS = [
    "age", "height_cm", "weight_kg", "distance_covered_km",
    "sprint_distance_km", "top_speed_kmh", "accelerations",
    "decelerations", "stamina_score",
]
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
ENGINEERED_COLS = [
    "shot_accuracy", "goal_conversion", "dribble_success_rate",
    "cross_accuracy", "aerial_win_rate",
    "goals_per90", "assists_per90", "shots_per90", "key_passes_per90",
    "successful_passes_per90", "total_passes_per90", "tackles_per90",
    "interceptions_per90", "recoveries_per90",
]
CAT_COLS = ["position", "preferred_foot"]


def make_pipeline(model, num_cols, cat_cols):
    pre = ColumnTransformer([
        ("num", StandardScaler(), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols),
    ])
    return Pipeline([("pre", pre), ("model", model)])


def make_models():
    return [
        ("Ridge", Ridge(alpha=1.0, random_state=RANDOM_STATE)),
        ("HistGBM", HistGradientBoostingRegressor(random_state=RANDOM_STATE)),
        ("NeuralNet", TorchMLPRegressor(random_state=RANDOM_STATE)),
    ]


def evaluate(name, X_train, X_test, y_train, y_test, num_cols, cat_cols, results):
    for model_name, model in make_models():
        pipe = make_pipeline(model, num_cols, cat_cols)
        pipe.fit(X_train, y_train)
        pred = pipe.predict(X_test)
        r2 = r2_score(y_test, pred)
        mae = mean_absolute_error(y_test, pred)
        rmse = root_mean_squared_error(y_test, pred)
        results.append({"run": name, "model": model_name, "r2": r2, "mae": mae, "rmse": rmse, "n": len(y_test)})
        print(f"[{name:22s}] {model_name:8s}  R2={r2:6.3f}  MAE={mae:7.4f}  RMSE={rmse:7.4f}  (n_test={len(y_test)})")


def run_player_rating_experiments(results):
    print("\n=== player_rating: raw vs fixed vs engineered (same played rows) ===")
    df = pd.read_csv(MODEL_READY_PATH)
    y = df["player_rating"]

    train_idx, test_idx = train_test_split(df.index, test_size=0.2, random_state=RANDOM_STATE)

    # A. raw physical/technical columns as originally computed from the raw CSV
    #    (recover the *uncorrected* pass_accuracy/shots by reloading raw rows for these players+matches).
    raw = pd.read_csv(RAW_PATH)
    raw_played = raw[raw.minutes_played > 0].reset_index(drop=True)
    # model_ready was built in the same row order/filter as raw_played, so indices line up.
    assert len(raw_played) == len(df)
    Xa = raw_played[PHYSICAL_COLS + TECHNICAL_RAW_COLS + CAT_COLS]
    evaluate("A raw fields", Xa.loc[train_idx], Xa.loc[test_idx], y.loc[train_idx], y.loc[test_idx],
              PHYSICAL_COLS + TECHNICAL_RAW_COLS, CAT_COLS, results)

    # B. same feature set, internal-consistency bugs fixed
    Xb = df[PHYSICAL_COLS + TECHNICAL_RAW_COLS + CAT_COLS]
    evaluate("B fixed fields", Xb.loc[train_idx], Xb.loc[test_idx], y.loc[train_idx], y.loc[test_idx],
              PHYSICAL_COLS + TECHNICAL_RAW_COLS, CAT_COLS, results)

    # C. fixed fields + engineered ratios/per-90 rates
    Xc = df[PHYSICAL_COLS + TECHNICAL_RAW_COLS + ENGINEERED_COLS + CAT_COLS]
    evaluate("C engineered", Xc.loc[train_idx], Xc.loc[test_idx], y.loc[train_idx], y.loc[test_idx],
              PHYSICAL_COLS + TECHNICAL_RAW_COLS + ENGINEERED_COLS, CAT_COLS, results)

    # D. naive: raw file including bench (minutes_played==0) rows -> inflated/misleading R2
    print("\n=== player_rating: pitfall of keeping unused-substitute rows ===")
    yd = raw["player_rating"]
    Xd = raw[PHYSICAL_COLS + TECHNICAL_RAW_COLS + CAT_COLS]
    train_idx_d, test_idx_d = train_test_split(raw.index, test_size=0.2, random_state=RANDOM_STATE)
    evaluate("D raw incl. bench", Xd.loc[train_idx_d], Xd.loc[test_idx_d], yd.loc[train_idx_d], yd.loc[test_idx_d],
              PHYSICAL_COLS + TECHNICAL_RAW_COLS, CAT_COLS, results)


def run_market_value_experiments(results):
    print("\n=== market_value_eur: fabricated totals vs recomputed real totals ===")
    pl = pd.read_csv(PLAYER_LEVEL_PATH)
    raw = pd.read_csv(RAW_PATH)
    raw_static = raw.drop_duplicates("player_id").set_index("player_id")[
        ["age", "height_cm", "weight_kg", "position", "preferred_foot",
         "total_goals_tournament", "total_assists_tournament",
         "total_minutes_tournament", "player_of_match_awards"]
    ].reset_index()

    y_log = np.log1p(pl["market_value_eur"])
    train_idx, test_idx = train_test_split(pl.index, test_size=0.2, random_state=RANDOM_STATE)

    bio_cols = ["age", "height_cm", "weight_kg"]
    cat_cols = ["position", "preferred_foot"]

    # A. bio + the original fabricated tournament totals
    fab_cols = ["total_goals_tournament", "total_assists_tournament", "total_minutes_tournament", "player_of_match_awards"]
    Xa = raw_static[bio_cols + fab_cols + cat_cols]
    evaluate_log("A fabricated totals", Xa.loc[train_idx], Xa.loc[test_idx], y_log.loc[train_idx], y_log.loc[test_idx],
                 bio_cols + fab_cols, cat_cols, results, pl["market_value_eur"], test_idx)

    # B. bio + recomputed real totals only (directly comparable to A)
    real_cols = ["total_goals_tournament", "total_assists_tournament", "total_minutes_tournament", "player_of_match_awards"]
    Xb = pl[bio_cols + real_cols + cat_cols]
    evaluate_log("B real totals", Xb.loc[train_idx], Xb.loc[test_idx], y_log.loc[train_idx], y_log.loc[test_idx],
                 bio_cols + real_cols, cat_cols, results, pl["market_value_eur"], test_idx)

    # C. bio + real totals + engineered per-player performance features
    perf_cols = [
        "avg_player_rating", "best_player_rating", "avg_pass_accuracy",
        "avg_shot_accuracy", "avg_dribble_success_rate", "avg_aerial_win_rate",
        "avg_distance_covered_km", "avg_top_speed_kmh", "avg_stamina_score",
        "total_shots", "total_key_passes", "total_tackles", "total_interceptions",
        "total_recoveries", "matches_played_tournament", "goals_per90", "assists_per90",
    ]
    Xc = pl[bio_cols + real_cols + perf_cols + cat_cols]
    evaluate_log("C real + engineered", Xc.loc[train_idx], Xc.loc[test_idx], y_log.loc[train_idx], y_log.loc[test_idx],
                 bio_cols + real_cols + perf_cols, cat_cols, results, pl["market_value_eur"], test_idx)


def evaluate_log(name, X_train, X_test, y_train, y_test, num_cols, cat_cols, results, y_eur_full, test_idx):
    for model_name, model in make_models():
        pipe = make_pipeline(model, num_cols, cat_cols)
        pipe.fit(X_train, y_train)
        pred_log = pipe.predict(X_test)
        r2_log = r2_score(y_test, pred_log)
        pred_eur = np.expm1(pred_log)
        y_eur_test = y_eur_full.loc[test_idx]
        mae_eur = mean_absolute_error(y_eur_test, pred_eur)
        r2_eur = r2_score(y_eur_test, pred_eur)
        results.append({
            "run": name, "model": model_name, "r2": r2_log, "r2_eur": r2_eur,
            "mae": mae_eur, "rmse": root_mean_squared_error(y_eur_test, pred_eur), "n": len(y_test),
        })
        print(f"[{name:22s}] {model_name:8s}  R2(log)={r2_log:6.3f}  R2(EUR)={r2_eur:6.3f}  "
              f"MAE(EUR)={mae_eur:,.0f}  (n_test={len(y_test)})")


def main():
    results = []
    run_player_rating_experiments(results)
    run_market_value_experiments(results)
    with open("model_results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\nSaved metrics -> model_results.json")


if __name__ == "__main__":
    main()
