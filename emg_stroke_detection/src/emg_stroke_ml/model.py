"""Training, patient-held-out evaluation, and persistence for the stroke/healthy classifier.

With only a handful of unique patients, a random/shuffled train-test split
would let windows from the same patient (and even the same recording
session) leak across the split -- the model could "cheat" by recognizing
that patient's baseline noise level rather than anything about stroke
pathology, and report inflated accuracy that will not generalize to a new
patient. So evaluation here always holds out one whole patient at a time
(Leave-One-Patient-Out / a group k-fold keyed on patient_id), and metrics
are reported at both the window level and the patient level (majority vote
of that patient's window predictions), since a clinical decision is made
per patient, not per 100ms window.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import joblib
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from .dataset import EmgDataset

CLASSIFIERS = {
    "rf": lambda seed: RandomForestClassifier(
        n_estimators=400, max_depth=None, min_samples_leaf=2,
        class_weight="balanced", random_state=seed, n_jobs=-1,
    ),
    "gb": lambda seed: GradientBoostingClassifier(random_state=seed),
    "svm": lambda seed: SVC(kernel="rbf", C=1.0, probability=True, class_weight="balanced", random_state=seed),
    "logreg": lambda seed: LogisticRegression(max_iter=2000, class_weight="balanced", random_state=seed),
}


def make_pipeline(classifier: str, seed: int = 0) -> Pipeline:
    if classifier not in CLASSIFIERS:
        raise ValueError(f"unknown classifier '{classifier}', choose from {list(CLASSIFIERS)}")
    return Pipeline([
        ("scaler", StandardScaler()),
        ("clf", CLASSIFIERS[classifier](seed)),
    ])


@dataclass
class FoldResult:
    held_out_patient: str
    n_windows: int
    window_accuracy: float
    window_f1: float
    patient_true: int
    patient_pred: int
    patient_confidence: float


@dataclass
class EvaluationReport:
    folds: list[FoldResult] = field(default_factory=list)

    @property
    def window_accuracy(self) -> float:
        return float(np.mean([f.window_accuracy for f in self.folds]))

    @property
    def patient_accuracy(self) -> float:
        correct = [f.patient_true == f.patient_pred for f in self.folds]
        return float(np.mean(correct))

    def summary(self) -> str:
        lines = [
            f"{'patient':<12}{'n_win':>8}{'win_acc':>10}{'win_f1':>10}{'true':>8}{'pred':>8}{'p(stroke)':>12}",
        ]
        for f in self.folds:
            lines.append(
                f"{f.held_out_patient:<12}{f.n_windows:>8}{f.window_accuracy:>10.3f}{f.window_f1:>10.3f}"
                f"{f.patient_true:>8}{f.patient_pred:>8}{f.patient_confidence:>12.3f}"
            )
        lines.append("")
        lines.append(f"mean window-level accuracy: {self.window_accuracy:.3f}")
        lines.append(f"patient-level accuracy (majority vote): {self.patient_accuracy:.3f} "
                      f"({sum(f.patient_true == f.patient_pred for f in self.folds)}/{len(self.folds)} patients)")
        cm = confusion_matrix([f.patient_true for f in self.folds], [f.patient_pred for f in self.folds], labels=[0, 1])
        lines.append("patient-level confusion matrix (rows=true, cols=pred, order=[healthy, stroke]):")
        lines.append(str(cm))
        return "\n".join(lines)


def leave_one_patient_out_eval(ds: EmgDataset, classifier: str = "rf", seed: int = 0) -> EvaluationReport:
    n_unique_patients = len(np.unique(ds.patient_ids))
    if n_unique_patients < 3:
        raise ValueError(
            f"only {n_unique_patients} unique patient_id(s) in the dataset -- leave-one-patient-out "
            "evaluation needs at least a few patients per group to mean anything. Check your manifest."
        )

    logo = LeaveOneGroupOut()
    report = EvaluationReport()
    for train_idx, test_idx in logo.split(ds.X, ds.y, groups=ds.patient_ids):
        held_out = ds.patient_ids[test_idx][0]
        pipe = make_pipeline(classifier, seed)
        pipe.fit(ds.X[train_idx], ds.y[train_idx])

        y_true = ds.y[test_idx]
        y_pred = pipe.predict(ds.X[test_idx])
        proba = pipe.predict_proba(ds.X[test_idx])[:, 1] if hasattr(pipe, "predict_proba") else y_pred.astype(float)

        patient_true = int(y_true[0])  # constant within a patient by construction
        patient_confidence = float(np.mean(proba))
        patient_pred = int(patient_confidence >= 0.5)

        report.folds.append(FoldResult(
            held_out_patient=str(held_out),
            n_windows=len(test_idx),
            window_accuracy=accuracy_score(y_true, y_pred),
            window_f1=f1_score(y_true, y_pred, zero_division=0),
            patient_true=patient_true,
            patient_pred=patient_pred,
            patient_confidence=patient_confidence,
        ))
    return report


def fit_final_model(ds: EmgDataset, classifier: str = "rf", seed: int = 0) -> Pipeline:
    """Fit on the *entire* dataset for deployment, after evaluation is already done via LOPO CV."""
    pipe = make_pipeline(classifier, seed)
    pipe.fit(ds.X, ds.y)
    return pipe


def save_model(pipe: Pipeline, feature_names: list[str], path: str) -> None:
    joblib.dump({"pipeline": pipe, "feature_names": feature_names}, path)


def load_model(path: str) -> tuple[Pipeline, list[str]]:
    bundle = joblib.load(path)
    return bundle["pipeline"], bundle["feature_names"]
