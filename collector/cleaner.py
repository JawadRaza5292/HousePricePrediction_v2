from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from collector.logger import get_logger
from collector.models import Property
from collector.validator import PropertyValidator

logger = get_logger("cleaner")


class PropertyCleaner:
    """Clean and normalize property data for downstream validation and storage."""

    def __init__(self) -> None:
        """Initialize the cleaner with a validator instance."""
        self.validator = PropertyValidator()

    def clean(self, property: Property) -> Property:
        """Clean a Property object and return a new cleaned Property object."""
        try:
            cleaned_data: dict[str, Any] = property.to_dict()

            cleaned_data["house_id"] = self.clean_text(property.house_id)
            cleaned_data["source"] = self.clean_text(property.source)
            cleaned_data["listing_url"] = self.clean_text(property.listing_url)
            cleaned_data["collection_date"] = self.clean_text(property.collection_date)
            cleaned_data["city"] = self.clean_city(property.city)
            cleaned_data["area"] = self.clean_text(property.area)
            cleaned_data["area_sqft"] = self.clean_numeric(property.area_sqft, 0.0)
            cleaned_data["bedrooms"] = self.clean_numeric(property.bedrooms, 0)
            cleaned_data["bathrooms"] = self.clean_numeric(property.bathrooms, 0)
            cleaned_data["floors"] = self.clean_numeric(property.floors, 0)
            cleaned_data["garage"] = self.clean_text(property.garage)
            cleaned_data["age"] = self.clean_numeric(property.age, 0)
            cleaned_data["furnished"] = self.clean_text(property.furnished)
            cleaned_data["solar_system"] = self.clean_text(property.solar_system)
            cleaned_data["electricity_backup"] = self.clean_text(
                property.electricity_backup
            )
            cleaned_data["road_width"] = self.clean_numeric(property.road_width, 0.0)
            cleaned_data["distance_city"] = self.clean_numeric(
                property.distance_city, 0.0
            )
            cleaned_data["nearby_school"] = self.clean_text(property.nearby_school)
            cleaned_data["nearby_hospital"] = self.clean_text(property.nearby_hospital)
            cleaned_data["nearby_market"] = self.clean_text(property.nearby_market)
            cleaned_data["property_type"] = self.clean_property_type(property.property_type)
            cleaned_data["house_price"] = self.clean_price(property.house_price)
            cleaned_data["latitude"] = self.clean_numeric(property.latitude, None)
            cleaned_data["longitude"] = self.clean_numeric(property.longitude, None)
            cleaned_data["description"] = self.clean_text(property.description)

            cleaned_property = Property.from_dict(cleaned_data)
            logger.info("Property cleaned successfully for house_id %s", cleaned_property.house_id)
            return cleaned_property
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Failed to clean property: %s", exc)
            return property

    def clean_text(self, value: str | None) -> str | None:
        """Clean text by trimming whitespace and collapsing repeated spaces."""
        try:
            if value is None:
                return None
            if not isinstance(value, str):
                value = str(value)
            cleaned = self.remove_duplicate_spaces(value.strip())
            return cleaned or None
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.warning("Failed to clean text value %r: %s", value, exc)
            return None

    def clean_numeric(self, value: object, default: Any = None) -> Any:
        """Convert a value into an integer or float where feasible."""
        try:
            if value is None:
                return default
            if isinstance(value, (int, float)):
                return value
            if isinstance(value, str):
                cleaned = value.strip().replace(",", "")
                match = re.search(r"[-+]?\d+(?:\.\d+)?", cleaned)
                if match:
                    numeric_value = match.group(0)
                    if "." in numeric_value:
                        return float(numeric_value)
                    return int(numeric_value)
            return default
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.warning("Failed to clean numeric value %r: %s", value, exc)
            return default

    def clean_price(self, price: object) -> float | None:
        """Clean and normalize a property price value."""
        try:
            if price is None:
                return None
            if isinstance(price, (int, float)):
                return float(price)
            if isinstance(price, str):
                cleaned = price.strip().upper()
                cleaned = cleaned.replace("PKR", "")
                cleaned = cleaned.replace("RS", "")
                cleaned = cleaned.replace("₹", "")
                cleaned = cleaned.replace("$", "")
                cleaned = cleaned.replace(",", "")
                cleaned = re.sub(r"\s+", "", cleaned)
                match = re.search(r"[-+]?\d+(?:\.\d+)?", cleaned)
                if match:
                    return float(match.group(0))
            return None
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.warning("Failed to clean price value %r: %s", price, exc)
            return None

    def clean_city(self, value: str | None) -> str | None:
        """Normalize a city name into a title-cased string."""
        cleaned = self.clean_text(value)
        if not cleaned:
            return None
        return cleaned.title()

    def clean_property_type(self, value: str | None) -> str | None:
        """Normalize a property type to a supported value."""
        cleaned = self.clean_text(value)
        if not cleaned:
            return None

        normalized = cleaned.lower()
        mapping = {
            "house": "House",
            "apartment": "Apartment",
            "villa": "Villa",
            "flat": "Flat",
            "plot": "Plot",
        }

        return mapping.get(normalized, cleaned.title())

    def remove_duplicate_spaces(self, text: str) -> str:
        """Collapse repeated whitespace characters into single spaces."""
        return re.sub(r"\s+", " ", text)

    def validate_cleaned_property(self, property: Property) -> bool:
        """Validate a cleaned property object using the validator module."""
        try:
            return self.validator.is_valid(property)
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.warning("Validation check failed: %s", exc)
            return False


if __name__ == "__main__":
    cleaner = PropertyCleaner()
    dirty_property = Property(
        house_id=" H1001 ",
        city="  karachi  ",
        area="  Model   Town  ",
        property_type=" house ",
        house_price="PKR 5,000,000",
        description=" Beautiful   house   near market ",
    )

    cleaned_property = cleaner.clean(dirty_property)

    print("==============================================")
    print("Cleaner Module Loaded Successfully")
    print("==============================================")
    print("Before Cleaning:")
    print(dirty_property)
    print("\nAfter Cleaning:")
    print(cleaned_property)
    print("\nValidation:")
    print(cleaner.validate_cleaned_property(cleaned_property))
    print("==============================================")
