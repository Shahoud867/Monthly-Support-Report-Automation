"""Stage 10: aggregate the batch into a single statistics summary."""

from __future__ import annotations

import pandas as pd

from monthly_support.models import TicketStats


def compute_statistics(df: pd.DataFrame, target_month: str) -> TicketStats:
    """Reduce a processed ticket batch into a :class:`TicketStats` summary."""
    sentiment_counts: dict[str, int] = {
        str(key): int(count) for key, count in df["sentiment"].value_counts().items()
    }
    average_resolution = float(round(df["resolution_days"].mean(), 1)) if len(df) else 0.0

    return TicketStats(
        target_month=target_month,
        total_tickets=len(df),
        average_resolution_days=average_resolution,
        sentiment_counts=sentiment_counts,
        high_priority_count=int(df.get("reviewed", pd.Series(dtype=bool)).sum()),
    )
