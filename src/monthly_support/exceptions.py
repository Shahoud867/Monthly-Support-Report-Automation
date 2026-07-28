"""Domain-specific exceptions.

Using specific exception types (instead of bare ``Exception``) lets callers
distinguish between a bad month string, insufficient data, and a failed
email delivery, and lets the CLI map each one to a clear, actionable error
message instead of a raw traceback.
"""

from __future__ import annotations


class MonthlySupportError(Exception):
    """Base class for all errors raised by this package."""


class DataLoadError(MonthlySupportError):
    """Raised when ticket data cannot be loaded from the configured source."""


class DataValidationError(MonthlySupportError):
    """Raised when loaded ticket data fails quality/completeness checks."""


class InvalidMonthError(MonthlySupportError):
    """Raised when a ``target_month`` string is not valid ``YYYY-MM``."""


class EmailDeliveryError(MonthlySupportError):
    """Raised when the report email fails to send."""
