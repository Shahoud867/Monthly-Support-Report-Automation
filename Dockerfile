FROM python:3.14-slim

WORKDIR /app

# Install dependencies first for better layer caching.
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir .

COPY tests/fixtures ./tests/fixtures

ENV MSR_DATA_DIR=/app/tests/fixtures

ENTRYPOINT ["monthly-support-report"]
CMD ["--month", "2025-05"]
