"""Stage 2: validate data quality and completeness before processing."""

from __future__ import annotations

import logging

import pandas as pd

from monthly_support.exceptions import DataValidationError

logger = logging.getLogger(__name__)

REQUIRED_NON_NULL_COLUMNS = ["ticket_description", "open_date", "close_date"]


def validate_tickets(df: pd.DataFrame, min_records: int = 1) -> pd.DataFrame:
    """Drop incomplete rows and enforce a minimum viable record count.

    Raises:
        DataValidationError: if fewer than ``min_records`` valid rows remain.
    """
    before = len(df)
    df = df.dropna(subset=REQUIRED_NON_NULL_COLUMNS).copy()
    dropped = before - len(df)
    if dropped:
        logger.warning("Dropped %d incomplete ticket record(s)", dropped)

    if len(df) < min_records:
        raise DataValidationError(
            f"Insufficient valid data: {len(df)} record(s), minimum {min_records} required"
        )

    return df
