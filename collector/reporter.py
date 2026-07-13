from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from collector.database import DatabaseManager
from collector.logger import get_logger

logger = get_logger("reporter")


class PropertyReporter:
    """Generate summary statistics for stored property records."""

    def __init__(self) -> None:
        """Initialize the reporter with a database manager."""
        self.database_manager = DatabaseManager()

    def get_total_properties(self) -> int:
        """Return the total number of properties in the database."""
        try:
            return self.database_manager.count_properties()
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Failed to count properties: %s", exc)
            return 0

    def get_average_price(self) -> float:
        """Return the average house price across all properties."""
        try:
            properties = self.database_manager.get_all_properties()
            if not properties:
                return 0.0
            prices = [property_obj.house_price for property_obj in properties if property_obj.house_price]
            return round(sum(prices) / len(prices), 2) if prices else 0.0
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Failed to calculate average price: %s", exc)
            return 0.0

    def get_min_max_price(self) -> dict[str, float | None]:
        """Return the minimum and maximum house prices."""
        try:
            properties = self.database_manager.get_all_properties()
            prices = [property_obj.house_price for property_obj in properties if property_obj.house_price]
            if not prices:
                return {"min_price": 0.0, "max_price": 0.0}
            return {
                "min_price": round(min(prices), 2),
                "max_price": round(max(prices), 2),
            }
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Failed to determine price range: %s", exc)
            return {"min_price": 0.0, "max_price": 0.0}

    def get_city_statistics(self) -> dict[str, int]:
        """Return property counts grouped by city."""
        try:
            properties = self.database_manager.get_all_properties()
            stats: dict[str, int] = {}
            for property_obj in properties:
                city = property_obj.city or "Unknown"
                stats[city] = stats.get(city, 0) + 1
            return dict(sorted(stats.items()))
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Failed to calculate city statistics: %s", exc)
            return {}

    def get_property_type_statistics(self) -> dict[str, int]:
        """Return property counts grouped by property type."""
        try:
            properties = self.database_manager.get_all_properties()
            stats: dict[str, int] = {}
            for property_obj in properties:
                property_type = property_obj.property_type or "Unknown"
                stats[property_type] = stats.get(property_type, 0) + 1
            return dict(sorted(stats.items()))
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Failed to calculate property type statistics: %s", exc)
            return {}

    def get_price_statistics(self) -> dict[str, float | None]:
        """Return the minimum, maximum, and average property prices."""
        try:
            properties = self.database_manager.get_all_properties()
            prices = [property_obj.house_price for property_obj in properties if property_obj.house_price]
            if not prices:
                return {"min_price": 0.0, "max_price": 0.0, "average_price": 0.0}
            return {
                "min_price": round(min(prices), 2),
                "max_price": round(max(prices), 2),
                "average_price": round(sum(prices) / len(prices), 2),
            }
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Failed to calculate price statistics: %s", exc)
            return {"min_price": 0.0, "max_price": 0.0, "average_price": 0.0}

    def generate_summary_report(self) -> dict[str, Any]:
        """Return a structured summary report for the current database state."""
        try:
            return {
                "total_properties": self.get_total_properties(),
                "average_price": self.get_average_price(),
                "price_range": self.get_min_max_price(),
                "cities": self.get_city_statistics(),
                "property_types": self.get_property_type_statistics(),
            }
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Failed to generate summary report: %s", exc)
            return {
                "total_properties": 0,
                "average_price": 0.0,
                "price_range": {"min_price": 0.0, "max_price": 0.0},
                "cities": {},
                "property_types": {},
            }


if __name__ == "__main__":
    reporter = PropertyReporter()

    print("==============================================")
    print("Reporter Module Loaded Successfully")
    print("==============================================")
    print("Database Connection:")
    try:
        reporter.database_manager.connect()
        print("SUCCESS")
    except Exception as exc:  # pragma: no cover - defensive logging
        logger.exception("Database connection check failed: %s", exc)
        print("FAILED")

    print("\nProperty Statistics:")
    print("Total Properties:")
    print(reporter.get_total_properties())
    print("\nAverage Price:")
    print(reporter.get_average_price())
    print("\nCity Statistics:")
    print(reporter.get_city_statistics())
    print("\nProperty Type Statistics:")
    print(reporter.get_property_type_statistics())
    print("==============================================")
