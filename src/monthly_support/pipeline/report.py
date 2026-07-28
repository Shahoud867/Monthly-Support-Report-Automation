"""Stage 11: render the final Markdown report from computed statistics."""

from __future__ import annotations

from monthly_support.models import TicketStats


def render_report(stats: TicketStats) -> str:
    """Render the exact Markdown report format required downstream (email body)."""
    return (
        f"# Support Ticket Summary for {stats.target_month}\n\n"
        f"**Total Tickets:** {stats.total_tickets}\n"
        f"**Average Response Time:** {stats.average_resolution_days} days\n\n"
        f"## Sentiment Breakdown\n"
        f"- Positive: {stats.positive}\n"
        f"- Neutral: {stats.neutral}\n"
        f"- Negative: {stats.negative}"
    )


def render_subject(stats: TicketStats, discord_username: str) -> str:
    """Render the required email subject line format."""
    return f"Monthly Support Ticket Report – {stats.target_month} – {discord_username}"
