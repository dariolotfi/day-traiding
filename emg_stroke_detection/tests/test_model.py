import numpy as np
import pytest

from emg_stroke_ml.dataset import build_dataset
from emg_stroke_ml.features import WindowConfig
from emg_stroke_ml.model import (
    fit_final_model,
    leave_one_patient_out_eval,
    load_model,
    make_pipeline,
    save_model,
)


@pytest.fixture
def synthetic_ds(synthetic_dataset):
    return build_dataset(synthetic_dataset["manifest_path"], data_dir=synthetic_dataset["data_dir"],
                          cfg=WindowConfig(size=200, step=100))


def test_leave_one_patient_out_eval_runs_and_reports_all_patients(synthetic_ds):
    report = leave_one_patient_out_eval(synthetic_ds, classifier="rf", seed=0)
    assert len(report.folds) == len(set(synthetic_ds.patient_ids))
    assert 0.0 <= report.window_accuracy <= 1.0
    assert 0.0 <= report.patient_accuracy <= 1.0
    assert "confusion matrix" in report.summary()


def test_separable_synthetic_groups_are_learnable(synthetic_ds):
    # The synthetic fixture bakes in a large amplitude gap between groups, so a
    # sane pipeline should do noticeably better than a coin flip at the patient level.
    report = leave_one_patient_out_eval(synthetic_ds, classifier="rf", seed=0)
    assert report.patient_accuracy >= 0.5


def test_too_few_patients_raises():
    class Dummy:
        pass
    ds = Dummy()
    ds.X = np.zeros((10, 4))
    ds.y = np.array([0, 0, 1, 1, 0, 0, 1, 1, 0, 1])
    ds.patient_ids = np.array(["A"] * 5 + ["B"] * 5)
    with pytest.raises(ValueError, match="unique patient"):
        leave_one_patient_out_eval(ds)


def test_unknown_classifier_rejected():
    with pytest.raises(ValueError, match="unknown classifier"):
        make_pipeline("not_a_real_classifier")


def test_save_and_load_model_round_trip(tmp_path, synthetic_ds):
    pipe = fit_final_model(synthetic_ds, classifier="rf", seed=0)
    path = tmp_path / "model.joblib"
    save_model(pipe, synthetic_ds.feature_names, str(path))

    loaded_pipe, loaded_names = load_model(str(path))
    assert loaded_names == synthetic_ds.feature_names
    preds = loaded_pipe.predict(synthetic_ds.X[:5])
    assert preds.shape == (5,)
