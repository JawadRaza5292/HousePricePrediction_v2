from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional


@dataclass
class Property:
    """
    Represents a real estate property record for the data pipeline.
    """

    id: Optional[int] = None
    house_id: str = ""
    source: str = ""
    listing_url: str = ""
    collection_date: str = ""
    city: str = ""
    area: str = ""
    area_sqft: float = 0.0
    bedrooms: int = 0
    bathrooms: int = 0
    floors: int = 0
    garage: str = ""
    age: int = 0
    furnished: str = ""
    solar_system: str = ""
    electricity_backup: str = ""
    road_width: float = 0.0
    distance_city: float = 0.0
    nearby_school: str = ""
    nearby_hospital: str = ""
    nearby_market: str = ""
    property_type: str = ""
    house_price: float = 0.0
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    description: str = ""

    created_at: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    updated_at: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

    def to_dict(self) -> dict[str, Any]:
        """
        Convert the Property object into a dictionary.
        """
        return {
            "id": self.id,
            "house_id": self.house_id,
            "source": self.source,
            "listing_url": self.listing_url,
            "collection_date": self.collection_date,
            "city": self.city,
            "area": self.area,
            "area_sqft": self.area_sqft,
            "bedrooms": self.bedrooms,
            "bathrooms": self.bathrooms,
            "floors": self.floors,
            "garage": self.garage,
            "age": self.age,
            "furnished": self.furnished,
            "solar_system": self.solar_system,
            "electricity_backup": self.electricity_backup,
            "road_width": self.road_width,
            "distance_city": self.distance_city,
            "nearby_school": self.nearby_school,
            "nearby_hospital": self.nearby_hospital,
            "nearby_market": self.nearby_market,
            "property_type": self.property_type,
            "house_price": self.house_price,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "description": self.description,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Property":
        """
        Create a Property object from a dictionary.
        """
        return cls(
            id=data.get("id"),
            house_id=data.get("house_id", ""),
            source=data.get("source", ""),
            listing_url=data.get("listing_url", ""),
            collection_date=data.get("collection_date", ""),
            city=data.get("city", ""),
            area=data.get("area", ""),
            area_sqft=round(float(data.get("area_sqft", 0.0) or 0.0), 2),
            bedrooms=int(data.get("bedrooms", 0) or 0),
            bathrooms=int(data.get("bathrooms", 0) or 0),
            floors=int(data.get("floors", 0) or 0),
            garage=data.get("garage", ""),
            age=int(data.get("age", 0) or 0),
            furnished=data.get("furnished", ""),
            solar_system=data.get("solar_system", ""),
            electricity_backup=data.get("electricity_backup", ""),
            road_width=round(float(data.get("road_width", 0.0) or 0.0), 2),
            distance_city=round(float(data.get("distance_city", 0.0) or 0.0), 2),
            nearby_school=data.get("nearby_school", ""),
            nearby_hospital=data.get("nearby_hospital", ""),
            nearby_market=data.get("nearby_market", ""),
            property_type=data.get("property_type", ""),
            house_price=round(float(data.get("house_price", 0.0) or 0.0), 2),
            latitude=data.get("latitude"),
            longitude=data.get("longitude"),
            description=data.get("description", ""),
            created_at=data.get(
                "created_at",
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
            updated_at=data.get(
                "updated_at",
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )

    def __str__(self) -> str:
        """
        Return a readable string representation of the Property object.
        """
        return (
            f"Property("
            f"House_ID={self.house_id}, "
            f"City={self.city}, "
            f"Area={self.area}, "
            f"Price={self.house_price}"
            f")"
        )

    def __repr__(self) -> str:
        """
        Return the official string representation of the Property object.
        """
        return self.__str__()


if __name__ == "__main__":
    sample_property = Property(
        house_id="H001",
        source="Zameen",
        listing_url="https://www.zameen.com/sample",
        collection_date="2026-07-13",
        city="Nawabshah",
        area="Model Town",
        area_sqft=2400,
        bedrooms=4,
        bathrooms=4,
        floors=2,
        garage="Yes",
        age=5,
        furnished="Yes",
        solar_system="Yes",
        electricity_backup="Yes",
        road_width=40,
        distance_city=2.5,
        nearby_school="Yes",
        nearby_hospital="Yes",
        nearby_market="Yes",
        property_type="House",
        house_price=15000000,
        latitude=26.2442,
        longitude=68.4100,
        description="Sample property for testing."
    )

    print("\n==============================================")
    print(" Property Model Loaded Successfully")
    print("==============================================")
    print(sample_property)
    print("==============================================")