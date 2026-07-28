"""Centralized logging setup.

Replaces the original script's bare ``print()`` calls with the standard
``logging`` module so verbosity is configurable (``MSR_LOG_LEVEL``) and
output includes timestamps/levels/module names, which matters once this
runs unattended (cron, CI, a container) instead of an interactive terminal.
"""

from __future__ import annotations

import logging
import sys


def configure_logging(level: str = "INFO") -> None:
    """Configure the root logger once, idempotently.

    Safe to call multiple times (e.g. once from the CLI, once from a test
    fixture) — later calls only adjust the level, they do not stack
    duplicate handlers.
    """
    root = logging.getLogger()
    numeric_level = getattr(logging, level.upper(), logging.INFO)

    if not root.handlers:
        handler = logging.StreamHandler(stream=sys.stdout)
        handler.setFormatter(
            logging.Formatter(
                fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )
        root.addHandler(handler)

    root.setLevel(numeric_level)
