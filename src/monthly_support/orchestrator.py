"""The pipeline flow: the single place these 12 stages are wired together.

Original issue: the repo had two disconnected implementations of this
flow — ``complete_flow.json`` + ``components/*.py`` (a Langflow-shaped
scaffold that was never executed) and a second, duplicated inline version
in ``run.py`` (the only thing that actually ran). This module is now the
one place the stages are composed; both the CLI and any future
integration (e.g. a real Langflow flow, a scheduled job) call into it.
"""

from __future__ import annotations

import logging

from monthly_support.config import Settings
from monthly_support.models import ReportRunResult
from monthly_support.pipeline import (
    date_filter,
    email_sender,
    enrichment,
    loader,
    loop_processor,
    report,
    router,
    sentiment,
    stats,
    transformer,
    validator,
)

logger = logging.getLogger(__name__)


def run_pipeline(
    target_month: str,
    settings: Settings,
    data_source: loader.DataSource = "csv",
    dry_run: bool = True,
) -> ReportRunResult:
    """Run the full 12-stage pipeline and return the final result.

    Stages, in order: load -> validate -> transform -> enrich -> filter by
    month -> route (sequential/parallel) -> classify priority -> mark
    reviewed -> analyze sentiment -> compute stats -> render report -> send
    email.
    """
    df = loader.load_tickets(settings.csv_path, settings.sqlite_path, source=data_source)
    df = validator.validate_tickets(df)
    df = transformer.transform_tickets(df)
    df = enrichment.enrich_with_reputation(df)
    df = date_filter.filter_by_month(df, target_month)
    df = validator.validate_tickets(df, min_records=1)

    route = router.route_tickets(df)
    logger.info("Processing route selected: %s (%d tickets)", route.value, len(df))

    df = loop_processor.compute_priority_and_review_flags(df)
    df = sentiment.analyze_sentiment(df, route=route)

    ticket_stats = stats.compute_statistics(df, target_month=target_month)
    report_body = report.render_report(ticket_stats)
    subject = report.render_subject(ticket_stats, discord_username=settings.discord_username)

    email_result = email_sender.send_report(
        subject=subject,
        body=report_body,
        recipient=settings.recipient_email,
        sender_email=settings.sender_email,
        sender_password=settings.sender_password,
        smtp_host=settings.smtp_host,
        smtp_port=settings.smtp_port,
        dry_run=dry_run,
    )

    return ReportRunResult(
        target_month=target_month,
        report_body=report_body,
        stats=ticket_stats,
        email_result=email_result,
    )
