from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from collector.logger import get_logger
from collector.models import Property


logger = get_logger("validator")


class PropertyValidator:
    """Validate Property objects for completeness and data quality."""

    def validate(
        self,
        property: Property
    ) -> dict[str, Any]:
        """
        Validate a complete property object.

        Returns:
            Dictionary containing:
            - valid status
            - errors list
            - warnings list
        """

        try:
            errors: list[str] = []
            warnings: list[str] = []

            errors.extend(
                self.validate_required_fields(property)
            )

            errors.extend(
                self.validate_numeric_fields(property)
            )

            errors.extend(
                self.validate_text_fields(property)
            )

            errors.extend(
                self.validate_location(property)
            )

            errors.extend(
                self.validate_url(property)
            )

            warnings.extend(
                self.validate_duplicates(property)
            )

            valid = not errors

            logger.info(
                "Validation completed for property %s with status %s",
                property.house_id or "unknown",
                "VALID" if valid else "INVALID",
            )

            return {
                "valid": valid,
                "errors": errors,
                "warnings": warnings,
            }

        except Exception as exc:
            logger.exception(
                "Unexpected validation error: %s",
                exc
            )

            return {
                "valid": False,
                "errors": [
                    "Validation failed due to unexpected error"
                ],
                "warnings": [],
            }

    def validate_required_fields(
        self,
        property: Property
    ) -> list[str]:
        """Validate mandatory property fields."""

        errors: list[str] = []

        required_fields = {
            "house_id": property.house_id,
            "city": property.city,
            "area": property.area,
            "property_type": property.property_type,
            "house_price": property.house_price,
        }

        for field, value in required_fields.items():

            if value in (None, ""):
                errors.append(
                    f"{field} is required"
                )

        return errors

    def validate_numeric_fields(
        self,
        property: Property
    ) -> list[str]:
        """Validate numeric property attributes."""

        errors: list[str] = []

        numeric_rules = {
            "area_sqft": (
                property.area_sqft,
                lambda x: x > 0,
                "area_sqft must be greater than 0",
            ),

            "bedrooms": (
                property.bedrooms,
                lambda x: x >= 0,
                "bedrooms cannot be negative",
            ),

            "bathrooms": (
                property.bathrooms,
                lambda x: x >= 0,
                "bathrooms cannot be negative",
            ),

            "floors": (
                property.floors,
                lambda x: x >= 0,
                "floors cannot be negative",
            ),

            "age": (
                property.age,
                lambda x: x >= 0,
                "age cannot be negative",
            ),

            "road_width": (
                property.road_width,
                lambda x: x >= 0,
                "road_width cannot be negative",
            ),

            "distance_city": (
                property.distance_city,
                lambda x: x >= 0,
                "distance_city cannot be negative",
            ),

            "house_price": (
                property.house_price,
                lambda x: x > 0,
                "house_price must be greater than 0",
            ),
        }

        for _, (value, rule, message) in numeric_rules.items():

            if value is not None and not rule(value):
                errors.append(message)

        return errors

    def validate_text_fields(
        self,
        property: Property
    ) -> list[str]:
        """Validate text based fields."""

        errors: list[str] = []

        text_fields = {
            "city": property.city,
            "area": property.area,
            "property_type": property.property_type,
            "garage": property.garage,
            "furnished": property.furnished,
        }

        for field, value in text_fields.items():

            if value is None:
                continue

            if not isinstance(value, str):

                errors.append(
                    f"{field} must be text"
                )

                continue

            if not value.strip():

                errors.append(
                    f"{field} cannot be empty"
                )

        return errors

    def validate_location(
        self,
        property: Property
    ) -> list[str]:
        """Validate latitude and longitude."""

        errors: list[str] = []

        if property.latitude is not None:

            if not -90 <= property.latitude <= 90:
                errors.append(
                    "latitude must be between -90 and 90"
                )

        if property.longitude is not None:

            if not -180 <= property.longitude <= 180:
                errors.append(
                    "longitude must be between -180 and 180"
                )

        return errors

    def validate_url(
        self,
        property: Property
    ) -> list[str]:
        """Validate property listing URL."""

        errors: list[str] = []

        if property.listing_url:

            url = property.listing_url.strip()

            if not url.startswith(
                ("http://", "https://")
            ):
                errors.append(
                    "listing_url must start with http:// or https://"
                )

        return errors

    def validate_duplicates(
        self,
        property: Property
    ) -> list[str]:
        """Return possible duplicate warnings."""

        warnings: list[str] = []

        if (
            property.house_id
            and property.listing_url
        ):
            warnings.append(
                "Possible duplicate property record"
            )

        return warnings

    def is_valid(
        self,
        property: Property
    ) -> bool:
        """Return validation status only."""

        return self.validate(property)["valid"]

    def get_validation_summary(
        self,
        property: Property
    ) -> str:
        """Return readable validation report."""

        result = self.validate(property)

        output = [
            "Property Validation Result",
            "--------------------------",
            (
                "Status: VALID"
                if result["valid"]
                else "Status: INVALID"
            ),
        ]

        if result["errors"]:

            output.append("")
            output.append("Errors:")

            output.extend(
                f"- {error}"
                for error in result["errors"]
            )

        if result["warnings"]:

            output.append("")
            output.append("Warnings:")

            output.extend(
                f"- {warning}"
                for warning in result["warnings"]
            )

        return "\n".join(output)


if __name__ == "__main__":

    validator = PropertyValidator()

    sample_property = Property(
        house_id="H1001",
        city="Nawabshah",
        area="Model Town",
        property_type="House",
        house_price=15000000,
        area_sqft=2400,
        bedrooms=3,
        bathrooms=2,
        floors=2,
        age=5,
        road_width=30,
        distance_city=5,
        garage="Yes",
        furnished="Yes",
        listing_url="https://example.com/property/1001",
        latitude=26.24,
        longitude=68.35,
    )

    result = validator.validate(
        sample_property
    )

    print("==============================================")
    print("Validator Module Loaded Successfully")
    print("==============================================")

    print("Validation Status:")

    print(
        "VALID"
        if result["valid"]
        else "INVALID"
    )

    print("Errors:")
    print(result["errors"])

    print("Warnings:")
    print(result["warnings"])

    print("==============================================")