from __future__ import annotations

import smtplib
from collections.abc import Iterator
from contextlib import contextmanager

from monthly_support.pipeline.email_sender import send_report


def _base_kwargs() -> dict:
    return dict(
        subject="Subject",
        body="Body",
        recipient="contact@langflow.org",
        sender_email="sender@example.com",
        sender_password="secret",
        smtp_host="smtp.example.com",
        smtp_port=465,
    )


def test_dry_run_never_touches_smtp() -> None:
    calls = []

    @contextmanager
    def factory(host: str, port: int) -> Iterator[None]:
        calls.append((host, port))
        yield None

    result = send_report(**_base_kwargs(), dry_run=True, smtp_client_factory=factory)
    assert result.status == "skipped"
    assert calls == []


def test_missing_credentials_skips_without_touching_smtp() -> None:
    kwargs = _base_kwargs()
    kwargs["sender_email"] = None
    kwargs["sender_password"] = None

    calls = []

    @contextmanager
    def factory(host: str, port: int) -> Iterator[None]:
        calls.append((host, port))
        yield None

    result = send_report(**kwargs, dry_run=False, smtp_client_factory=factory)
    assert result.status == "skipped"
    assert calls == []


class _FakeSmtpServer:
    def __init__(self, fail_auth: bool = False, fail_other: bool = False) -> None:
        self.fail_auth = fail_auth
        self.fail_other = fail_other
        self.logged_in: tuple[str, str] | None = None
        self.sent_message = None

    def login(self, email: str, password: str) -> None:
        if self.fail_auth:
            raise smtplib.SMTPAuthenticationError(535, b"bad credentials")
        self.logged_in = (email, password)

    def send_message(self, message) -> None:  # noqa: ANN001
        if self.fail_other:
            raise smtplib.SMTPException("mailbox full")
        self.sent_message = message


def test_successful_send_returns_sent_status() -> None:
    server = _FakeSmtpServer()

    @contextmanager
    def factory(host: str, port: int) -> Iterator[_FakeSmtpServer]:
        yield server

    result = send_report(**_base_kwargs(), dry_run=False, smtp_client_factory=factory)
    assert result.status == "sent"
    assert server.logged_in == ("sender@example.com", "secret")


def test_auth_failure_returns_actionable_message() -> None:
    server = _FakeSmtpServer(fail_auth=True)

    @contextmanager
    def factory(host: str, port: int) -> Iterator[_FakeSmtpServer]:
        yield server

    result = send_report(**_base_kwargs(), dry_run=False, smtp_client_factory=factory)
    assert result.status == "failed"
    assert "App Password" in result.message


def test_smtp_exception_returns_failed_status() -> None:
    server = _FakeSmtpServer(fail_other=True)

    @contextmanager
    def factory(host: str, port: int) -> Iterator[_FakeSmtpServer]:
        yield server

    result = send_report(**_base_kwargs(), dry_run=False, smtp_client_factory=factory)
    assert result.status == "failed"


def test_network_error_returns_failed_status() -> None:
    @contextmanager
    def factory(host: str, port: int) -> Iterator[None]:
        raise OSError("connection refused")
        yield None  # pragma: no cover - unreachable, satisfies generator shape

    result = send_report(**_base_kwargs(), dry_run=False, smtp_client_factory=factory)
    assert result.status == "failed"
