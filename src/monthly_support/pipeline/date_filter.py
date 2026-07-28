"""Stage 5: filter tickets down to a single target month."""

from __future__ import annotations

import re

import pandas as pd

from monthly_support.exceptions import InvalidMonthError

_MONTH_PATTERN = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


def parse_target_month(target_month: str) -> pd.Timestamp:
    """Validate and parse a ``YYYY-MM`` string.

    Raises:
        InvalidMonthError: with a clear, actionable message instead of a
            raw ``pandas`` parsing traceback.
    """
    if not _MONTH_PATTERN.match(target_month):
        raise InvalidMonthError(
            f"Invalid month {target_month!r}: expected format 'YYYY-MM', e.g. '2025-05'"
        )
    return pd.Timestamp(target_month)


def filter_by_month(df: pd.DataFrame, target_month: str) -> pd.DataFrame:
    """Return only tickets opened during ``target_month``."""
    target = parse_target_month(target_month)
    mask = (df["open_date"].dt.year == target.year) & (df["open_date"].dt.month == target.month)
    return df.loc[mask].copy()
