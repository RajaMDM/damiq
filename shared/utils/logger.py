"""
Centralized structured logger for FORGE.

Every stage logs through this — keeps log shape consistent across
HERMES, VESTA, HEPHAESTUS, IRIS, and ATLAS.

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import logging
import sys
from typing import Optional


_CONFIGURED = False


def get_logger(name: str, level: Optional[str] = None) -> logging.Logger:
    """
    Return a configured logger.

    Args:
        name: Logger name, typically `__name__` of the calling module.
        level: Log level override (DEBUG/INFO/WARNING/ERROR). Defaults to INFO.

    Returns:
        A logging.Logger configured with FORGE's standard format.
    """
    global _CONFIGURED
    if not _CONFIGURED:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(
            logging.Formatter(
                fmt="%(asctime)s | %(levelname)-7s | %(name)-30s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )
        root = logging.getLogger("forge")
        root.handlers = [handler]
        root.setLevel(logging.INFO)
        root.propagate = False
        _CONFIGURED = True

    logger = logging.getLogger(f"forge.{name}")
    if level:
        logger.setLevel(level.upper())
    return logger
