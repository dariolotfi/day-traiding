import numpy as np
import pandas as pd

from emg_stroke_ml.features import (
    FEATURE_NAMES_PER_CHANNEL,
    WindowConfig,
    channel_features,
    feature_names,
    window_session,
)


def test_channel_features_on_constant_signal():
    x = np.full(100, 5.0)
    feats = channel_features(x, WindowConfig())
    assert feats["mav"] == 5.0
    assert feats["rms"] == 5.0
    assert feats["std"] == 0.0
    assert feats["zc"] == 0
    assert feats["wl"] == 0.0


def test_zero_crossings_counts_sign_flips():
    x = np.array([1.0, -1.0, 1.0, -1.0, 1.0])
    feats = channel_features(x, WindowConfig(zc_threshold=0.5))
    assert feats["zc"] == 4


def test_window_session_shapes():
    rng = np.random.default_rng(0)
    n = 1000
    data = pd.DataFrame({
        **{f"channel_{i}": rng.normal(size=n) for i in range(1, 9)},
        "gesture_label": rng.integers(0, 3, size=n),
    })
    cfg = WindowConfig(size=200, step=100)
    X, modes = window_session(data, cfg)
    expected_windows = (n - cfg.size) // cfg.step + 1
    assert X.shape == (expected_windows, 8 * len(FEATURE_NAMES_PER_CHANNEL))
    assert modes.shape == (expected_windows,)
    assert set(np.unique(modes)).issubset({0, 1, 2})


def test_window_session_too_short_returns_empty():
    data = pd.DataFrame({**{f"channel_{i}": [1.0, 2.0] for i in range(1, 9)}, "gesture_label": [0, 0]})
    X, modes = window_session(data, WindowConfig(size=200, step=100))
    assert X.shape[0] == 0
    assert modes.shape[0] == 0


def test_feature_names_length_matches_matrix_width():
    names = feature_names(WindowConfig())
    assert len(names) == 8 * len(FEATURE_NAMES_PER_CHANNEL)
    assert names[0] == "channel_1_mav"
