from __future__ import annotations

import pandas as pd

from monthly_support.pipeline.router import ProcessingRoute
from monthly_support.pipeline.sentiment import KeywordSentimentAnalyzer, analyze_sentiment


def test_classify_one_positive() -> None:
    analyzer = KeywordSentimentAnalyzer()
    assert analyzer.classify_one("Thank you for the great support!") == "positive"


def test_classify_one_negative() -> None:
    analyzer = KeywordSentimentAnalyzer()
    assert analyzer.classify_one("There was a delay and the issue persists.") == "negative"


def test_classify_one_neutral_when_no_keywords_match() -> None:
    analyzer = KeywordSentimentAnalyzer()
    assert analyzer.classify_one("Checking on my ticket status.") == "neutral"


def test_classify_one_positive_wins_on_tie_break_toward_more_positive_hits() -> None:
    analyzer = KeywordSentimentAnalyzer()
    text = "Thank you, great job, but there was an issue."
    assert analyzer.classify_one(text) == "positive"


def test_analyze_sentiment_sequential_route(raw_tickets_df: pd.DataFrame) -> None:
    result = analyze_sentiment(raw_tickets_df, route=ProcessingRoute.SEQUENTIAL)
    assert list(result["sentiment"]) == ["positive", "negative", "neutral", "positive"]


def test_analyze_sentiment_parallel_route_matches_sequential_output() -> None:
    texts = ["Thank you, great!" for _ in range(250)]
    df = pd.DataFrame({"ticket_description": texts})

    sequential = analyze_sentiment(df, route=ProcessingRoute.SEQUENTIAL)
    parallel = analyze_sentiment(df, route=ProcessingRoute.PARALLEL)

    assert list(sequential["sentiment"]) == list(parallel["sentiment"])
