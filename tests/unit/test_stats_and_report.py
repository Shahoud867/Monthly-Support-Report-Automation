from __future__ import annotations

import pandas as pd

from monthly_support.pipeline.report import render_report, render_subject
from monthly_support.pipeline.stats import compute_statistics


def _sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "resolution_days": [1, 2, 3, 4],
            "sentiment": ["positive", "positive", "neutral", "negative"],
            "reviewed": [True, False, False, False],
        }
    )


def test_compute_statistics_aggregates_correctly() -> None:
    stats = compute_statistics(_sample_df(), target_month="2025-05")
    assert stats.total_tickets == 4
    assert stats.average_resolution_days == 2.5
    assert stats.positive == 2
    assert stats.neutral == 1
    assert stats.negative == 1
    assert stats.high_priority_count == 1


def test_compute_statistics_handles_empty_dataframe() -> None:
    empty = pd.DataFrame({"resolution_days": [], "sentiment": []})
    stats = compute_statistics(empty, target_month="2025-05")
    assert stats.total_tickets == 0
    assert stats.average_resolution_days == 0.0


def test_render_report_matches_required_format() -> None:
    stats = compute_statistics(_sample_df(), target_month="2025-05")
    body = render_report(stats)
    assert body == (
        "# Support Ticket Summary for 2025-05\n\n"
        "**Total Tickets:** 4\n"
        "**Average Response Time:** 2.5 days\n\n"
        "## Sentiment Breakdown\n"
        "- Positive: 2\n"
        "- Neutral: 1\n"
        "- Negative: 1"
    )


def test_render_subject_matches_required_format() -> None:
    stats = compute_statistics(_sample_df(), target_month="2025-05")
    subject = render_subject(stats, discord_username="SupportAnalyst")
    assert subject == "Monthly Support Ticket Report – 2025-05 – SupportAnalyst"
