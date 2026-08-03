import numpy as np
import pytest

from emg_stroke_ml.dataset import build_dataset, load_manifest
from emg_stroke_ml.features import WindowConfig


def test_build_dataset_basic_shapes(synthetic_dataset):
    ds = build_dataset(synthetic_dataset["manifest_path"], data_dir=synthetic_dataset["data_dir"],
                        cfg=WindowConfig(size=200, step=100))
    assert ds.X.shape[0] > 0
    assert ds.X.shape[1] == len(ds.feature_names)
    assert set(np.unique(ds.y)) == {0, 1}
    assert set(np.unique(ds.patient_ids)) == set(synthetic_dataset["patients"])
    # every window's session id should be "<patient>::day_<n>"
    assert all("::day_" in s for s in ds.session_ids)


def test_group_label_matches_manifest(synthetic_dataset):
    ds = build_dataset(synthetic_dataset["manifest_path"], data_dir=synthetic_dataset["data_dir"])
    for patient_id, (group, *_rest) in synthetic_dataset["patients"].items():
        mask = ds.patient_ids == patient_id
        expected = 0 if group == "healthy" else 1
        assert set(np.unique(ds.y[mask])) == {expected}


def test_unknown_group_value_rejected(tmp_path):
    manifest = tmp_path / "manifest.csv"
    manifest.write_text("file_path,patient_id,group\nsome.xlsx,P1,not_a_group\n")
    with pytest.raises(ValueError, match="unknown group value"):
        load_manifest(str(manifest))


def test_missing_required_column_rejected(tmp_path):
    manifest = tmp_path / "manifest.csv"
    manifest.write_text("file_path,patient_id\nsome.xlsx,P1\n")
    with pytest.raises(ValueError, match="missing required column"):
        load_manifest(str(manifest))


def test_block_pattern_restricts_to_named_blocks(synthetic_dataset):
    manifest_path = synthetic_dataset["manifest_path"]
    # Override H1's row to only claim day_1 and day_2, leaving day_3..5 unmatched (should warn, not error).
    lines = open(manifest_path).read().splitlines()
    lines = [l if not l.startswith("raw/H1.xlsx") else 'raw/H1.xlsx,H1,healthy,synthetic,"day_1,day_2"'
             for l in lines]
    open(manifest_path, "w").write("\n".join(lines) + "\n")

    with pytest.warns(UserWarning, match="matched no manifest row"):
        ds = build_dataset(manifest_path, data_dir=synthetic_dataset["data_dir"])

    h1_sessions = set(s for s in ds.session_ids if s.startswith("H1::"))
    assert h1_sessions == {"H1::day_1", "H1::day_2"}


def test_overlapping_block_patterns_raise(synthetic_dataset):
    manifest_path = synthetic_dataset["manifest_path"]
    with open(manifest_path, "a") as f:
        f.write('raw/H1.xlsx,H1_dup,healthy,synthetic,"day_1"\n')
    with pytest.raises(ValueError, match="matched 2 manifest rows"):
        build_dataset(manifest_path, data_dir=synthetic_dataset["data_dir"])
