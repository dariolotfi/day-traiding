import pytest

from emg_stroke_ml.io import parse_emg_workbook


def test_parses_all_blocks_and_channel_columns(synthetic_dataset):
    blocks = parse_emg_workbook(f"{synthetic_dataset['data_dir']}/raw/H1.xlsx")
    assert len(blocks) == 5
    labels = [b.block_label for b in blocks]
    assert labels == ["day_1", "day_2", "day_3", "day_4", "day_5"]
    for b in blocks:
        assert b.session_unit == "day"
        assert list(b.data.columns) == [f"channel_{i}" for i in range(1, 9)] + ["gesture_label"]
        assert len(b.data) == 600


def test_session_index_parsed_from_label(synthetic_dataset):
    blocks = parse_emg_workbook(f"{synthetic_dataset['data_dir']}/raw/H1.xlsx")
    assert [b.session_index for b in blocks] == [1, 2, 3, 4, 5]


def test_missing_channel_header_raises(tmp_path):
    import openpyxl
    path = tmp_path / "bad.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    ws.cell(row=1, column=1, value="subject 1")
    ws.cell(row=2, column=1, value="Not Channel 1")
    ws.cell(row=3, column=1, value=0)
    wb.save(path)
    with pytest.raises(ValueError, match="could not find"):
        parse_emg_workbook(str(path))
