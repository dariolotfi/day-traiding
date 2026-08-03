"""Build a labeled window-level feature dataset from a manifest + EMG workbooks.

The spreadsheets never carry a stroke/healthy label themselves -- only a
per-block session tag such as ``"day_3"`` or ``"subject 7"``, which is
sometimes a recording day for one patient and sometimes (per the sample
files) a different person entirely. Only the person running this pipeline
knows which is which for their data, so that mapping lives in a manifest
CSV that is matched against blocks by pattern, not inferred.

Manifest columns
-----------------
file_path      path to the .xlsx, resolved relative to --data-dir if not absolute
patient_id     stable id for the real, individual patient this row describes
group          "healthy" or "stroke"
task           free-text label for the task/DOF condition, e.g. "4_DOF" (optional)
block_pattern  which blocks in the file this row applies to. Defaults to "*"
               (every block in the file belongs to this one patient/group).
               Can be a comma-separated list of exact block labels
               (e.g. "subject 1,subject 2") when one file's blocks are
               split across more than one real patient.
"""
from __future__ import annotations

import fnmatch
import os
import warnings
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .features import WindowConfig, feature_names, window_session
from .io import parse_emg_workbook

GROUP_LABELS = {"healthy": 0, "stroke": 1}
REQUIRED_MANIFEST_COLUMNS = ["file_path", "patient_id", "group"]


@dataclass
class EmgDataset:
    X: np.ndarray
    y: np.ndarray                 # 0 = healthy, 1 = stroke
    patient_ids: np.ndarray       # group key for patient-level CV / aggregation
    session_ids: np.ndarray       # e.g. "P1::day_3" -- finer-grained than patient
    tasks: np.ndarray
    feature_names: list[str]


def load_manifest(manifest_path: str) -> pd.DataFrame:
    df = pd.read_csv(manifest_path, dtype=str, comment="#")
    df.columns = [c.strip() for c in df.columns]
    missing = [c for c in REQUIRED_MANIFEST_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"manifest {manifest_path} is missing required column(s): {missing}")
    if "block_pattern" not in df.columns:
        df["block_pattern"] = "*"
    if "task" not in df.columns:
        df["task"] = ""
    df["block_pattern"] = df["block_pattern"].fillna("*")
    df["group"] = df["group"].str.strip().str.lower()
    bad_groups = sorted(set(df["group"]) - set(GROUP_LABELS))
    if bad_groups:
        raise ValueError(f"manifest has unknown group value(s) {bad_groups}, expected 'healthy' or 'stroke'")
    return df


def _block_matches(block_label: str, pattern: str) -> bool:
    if pattern.strip() == "*":
        return True
    candidates = [p.strip() for p in pattern.split(",")]
    return any(fnmatch.fnmatchcase(block_label.lower(), c.lower()) for c in candidates)


def build_dataset(manifest_path: str, data_dir: str | None = None, cfg: WindowConfig | None = None) -> EmgDataset:
    cfg = cfg or WindowConfig()
    manifest = load_manifest(manifest_path)

    # Phase 1: parse every matched block and hold the raw feature blocks +
    # per-window gesture mode. Gesture one-hot columns (if enabled) need the
    # full label universe across *all* files, which we only know once this
    # pass is complete, so the final X is assembled in phase 2.
    pending: list[tuple[np.ndarray, np.ndarray, str, str, str, int]] = []  # feats, modes, patient_id, session_id, task, group_label
    all_gesture_values: set[int] = set()

    for file_path, rows in manifest.groupby("file_path"):
        resolved = file_path if os.path.isabs(file_path) else os.path.join(data_dir or ".", file_path)
        blocks = parse_emg_workbook(resolved)

        for block in blocks:
            matches = rows[rows["block_pattern"].apply(lambda p: _block_matches(block.block_label, p))]
            if matches.empty:
                warnings.warn(f"{file_path}: block '{block.block_label}' matched no manifest row, skipping")
                continue
            if len(matches) > 1:
                raise ValueError(
                    f"{file_path}: block '{block.block_label}' matched {len(matches)} manifest rows "
                    "(patterns overlap) -- narrow block_pattern so each block maps to exactly one row"
                )
            row = matches.iloc[0]

            feats, gesture_modes = window_session(block.data, cfg)
            if feats.shape[0] == 0:
                warnings.warn(f"{file_path}: block '{block.block_label}' shorter than one window, skipping")
                continue

            all_gesture_values.update(int(g) for g in np.unique(gesture_modes) if g >= 0)
            pending.append((
                feats,
                gesture_modes,
                row["patient_id"],
                f"{row['patient_id']}::{block.block_label}",
                row["task"] or "unknown",
                GROUP_LABELS[row["group"]],
            ))

    if not pending:
        raise ValueError("no windows were produced -- check the manifest against the workbook block labels")

    gesture_universe = sorted(all_gesture_values)
    X_parts, y_parts, patient_parts, session_parts, task_parts = [], [], [], [], []
    for feats, gesture_modes, patient_id, session_id, task, group_label in pending:
        if cfg.include_gesture_label:
            one_hot = np.zeros((feats.shape[0], len(gesture_universe)), dtype=np.float64)
            for row_idx, g in enumerate(gesture_modes):
                if g in gesture_universe:
                    one_hot[row_idx, gesture_universe.index(g)] = 1.0
            feats = np.concatenate([feats, one_hot], axis=1)
        X_parts.append(feats)
        y_parts.append(np.full(feats.shape[0], group_label))
        patient_parts.append(np.full(feats.shape[0], patient_id))
        session_parts.append(np.full(feats.shape[0], session_id))
        task_parts.append(np.full(feats.shape[0], task))

    X = np.concatenate(X_parts, axis=0)
    names = feature_names(cfg, gesture_universe if cfg.include_gesture_label else None)

    return EmgDataset(
        X=X,
        y=np.concatenate(y_parts),
        patient_ids=np.concatenate(patient_parts),
        session_ids=np.concatenate(session_parts),
        tasks=np.concatenate(task_parts),
        feature_names=names,
    )
