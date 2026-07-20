"""
collector/validator.py
PropertyValidator for the House Price Prediction Pipeline.
Validates Property objects before database insertion.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Tuple

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from collector.logger import get_logger
from collector.models import Property

logger = get_logger("validator")

_REQUIRED_FIELDS = [
    "house_id", "city", "area", "property_type",
    "house_price", "area_sqft",
]

_YES_NO_FIELDS = [
    "garage", "furnished", "solar_system",
    "electricity_backup", "nearby_school",
    "nearby_hospital", "nearby_market",
]

_YES_VALUES = {"yes", "y", "true", "1"}
_NO_VALUES  = {"no",  "n", "false", "0"}
_VALID_YES_NO = _YES_VALUES | _NO_VALUES


class ValidationResult:
    """Holds the outcome of a single property validation."""

    __slots__ = ("is_valid", "errors", "warnings")

    def __init__(self) -> None:
        self.is_valid: bool = True
        self.errors:   List[str] = []
        self.warnings: List[str] = []

    def add_error(self, msg: str) -> None:
        self.errors.append(msg)
        self.is_valid = False

    def add_warning(self, msg: str) -> None:
        self.warnings.append(msg)


class PropertyValidator:
    """Validates Property objects for the data pipeline."""

    def __init__(self) -> None:
        self._seen_urls: set[str] = set()
        self._seen_ids:  set[str] = set()

    # ------------------------------------------------------------------
    # Individual validators
    # ------------------------------------------------------------------
    def validate_required_fields(
        self, prop: Property, result: ValidationResult
    ) -> None:
        """Ensure all required fields are non-empty."""
        for field in _REQUIRED_FIELDS:
            value = getattr(prop, field, None)
            if value is None or str(value).strip() == "" or value == 0 and field == "house_price":
                result.add_error(f"Required field missing or empty: '{field}'")

    def validate_numeric_fields(
        self, prop: Property, result: ValidationResult
    ) -> None:
        """Validate numeric constraints."""
        if prop.house_price <= 0:
            result.add_error(f"house_price must be positive, got {prop.house_price}")
        if prop.area_sqft <= 0:
            result.add_error(f"area_sqft must be positive, got {prop.area_sqft}")
        if prop.bedrooms < 0:
            result.add_error(f"bedrooms must be >= 0, got {prop.bedrooms}")
        if prop.bathrooms < 0:
            result.add_error(f"bathrooms must be >= 0, got {prop.bathrooms}")
        if prop.floors < 0:
            result.add_error(f"floors must be >= 0, got {prop.floors}")
        if prop.road_width < 0:
            result.add_error(f"road_width must be >= 0, got {prop.road_width}")
        if prop.age < 0:
            result.add_warning(f"age is negative ({prop.age}), expected >= 0")

    def validate_coordinates(
        self, prop: Property, result: ValidationResult
    ) -> None:
        """Validate latitude and longitude when provided."""
        if prop.latitude is not None:
            if not (-90.0 <= prop.latitude <= 90.0):
                result.add_error(f"latitude out of range: {prop.latitude}")
        if prop.longitude is not None:
            if not (-180.0 <= prop.longitude <= 180.0):
                result.add_error(f"longitude out of range: {prop.longitude}")

    def validate_yes_no_fields(
        self, prop: Property, result: ValidationResult
    ) -> None:
        """Ensure yes/no fields contain normalizable values."""
        for field in _YES_NO_FIELDS:
            value = str(getattr(prop, field, "") or "").strip().lower()
            if value and value not in _VALID_YES_NO:
                result.add_warning(
                    f"Field '{field}' has unexpected value '{value}'; "
                    "expected Yes/No."
                )

    def _check_duplicates(
        self, prop: Property, result: ValidationResult
    ) -> None:
        """Flag duplicate listing_url or house_id within this session."""
        if prop.listing_url and prop.listing_url in self._seen_urls:
            result.add_error(f"Duplicate listing_url: '{prop.listing_url}'")
        if prop.house_id and prop.house_id in self._seen_ids:
            result.add_error(f"Duplicate house_id: '{prop.house_id}'")

    def _register(self, prop: Property) -> None:
        """Register identifiers after a successful validation."""
        if prop.listing_url:
            self._seen_urls.add(prop.listing_url)
        if prop.house_id:
            self._seen_ids.add(prop.house_id)

    # ------------------------------------------------------------------
    # Main entry point
    # ------------------------------------------------------------------
    def validate_property(
        self, prop: Property
    ) -> Tuple[bool, List[str], List[str]]:
        """
        Run all validations on a Property object.

        Returns:
            Tuple of (is_valid, errors, warnings).
        """
        result = ValidationResult()
        self.validate_required_fields(prop, result)
        self.validate_numeric_fields(prop, result)
        self.validate_coordinates(prop, result)
        self.validate_yes_no_fields(prop, result)
        self._check_duplicates(prop, result)

        if result.is_valid:
            self._register(prop)

        if not result.is_valid:
            logger.warning(
                "Validation failed for %s: %s", prop.house_id, result.errors
            )
        return result.is_valid, result.errors, result.warnings

    def validate(self, property_obj: Property) -> dict:
        """Compatibility wrapper — returns {valid, errors, warnings} dict."""
        is_valid, errors, warnings = self.validate_property(property_obj)
        return {"valid": is_valid, "errors": errors, "warnings": warnings}

    # ------------------------------------------------------------------
    # Normalizer (utility)
    # ------------------------------------------------------------------
    @staticmethod
    def normalize_yes_no(value: str) -> str:
        """Normalize a yes/no-like string to 'Yes' or 'No'."""
        normalized = str(value).strip().lower()
        if normalized in _YES_VALUES:
            return "Yes"
        if normalized in _NO_VALUES:
            return "No"
        return value  # return as-is if unrecognized


# ======================================================================
# Self-test
# ======================================================================
if __name__ == "__main__":
    from collector.models import Property

    validator = PropertyValidator()

    good = Property(
        house_id="H001",
        source="Zameen",
        listing_url="https://zameen.com/1",
        collection_date="2026-07-13",
        city="Nawabshah",
        area="Model Town",
        area_sqft=2400.0,
        bedrooms=4,
        bathrooms=3,
        floors=2,
        garage="Yes",
        age=5,
        furnished="Yes",
        solar_system="No",
        electricity_backup="Yes",
        road_width=40.0,
        distance_city=2.5,
        nearby_school="Yes",
        nearby_hospital="No",
        nearby_market="Yes",
        property_type="House",
        house_price=15_000_000.0,
        latitude=26.24,
        longitude=68.41,
    )

    is_valid, errors, warnings = validator.validate_property(good)
    print("=" * 50)
    print("PropertyValidator Self-Test")
    print("=" * 50)
    print(f"Valid   : {is_valid}")
    print(f"Errors  : {errors}")
    print(f"Warnings: {warnings}")
    print("=" * 50)
    print("Validator module loaded successfully.")
