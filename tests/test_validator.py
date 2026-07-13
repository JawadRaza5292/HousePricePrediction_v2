from __future__ import annotations

from collector.models import Property
from collector.validator import PropertyValidator


def test_valid_property() -> None:
    validator = PropertyValidator()
    property_obj = Property(
        house_id="V001",
        city="Karachi",
        area="Model Town",
        property_type="House",
        house_price=5000000,
        area_sqft=2400,
        bedrooms=3,
        bathrooms=2,
        floors=2,
        age=5,
        road_width=30,
        distance_city=8,
        garage="Yes",
        furnished="Yes",
        listing_url="https://example.com/property",
        latitude=24.86,
        longitude=67.01,
    )

    result = validator.validate(property_obj)
    assert result["valid"] is True
    assert result["errors"] == []


def test_invalid_property() -> None:
    validator = PropertyValidator()
    property_obj = Property(
        house_id="",
        city="",
        area="",
        property_type="",
        house_price=-1,
    )

    result = validator.validate(property_obj)
    assert result["valid"] is False
    assert len(result["errors"]) > 0
