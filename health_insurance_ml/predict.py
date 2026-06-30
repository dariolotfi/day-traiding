"""
Predict insurance charges for new people using the saved best model.

Usage
-----
    # Run the bundled example:
    python predict.py

    # Or one person from the command line:
    python predict.py --age 45 --sex male --bmi 31.2 \
        --children 2 --smoker yes --region southeast

The model expects the engineered feature set, so we rebuild it here with the
same function used during training.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import joblib
import pandas as pd

from train import OUT_DIR, engineer_features

MODEL_PATH = OUT_DIR / "best_model.joblib"


def predict(records: list[dict]) -> list[float]:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"{MODEL_PATH} not found — run `python train.py` first."
        )
    model = joblib.load(MODEL_PATH)
    df = pd.DataFrame(records)
    df["charges"] = 0.0  # placeholder so engineer_features runs unchanged
    feats = engineer_features(df).drop(columns=["charges"])
    return [float(v) for v in model.predict(feats)]


def _cli() -> None:
    p = argparse.ArgumentParser(description="Predict yearly insurance charges.")
    p.add_argument("--age", type=int)
    p.add_argument("--sex", choices=["male", "female"])
    p.add_argument("--bmi", type=float)
    p.add_argument("--children", type=int)
    p.add_argument("--smoker", choices=["yes", "no"])
    p.add_argument(
        "--region",
        choices=["northeast", "northwest", "southeast", "southwest"],
    )
    args = p.parse_args()

    if args.age is None:
        examples = [
            {"age": 19, "sex": "female", "bmi": 27.9, "children": 0,
             "smoker": "yes", "region": "southwest"},
            {"age": 45, "sex": "male", "bmi": 31.2, "children": 2,
             "smoker": "no", "region": "southeast"},
        ]
        for rec, pred in zip(examples, predict(examples)):
            print(f"{rec}  ->  predicted charges = ${pred:,.2f}")
        return

    rec = {
        "age": args.age, "sex": args.sex, "bmi": args.bmi,
        "children": args.children, "smoker": args.smoker, "region": args.region,
    }
    print(f"{rec}  ->  predicted charges = ${predict([rec])[0]:,.2f}")


if __name__ == "__main__":
    _cli()
