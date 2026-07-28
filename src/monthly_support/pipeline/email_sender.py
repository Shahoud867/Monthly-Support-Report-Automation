"""Stage 12: send the report by email.

Original issues fixed here:
  * bare ``except Exception`` swallowed every failure mode identically —
    now specific ``smtplib`` exceptions are caught and mapped to actionable
    messages (e.g. distinguishing auth failure from a network error).
  * no dry-run safeguard — sending was gated only by "are credentials
    present", so setting env vars for an unrelated test could silently
    send a real email. ``send_report`` now takes an explicit ``dry_run``
    flag that defaults to ``True`` at the CLI layer.
  * SMTP client is injected (``smtp_client_factory``) so tests never touch
    the network.
"""

from __future__ import annotations

import logging
import smtplib
from collections.abc import Callable
from contextlib import AbstractContextManager
from email.mime.text import MIMEText

from monthly_support.models import EmailResult

logger = logging.getLogger(__name__)

SmtpClientFactory = Callable[[str, int], AbstractContextManager[smtplib.SMTP]]


def _default_smtp_client_factory(host: str, port: int) -> smtplib.SMTP_SSL:
    return smtplib.SMTP_SSL(host, port)


def send_report(
    *,
    subject: str,
    body: str,
    recipient: str,
    sender_email: str | None,
    sender_password: str | None,
    smtp_host: str,
    smtp_port: int,
    dry_run: bool = True,
    smtp_client_factory: SmtpClientFactory = _default_smtp_client_factory,
) -> EmailResult:
    """Send (or simulate sending) the report email.

    Returns an :class:`EmailResult` describing the outcome; never raises
    for expected failure modes (auth, connection) so the CLI can print a
    clean message instead of a traceback.
    """
    if dry_run:
        logger.info("Dry run enabled: email to %s was not sent", recipient)
        return EmailResult(
            status="skipped",
            message="Dry run: no email sent. Pass --send to deliver for real.",
            recipient=recipient,
            subject=subject,
        )

    if not sender_email or not sender_password:
        logger.warning("Email send requested but SENDER_EMAIL/SENDER_PASSWORD are not set")
        return EmailResult(
            status="skipped",
            message="No sender credentials configured (SENDER_EMAIL / SENDER_PASSWORD).",
            recipient=recipient,
            subject=subject,
        )

    message = MIMEText(body)
    message["Subject"] = subject
    message["From"] = sender_email
    message["To"] = recipient

    try:
        with smtp_client_factory(smtp_host, smtp_port) as server:
            server.login(sender_email, sender_password)
            server.send_message(message)
    except smtplib.SMTPAuthenticationError as exc:
        logger.error("SMTP authentication failed: %s", exc)
        return EmailResult(
            status="failed",
            message=(
                "Authentication failed. If using Gmail, confirm you generated an "
                "App Password (not your regular password) with 2FA enabled."
            ),
            recipient=recipient,
            subject=subject,
        )
    except smtplib.SMTPException as exc:
        logger.error("SMTP error while sending report: %s", exc)
        return EmailResult(
            status="failed",
            message=f"Email server rejected the request: {exc}",
            recipient=recipient,
            subject=subject,
        )
    except OSError as exc:
        logger.error("Network error while sending report: %s", exc)
        return EmailResult(
            status="failed",
            message=f"Could not reach {smtp_host}:{smtp_port} ({exc})",
            recipient=recipient,
            subject=subject,
        )

    logger.info("Email sent to %s", recipient)
    return EmailResult(
        status="sent",
        message="Email sent successfully",
        recipient=recipient,
        subject=subject,
    )
