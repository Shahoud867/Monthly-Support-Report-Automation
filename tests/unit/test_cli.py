from __future__ import annotations

from pathlib import Path

import pytest

from monthly_support.cli import main

FIXTURES_DIR = Path(__file__).parent.parent / "fixtures"


@pytest.fixture(autouse=True)
def _point_at_fixtures(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MSR_DATA_DIR", str(FIXTURES_DIR))
    monkeypatch.delenv("SENDER_EMAIL", raising=False)
    monkeypatch.delenv("SENDER_PASSWORD", raising=False)


def test_cli_dry_run_exits_zero_and_prints_report(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main(["--month", "2025-05"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "STATUS: skipped" in captured.out
    assert "Total Tickets:" in captured.out


def test_cli_rejects_invalid_month(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main(["--month", "not-a-month"])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Error:" in captured.err


def test_cli_send_without_credentials_reports_skipped(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main(["--month", "2025-05", "--send"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "STATUS: skipped" in captured.out
