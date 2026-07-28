from __future__ import annotations

import pandas as pd

from monthly_support.pipeline.router import ProcessingRoute, route_tickets


def test_small_batch_routes_sequential() -> None:
    df = pd.DataFrame({"x": range(50)})
    assert route_tickets(df) is ProcessingRoute.SEQUENTIAL


def test_large_batch_routes_parallel() -> None:
    df = pd.DataFrame({"x": range(150)})
    assert route_tickets(df) is ProcessingRoute.PARALLEL


def test_threshold_boundary_is_exclusive() -> None:
    df = pd.DataFrame({"x": range(100)})
    assert route_tickets(df, threshold=100) is ProcessingRoute.SEQUENTIAL
