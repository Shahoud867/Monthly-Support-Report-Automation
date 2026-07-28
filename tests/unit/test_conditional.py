from __future__ import annotations

from monthly_support.pipeline.conditional import classify_batch_priority


def test_below_threshold_is_normal() -> None:
    assert classify_batch_priority(9) == "normal"


def test_at_threshold_is_high() -> None:
    assert classify_batch_priority(10) == "high"


def test_above_threshold_is_high() -> None:
    assert classify_batch_priority(50) == "high"
