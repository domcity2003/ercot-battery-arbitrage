from datetime import UTC, datetime
from io import BytesIO
from zipfile import ZipFile

import pandas as pd
import pytest
from openpyxl import Workbook

from ercot_arb.data import (
    COLUMNS,
    HUBS,
    align_markets,
    fetch_archive,
    interval_start_utc,
    read_archive,
)


def test_repeated_fall_hour_maps_to_distinct_utc_intervals():
    first = interval_start_utc("11/02/2025", 2, 4, "N")
    repeated = interval_start_utc("11/02/2025", 2, 1, "Y")
    assert first == datetime(2025, 11, 2, 6, 45, tzinfo=UTC)
    assert repeated == datetime(2025, 11, 2, 7, tzinfo=UTC)


def test_spring_forward_skips_the_nonexistent_wall_clock_hour():
    assert interval_start_utc("03/09/2025", 2, 4, "N") == datetime(2025, 3, 9, 7, 45, tzinfo=UTC)
    assert interval_start_utc("03/09/2025", 4, 1, "N") == datetime(2025, 3, 9, 8, tzinfo=UTC)
    with pytest.raises(ValueError, match="daylight-saving"):
        interval_start_utc("03/09/2025", 3, 1, "N")


def test_archive_cache_and_workbook_keep_only_study_hubs(tmp_path, monkeypatch):
    workbook = Workbook()
    workbook.active.append(COLUMNS["rt"])
    workbook.active.append(("01/01/2025", 1, 1, "N", "HB_NORTH", "HU", -2.56))
    workbook.active.append(("01/01/2025", 1, 1, "N", "HB_NORTH", "SH", 0))
    workbook.active.append(("01/01/2025", 1, 1, "N", "LZ_NORTH", "LZ", 0))
    workbook_stream = BytesIO()
    workbook.save(workbook_stream)
    archive_stream = BytesIO()
    with ZipFile(archive_stream, "w") as archive:
        archive.writestr("RTMLZHBSPP_2025.xlsx", workbook_stream.getvalue())
    monkeypatch.setattr(
        "ercot_arb.data.urlopen",
        lambda url, timeout: BytesIO(archive_stream.getvalue()),
    )
    path, provenance = fetch_archive(tmp_path / "raw", 2025, "rt")
    assert len(provenance["sha256"]) == 64
    frame = read_archive(path, "rt")
    assert frame["hub"].tolist() == ["HB_NORTH"]
    assert frame["rt"].tolist() == [-2.56]
    assert frame["timestamp_utc"].tolist() == [datetime(2025, 1, 1, 6, tzinfo=UTC)]


def test_leap_year_alignment_and_gap_detection():
    hours = pd.date_range("2024-01-01 06:00Z", periods=8784, freq="h")
    quarter_hours = pd.date_range("2024-01-01 06:00Z", periods=35136, freq="15min")
    da = pd.DataFrame((ts, hub, price) for price, ts in enumerate(hours) for hub in HUBS)
    da.columns = ["timestamp_utc", "hub", "da"]
    rt = pd.DataFrame((ts, hub, -1) for ts in quarter_hours for hub in HUBS)
    rt.columns = ["timestamp_utc", "hub", "rt"]
    aligned = align_markets(da, rt, 2024)
    assert len(aligned) == 35136 * 3
    assert aligned.loc[aligned["hub"] == "HB_NORTH", "da"].tolist()[:5] == [0, 0, 0, 0, 1]
    with pytest.raises(ValueError, match="1 missing"):
        align_markets(da, rt.iloc[1:], 2024)
