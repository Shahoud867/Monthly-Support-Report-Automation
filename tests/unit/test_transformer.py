from __future__ import annotations

import pandas as pd

from monthly_support.pipeline.transformer import (
    classify_customer_type,
    extract_email_domain,
    transform_tickets,
)


def test_extract_email_domain_normal_address() -> None:
    assert extract_email_domain("user@example.com") == "example.com"


def test_extract_email_domain_lowercases() -> None:
    assert extract_email_domain("user@EXAMPLE.COM") == "example.com"


def test_extract_email_domain_missing_at_sign_returns_unknown() -> None:
    assert extract_email_domain("not-an-email") == "unknown"


def test_extract_email_domain_non_string_returns_unknown() -> None:
    assert extract_email_domain(float("nan")) == "unknown"  # type: ignore[arg-type]


def test_classify_customer_type_free_webmail_is_consumer() -> None:
    assert classify_customer_type("gmail.com") == "consumer"


def test_classify_customer_type_other_domain_is_business() -> None:
    assert classify_customer_type("acme-corp.io") == "business"


def test_transform_tickets_adds_expected_columns(raw_tickets_df: pd.DataFrame) -> None:
    result = transform_tickets(raw_tickets_df)
    assert "email_domain" in result.columns
    assert "customer_type" in result.columns
    assert result.loc[result["email"] == "bo@gmail.com", "customer_type"].iloc[0] == "consumer"
