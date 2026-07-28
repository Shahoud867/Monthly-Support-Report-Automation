"""Integration test: run the full pipeline against the real fixture dataset.

This is the test that would have caught the original repo's core defect:
that `run.py` and `components/` were two disconnected implementations.
Here there is exactly one pipeline, exercised end to end.
"""

from __future__ import annotations

from monthly_support.config import Settings
from monthly_support.orchestrator import run_pipeline


def test_full_pipeline_matches_known_expected_output(settings: Settings) -> None:
    result = run_pipeline(target_month="2025-05", settings=settings, dry_run=True)

    assert result.stats.total_tickets == 435
    assert result.stats.average_resolution_days == 5.6
    assert result.stats.positive == 89
    assert result.stats.neutral == 247
    assert result.stats.negative == 99
    assert result.email_result.status == "skipped"
    assert "Support Ticket Summary for 2025-05" in result.report_body


def test_full_pipeline_sqlite_source_matches_csv_source(settings: Settings) -> None:
    csv_result = run_pipeline(
        target_month="2025-05", settings=settings, data_source="csv", dry_run=True
    )
    sqlite_result = run_pipeline(
        target_month="2025-05", settings=settings, data_source="sqlite", dry_run=True
    )
    assert csv_result.stats == sqlite_result.stats
