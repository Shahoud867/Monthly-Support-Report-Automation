from __future__ import annotations

import pandas as pd

from monthly_support.pipeline.enrichment import (
    ReputationProvider,
    StaticReputationProvider,
    enrich_with_reputation,
)


def test_static_provider_always_returns_verified() -> None:
    assert StaticReputationProvider().lookup("anything.com") == "verified"


def test_enrich_with_reputation_uses_default_provider() -> None:
    df = pd.DataFrame({"email_domain": ["a.com", "b.com", "a.com"]})
    result = enrich_with_reputation(df)
    assert (result["api_reputation"] == "verified").all()


class _FakeProvider:
    def lookup(self, domain: str) -> str:
        return "risky" if domain == "bad.com" else "trusted"


def test_enrich_with_reputation_accepts_custom_provider() -> None:
    provider: ReputationProvider = _FakeProvider()
    df = pd.DataFrame({"email_domain": ["good.com", "bad.com"]})
    result = enrich_with_reputation(df, provider=provider)
    assert result.loc[result["email_domain"] == "bad.com", "api_reputation"].iloc[0] == "risky"
    assert result.loc[result["email_domain"] == "good.com", "api_reputation"].iloc[0] == "trusted"
