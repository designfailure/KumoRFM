"""
Logging configuration for KumoRFM Agent
"""

import sys
from pathlib import Path

from loguru import logger

from .config import config


def setup_logger():
    """
    Configure loguru logger based on config
    """
    # Remove default handler
    logger.remove()

    # Get log configuration
    log_config = config.log
    log_level = log_config.level.upper()
    log_file = Path(log_config.file)

    # Ensure log directory exists
    log_file.parent.mkdir(parents=True, exist_ok=True)

    # Console logging
    if log_config.to_console:
        logger.add(
            sys.stdout,
            level=log_level,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            colorize=log_config.colorize,
        )

    # File logging
    if log_config.format == "json":
        logger.add(
            log_file,
            level=log_level,
            rotation=log_config.rotation,
            retention=log_config.retention,
            serialize=True,  # JSON format
            enqueue=True,  # Thread-safe
        )
    else:
        logger.add(
            log_file,
            level=log_level,
            rotation=log_config.rotation,
            retention=log_config.retention,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            enqueue=True,
        )

    logger.info(f"Logger initialized - Level: {log_level}, File: {log_file}")

    return logger


# Initialize logger
app_logger = setup_logger()
