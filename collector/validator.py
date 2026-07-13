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
    """Validate Property objects for completeness and basic data quality."""

    def validate(self, property: Property) -> dict[str, Any]:
        """Validate a complete property object and return structured results."""
        try:
            errors: list[str] = []
            warnings: list[str] = []

            errors.extend(self.validate_required_fields(property))
            errors.extend(self.validate_numeric_fields(property))
            errors.extend(self.validate_text_fields(property))
            errors.extend(self.validate_location(property))
            errors.extend(self.validate_url(property))
            warnings.extend(self.validate_duplicates(property))

            is_valid_result = not errors
            logger.info(
                "Validation completed for property %s with status %s",
                property.house_id or "unknown",
                "VALID" if is_valid_result else "INVALID",
            )

            return {
                "valid": is_valid_result,
                "errors": errors,
                "warnings": warnings,
            }
        except Exception as exc:  # pragma: no cover - defensive logging
            logger.exception("Unexpected error during property validation: %s", exc)
            return {
                "valid": False,
                "errors": ["Validation failed due to an unexpected error"],
                "warnings": [],
            }

    def validate_required_fields(self, property: Property) -> list[str]:
        """Validate required property fields for presence."""
        errors: list[str] = []
        required_fields = [
            ("house_id", property.house_id),
            ("city", property.city),
            ("area", property.area),
            ("property_type", property.property_type),
            ("house_price", property.house_price),
        ]

        for field_name, value in required_fields:
            if value in (None, ""):
                errors.append(f"{field_name} is required")

        if property.house_price is not None and property.house_price <= 0:
            errors.append("house_price must be greater than 0")

        return errors

    def validate_numeric_fields(self, property: Property) -> list[str]:
        """Validate numeric property fields against basic business rules."""
        errors: list[str] = []

        numeric_checks = [
            ("area_sqft", property.area_sqft, lambda value: value > 0),
            ("bedrooms", property.bedrooms, lambda value: value >= 0),
            ("bathrooms", property.bathrooms, lambda value: value >= 0),
            ("floors", property.floors, lambda value: value >= 0),
            ("age", property.age, lambda value: value >= 0),
            ("road_width", property.road_width, lambda value: value >= 0),
            ("distance_city", property.distance_city, lambda value: value >= 0),
            ("house_price", property.house_price, lambda value: value > 0),
        ]

        for field_name, value, validator in numeric_checks:
            if value is None:
                continue
            if not validator(value):
                if field_name == "area_sqft":
                    errors.append("area_sqft must be greater than 0")
                elif field_name in {"bedrooms", "bathrooms", "floors"}:
                    errors.append(f"{field_name} cannot be negative")
                elif field_name == "house_price":
                    errors.append("house_price must be greater than 0")
                elif field_name in {"age", "road_width", "distance_city"}:
                    errors.append(f"{field_name} cannot be negative")

        if property.latitude is not None and not (-90 <= property.latitude <= 90):
            errors.append("latitude must be between -90 and 90")

        if property.longitude is not None and not (-180 <= property.longitude <= 180):
            errors.append("longitude must be between -180 and 180")

        return errors

    def validate_text_fields(self, property: Property) -> list[str]:
        """Validate textual fields for blank or whitespace-only values."""
        errors: list[str] = []
        text_fields = [
            ("city", property.city),
            ("area", property.area),
            ("property_type", property.property_type),
            ("garage", property.garage),
            ("furnished", property.furnished),
        ]

        for field_name, value in text_fields:
            if value is None:
                continue
            if not isinstance(value, str):
                errors.append(f"{field_name} must be a string")
                continue
            if not value.strip():
                errors.append(f"{field_name} cannot be empty or whitespace")

        return errors

    def validate_location(self, property: Property) -> list[str]:
        """Validate latitude and longitude values."""
        errors: list[str] = []

        if property.latitude is not None and not (-90 <= property.latitude <= 90):
            errors.append("latitude must be between -90 and 90")

        if property.longitude is not None and not (-180 <= property.longitude <= 180):
            errors.append("longitude must be between -180 and 180")

        return errors

    def validate_url(self, property: Property) -> list[str]:
        """Validate the listing URL when provided."""
        errors: list[str] = []

        if property.listing_url:
            listing_url = property.listing_url.strip()
            if not listing_url.startswith(("http://", "https://")):
                errors.append("listing_url must start with http:// or https://")

        return errors

    def validate_duplicates(self, property: Property) -> list[str]:
        """Prepare duplicate detection warnings for known identifiers."""
        warnings: list[str] = []

        if property.house_id and property.listing_url:
            warnings.append("Possible duplicate property record")

        return warnings

    def is_valid(self, property: Property) -> bool:
        """Return True if the property passes validation."""
        return self.validate(property)["valid"]

    def get_validation_summary(self, property: Property) -> str:
        """Return a readable validation summary string."""
        result = self.validate(property)
        lines = [
            "Property Validation Result",
            "--------------------------",
            f"Status: {'VALID' if result['valid'] else 'INVALID'}",
        ]

        if result["errors"]:
            lines.append("")
            lines.append("Errors:")
            lines.extend(f"- {error}" for error in result["errors"])

        if result["warnings"]:
            lines.append("")
            lines.append("Warnings:")
            lines.extend(f"- {warning}" for warning in result["warnings"])

        return "\n".join(lines)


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

    result = validator.validate(sample_property)

    print("==============================================")
    print("Validator Module Loaded Successfully")
    print("==============================================")
    print("Validation Status:")
    print("VALID" if result["valid"] else "INVALID")
    print("Errors:")
    print(result["errors"])
    print("Warnings:")
    print(result["warnings"])
    print("==============================================")
