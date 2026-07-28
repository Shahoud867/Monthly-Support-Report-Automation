from __future__ import annotations

import pandas as pd
import pytest

from monthly_support.exceptions import DataValidationError
from monthly_support.pipeline.validator import validate_tickets


def test_drops_rows_missing_required_fields() -> None:
    df = pd.DataFrame(
        {
            "ticket_description": ["ok", None, "ok"],
            "open_date": ["2025-01-01", "2025-01-01", None],
            "close_date": ["2025-01-02", "2025-01-02", "2025-01-02"],
        }
    )
    result = validate_tickets(df, min_records=1)
    assert len(result) == 1


def test_raises_when_below_minimum_records() -> None:
    df = pd.DataFrame(
        {
            "ticket_description": [None],
            "open_date": ["2025-01-01"],
            "close_date": ["2025-01-02"],
        }
    )
    with pytest.raises(DataValidationError):
        validate_tickets(df, min_records=1)
