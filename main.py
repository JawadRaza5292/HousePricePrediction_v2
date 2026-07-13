from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from collector.api import app as fastapi_app
from collector.database import DatabaseManager
from collector.exporter import PropertyExporter
from collector.importer import PropertyImporter
from collector.logger import get_logger
from collector.reporter import PropertyReporter
from collector.service import PropertyService

logger = get_logger("main")

APP_NAME = "HousePricePrediction_v2"
APP_VERSION = "1.0.0"


def initialize_application() -> dict[str, Any]:
    """Initialize database, service, and supporting components for the app."""
    try:
        database_manager = DatabaseManager()
        database_manager.connect()
        database_manager.create_tables()

        service = PropertyService()
        service.get_all_properties()

        reporter = PropertyReporter()
        reporter.get_total_properties()

        exporter = PropertyExporter()
        exporter.export_dir.exists()

        importer = PropertyImporter()
        importer.database_manager.connect()

        logger.info("Application initialized successfully")
        return {
            "database": "READY",
            "service": "READY",
            "api": "READY",
            "reporter": "READY",
            "exporter": "READY",
            "importer": "READY",
        }
    except Exception as exc:  # pragma: no cover - defensive logging
        logger.exception("Application initialization failed: %s", exc)
        return {
            "database": "FAILED",
            "service": "FAILED",
            "api": "FAILED",
            "reporter": "FAILED",
            "exporter": "FAILED",
            "importer": "FAILED",
        }


def shutdown_application() -> None:
    """Close database resources and log shutdown."""
    try:
        database_manager = DatabaseManager()
        database_manager.close()
        logger.info("Application shutdown complete")
    except Exception as exc:  # pragma: no cover - defensive logging
        logger.exception("Application shutdown failed: %s", exc)


if __name__ == "__main__":
    status = initialize_application()

    print("==============================================")
    print(f"{APP_NAME} Started Successfully")
    print("==============================================")
    print("Version:")
    print(APP_VERSION)
    print("\nComponents:")
    print("Database:")
    print(status["database"])
    print("\nService Layer:")
    print(status["service"])
    print("\nAPI:")
    print(status["api"])
    print("\nReporter:")
    print(status["reporter"])
    print("\nExporter:")
    print(status["exporter"])
    print("\nImporter:")
    print(status["importer"])
    print("==============================================")

    shutdown_application()
