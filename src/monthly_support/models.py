"""Typed data structures passed between pipeline stages.

Using dataclasses instead of loose dicts gives static type checking
(mypy) and IDE autocompletion across stage boundaries, and documents the
pipeline's contract in one place instead of implicitly through code.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TicketStats:
    """Aggregate statistics computed over a filtered set of tickets."""

    target_month: str
    total_tickets: int
    average_resolution_days: float
    sentiment_counts: dict[str, int]
    high_priority_count: int

    @property
    def positive(self) -> int:
        return self.sentiment_counts.get("positive", 0)

    @property
    def neutral(self) -> int:
        return self.sentiment_counts.get("neutral", 0)

    @property
    def negative(self) -> int:
        return self.sentiment_counts.get("negative", 0)


@dataclass(frozen=True)
class EmailResult:
    """Outcome of an attempted (or skipped) email send."""

    status: str  # "sent" | "skipped" | "failed"
    message: str
    recipient: str
    subject: str


@dataclass(frozen=True)
class ReportRunResult:
    """Final result returned by the pipeline: report body + delivery outcome."""

    target_month: str
    report_body: str
    stats: TicketStats
    email_result: EmailResult
