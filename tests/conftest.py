from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from monthly_support.config import Settings

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def settings() -> Settings:
    return Settings(data_dir=FIXTURES_DIR)


@pytest.fixture
def raw_tickets_df() -> pd.DataFrame:
    """A small, hand-built DataFrame (not the large fixture) for fast unit tests."""
    return pd.DataFrame(
        {
            "id": [1, 2, 3, 4],
            "first_name": ["Ann", "Bo", "Cy", "Dee"],
            "last_name": ["A", "B", "C", "D"],
            "email": [
                "ann@example.com",
                "bo@gmail.com",
                "cy@example.com",
                "dee@example.com",
            ],
            "ticket_description": [
                "Thank you, great job resolving this quickly.",
                "There is still an issue and a delay in the fix.",
                "Just checking on my request status.",
                "Excellent support, very satisfied with the resolution.",
            ],
            "open_date": ["2025-05-01", "2025-05-02", "2025-05-03", "2025-04-30"],
            "close_date": ["2025-05-03", "2025-05-10", "2025-05-05", "2025-05-02"],
        }
    )
