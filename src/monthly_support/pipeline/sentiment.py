"""Stage 9: classify ticket sentiment.

Original issue: called "SentimentAnalyzer" but implemented (and
documented) as if it were a model-based classifier. It is, and remains, a
lightweight keyword heuristic — that's a reasonable, fast, dependency-free
choice for this dataset size, but the class name and docstring now say so
explicitly rather than implying NLP/ML that isn't there.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from monthly_support.pipeline.router import ProcessingRoute

POSITIVE_KEYWORDS = {"thank", "great", "excellent", "satisfied"}
NEGATIVE_KEYWORDS = {"issue", "problem", "dissatisfied", "delay"}

BATCH_SIZE = 100
MAX_WORKERS = 4


class KeywordSentimentAnalyzer:
    """Classifies text as positive/negative/neutral via keyword overlap.

    This is a heuristic, not a trained model: it counts overlap between a
    ticket description's words and two small keyword sets. It is fast,
    has zero external dependencies, and is adequate for coarse triage —
    swap in a real NLP model here if finer-grained accuracy is needed.
    """

    def classify_one(self, text: str) -> str:
        words = set(text.lower().split())
        positive_hits = len(words & POSITIVE_KEYWORDS)
        negative_hits = len(words & NEGATIVE_KEYWORDS)
        if positive_hits > negative_hits:
            return "positive"
        if negative_hits > 0:
            return "negative"
        return "neutral"

    def classify_batch(self, texts: list[str]) -> list[str]:
        return [self.classify_one(text) for text in texts]


def analyze_sentiment(
    df: pd.DataFrame,
    route: ProcessingRoute,
    analyzer: KeywordSentimentAnalyzer | None = None,
) -> pd.DataFrame:
    """Add a ``sentiment`` column, processed in parallel for large batches."""
    analyzer = analyzer or KeywordSentimentAnalyzer()
    df = df.copy()
    texts = df["ticket_description"].tolist()

    if route is ProcessingRoute.PARALLEL and len(texts) > BATCH_SIZE:
        batches = [texts[i : i + BATCH_SIZE] for i in range(0, len(texts), BATCH_SIZE)]
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            results = list(executor.map(analyzer.classify_batch, batches))
        sentiments = [item for batch in results for item in batch]
    else:
        sentiments = analyzer.classify_batch(texts)

    df["sentiment"] = sentiments
    return df
