"""Stage 1: load raw ticket data from CSV or SQLite.

Original issue: ``DataLoader`` hardcoded ``c:\\MonthlySupport\\tickets.csv``
and a second, matching hardcoded path in ``run.py`` — the project only ran
on the author's machine. Paths are now resolved via ``Settings`` (relative
to the package, overridable via ``MSR_DATA_DIR``), so a fresh clone works
on any OS out of the box.
"""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path
from typing import Literal

import pandas as pd

from monthly_support.exceptions import DataLoadError

logger = logging.getLogger(__name__)

DataSource = Literal["csv", "sqlite"]

REQUIRED_COLUMNS = {
    "id",
    "first_name",
    "last_name",
    "email",
    "ticket_description",
    "open_date",
    "close_date",
}


def load_tickets(
    csv_path: Path,
    sqlite_path: Path,
    source: DataSource = "csv",
) -> pd.DataFrame:
    """Load ticket data and derive ``resolution_days``.

    Raises:
        DataLoadError: if the source file is missing, unreadable, or does
            not contain the columns the rest of the pipeline depends on.
    """
    try:
        if source == "csv":
            logger.info("Loading tickets from CSV: %s", csv_path)
            df = pd.read_csv(csv_path)
        else:
            logger.info("Loading tickets from SQLite: %s", sqlite_path)
            with sqlite3.connect(sqlite_path) as conn:
                df = pd.read_sql_query("SELECT * FROM tickets", conn)
    except (OSError, pd.errors.ParserError, sqlite3.Error) as exc:
        raise DataLoadError(f"Failed to load tickets from {source}: {exc}") from exc

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise DataLoadError(f"Ticket data is missing required columns: {sorted(missing)}")

    df["open_date"] = pd.to_datetime(df["open_date"], errors="coerce")
    df["close_date"] = pd.to_datetime(df["close_date"], errors="coerce")
    df["resolution_days"] = (df["close_date"] - df["open_date"]).dt.days

    logger.info("Loaded %d ticket records", len(df))
    return df
