from __future__ import annotations

import pandas as pd
import pytest

from monthly_support.exceptions import InvalidMonthError
from monthly_support.pipeline.date_filter import filter_by_month, parse_target_month


@pytest.mark.parametrize("bad_month", ["2025", "2025/05", "25-05", "2025-13", "not-a-month", ""])
def test_parse_target_month_rejects_invalid_input(bad_month: str) -> None:
    with pytest.raises(InvalidMonthError):
        parse_target_month(bad_month)


def test_parse_target_month_accepts_valid_input() -> None:
    result = parse_target_month("2025-05")
    assert result.year == 2025
    assert result.month == 5


def test_filter_by_month_keeps_only_matching_rows(raw_tickets_df: pd.DataFrame) -> None:
    df = raw_tickets_df.copy()
    df["open_date"] = pd.to_datetime(df["open_date"])
    filtered = filter_by_month(df, "2025-05")
    assert len(filtered) == 3
    assert (filtered["open_date"].dt.month == 5).all()


def test_filter_by_month_raises_for_invalid_month(raw_tickets_df: pd.DataFrame) -> None:
    df = raw_tickets_df.copy()
    df["open_date"] = pd.to_datetime(df["open_date"])
    with pytest.raises(InvalidMonthError):
        filter_by_month(df, "bogus")
