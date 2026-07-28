"""Monthly Support Report Automation.

A small, testable pipeline that loads support-ticket data, computes
sentiment and resolution-time statistics, renders a Markdown report,
and (optionally) emails it out.
"""

from __future__ import annotations

__version__ = "1.0.0"
