# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.0.0] - 2026-07-28

### Changed (breaking)

- **Restructured the entire project** from a flat script + unused
  Langflow-component scaffold into a proper installable package
  (`src/monthly_support/`). The CLI invocation changed from
  `python run.py` to `monthly-support-report --month YYYY-MM [--send]`
  (or `python -m monthly_support.cli ...` without installing).
- Sending a real email now requires the explicit `--send` flag; every run
  is a dry run by default, regardless of whether SMTP credentials are set.

### Added

- Installable package with a console-script entry point
  (`monthly-support-report`).
- CLI flags: `--month`, `--data-source`, `--send`, `--log-level`.
- Full `pytest` suite (unit + integration), 97%+ coverage, run in CI on
  Python 3.10–3.12.
- `ruff` (lint + format) and `mypy` (strict-ish type checking), enforced in
  CI and via `pre-commit`.
- GitHub Actions CI (`ci.yml`) and a Docker build/run smoke test.
- `Dockerfile` for reproducible, containerized execution.
- `Dependabot` config for pip, GitHub Actions, and Docker base image.
- GitHub community health files: `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`,
  `SECURITY.md`, issue templates, PR template.
- `docs/ARCHITECTURE.md` with a pipeline diagram.
- `.env.example` documenting all supported environment variables.

### Fixed

- **Architecture**: `run.py` previously duplicated all pipeline logic
  inline and never used the 12 `components/*.py` files or
  `complete_flow.json` — those were dead scaffolding. There is now exactly
  one implementation (`src/monthly_support/pipeline/`), composed once in
  `orchestrator.py`.
- **Portability**: removed hardcoded `c:\MonthlySupport\...` paths; data
  location now resolves relative to the package (overridable via
  `MSR_DATA_DIR`), so the project runs immediately after `git clone` on
  any OS.
- **Performance**: replaced a `df.iterrows()` loop (the slowest pandas
  mutation pattern) with a vectorized boolean-mask assignment in the
  review-flagging stage.
- **Error handling**: replaced bare `except Exception` in the email-send
  path with specific `smtplib`/`OSError` handling and actionable messages
  (e.g. distinguishing an authentication failure from a network error).
- **Logging**: replaced all `print()` diagnostics with the standard
  `logging` module (`MSR_LOG_LEVEL`-configurable).
- **Input validation**: `--month` is now validated against `YYYY-MM` with
  a clear error message instead of an opaque `pandas` parsing traceback.
- **Honesty of component naming**: renamed/documented components that
  were mocked or heuristic rather than what their names implied —
  `APILookup` → `enrichment.StaticReputationProvider` (explicitly labeled
  as an offline stub, pluggable with a real provider), `SentimentAnalyzer`
  → `KeywordSentimentAnalyzer` (documented as a keyword heuristic, not a
  trained model).
- **Repository hygiene**: removed committed `__pycache__`/`.pyc` files,
  added `.gitignore`; moved `tickets.csv`/`tickets.db` into
  `tests/fixtures/` with a `DATA_CARD.md` documenting they are synthetic
  test fixtures, not production data.
- **Dependencies**: pinned version ranges in `pyproject.toml`; dropped the
  unused `langflow` runtime dependency (the components subclassing it
  were never executed).
- Added `LICENSE` (MIT) — previously the repository had none.

### Removed

- `MonthlySupport/run.py`, `MonthlySupport/components/`,
  `MonthlySupport/complete_flow.json` — superseded by
  `src/monthly_support/`.
