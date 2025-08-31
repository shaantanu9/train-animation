#!/usr/bin/env python3
"""
Logging Configuration for Train Scraper

Comprehensive logging setup with file and console handlers.
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional
from .config import get_config


def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = None,
    console_level: str = "INFO",
    max_bytes: int = 10 * 1024 * 1024,  # 10MB
    backup_count: int = 5
) -> logging.Logger:
    """
    Setup comprehensive logging configuration

    Args:
        level: Logging level for file handler
        log_file: Path to log file (optional)
        console_level: Logging level for console handler
        max_bytes: Maximum size of log file before rotation
        backup_count: Number of backup log files to keep

    Returns:
        Root logger instance
    """

    # Get configuration
    config = get_config()

    # Create logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, level.upper()))

    # Remove existing handlers to avoid duplicates
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    # Create formatters
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - [%(threadName)s] - %(message)s'
    )

    console_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )

    # File handler with rotation
    if log_file is None:
        log_file = config.data.log_file

    # Ensure log directory exists
    log_path = config.get_full_path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    file_handler = logging.handlers.RotatingFileHandler(
        str(log_path),
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_handler.setLevel(getattr(logging, level.upper()))
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, console_level.upper()))
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # Log initial setup
    logger.info("=" * 60)
    logger.info("Train Scraper Logging Initialized")
    logger.info(f"Log Level: {level}")
    logger.info(f"Log File: {log_path}")
    logger.info(f"Console Level: {console_level}")
    logger.info("=" * 60)

    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance with the specified name

    Args:
        name: Logger name (usually __name__)

    Returns:
        Logger instance
    """
    return logging.getLogger(name)


class ProgressLogger:
    """Specialized logger for progress tracking"""

    def __init__(self, total_items: int, logger_name: str = "progress"):
        self.total = total_items
        self.current = 0
        self.logger = get_logger(logger_name)

    def update(self, increment: int = 1, message: str = ""):
        """Update progress counter"""
        self.current += increment
        progress_percent = (self.current / self.total) * 100

        log_message = f"Progress: {self.current}/{self.total} ({progress_percent:.1f}%)"
        if message:
            log_message += f" - {message}"

        self.logger.info(log_message)

    def reset(self):
        """Reset progress counter"""
        self.current = 0
        self.logger.info("Progress reset")

    def complete(self, message: str = "Processing completed"):
        """Mark progress as complete"""
        self.logger.info(f"{message} - Total: {self.total}, Processed: {self.current}")


class TrainScraperLogger:
    """Specialized logger for train scraping operations"""

    def __init__(self):
        self.logger = get_logger("train_scraper")

    def log_train_start(self, train_no: str, date: str):
        """Log start of train processing"""
        self.logger.info(f"🚂 Starting processing for train {train_no} on {date}")

    def log_train_success(self, train_no: str, processing_time: float):
        """Log successful train processing"""
        self.logger.info(f"✅ Train {train_no} processed successfully in {processing_time:.2f}s")
    def log_train_error(self, train_no: str, error: str):
        """Log train processing error"""
        self.logger.error(f"❌ Error processing train {train_no}: {error}")

    def log_batch_start(self, batch_number: int, batch_size: int):
        """Log start of batch processing"""
        self.logger.info(f"📦 Starting batch {batch_number} with {batch_size} trains")

    def log_batch_complete(self, batch_number: int, success_count: int, error_count: int):
        """Log completion of batch processing"""
        self.logger.info(f"✅ Batch {batch_number} completed - Success: {success_count}, Errors: {error_count}")

    def log_request_attempt(self, train_no: str, attempt: int, max_retries: int):
        """Log HTTP request attempt"""
        self.logger.debug(f"🔄 Train {train_no} - Attempt {attempt}/{max_retries}")

    def log_proxy_change(self, proxy: str):
        """Log proxy change"""
        self.logger.debug(f"🔀 Switched to proxy: {proxy or 'Direct'}")

    def log_user_agent_change(self, user_agent: str):
        """Log user agent change"""
        self.logger.debug(f"🎭 Switched user agent: {user_agent[:50]}...")

    def log_rate_limit(self, delay: float):
        """Log rate limiting delay"""
        self.logger.debug(f"⏱️  Rate limiting: {delay:.2f}s")

    def log_checkpoint_saved(self, checkpoint_file: str):
        """Log checkpoint save"""
        self.logger.info(f"💾 Checkpoint saved to {checkpoint_file}")

    def log_checkpoint_loaded(self, checkpoint_file: str):
        """Log checkpoint load"""
        self.logger.info(f"📂 Checkpoint loaded from {checkpoint_file}")


# Global logger instances
scraper_logger = TrainScraperLogger()

def get_scraper_logger() -> TrainScraperLogger:
    """Get global scraper logger instance"""
    return scraper_logger
