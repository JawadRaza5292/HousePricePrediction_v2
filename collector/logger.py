from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from collector.config import CONFIG


def get_logger(name: str = "") -> logging.Logger:
    """
    Create and return a configured logger.

    Parameters:
        name (str): Module name.

    Returns:
        logging.Logger: Configured logger instance.
    """

    logger_name = (
        f"HousePricePrediction.{name}"
        if name
        else "HousePricePrediction"
    )

    logger = logging.getLogger(logger_name)

    # Prevent duplicate handlers
    if logger.handlers:
        return logger

    logger.setLevel(CONFIG.LOG_LEVEL)
    logger.propagate = False

    # Create logs directory if it does not exist
    CONFIG.logs_dir.mkdir(parents=True, exist_ok=True)

    # Log format
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # File handler
    file_handler = RotatingFileHandler(
        filename=CONFIG.log_file,
        maxBytes=5 * 1024 * 1024,  # 5 MB
        backupCount=5,
        encoding="utf-8",
    )

    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    # Console handler
    console_handler = logging.StreamHandler()

    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Add handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


if __name__ == "__main__":
    logger = get_logger("main")

    logger.info("Logger initialized successfully.")
    logger.warning("This is a sample warning message.")
    logger.error("This is a sample error message.")

    print("\n==============================================")
    print(" Logger Module Initialized Successfully")
    print("==============================================")
    print(f"Log File : {CONFIG.log_file.resolve()}")
    print("==============================================")