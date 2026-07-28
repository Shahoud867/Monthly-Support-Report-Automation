"""Stage 3: derive additional fields via inline transformation functions."""

from __future__ import annotations

import pandas as pd

FREE_EMAIL_DOMAINS = {"gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "icloud.com"}


def extract_email_domain(email: str) -> str:
    """Return the domain portion of an email address, or ``"unknown"``."""
    if not isinstance(email, str) or "@" not in email:
        return "unknown"
    return email.rsplit("@", 1)[-1].lower()


def classify_customer_type(domain: str) -> str:
    """Classify a customer as ``"consumer"`` (free webmail) or ``"business"``."""
    return "consumer" if domain in FREE_EMAIL_DOMAINS else "business"


def transform_tickets(df: pd.DataFrame) -> pd.DataFrame:
    """Add ``email_domain`` and ``customer_type`` columns."""
    df = df.copy()
    df["email_domain"] = df["email"].apply(extract_email_domain)
    df["customer_type"] = df["email_domain"].apply(classify_customer_type)
    return df
