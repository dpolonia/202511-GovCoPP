"""
Logging Utility
===============

Centralized logging configuration using loguru.
"""

import sys
from pathlib import Path
from loguru import logger
from .config import config

# Remove default logger
logger.remove()

# Create logs directory
logs_dir = Path("logs")
logs_dir.mkdir(exist_ok=True)

# Add console logger with colors
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level=config.LOG_LEVEL,
    colorize=True
)

# Add file logger for all logs
logger.add(
    "logs/govcopp_scraper_{time:YYYY-MM-DD}.log",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    level="DEBUG",
    rotation="00:00",  # Rotate at midnight
    retention="30 days",
    compression="zip"
)

# Add error-only file logger
logger.add(
    "logs/errors_{time:YYYY-MM-DD}.log",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    level="ERROR",
    rotation="00:00",
    retention="90 days",
    compression="zip"
)


def get_logger(name: str):
    """Get a logger instance with a specific name."""
    return logger.bind(name=name)


# Export the logger
__all__ = ["logger", "get_logger"]
