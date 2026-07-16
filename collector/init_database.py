"""
collector/init_database.py
Initialization script for the House Price Prediction Pipeline.
Creates all required directories, the SQLite database, tables, and indexes.
"""
from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from collector.config import CONFIG
from collector.database import DatabaseManager
from collector.logger import get_logger

logger = get_logger("init_database")


def initialize() -> None:
    """Run the full initialization sequence."""

    # 1. Ensure all project directories exist
    CONFIG.create_directories()
    logger.info("Directories verified.")

    # 2. Initialize database
    with DatabaseManager() as db:
        db.create_tables()

    # 3. Print banner
    print("=" * 40)
    print("  House Price Prediction Pipeline")
    print("=" * 40)
    print("  Database created successfully")
    print(f"  Database Path  : {CONFIG.database_path.resolve()}")
    print("  Tables Created : properties")
    print("  Indexes Created: city, area, house_price")
    print("  Ready for Data Import")
    print("=" * 40)

    logger.info("Pipeline initialization complete.")


if __name__ == "__main__":
    initialize()
