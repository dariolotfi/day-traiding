#!/usr/bin/env python3
"""CLI: train a stroke-vs-healthy EMG classifier and evaluate it patient-by-patient.

Example:
    python -m emg_stroke_ml.train --manifest data/manifest/manifest.csv \\
        --data-dir data/raw --output-dir artifacts --classifier rf
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from .dataset import build_dataset
from .features import WindowConfig
from .model import EvaluationReport, fit_final_model, leave_one_patient_out_eval, save_model


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--manifest", required=True, help="path to the manifest CSV (see data/manifest/manifest_template.csv)")
    p.add_argument("--data-dir", default=".", help="root directory that relative file_path entries in the manifest resolve against")
    p.add_argument("--output-dir", default="artifacts", help="where to write the trained model and evaluation report")
    p.add_argument("--classifier", default="rf", choices=["rf", "gb", "svm", "logreg"])
    p.add_argument("--window-size", type=int, default=200, help="samples per window")
    p.add_argument("--window-step", type=int, default=100, help="hop between window starts")
    p.add_argument("--fs", type=float, default=1000.0, help="sampling rate in Hz, used only for frequency-domain features")
    p.add_argument("--include-gesture-label", action="store_true",
                    help="add one-hot gesture/rest columns as features (off by default -- see README for the leakage tradeoff)")
    p.add_argument("--seed", type=int, default=0)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    cfg = WindowConfig(
        size=args.window_size,
        step=args.window_step,
        fs=args.fs,
        include_gesture_label=args.include_gesture_label,
    )

    print(f"Parsing workbooks + extracting features (window={cfg.size} samples, step={cfg.step})...")
    ds = build_dataset(args.manifest, data_dir=args.data_dir, cfg=cfg)
    print(f"Built {ds.X.shape[0]} windows x {ds.X.shape[1]} features "
          f"across {len(set(ds.patient_ids))} patients ({sum(ds.y == 0)} healthy windows, {sum(ds.y == 1)} stroke windows).")

    print("\nRunning leave-one-patient-out cross-validation...")
    report: EvaluationReport = leave_one_patient_out_eval(ds, classifier=args.classifier, seed=args.seed)
    print(report.summary())

    os.makedirs(args.output_dir, exist_ok=True)
    with open(os.path.join(args.output_dir, "cv_report.txt"), "w") as f:
        f.write(report.summary() + "\n")

    print("\nFitting final model on all data for deployment...")
    final_pipe = fit_final_model(ds, classifier=args.classifier, seed=args.seed)
    model_path = os.path.join(args.output_dir, "model.joblib")
    save_model(final_pipe, ds.feature_names, model_path)

    with open(os.path.join(args.output_dir, "run_config.json"), "w") as f:
        json.dump({
            "classifier": args.classifier,
            "window_size": cfg.size,
            "window_step": cfg.step,
            "fs": cfg.fs,
            "include_gesture_label": cfg.include_gesture_label,
            "seed": args.seed,
            "n_features": len(ds.feature_names),
            "n_patients": len(set(ds.patient_ids)),
            "window_accuracy_cv": report.window_accuracy,
            "patient_accuracy_cv": report.patient_accuracy,
        }, f, indent=2)

    print(f"\nSaved model to {model_path}")
    print(f"IMPORTANT: with only {len(set(ds.patient_ids))} unique patients, treat the accuracy above as a "
          "rough signal, not a validated clinical result -- see README's 'How much to trust this' section.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
