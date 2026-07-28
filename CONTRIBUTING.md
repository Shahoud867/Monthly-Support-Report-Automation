# Contributing

Thanks for considering a contribution! This is a small project, so the
process is intentionally lightweight.

## Getting set up

```bash
git clone https://github.com/Shahoud867/Monthly-Support-Report-Automation.git
cd Monthly-Support-Report-Automation
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pre-commit install
```

## Making a change

1. Create a branch: `git checkout -b feature/short-description`.
2. Make your change. Keep pipeline stages in `src/monthly_support/pipeline/`
   small, pure, and independently testable — see `docs/ARCHITECTURE.md`.
3. Add or update tests in `tests/unit/` (and `tests/integration/` if the
   change affects how stages compose).
4. Run the full local check before opening a PR:

   ```bash
   ruff check src tests
   ruff format --check src tests
   mypy src
   pytest
   ```

5. Update `CHANGELOG.md` under `Unreleased`.
6. Open a PR against `main` using the PR template checklist.

## Code style

- Formatting and linting are enforced by `ruff` (see `pyproject.toml`) and
  checked in CI — run `ruff format` to auto-fix style issues.
- Type hints are required on new public functions; `mypy src` must pass.
- Prefer small, focused functions over large ones — each pipeline stage
  should do one thing and be testable without the rest of the pipeline.

## Reporting bugs / requesting features

Please use the issue templates under **Issues → New Issue**.

## Code of Conduct

This project follows the [Code of Conduct](CODE_OF_CONDUCT.md). By
participating, you agree to abide by it.
