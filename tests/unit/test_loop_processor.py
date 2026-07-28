from __future__ import annotations

import pandas as pd

from monthly_support.pipeline.loop_processor import compute_priority_and_review_flags


def test_low_slow_count_yields_normal_priority_and_no_reviews() -> None:
    df = pd.DataFrame({"resolution_days": [1, 2, 3, 100]})
    result = compute_priority_and_review_flags(df)
    assert (result["priority"] == "normal").all()
    assert not result["reviewed"].any()


def test_high_slow_count_yields_high_priority_and_flags_slow_tickets() -> None:
    # 11 low values + 11 high values -> median sits between them (50), so all
    # 11 high values exceed it -> >=10 slow tickets -> "high" priority.
    resolution_days = [0] * 11 + [100] * 11
    df = pd.DataFrame({"resolution_days": resolution_days})
    result = compute_priority_and_review_flags(df)
    assert (result["priority"] == "high").all()
    assert result["reviewed"].sum() == 11
