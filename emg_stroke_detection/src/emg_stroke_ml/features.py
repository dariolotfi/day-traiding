"""Windowing and time/frequency-domain feature extraction for sEMG signals.

Feature set is the standard hand-crafted battery used throughout the sEMG
literature (Hudgins/Phinyomark-style time-domain features + a couple of
frequency-domain ones). Hand-crafted features + a shallow classifier are
the right call here rather than a deep net: with only a handful of unique
patients, a CNN/LSTM has more than enough capacity to memorize per-subject
recording artifacts instead of learning anything about stroke pathology.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

CHANNEL_COLUMNS = [f"channel_{i}" for i in range(1, 9)]


@dataclass
class WindowConfig:
    size: int = 200          # samples per window
    step: int = 100          # hop between window starts (50% overlap by default)
    fs: float = 1000.0       # sampling rate in Hz, only used for frequency features
    zc_threshold: float = 4.0
    ssc_threshold: float = 4.0
    wamp_threshold: float = 10.0
    include_gesture_label: bool = False  # see README: off by default, potential leakage


def _zero_crossings(x: np.ndarray, threshold: float) -> int:
    signs_differ = (x[:-1] * x[1:]) < 0
    big_enough = np.abs(x[:-1] - x[1:]) >= threshold
    return int(np.sum(signs_differ & big_enough))


def _slope_sign_changes(x: np.ndarray, threshold: float) -> int:
    d1 = x[1:-1] - x[:-2]
    d2 = x[1:-1] - x[2:]
    same_dir = (d1 * d2) > 0
    big_enough = (np.abs(d1) >= threshold) | (np.abs(d2) >= threshold)
    return int(np.sum(same_dir & big_enough))


def _willison_amplitude(x: np.ndarray, threshold: float) -> int:
    return int(np.sum(np.abs(np.diff(x)) >= threshold))


def _mean_median_frequency(x: np.ndarray, fs: float) -> tuple[float, float]:
    n = len(x)
    freqs = np.fft.rfftfreq(n, d=1.0 / fs)
    power = np.abs(np.fft.rfft(x - x.mean())) ** 2
    total_power = power.sum()
    if total_power <= 0:
        return 0.0, 0.0
    mnf = float(np.sum(freqs * power) / total_power)
    cumulative = np.cumsum(power)
    mdf_idx = int(np.searchsorted(cumulative, total_power / 2.0))
    mdf = float(freqs[min(mdf_idx, len(freqs) - 1)])
    return mnf, mdf


def channel_features(x: np.ndarray, cfg: WindowConfig) -> dict[str, float]:
    """Time + frequency domain features for one channel's window."""
    x = x.astype(np.float64)
    mnf, mdf = _mean_median_frequency(x, cfg.fs)
    return {
        "mav": float(np.mean(np.abs(x))),
        "rms": float(np.sqrt(np.mean(x ** 2))),
        "std": float(np.std(x)),
        "var": float(np.var(x)),
        "wl": float(np.sum(np.abs(np.diff(x)))),
        "zc": float(_zero_crossings(x, cfg.zc_threshold)),
        "ssc": float(_slope_sign_changes(x, cfg.ssc_threshold)),
        "wamp": float(_willison_amplitude(x, cfg.wamp_threshold)),
        "skew": float(pd.Series(x).skew()),
        "kurtosis": float(pd.Series(x).kurtosis()),
        "iemg": float(np.sum(np.abs(x))),
        "mnf": mnf,
        "mdf": mdf,
    }


FEATURE_NAMES_PER_CHANNEL = list(channel_features(np.zeros(16), WindowConfig()).keys())


def feature_names(cfg: WindowConfig, gesture_labels: list[int] | None = None) -> list[str]:
    names = [f"{ch}_{feat}" for ch in CHANNEL_COLUMNS for feat in FEATURE_NAMES_PER_CHANNEL]
    if cfg.include_gesture_label and gesture_labels is not None:
        names += [f"gesture_{g}" for g in gesture_labels]
    return names


def window_session(data: pd.DataFrame, cfg: WindowConfig) -> tuple[np.ndarray, np.ndarray]:
    """Slide fixed-size windows over one session's samples.

    Returns ``(X, gesture_mode)`` where ``X`` is ``n_windows x (8 * n_feats)``
    and ``gesture_mode`` is the most common gesture label observed in each
    window (returned separately so callers can decide whether/how to use it).
    """
    n_samples = len(data)
    if n_samples < cfg.size:
        return np.empty((0, 8 * len(FEATURE_NAMES_PER_CHANNEL))), np.empty((0,), dtype=int)

    channels = data[CHANNEL_COLUMNS].to_numpy()
    gestures = data["gesture_label"].to_numpy()

    starts = range(0, n_samples - cfg.size + 1, cfg.step)
    rows = []
    modes = []
    for start in starts:
        end = start + cfg.size
        feat_row = []
        for ch_idx in range(8):
            feats = channel_features(channels[start:end, ch_idx], cfg)
            feat_row.extend(feats[name] for name in FEATURE_NAMES_PER_CHANNEL)
        rows.append(feat_row)
        window_gestures = gestures[start:end]
        valid = window_gestures[~np.isnan(window_gestures)]
        modes.append(int(pd.Series(valid).mode().iloc[0]) if len(valid) else -1)

    return np.asarray(rows, dtype=np.float64), np.asarray(modes, dtype=int)
