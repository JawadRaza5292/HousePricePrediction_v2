from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from collector.cleaner import PropertyCleaner
from collector.database import DatabaseManager
from collector.logger import get_logger
from collector.models import Property
from collector.reporter import PropertyReporter
from collector.validator import PropertyValidator

logger = get_logger("service")


class PropertyService:
    """Provide business logic for creating, retrieving, updating, and searching properties."""

    def __init__(self) -> None:
        """Initialize the service with database, cleaner, validator, and reporter components."""
        self.database_manager = DatabaseManager()
        self.cleaner = PropertyCleaner()
        self.validator = PropertyValidator()
        self.reporter = PropertyReporter()

    def create_property(self, property: Property) -> Optional[Property]:
        """Clean, validate, and insert a new property into the database."""
        try:
            cleaned_property = self.cleaner.clean(property)
            validation_result = self.validator.validate(cleaned_property)
            if not validation_result["valid"]:
                logger.warning(
                    "Property creation failed validation: %s",
                    validation_result["errors"],
                )
                return None
            return self.database_manager.insert_property(cleaned_property)
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Property creation failed: %s", exc)
            return None

    def get_property(self, property_id: int) -> Optional[Property]:
        """Retrieve a property by its database identifier."""
        try:
            return self.database_manager.get_property_by_id(property_id)
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Failed to fetch property %s: %s", property_id, exc)
            return None

    def get_all_properties(self) -> list[Property]:
        """Return all properties from the database."""
        try:
            return self.database_manager.get_all_properties()
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Failed to fetch all properties: %s", exc)
            return []

    def update_property(self, property: Property) -> Optional[Property]:
        """Clean, validate, and update an existing property record."""
        try:
            if property.id is None:
                logger.warning("Cannot update property without an id")
                return None

            cleaned_property = self.cleaner.clean(property)
            validation_result = self.validator.validate(cleaned_property)
            if not validation_result["valid"]:
                logger.warning(
                    "Property update failed validation: %s",
                    validation_result["errors"],
                )
                return None

            existing_property = self.database_manager.get_property_by_id(property.id)
            if existing_property is None:
                logger.warning("Property with id %s does not exist", property.id)
                return None

            return self.database_manager.update_property(cleaned_property)
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Property update failed: %s", exc)
            return None

    def delete_property(self, property_id: int) -> bool:
        """Delete a property record by id."""
        try:
            return self.database_manager.delete_property(property_id)
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Property deletion failed for id %s: %s", property_id, exc)
            return False

    def search_properties(
        self,
        city: Optional[str] = None,
        area: Optional[str] = None,
        property_type: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
    ) -> list[Property]:
        """Search properties using the database layer with optional filters."""
        try:
            if city is not None:
                return self.database_manager.search_by_city(city)
            if area is not None:
                return self.database_manager.search_by_area(area)
            if property_type is not None:
                return self.database_manager.search_by_property_type(property_type)
            if min_price is not None and max_price is not None:
                return self.database_manager.search_by_price_range(min_price, max_price)
            return self.database_manager.get_all_properties()
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Property search failed: %s", exc)
            return []

    def get_statistics(self) -> dict[str, Any]:
        """Return complete property statistics from the reporting layer."""
        try:
            return self.reporter.generate_summary_report()
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Statistics generation failed: %s", exc)
            return {}


if __name__ == "__main__":
    service = PropertyService()

    print("==============================================")
    print("Service Module Loaded Successfully")
    print("==============================================")
    print("Database Connection:")
    try:
        service.database_manager.connect()
        print("SUCCESS")
    except Exception as exc:  # pragma: no cover - defensive logging
        logger.exception("Database connection check failed: %s", exc)
        print("FAILED")

    print("\nService Operations:")
    print("Create Property:")
    sample_property = Property(
        house_id="S1001",
        city="Karachi",
        area="Model Town",
        property_type="House",
        house_price=5000000,
    )
    created_property = service.create_property(sample_property)
    print("SUCCESS" if created_property is not None else "FAILED")

    print("\nGet Properties:")
    properties = service.get_all_properties()
    print("SUCCESS" if isinstance(properties, list) else "FAILED")

    print("\nStatistics:")
    print(service.get_statistics())
    print("==============================================")
