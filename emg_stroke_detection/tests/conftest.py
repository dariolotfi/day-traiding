"""Synthetic EMG workbooks matching the real block layout, for tests/demo.

Real patient data is never committed to the repo. These fixtures fabricate
small workbooks with the same "N column-blocks of Channel1..8 + Labels"
shape as the real files (see src/emg_stroke_ml/io.py), with a synthetic
group difference baked in (higher-amplitude, noisier signal for the
"stroke" group) purely so the end-to-end pipeline has something learnable
to check against in tests.
"""
from __future__ import annotations

import numpy as np
import openpyxl
import pytest


def _write_workbook(path, block_labels, n_samples, group_amplitude, group_noise, seed):
    rng = np.random.default_rng(seed)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"

    col = 1
    for label in block_labels:
        ws.cell(row=1, column=col, value=label)
        for ch in range(8):
            ws.cell(row=2, column=col + ch, value=f"Channel {ch + 1}")
        ws.cell(row=2, column=col + 8, value="Labels")

        for r in range(n_samples):
            for ch in range(8):
                value = rng.normal(0, group_amplitude) + rng.normal(0, group_noise)
                ws.cell(row=3 + r, column=col + ch, value=round(float(value)))
            ws.cell(row=3 + r, column=col + 8, value=int(rng.integers(0, 3)))

        col += 10  # 9 data columns + 1 spacer

    wb.save(path)


@pytest.fixture
def synthetic_dataset(tmp_path):
    """Builds a tiny 6-patient (3 healthy, 3 stroke) dataset + manifest on disk."""
    data_dir = tmp_path / "raw"
    data_dir.mkdir()

    patients = {
        "H1": ("healthy", 10, 1.0),
        "H2": ("healthy", 11, 1.1),
        "H3": ("healthy", 9, 0.9),
        "S1": ("stroke", 28, 4.0),
        "S2": ("stroke", 30, 4.5),
        "S3": ("stroke", 26, 3.5),
    }

    manifest_rows = ["file_path,patient_id,group,task,block_pattern"]
    for i, (patient_id, (group, amplitude, noise)) in enumerate(patients.items()):
        file_name = f"{patient_id}.xlsx"
        _write_workbook(
            data_dir / file_name,
            block_labels=[f"day_{d}" for d in range(1, 6)],
            n_samples=600,
            group_amplitude=amplitude,
            group_noise=noise,
            seed=100 + i,
        )
        manifest_rows.append(f"raw/{file_name},{patient_id},{group},synthetic,*")

    manifest_path = tmp_path / "manifest.csv"
    manifest_path.write_text("\n".join(manifest_rows) + "\n")

    return {"data_dir": str(tmp_path), "manifest_path": str(manifest_path), "patients": patients}
