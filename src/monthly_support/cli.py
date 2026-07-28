"""Command-line entry point.

Original issue: ``target_month`` was only a Python function default —
running for a different month meant editing source code. Also, presence
of env-var credentials was the *only* thing gating a real send, so a
credential set for an unrelated purpose could trigger a silent real send.
Both are fixed here: month is a CLI argument, and sending requires the
explicit ``--send`` flag (default is always a safe dry run).
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys

from monthly_support.config import Settings
from monthly_support.exceptions import MonthlySupportError
from monthly_support.logging_config import configure_logging
from monthly_support.orchestrator import run_pipeline


def _default_month() -> str:
    today = dt.date.today()
    previous_month = today.replace(day=1) - dt.timedelta(days=1)
    return previous_month.strftime("%Y-%m")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="monthly-support-report",
        description="Generate (and optionally email) the monthly support ticket report.",
    )
    parser.add_argument(
        "--month",
        default=None,
        help="Target month as YYYY-MM (default: previous calendar month).",
    )
    parser.add_argument(
        "--data-source",
        choices=["csv", "sqlite"],
        default="csv",
        help="Which ticket data source to read from (default: csv).",
    )
    parser.add_argument(
        "--send",
        action="store_true",
        help="Actually send the report by email. Without this flag, the run is a dry run.",
    )
    parser.add_argument(
        "--log-level",
        default=None,
        help="Override MSR_LOG_LEVEL (e.g. DEBUG, INFO, WARNING).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    # The report subject uses an en dash (–); Windows consoles often default
    # to a non-UTF-8 code page and would otherwise mangle it or raise
    # UnicodeEncodeError. Force UTF-8 output regardless of platform.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    args = build_parser().parse_args(argv)
    settings = Settings.from_env()

    configure_logging(args.log_level or settings.log_level)

    target_month = args.month or _default_month()

    try:
        result = run_pipeline(
            target_month=target_month,
            settings=settings,
            data_source=args.data_source,
            dry_run=not args.send,
        )
    except MonthlySupportError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"EMAIL TO: {result.email_result.recipient}")
    print(f"SUBJECT: {result.email_result.subject}")
    print(f"STATUS: {result.email_result.status}")
    print(f"MESSAGE: {result.email_result.message}")
    print(f"BODY:\n{result.report_body}")

    return 0 if result.email_result.status != "failed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
