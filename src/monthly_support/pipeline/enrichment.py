"""Stage 4: enrich tickets with a domain-reputation lookup.

Original issue: ``APILookup`` claimed "External API data enrichment" but
only ever returned a hardcoded ``{"reputation": "verified"}`` for every
domain — the "external" call didn't exist. Renamed and restructured
around a ``ReputationProvider`` protocol so the default, offline
``StaticReputationProvider`` is labeled honestly, and a real HTTP-backed
provider can be swapped in later without touching the pipeline.
"""

from __future__ import annotations

import logging
from typing import Protocol

import pandas as pd

logger = logging.getLogger(__name__)


class ReputationProvider(Protocol):
    """Anything that can classify a domain's reputation."""

    def lookup(self, domain: str) -> str: ...


class StaticReputationProvider:
    """Offline placeholder provider.

    Returns ``"verified"`` for every domain. This is intentionally a stub,
    not a real external API call — wire in an HTTP-backed
    ``ReputationProvider`` implementation here if real reputation data is
    ever required.
    """

    def lookup(self, domain: str) -> str:  # noqa: ARG002 - stub by design
        return "verified"


def enrich_with_reputation(
    df: pd.DataFrame,
    provider: ReputationProvider | None = None,
) -> pd.DataFrame:
    """Add an ``api_reputation`` column, one lookup per unique domain."""
    provider = provider or StaticReputationProvider()
    df = df.copy()

    unique_domains: list[str] = (
        df["email_domain"].unique().tolist() if "email_domain" in df.columns else []
    )
    reputation_by_domain = {domain: provider.lookup(domain) for domain in unique_domains}
    logger.debug("Resolved reputation for %d unique domain(s)", len(reputation_by_domain))

    df["api_reputation"] = df["email_domain"].map(reputation_by_domain).fillna("unknown")
    return df
