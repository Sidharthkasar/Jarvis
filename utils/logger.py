"""
utils/logger.py

Centralized logging setup for JARVIS.

Every module gets its logger via `get_logger(__name__)` so log lines are
traceable to their source file. Logs go to both the console (for
immediate feedback) and a rotating file under logs/ (for history).

IMPORTANT: Never pass API keys, passwords, or tokens to these loggers.
Callers are responsible for keeping secrets out of log messages.
"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from config import LOG_FILE, LOG_LEVEL

_configured = False


def _configure_root_logger() -> None:
    """Set up the root logger once per process."""
    global _configured
    if _configured:
        return

    root = logging.getLogger("jarvis")
    root.setLevel(LOG_LEVEL)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler — concise, for the person watching the terminal.
    console_handler = logging.StreamHandler()
    console_handler.setLevel(LOG_LEVEL)
    console_handler.setFormatter(formatter)

    # Rotating file handler — keeps history without growing unbounded.
    file_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=2_000_000, backupCount=3, encoding="utf-8"
    )
    file_handler.setLevel(LOG_LEVEL)
    file_handler.setFormatter(formatter)

    root.addHandler(console_handler)
    root.addHandler(file_handler)

    _configured = True


def get_logger(name: str) -> logging.Logger:
    """Return a namespaced logger under the 'jarvis' hierarchy.

    Usage: logger = get_logger(__name__)
    """
    _configure_root_logger()
    return logging.getLogger(f"jarvis.{name}")
