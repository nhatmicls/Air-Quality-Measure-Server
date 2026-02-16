"""
Logging Configuration with File Rotation and Retention

Features:
- Rotating file handlers (50MB max per file)
- 7-day retention (7 backup files)
- Separate logs for app, errors, and access
- Automatic cleanup of old logs
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional

from app.core.config import settings


def setup_logging(log_dir: Optional[Path] = None) -> None:
    """
    Configure application logging with file rotation and retention.

    Args:
        log_dir: Directory to store log files (default: from settings)

    Log Files:
        - app.log: All application logs (DEBUG/INFO)
        - error.log: Errors and exceptions only (ERROR/CRITICAL)
        - access.log: HTTP access logs (INFO)

    Rotation Policy:
        - Max file size: 50MB
        - Backup count: 7 files (approximately 7 days)
        - Old files automatically deleted
    """
    # Use provided log_dir or default from settings
    if log_dir is None:
        log_dir = Path(settings.LOG_DIR)

    # Create logs directory if it doesn't exist
    try:
        log_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        print(f"Failed to create log directory {log_dir}: {e}", file=sys.stderr)
        print("Falling back to console logging only", file=sys.stderr)
        _setup_console_logging_only()
        return

    # Log format
    log_format = settings.LOG_FORMAT
    date_format = "%Y-%m-%d %H:%M:%S"

    formatter = logging.Formatter(log_format, datefmt=date_format)

    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)  # Capture all levels, handlers will filter

    # Remove existing handlers to avoid duplicates
    root_logger.handlers.clear()

    # Console Handler (always active)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(settings.LOG_LEVEL)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    try:
        # App Log Handler (all logs)
        app_log_file = log_dir / "app.log"
        app_handler = logging.handlers.RotatingFileHandler(
            filename=str(app_log_file),
            maxBytes=settings.LOG_MAX_BYTES,
            backupCount=settings.LOG_BACKUP_COUNT,
            encoding="utf-8",
        )
        app_handler.setLevel(settings.LOG_LEVEL)
        app_handler.setFormatter(formatter)
        root_logger.addHandler(app_handler)

        # Error Log Handler (errors only)
        error_log_file = log_dir / "error.log"
        error_handler = logging.handlers.RotatingFileHandler(
            filename=str(error_log_file),
            maxBytes=settings.LOG_MAX_BYTES,
            backupCount=settings.LOG_BACKUP_COUNT,
            encoding="utf-8",
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(formatter)
        root_logger.addHandler(error_handler)

        # Access Log Handler (HTTP access logs)
        access_log_file = log_dir / "access.log"
        access_handler = logging.handlers.RotatingFileHandler(
            filename=str(access_log_file),
            maxBytes=settings.LOG_MAX_BYTES,
            backupCount=settings.LOG_BACKUP_COUNT,
            encoding="utf-8",
        )
        access_handler.setLevel(logging.INFO)
        access_handler.setFormatter(formatter)

        # Create access logger (separate from root)
        access_logger = logging.getLogger("access")
        access_logger.setLevel(logging.INFO)
        access_logger.addHandler(access_handler)
        access_logger.propagate = False  # Don't propagate to root logger

        logging.info(f"Logging initialized successfully")
        logging.info(f"Log directory: {log_dir}")
        logging.info(f"Log level: {settings.LOG_LEVEL}")
        logging.info(f"Max log file size: {settings.LOG_MAX_BYTES / (1024 * 1024):.1f} MB")
        logging.info(f"Log retention: {settings.LOG_BACKUP_COUNT} backup files")

    except Exception as e:
        print(f"Failed to setup file logging: {e}", file=sys.stderr)
        print("Using console logging only", file=sys.stderr)


def _setup_console_logging_only() -> None:
    """Fallback: Setup console logging only if file logging fails."""
    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s [%(name)s:%(lineno)d] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.handlers.clear()
    root_logger.addHandler(console_handler)


def get_access_logger() -> logging.Logger:
    """Get the access logger for HTTP request logging."""
    return logging.getLogger("access")
