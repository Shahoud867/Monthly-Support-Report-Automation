# Monthly Support Report Automation

[![CI](https://github.com/Shahoud867/Monthly-Support-Report-Automation/actions/workflows/ci.yml/badge.svg)](https://github.com/Shahoud867/Monthly-Support-Report-Automation/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-261230.svg)](https://github.com/astral-sh/ruff)

A small, tested pipeline that turns a raw support-ticket export (CSV or
SQLite) into a monthly summary report — total tickets, average resolution
time, sentiment breakdown — and optionally emails it out.

## Why this exists

Manually pulling a support-ticket export every month, computing basic
stats, and writing up a summary is repetitive and error-prone. This project
automates that: point it at a data source and a month, and it produces a
consistent, correctly formatted report every time.

## Features

- **One CLI, one pipeline.** Load → validate → transform → enrich → filter
  → route → classify → analyze sentiment → aggregate → render → send —
  twelve small, independently tested stages, composed once. See
  [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the full diagram.
- **CSV or SQLite** as the data source, selectable via `--data-source`.
- **Safe by default.** Every run is a dry run unless you pass `--send` —
  setting SMTP credentials for another purpose can't accidentally trigger
  a real email.
- **Keyword-based sentiment triage**, parallelized with a `ThreadPoolExecutor`
  for large batches.
- **Actionable errors** (invalid month format, missing data columns, SMTP
  auth failure) instead of raw stack traces.
- **97%+ test coverage**, enforced lint/format/type-check in CI, and a
  Docker image for reproducible runs.

## Quick start

```bash
git clone https://github.com/Shahoud867/Monthly-Support-Report-Automation.git
cd Monthly-Support-Report-Automation
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .

monthly-support-report --month 2025-05
```

This runs against the bundled synthetic fixture dataset
(`tests/fixtures/tickets.csv`) in **dry-run mode** — no email is sent — and
prints:

```text
EMAIL TO: contact@langflow.org
SUBJECT: Monthly Support Ticket Report – 2025-05 – SupportAnalyst
STATUS: skipped
MESSAGE: Dry run: no email sent. Pass --send to deliver for real.
BODY:
# Support Ticket Summary for 2025-05

**Total Tickets:** 435
**Average Response Time:** 5.6 days

## Sentiment Breakdown
- Positive: 89
- Neutral: 247
- Negative: 99
```

## Usage

```bash
# Dry run for a specific month (default: previous calendar month)
monthly-support-report --month 2025-06

# Read from the SQLite fixture instead of CSV
monthly-support-report --month 2025-06 --data-source sqlite

# Actually send the email (requires SENDER_EMAIL / SENDER_PASSWORD)
monthly-support-report --month 2025-06 --send

# Verbose logging
monthly-support-report --month 2025-06 --log-level DEBUG
```

Run without installing:

```bash
python -m monthly_support.cli --month 2025-05
```

### Sending real email

1. Copy `.env.example` to `.env` and fill in `SENDER_EMAIL` /
   `SENDER_PASSWORD` (for Gmail: enable 2FA, then generate an
   [App Password](https://support.google.com/accounts/answer/185833) —
   never use your regular password).
2. Export them (or use a tool like `python-dotenv`/`direnv` to load `.env`
   automatically):
   ```bash
   export SENDER_EMAIL=your-email@gmail.com
   export SENDER_PASSWORD=your-app-password
   ```
3. Run with `--send`:
   ```bash
   monthly-support-report --month 2025-05 --send
   ```

Without `--send`, credentials are never used and no network call is made.

## Configuration

All configuration is via environment variables (see `.env.example`):

| Variable | Default | Purpose |
| --- | --- | --- |
| `SENDER_EMAIL` | — | SMTP sender address (required for `--send`) |
| `SENDER_PASSWORD` | — | SMTP app password (required for `--send`) |
| `MSR_DATA_DIR` | `tests/fixtures` | Directory containing `tickets.csv`/`tickets.db` |
| `MSR_RECIPIENT_EMAIL` | `contact@langflow.org` | Report recipient |
| `MSR_SMTP_HOST` | `smtp.gmail.com` | SMTP server |
| `MSR_SMTP_PORT` | `465` | SMTP port (SSL) |
| `MSR_DISCORD_USERNAME` | `SupportAnalyst` | Name used in the report subject line |
| `MSR_LOG_LEVEL` | `INFO` | Log verbosity |

## Docker

```bash
docker build -t monthly-support-report .
docker run --rm monthly-support-report --month 2025-05
```

## Development

```bash
pip install -e ".[dev]"
pre-commit install

ruff check src tests           # lint
ruff format src tests          # format
mypy src                       # type-check
pytest                         # test (97%+ coverage, see terminal output)
```

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the full workflow and
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for how the pipeline is
structured.

## Project status & roadmap

Current: v1.0.0 — stable CLI, full test suite, CI, Docker image.

Ideas for future versions (not yet implemented; contributions welcome):

- Real (non-mocked) domain-reputation provider behind the existing
  `ReputationProvider` protocol.
- Scheduled execution (GitHub Actions cron or a documented deployment
  recipe) to make this genuinely "automated" rather than manually invoked.
- Pluggable sentiment backend (e.g. a lightweight model) alongside the
  current keyword heuristic.

See [`CHANGELOG.md`](CHANGELOG.md) for release history.

## Data

The bundled `tests/fixtures/tickets.csv` / `tickets.db` are **synthetic
test fixtures**, not real customer data — see
[`tests/fixtures/DATA_CARD.md`](tests/fixtures/DATA_CARD.md).

## License

[MIT](LICENSE)
