from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from monthly_support.exceptions import DataLoadError
from monthly_support.pipeline.loader import load_tickets


def test_load_tickets_from_csv(tmp_path: Path) -> None:
    csv_path = tmp_path / "tickets.csv"
    csv_path.write_text(
        "id,first_name,last_name,email,ticket_description,open_date,close_date\n"
        "1,A,B,a@example.com,hello,2025-01-01,2025-01-03\n"
    )
    df = load_tickets(csv_path, tmp_path / "unused.db", source="csv")
    assert len(df) == 1
    assert df.loc[0, "resolution_days"] == 2


def test_load_tickets_missing_file_raises_data_load_error(tmp_path: Path) -> None:
    with pytest.raises(DataLoadError):
        load_tickets(tmp_path / "missing.csv", tmp_path / "missing.db", source="csv")


def test_load_tickets_missing_required_column_raises(tmp_path: Path) -> None:
    csv_path = tmp_path / "tickets.csv"
    csv_path.write_text("id,first_name\n1,A\n")
    with pytest.raises(DataLoadError):
        load_tickets(csv_path, tmp_path / "unused.db", source="csv")


def test_load_tickets_from_fixture_file(settings) -> None:  # noqa: ANN001
    df = load_tickets(settings.csv_path, settings.sqlite_path, source="csv")
    assert len(df) == 1000
    assert isinstance(df, pd.DataFrame)
