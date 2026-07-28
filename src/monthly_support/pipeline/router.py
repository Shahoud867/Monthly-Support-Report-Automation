"""Stage 6: route tickets through a processing strategy based on volume.

Real branching (not decorative): small ticket batches are processed
sequentially; large batches are flagged for the parallel path used later
by the sentiment stage. This is the "SubflowRouter" from the original
design, now backed by an actual decision the rest of the pipeline honors.
"""

from __future__ import annotations

from enum import Enum

import pandas as pd

PARALLEL_THRESHOLD = 100


class ProcessingRoute(str, Enum):
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"


def route_tickets(df: pd.DataFrame, threshold: int = PARALLEL_THRESHOLD) -> ProcessingRoute:
    """Decide whether the batch is large enough to warrant parallel processing."""
    return ProcessingRoute.PARALLEL if len(df) > threshold else ProcessingRoute.SEQUENTIAL
