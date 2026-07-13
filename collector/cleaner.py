from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from collector.logger import get_logger
from collector.models import Property
from collector.validator import PropertyValidator


logger = get_logger("cleaner")


class PropertyCleaner:
    """Clean and normalize property data before validation and storage."""

    def __init__(self) -> None:
        """Initialize cleaner with validator."""
        self.validator = PropertyValidator()

    def clean(self, property: Property) -> Property:
        """
        Clean property fields and return a new Property object.

        Args:
            property: Raw Property object.

        Returns:
            Cleaned Property object.
        """

        try:
            cleaned_data: dict[str, Any] = property.to_dict()

            cleaned_data["house_id"] = self.clean_text(
                property.house_id
            )

            cleaned_data["source"] = self.clean_text(
                property.source
            )

            cleaned_data["listing_url"] = self.clean_text(
                property.listing_url
            )

            cleaned_data["collection_date"] = self.clean_text(
                property.collection_date
            )

            cleaned_data["city"] = self.clean_city(
                property.city
            )

            cleaned_data["area"] = self.clean_text(
                property.area
            )

            cleaned_data["area_sqft"] = self.clean_numeric(
                property.area_sqft
            )

            cleaned_data["bedrooms"] = self.clean_numeric(
                property.bedrooms
            )

            cleaned_data["bathrooms"] = self.clean_numeric(
                property.bathrooms
            )

            cleaned_data["floors"] = self.clean_numeric(
                property.floors
            )

            cleaned_data["garage"] = self.clean_text(
                property.garage
            )

            cleaned_data["age"] = self.clean_numeric(
                property.age
            )

            cleaned_data["furnished"] = self.clean_text(
                property.furnished
            )

            cleaned_data["solar_system"] = self.clean_text(
                property.solar_system
            )

            cleaned_data["electricity_backup"] = self.clean_text(
                property.electricity_backup
            )

            cleaned_data["road_width"] = self.clean_numeric(
                property.road_width
            )

            cleaned_data["distance_city"] = self.clean_numeric(
                property.distance_city
            )

            cleaned_data["nearby_school"] = self.clean_text(
                property.nearby_school
            )

            cleaned_data["nearby_hospital"] = self.clean_text(
                property.nearby_hospital
            )

            cleaned_data["nearby_market"] = self.clean_text(
                property.nearby_market
            )

            cleaned_data["property_type"] = self.clean_property_type(
                property.property_type
            )

            cleaned_data["house_price"] = self.clean_price(
                property.house_price
            )

            cleaned_data["latitude"] = self.clean_numeric(
                property.latitude
            )

            cleaned_data["longitude"] = self.clean_numeric(
                property.longitude
            )

            cleaned_data["description"] = self.clean_text(
                property.description
            )

            cleaned_property = Property.from_dict(
                cleaned_data
            )

            logger.info(
                "Property cleaned successfully for house_id %s",
                cleaned_property.house_id,
            )

            return cleaned_property

        except Exception as exc:

            logger.exception(
                "Failed to clean property: %s",
                exc
            )

            return property

    def clean_text(
        self,
        value: str | None
    ) -> str | None:
        """
        Remove extra spaces from text.

        Returns:
            Cleaned text or None.
        """

        try:

            if value is None:
                return None

            cleaned = self.remove_duplicate_spaces(
                str(value).strip()
            )

            return cleaned if cleaned else None

        except Exception as exc:

            logger.warning(
                "Text cleaning failed: %s",
                exc
            )

            return None

    def clean_numeric(
        self,
        value: object
    ) -> int | float | None:
        """
        Convert values into numeric format.
        """

        try:

            if value is None:
                return None

            if isinstance(value, (int, float)):
                return value

            cleaned = str(value)
            cleaned = cleaned.replace(",", "")

            match = re.search(
                r"[-+]?\d+(?:\.\d+)?",
                cleaned
            )

            if not match:
                return None

            number = match.group()

            if "." in number:
                return float(number)

            return int(number)

        except Exception as exc:

            logger.warning(
                "Numeric cleaning failed: %s",
                exc
            )

            return None

    def clean_price(
        self,
        price: object
    ) -> float | None:
        """
        Convert property price into float.
        """

        try:

            if price is None:
                return None

            if isinstance(price, (int, float)):
                return float(price)

            value = str(price).upper()

            replacements = [
                "PKR",
                "RS",
                "₹",
                "$",
                ",",
            ]

            for item in replacements:
                value = value.replace(
                    item,
                    "",
                )

            value = value.strip()

            match = re.search(
                r"[-+]?\d+(?:\.\d+)?",
                value
            )

            if match:
                return float(match.group())

            return None

        except Exception as exc:

            logger.warning(
                "Price cleaning failed: %s",
                exc
            )

            return None

    def clean_city(
        self,
        value: str | None
    ) -> str | None:
        """
        Normalize city name.
        """

        cleaned = self.clean_text(value)

        if cleaned:
            return cleaned.title()

        return None

    def clean_property_type(
        self,
        value: str | None
    ) -> str | None:
        """
        Normalize property type.
        """

        cleaned = self.clean_text(value)

        if not cleaned:
            return None

        mapping = {
            "house": "House",
            "apartment": "Apartment",
            "villa": "Villa",
            "flat": "Flat",
            "plot": "Plot",
        }

        return mapping.get(
            cleaned.lower(),
            cleaned.title()
        )

    def remove_duplicate_spaces(
        self,
        text: str
    ) -> str:
        """
        Replace multiple spaces with single space.
        """

        return re.sub(
            r"\s+",
            " ",
            text
        )

    def validate_cleaned_property(
        self,
        property: Property
    ) -> bool:
        """
        Validate cleaned property.
        """

        try:

            return self.validator.is_valid(
                property
            )

        except Exception as exc:

            logger.warning(
                "Validation failed: %s",
                exc
            )

            return False


if __name__ == "__main__":

    cleaner = PropertyCleaner()

    dirty_property = Property(
        house_id=" H1001 ",
        city="  karachi  ",
        area="  Model   Town  ",
        property_type=" house ",
        house_price="PKR 5,000,000",
        area_sqft="2500 sqft",
        bedrooms="3",
        bathrooms="2",
        floors="2",
        age="5 years",
        garage=" Yes ",
        furnished=" Yes ",
        latitude="24.86",
        longitude="67.01",
        description=" Beautiful   house   near market ",
    )

    cleaned_property = cleaner.clean(
        dirty_property
    )

    print("==============================================")
    print("Cleaner Module Loaded Successfully")
    print("==============================================")

    print("Before Cleaning:")
    print(dirty_property)

    print("\nAfter Cleaning:")
    print(cleaned_property)

    print("\nValidation:")

    print(
        cleaner.validate_cleaned_property(
            cleaned_property
        )
    )

    print("==============================================")