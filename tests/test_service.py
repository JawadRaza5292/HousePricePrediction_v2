from __future__ import annotations

from collector.models import Property
from collector.service import PropertyService


def test_create_property_service() -> None:
    service = PropertyService()
    property_obj = Property(
        house_id="S001",
        city="Karachi",
        area="Model Town",
        property_type="House",
        house_price=5000000,
        area_sqft=2400,
        bedrooms=3,
        bathrooms=2,
        floors=2,
    )

    created = service.create_property(property_obj)
    assert created is None or created.house_id == "S001"


def test_get_all_properties_service() -> None:
    service = PropertyService()
    properties = service.get_all_properties()
    assert isinstance(properties, list)
