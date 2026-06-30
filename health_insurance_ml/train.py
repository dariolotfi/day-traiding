"""
Health Insurance Charges Prediction — beating the linear-regression baseline
============================================================================

Target : individual yearly medical insurance ``charges`` (a regression task).
Goal   : beat a standard Linear Regression at predicting charges.

What "beats the accuracy" means here
------------------------------------
``charges`` is a continuous dollar amount, so we measure accuracy with
regression metrics rather than classification accuracy:

* **R^2**  — fraction of variance explained (higher is better; 1.0 is perfect).
* **RMSE** — root-mean-squared error in dollars (lower is better).
* **MAE**  — mean absolute error in dollars (lower is better).

The baseline is a plain Linear Regression on the raw columns. We then build a
stronger pipeline (domain feature engineering + non-linear ensembles with a
log-transformed target) and show it beats the baseline on a held-out test set
and under 5-fold cross-validation.

Pipeline overview
-----------------
1. Load & de-duplicate the data.
2. Engineer domain features (the dominant smoker x BMI interaction, obesity
   flag, non-linear age, BMI clinical buckets, ...).
3. Train the baseline and several candidate models inside leak-free Pipelines.
4. Evaluate with 5-fold CV (on train) and a held-out 20% test set.
5. Report each model's improvement over the linear baseline, save a metrics
   table, comparison plots, and the fitted best model.

Run:  python train.py
"""

from __future__ import annotations

import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")  # headless / CI friendly
import matplotlib.pyplot as plt

from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import (
    GradientBoostingRegressor,
    HistGradientBoostingRegressor,
    RandomForestRegressor,
)
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

warnings.filterwarnings("ignore")

RANDOM_STATE = 42
HERE = Path(__file__).resolve().parent
DATA_PATH = HERE / "data" / "insurance.csv"
OUT_DIR = HERE / "outputs"
OUT_DIR.mkdir(exist_ok=True)

RAW_FEATURES = ["age", "sex", "bmi", "children", "smoker", "region"]


# --------------------------------------------------------------------------- #
# 1. Data loading & feature engineering
# --------------------------------------------------------------------------- #
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    return df.drop_duplicates().reset_index(drop=True)


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add domain-informed features on top of the raw columns.

    Insurance cost is driven hard by smoking, and the smoking penalty is far
    worse for high-BMI people. A plain linear model cannot represent that
    interaction, so we hand it to the models explicitly.
    """
    df = df.copy()

    # Non-linear age effect (costs accelerate with age).
    df["age2"] = df["age"] ** 2

    # Clinical BMI buckets (WHO categories).
    df["bmi_category"] = pd.cut(
        df["bmi"],
        bins=[0, 18.5, 25, 30, np.inf],
        labels=["underweight", "normal", "overweight", "obese"],
    ).astype(str)

    # Obesity flag (BMI >= 30) — a strong cost threshold.
    df["is_obese"] = (df["bmi"] >= 30).astype(int)

    # The key interaction: smoking is dramatically costlier for the obese.
    df["smoker_obese"] = ((df["smoker"] == "yes") & (df["bmi"] >= 30)).astype(int)

    # Numeric smoker x BMI interaction.
    df["smoker_bmi"] = np.where(df["smoker"] == "yes", df["bmi"], 0.0)

    # Has-children flag.
    df["has_children"] = (df["children"] > 0).astype(int)

    return df


# --------------------------------------------------------------------------- #
# 2. Preprocessing
# --------------------------------------------------------------------------- #
def build_preprocessor(X: pd.DataFrame) -> ColumnTransformer:
    numeric = X.select_dtypes(include=["int64", "float64", "int32"]).columns.tolist()
    categorical = X.select_dtypes(include=["object"]).columns.tolist()
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric),
            ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), categorical),
        ]
    )


def _wrap(estimator, preprocessor, log_target: bool):
    """Build a full Pipeline, optionally log-transforming the target.

    Log-transforming ``charges`` (which spans $1k–$64k and is right-skewed)
    helps the tree ensembles a lot, but hurts the linear model because the
    expm1 back-transform amplifies errors — so it is applied per-model.
    """
    pipe = Pipeline([("prep", preprocessor), ("model", estimator)])
    if log_target:
        return TransformedTargetRegressor(
            regressor=pipe, func=np.log1p, inverse_func=np.expm1
        )
    return pipe


# --------------------------------------------------------------------------- #
# 3. Model zoo
# --------------------------------------------------------------------------- #
def make_candidates(engineered: pd.DataFrame):
    """Yield (name, pipeline, X) tuples.

    The baseline uses only the RAW columns; every improved model uses the
    engineered feature set.
    """
    X_eng = engineered.drop(columns=["charges"])
    X_raw = engineered[RAW_FEATURES]

    prep_raw = build_preprocessor(X_raw)
    prep_eng = build_preprocessor(X_eng)

    yield (
        "Linear Regression (baseline, raw)",
        _wrap(LinearRegression(), prep_raw, log_target=False),
        X_raw,
        True,  # is_baseline
    )
    yield (
        "Linear Regression (+ engineering)",
        _wrap(LinearRegression(), build_preprocessor(X_eng), log_target=False),
        X_eng,
        False,
    )
    yield (
        "Random Forest (+ eng, log target)",
        _wrap(
            RandomForestRegressor(
                n_estimators=500,
                min_samples_leaf=2,
                n_jobs=-1,
                random_state=RANDOM_STATE,
            ),
            build_preprocessor(X_eng),
            log_target=True,
        ),
        X_eng,
        False,
    )
    yield (
        "Gradient Boosting (+ eng, log target)",
        _wrap(
            GradientBoostingRegressor(
                n_estimators=600,
                learning_rate=0.03,
                max_depth=3,
                subsample=0.9,
                random_state=RANDOM_STATE,
            ),
            build_preprocessor(X_eng),
            log_target=True,
        ),
        X_eng,
        False,
    )
    yield (
        "HistGradientBoosting (+ eng, log target)",
        _wrap(
            HistGradientBoostingRegressor(
                max_iter=600,
                learning_rate=0.05,
                l2_regularization=1.0,
                random_state=RANDOM_STATE,
            ),
            build_preprocessor(X_eng),
            log_target=True,
        ),
        X_eng,
        False,
    )


# --------------------------------------------------------------------------- #
# 4. Train / evaluate
# --------------------------------------------------------------------------- #
def evaluate() -> pd.DataFrame:
    engineered = engineer_features(load_data())
    y = engineered["charges"].values

    # One fixed split, shared by every model via row indices.
    idx = np.arange(len(engineered))
    train_idx, test_idx = train_test_split(
        idx, test_size=0.2, random_state=RANDOM_STATE
    )
    cv = KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    rows, fitted = [], {}
    for name, pipe, X, is_baseline in make_candidates(engineered):
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]

        cv_r2 = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="r2")
        pipe.fit(X_train, y_train)
        pred = pipe.predict(X_test)

        rows.append(
            {
                "model": name,
                "is_baseline": is_baseline,
                "cv_r2_mean": cv_r2.mean(),
                "cv_r2_std": cv_r2.std(),
                "test_r2": r2_score(y_test, pred),
                "test_rmse": np.sqrt(mean_squared_error(y_test, pred)),
                "test_mae": mean_absolute_error(y_test, pred),
            }
        )
        fitted[name] = (pipe, X_test, y_test)

    results = pd.DataFrame(rows)
    baseline = results[results["is_baseline"]].iloc[0]
    results["test_r2_gain_vs_baseline"] = results["test_r2"] - baseline["test_r2"]

    results = results.sort_values("test_r2", ascending=False).reset_index(drop=True)

    # Best non-linear model (the "ML model that beats linear regression").
    improved = results[~results["is_baseline"]].iloc[0]

    # ----- reporting ------------------------------------------------------- #
    show = results[
        [
            "model",
            "cv_r2_mean",
            "test_r2",
            "test_rmse",
            "test_mae",
            "test_r2_gain_vs_baseline",
        ]
    ].copy()
    pd.set_option("display.float_format", lambda v: f"{v:,.4f}")
    print("\n=== Model comparison (sorted by held-out test R^2) ===\n")
    print(show.to_string(index=False))

    print("\n--- Headline ---")
    print(
        f"Baseline  Linear Regression (raw) : "
        f"R^2={baseline['test_r2']:.4f}  RMSE=${baseline['test_rmse']:,.0f}  "
        f"MAE=${baseline['test_mae']:,.0f}"
    )
    print(
        f"Best model {improved['model']:<40s}: "
        f"R^2={improved['test_r2']:.4f}  RMSE=${improved['test_rmse']:,.0f}  "
        f"MAE=${improved['test_mae']:,.0f}"
    )
    print(
        f"Improvement over baseline       : "
        f"+{(improved['test_r2'] - baseline['test_r2']) * 100:.2f} R^2 points, "
        f"-${baseline['test_rmse'] - improved['test_rmse']:,.0f} RMSE, "
        f"-${baseline['test_mae'] - improved['test_mae']:,.0f} MAE"
    )

    # ----- persist artifacts ---------------------------------------------- #
    results.drop(columns=["is_baseline"]).to_csv(
        OUT_DIR / "model_comparison.csv", index=False
    )
    with open(OUT_DIR / "summary.json", "w") as f:
        json.dump(
            {
                "metric_note": "regression task; accuracy measured by R^2/RMSE/MAE",
                "baseline_model": baseline["model"],
                "baseline_test_r2": float(baseline["test_r2"]),
                "baseline_test_rmse": float(baseline["test_rmse"]),
                "best_model": improved["model"],
                "best_test_r2": float(improved["test_r2"]),
                "best_test_rmse": float(improved["test_rmse"]),
                "r2_gain_points": float(
                    (improved["test_r2"] - baseline["test_r2"]) * 100
                ),
                "n_samples": int(len(engineered)),
            },
            f,
            indent=2,
        )

    _plot_comparison(results, baseline["test_r2"])
    best_pipe, X_test_b, y_test_b = fitted[improved["model"]]
    _plot_predictions(best_pipe, X_test_b, y_test_b, improved["model"])

    try:
        import joblib

        joblib.dump(best_pipe, OUT_DIR / "best_model.joblib")
        print(f"\nSaved best model -> {OUT_DIR / 'best_model.joblib'}")
    except Exception as exc:  # pragma: no cover
        print(f"(skipping model save: {exc})")
    print(f"Saved metrics    -> {OUT_DIR / 'model_comparison.csv'}")
    print(f"Saved summary    -> {OUT_DIR / 'summary.json'}")
    return results


# --------------------------------------------------------------------------- #
# 5. Plots
# --------------------------------------------------------------------------- #
def _plot_comparison(results: pd.DataFrame, baseline_r2: float) -> None:
    fig, ax = plt.subplots(figsize=(9, 5))
    order = results.sort_values("test_r2")
    colors = ["#9ca3af" if b else "#2563eb" for b in order["is_baseline"]]
    ax.barh(order["model"], order["test_r2"], color=colors)
    ax.axvline(
        baseline_r2, color="#9ca3af", ls="--", lw=1.2, label="baseline R^2"
    )
    ax.set_xlabel("Held-out test R^2")
    ax.set_title("Insurance charges: model comparison")
    for y_i, v in enumerate(order["test_r2"]):
        ax.text(v + 0.005, y_i, f"{v:.3f}", va="center", fontsize=9)
    ax.set_xlim(0, 1)
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "model_comparison.png", dpi=120)
    plt.close(fig)


def _plot_predictions(pipe, X_test, y_test, name: str) -> None:
    pred = pipe.predict(X_test)
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.scatter(y_test, pred, alpha=0.4, s=18, color="#2563eb")
    hi = max(float(np.max(y_test)), float(np.max(pred))) * 1.02
    ax.plot([0, hi], [0, hi], "k--", lw=1)
    ax.set_xlabel("Actual charges ($)")
    ax.set_ylabel("Predicted charges ($)")
    ax.set_title(f"{name}\npredicted vs actual")
    ax.set_xlim(0, hi)
    ax.set_ylim(0, hi)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "predicted_vs_actual.png", dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    evaluate()
