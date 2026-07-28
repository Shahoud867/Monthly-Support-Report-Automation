"""Stage 8: mark individual tickets reviewed based on batch priority.

Original issue: the reference implementation used ``for idx, row in
df.iterrows(): ...`` — the slowest possible way to mutate a pandas
DataFrame row-by-row, directly contradicting the README's "vectorized
operations" and "performance optimization" claims. Replaced with a single
vectorized boolean-mask assignment; behaviorally identical, orders of
magnitude faster on large batches.
"""

from __future__ import annotations

import pandas as pd

from monthly_support.pipeline.conditional import classify_batch_priority


def compute_priority_and_review_flags(df: pd.DataFrame) -> pd.DataFrame:
    """Add ``priority`` and ``reviewed`` columns.

    ``priority`` is a single batch-level classification (see
    :func:`monthly_support.pipeline.conditional.classify_batch_priority`).
    ``reviewed`` is ``True`` for every ticket whose resolution time exceeded
    the batch median, but only when the batch itself is high priority.
    """
    df = df.copy()
    median_resolution = df["resolution_days"].median()
    is_slow = df["resolution_days"] > median_resolution

    priority = classify_batch_priority(int(is_slow.sum()))
    df["priority"] = priority
    df["reviewed"] = is_slow & (priority == "high")

    return df
