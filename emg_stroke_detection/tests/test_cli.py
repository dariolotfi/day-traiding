import json
import os

from emg_stroke_ml import train, predict


def test_train_then_predict_end_to_end(tmp_path, synthetic_dataset):
    output_dir = tmp_path / "artifacts"
    rc = train.main([
        "--manifest", synthetic_dataset["manifest_path"],
        "--data-dir", synthetic_dataset["data_dir"],
        "--output-dir", str(output_dir),
        "--window-size", "200",
        "--window-step", "100",
        "--classifier", "rf",
    ])
    assert rc == 0
    assert (output_dir / "model.joblib").exists()
    assert (output_dir / "cv_report.txt").exists()

    run_config = json.loads((output_dir / "run_config.json").read_text())
    assert run_config["n_patients"] == 6

    # Score one of the training files directly (just checking predict.py's
    # plumbing works against a real workbook, not held-out generalization).
    one_file = os.path.join(synthetic_dataset["data_dir"], "raw", "H1.xlsx")
    rc = predict.main([
        "--model", str(output_dir / "model.joblib"),
        "--file", one_file,
        "--window-size", "200",
        "--window-step", "100",
    ])
    assert rc == 0


def test_predict_rejects_gesture_label_models(tmp_path, synthetic_dataset):
    output_dir = tmp_path / "artifacts"
    train.main([
        "--manifest", synthetic_dataset["manifest_path"],
        "--data-dir", synthetic_dataset["data_dir"],
        "--output-dir", str(output_dir),
        "--include-gesture-label",
    ])
    import pytest
    with pytest.raises(ValueError, match="include-gesture-label"):
        predict.main([
            "--model", str(output_dir / "model.joblib"),
            "--file", os.path.join(synthetic_dataset["data_dir"], "raw", "H1.xlsx"),
        ])
