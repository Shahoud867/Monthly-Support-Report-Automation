"""Stage 7: classify overall batch priority via if/else branching.

If at least 10 tickets took longer than the median resolution time to
close, the whole batch is flagged ``"high"`` priority (e.g. to trigger a
follow-up review), otherwise ``"normal"``.
"""

from __future__ import annotations

HIGH_PRIORITY_THRESHOLD = 10


def classify_batch_priority(slow_ticket_count: int) -> str:
    """Return ``"high"`` if enough tickets exceeded the median, else ``"normal"``."""
    return "high" if slow_ticket_count >= HIGH_PRIORITY_THRESHOLD else "normal"
