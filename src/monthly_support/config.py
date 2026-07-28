"""Runtime configuration.

All environment-dependent values (data location, SMTP credentials, target
recipient) are centralized here and read from environment variables, so
nothing is hardcoded to a particular machine or OS, and secrets never live
in source code. Load a local ``.env`` file (see ``.env.example``) with
``python-dotenv`` before constructing ``Settings`` if you want file-based
local configuration; this module itself has no dependency on dotenv so it
stays usable in environments (CI, containers) that inject env vars directly.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_RECIPIENT = "contact@langflow.org"
DEFAULT_SMTP_HOST = "smtp.gmail.com"
DEFAULT_SMTP_PORT = 465

# Package-relative default so the project runs immediately after a fresh
# `git clone`, regardless of the operating system or the caller's cwd.
_PACKAGE_ROOT = Path(__file__).resolve().parent.parent.parent
_DEFAULT_DATA_DIR = _PACKAGE_ROOT / "tests" / "fixtures"


@dataclass(frozen=True)
class Settings:
    """Application settings resolved from environment variables.

    Nothing here is a secret's *value* — only whether it was supplied.
    ``sender_password`` is intentionally never logged or repr'd in full.
    """

    data_dir: Path = field(default_factory=lambda: _DEFAULT_DATA_DIR)
    csv_filename: str = "tickets.csv"
    sqlite_filename: str = "tickets.db"

    recipient_email: str = DEFAULT_RECIPIENT
    smtp_host: str = DEFAULT_SMTP_HOST
    smtp_port: int = DEFAULT_SMTP_PORT

    sender_email: str | None = None
    sender_password: str | None = None
    discord_username: str = "SupportAnalyst"

    log_level: str = "INFO"

    @property
    def csv_path(self) -> Path:
        return self.data_dir / self.csv_filename

    @property
    def sqlite_path(self) -> Path:
        return self.data_dir / self.sqlite_filename

    @property
    def has_email_credentials(self) -> bool:
        return bool(self.sender_email and self.sender_password)

    def __repr__(self) -> str:  # pragma: no cover - trivial
        redacted_password = "<set>" if self.sender_password else None
        return (
            f"Settings(data_dir={self.data_dir!r}, "
            f"recipient_email={self.recipient_email!r}, "
            f"smtp_host={self.smtp_host!r}, smtp_port={self.smtp_port!r}, "
            f"sender_email={self.sender_email!r}, "
            f"sender_password={redacted_password!r}, "
            f"discord_username={self.discord_username!r}, "
            f"log_level={self.log_level!r})"
        )

    @classmethod
    def from_env(cls) -> Settings:
        """Build settings from environment variables, falling back to defaults."""
        data_dir_env = os.getenv("MSR_DATA_DIR")
        return cls(
            data_dir=Path(data_dir_env) if data_dir_env else _DEFAULT_DATA_DIR,
            csv_filename=os.getenv("MSR_CSV_FILENAME", "tickets.csv"),
            sqlite_filename=os.getenv("MSR_SQLITE_FILENAME", "tickets.db"),
            recipient_email=os.getenv("MSR_RECIPIENT_EMAIL", DEFAULT_RECIPIENT),
            smtp_host=os.getenv("MSR_SMTP_HOST", DEFAULT_SMTP_HOST),
            smtp_port=int(os.getenv("MSR_SMTP_PORT", str(DEFAULT_SMTP_PORT))),
            sender_email=os.getenv("SENDER_EMAIL"),
            sender_password=os.getenv("SENDER_PASSWORD"),
            discord_username=os.getenv("MSR_DISCORD_USERNAME", "SupportAnalyst"),
            log_level=os.getenv("MSR_LOG_LEVEL", "INFO"),
        )
