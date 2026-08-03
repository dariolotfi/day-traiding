"""Parser for the multi-block EMG spreadsheet format used in this project.

Each ``.xlsx`` file holds one or more repeated column blocks laid out like::

    subject 1                                                    | subject 2 ...
    Channel 1  Channel 2  ... Channel 8  Labels                   | Channel 1 ...
    <sample>   <sample>   ... <sample>   <gesture>                | ...
    ...

Blocks are 9 data columns wide (8 EMG channels + 1 gesture/rest label) and
are separated by a single blank spacer column. The label in the block's
first row (e.g. ``"subject 1"``, ``"day_1"``) is free text set by whoever
exported the file -- it is *not* the stroke/healthy ground truth, it is
just a session identifier (a recording day, a trial, a subject number in
a reference dataset, etc.). Ground truth group labels have to come from a
manifest (see :mod:`emg_stroke_ml.dataset`) because they are not encoded
anywhere in the spreadsheet itself.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import pandas as pd

N_CHANNELS = 8
BLOCK_WIDTH = N_CHANNELS + 1  # 8 channels + 1 label column
_SESSION_RE = re.compile(r"^(?P<unit>[a-zA-Z]+)[ _]?(?P<idx>\d+)$")


@dataclass
class EmgBlock:
    """One parsed recording block (one column-group) from a workbook."""

    block_label: str        # raw text found in the spreadsheet, e.g. "day_3"
    session_unit: str       # normalized unit, e.g. "day" or "subject" or "block"
    session_index: int      # the numeric part, e.g. 3
    data: pd.DataFrame       # columns: channel_1..channel_8, gesture_label


def _normalize_session_label(label: str, fallback_index: int) -> tuple[str, int]:
    match = _SESSION_RE.match(str(label).strip())
    if match:
        return match.group("unit").lower(), int(match.group("idx"))
    return "block", fallback_index


def parse_emg_workbook(path: str, sheet_name: str = "Sheet1") -> list[EmgBlock]:
    """Parse an EMG workbook into a list of :class:`EmgBlock`.

    The layout is auto-detected by scanning the header row for
    ``"Channel 1"`` markers, so this works whether blocks are separated by
    a spacer column or packed tight, and regardless of how many blocks the
    file contains.
    """
    raw = pd.read_excel(path, sheet_name=sheet_name, header=None)
    if raw.shape[0] < 3:
        raise ValueError(f"{path}: expected at least a label row, a header row and one data row")

    block_label_row = raw.iloc[0]
    header_row = raw.iloc[1]

    block_starts = [
        col for col in range(raw.shape[1])
        if str(header_row.iloc[col]).strip().lower() == "channel 1"
    ]
    if not block_starts:
        raise ValueError(f"{path}: could not find any 'Channel 1' column header -- unexpected layout")

    blocks: list[EmgBlock] = []
    for running_idx, start in enumerate(block_starts, start=1):
        end = start + BLOCK_WIDTH  # exclusive; covers channel_1..8 + label
        if end > raw.shape[1]:
            raise ValueError(f"{path}: block starting at column {start} is truncated (need {BLOCK_WIDTH} columns)")

        sub_header = header_row.iloc[start:end].tolist()
        expected = [f"Channel {i}" for i in range(1, N_CHANNELS + 1)] + ["Labels"]
        if [str(h).strip() for h in sub_header] != expected:
            raise ValueError(f"{path}: unexpected sub-header {sub_header} at column {start}, expected {expected}")

        block_label = block_label_row.iloc[start]
        if pd.isna(block_label):
            block_label = f"block_{running_idx}"

        data = raw.iloc[2:, start:end].apply(pd.to_numeric, errors="coerce")
        data.columns = [f"channel_{i}" for i in range(1, N_CHANNELS + 1)] + ["gesture_label"]
        data = data.dropna(how="all").reset_index(drop=True)

        unit, idx = _normalize_session_label(block_label, running_idx)
        blocks.append(EmgBlock(
            block_label=str(block_label),
            session_unit=unit,
            session_index=idx,
            data=data,
        ))
    return blocks
