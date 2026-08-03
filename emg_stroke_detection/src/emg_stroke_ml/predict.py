#!/usr/bin/env python3
"""CLI: run a trained model on a new patient's EMG workbook.

Example:
    python -m emg_stroke_ml.predict --model artifacts/model.joblib \\
        --file data/raw/new_patient_4_DOF.xlsx --window-size 200 --window-step 100
"""
from __future__ import annotations

import argparse
import json
import sys

import numpy as np

from .features import WindowConfig, window_session
from .io import parse_emg_workbook
from .model import load_model


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", required=True, help="path to model.joblib produced by train.py")
    p.add_argument("--file", required=True, help="path to the new patient's .xlsx workbook")
    p.add_argument("--window-size", type=int, default=200)
    p.add_argument("--window-step", type=int, default=100)
    p.add_argument("--fs", type=float, default=1000.0)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    pipe, feature_names = load_model(args.model)
    # gesture one-hot columns (if the model was trained with --include-gesture-label)
    # can't be reconstructed for an unseen file in a principled way, so predict.py
    # only supports models trained without --include-gesture-label.
    include_gesture = any(name.startswith("gesture_") for name in feature_names)
    if include_gesture:
        raise ValueError(
            "this model was trained with --include-gesture-label; predict.py does not support "
            "scoring new files with that option since the gesture-label universe is not portable "
            "across files. Retrain without --include-gesture-label to use predict.py."
        )
    cfg = WindowConfig(size=args.window_size, step=args.window_step, fs=args.fs)

    blocks = parse_emg_workbook(args.file)
    per_block = []
    all_proba = []
    for block in blocks:
        feats, _ = window_session(block.data, cfg)
        if feats.shape[0] == 0:
            continue
        proba = pipe.predict_proba(feats)[:, 1]
        all_proba.append(proba)
        per_block.append({
            "block": block.block_label,
            "n_windows": int(len(proba)),
            "mean_p_stroke": float(np.mean(proba)),
        })

    if not all_proba:
        print("No block in this file was long enough to produce a single window.")
        return 1

    overall = float(np.mean(np.concatenate(all_proba)))
    result = {
        "file": args.file,
        "blocks": per_block,
        "overall_mean_p_stroke": overall,
        "predicted_group": "stroke" if overall >= 0.5 else "healthy",
    }
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
