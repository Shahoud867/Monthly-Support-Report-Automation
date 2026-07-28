# Architecture

## Overview

The project is a single, linear pipeline: load → validate → transform →
enrich → filter → route → classify → flag → analyze sentiment → aggregate
→ render → send. Each stage is a small, pure function (or, for the email
stage, a function with one deliberate side effect) in its own module under
`src/monthly_support/pipeline/`, composed exactly once in
`orchestrator.run_pipeline()`.

```mermaid
flowchart LR
    A[loader\nload_tickets] --> B[validator\nvalidate_tickets]
    B --> C[transformer\ntransform_tickets]
    C --> D[enrichment\nenrich_with_reputation]
    D --> E[date_filter\nfilter_by_month]
    E --> F[validator\nvalidate_tickets]
    F --> G{router\nroute_tickets}
    G -->|sequential| H
    G -->|parallel| H
    H[loop_processor\ncompute_priority_and_review_flags] --> I[sentiment\nanalyze_sentiment]
    I --> J[stats\ncompute_statistics]
    J --> K[report\nrender_report / render_subject]
    K --> L[email_sender\nsend_report]
```

## Why this structure

The original repository had two disconnected implementations of this same
flow: a Langflow-shaped scaffold (`complete_flow.json` +
`components/*.py`, 12 files subclassing `langflow.custom.Component`) that
was never executed, and a separate flat script (`run.py`) that duplicated
all of the same logic inline and was the only thing that actually ran.
That meant a bug fix in one place would silently drift from the other.

This rewrite keeps the "12 independent, composable stages" idea — it's a
reasonable way to decompose this problem — but makes it real: there is one
implementation per stage, it is the thing that runs, and it is the thing
covered by tests.

## Module map

| Module | Responsibility |
| --- | --- |
| `config.py` | Resolves all environment-dependent settings (`Settings.from_env()`) |
| `logging_config.py` | One-time `logging` setup, level from `MSR_LOG_LEVEL` |
| `models.py` | Typed data passed between stages (`TicketStats`, `EmailResult`, `ReportRunResult`) |
| `exceptions.py` | Domain-specific exceptions so the CLI can give actionable errors |
| `pipeline/loader.py` | Load from CSV or SQLite; derive `resolution_days` |
| `pipeline/validator.py` | Drop incomplete rows; enforce a minimum record count |
| `pipeline/transformer.py` | Derive `email_domain` / `customer_type` |
| `pipeline/enrichment.py` | Domain-reputation lookup behind a `ReputationProvider` protocol (default is an explicit offline stub) |
| `pipeline/date_filter.py` | Validate and filter to a single `YYYY-MM` month |
| `pipeline/router.py` | Decide sequential vs. parallel processing based on batch size |
| `pipeline/conditional.py` | Batch-level priority classification (if/else branching) |
| `pipeline/loop_processor.py` | Vectorized per-ticket "reviewed" flagging |
| `pipeline/sentiment.py` | Keyword-heuristic sentiment classification, parallelized for large batches |
| `pipeline/stats.py` | Aggregate into `TicketStats` |
| `pipeline/report.py` | Render the Markdown report body and email subject |
| `pipeline/email_sender.py` | Send (or dry-run) the report via SMTP, with an injectable client for testing |
| `orchestrator.py` | Composes all of the above into `run_pipeline()` |
| `cli.py` | `argparse`-based entry point |

## Design decisions worth calling out

- **Dry-run by default.** `send_report(..., dry_run=True)` is the default
  at every layer; the CLI only sends for real when `--send` is passed
  explicitly. This removes a footgun in the original design, where the
  mere presence of `SENDER_EMAIL`/`SENDER_PASSWORD` env vars (set for an
  unrelated reason) was enough to trigger a real send.
- **Dependency-injected SMTP client.** `email_sender.send_report` accepts
  an `smtp_client_factory`, so unit tests exercise the real
  success/auth-failure/network-failure branches without touching a
  network or a real inbox.
- **Honest naming over impressive-sounding naming.** `APILookup` became
  `enrichment.StaticReputationProvider`, explicitly documented as an
  offline placeholder rather than a real external call; `SentimentAnalyzer`
  became `KeywordSentimentAnalyzer`, documented as a keyword heuristic. A
  `ReputationProvider` protocol makes it straightforward to swap in a real
  implementation later without touching the pipeline.
