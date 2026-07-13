from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from collector.logger import get_logger
from collector.models import Property
from collector.service import PropertyService

logger = get_logger("api")


class PropertyCreateRequest(BaseModel):
    """Request model for creating a property."""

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


class PropertyResponse(BaseModel):
    """Response model for property data."""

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
    created_at: str = ""
    updated_at: str = ""


class PropertyUpdateRequest(PropertyCreateRequest):
    """Request model for updating a property."""


app = FastAPI(
    title="House Price Prediction API",
    description="API for property data management",
    version="1.0",
)

service = PropertyService()


@app.get("/")
def read_root() -> dict[str, str]:
    """Return a basic health message for the API."""
    return {"message": "House Price Prediction API is running"}


@app.get("/properties", response_model=list[PropertyResponse])
def get_properties() -> list[PropertyResponse]:
    """Return all properties from the database."""
    try:
        properties = service.get_all_properties()
        return [property_to_response(property_obj) for property_obj in properties]
    except Exception as exc:  # pragma: no cover - defensive logging
        logger.exception("Failed to list properties: %s", exc)
        raise HTTPException(status_code=500, detail="Unable to fetch properties") from exc


@app.get("/properties/{property_id}", response_model=PropertyResponse)
def get_property(property_id: int) -> PropertyResponse:
    """Return a single property by its database identifier."""
    try:
        property_obj = service.get_property(property_id)
        if property_obj is None:
            raise HTTPException(status_code=404, detail="Property not found")
        return property_to_response(property_obj)
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover - defensive logging
        logger.exception("Failed to fetch property %s: %s", property_id, exc)
        raise HTTPException(status_code=500, detail="Unable to fetch property") from exc


@app.post("/properties", response_model=PropertyResponse, status_code=status.HTTP_201_CREATED)
def create_property(payload: PropertyCreateRequest) -> PropertyResponse:
    """Create a new property record from a request payload."""
    try:
        property_obj = Property(**payload.model_dump())
        created_property = service.create_property(property_obj)
        if created_property is None:
            raise HTTPException(status_code=400, detail="Property creation failed")
        return property_to_response(created_property)
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover - defensive logging
        logger.exception("Failed to create property: %s", exc)
        raise HTTPException(status_code=500, detail="Unable to create property") from exc


@app.put("/properties/{property_id}", response_model=PropertyResponse)
def update_property(property_id: int, payload: PropertyUpdateRequest) -> PropertyResponse:
    """Update an existing property record."""
    try:
        property_obj = Property(id=property_id, **payload.model_dump())
        updated_property = service.update_property(property_obj)
        if updated_property is None:
            raise HTTPException(status_code=404, detail="Property not found")
        return property_to_response(updated_property)
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover - defensive logging
        logger.exception("Failed to update property %s: %s", property_id, exc)
        raise HTTPException(status_code=500, detail="Unable to update property") from exc


@app.delete("/properties/{property_id}")
def delete_property(property_id: int) -> dict[str, Any]:
    """Delete a property record by its identifier."""
    try:
        deleted = service.delete_property(property_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Property not found")
        return {"deleted": True, "property_id": property_id}
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover - defensive logging
        logger.exception("Failed to delete property %s: %s", property_id, exc)
        raise HTTPException(status_code=500, detail="Unable to delete property") from exc


@app.get("/statistics")
def get_statistics() -> dict[str, Any]:
    """Return reporting statistics for all properties."""
    try:
        return service.get_statistics()
    except Exception as exc:  # pragma: no cover - defensive logging
        logger.exception("Failed to fetch statistics: %s", exc)
        raise HTTPException(status_code=500, detail="Unable to fetch statistics") from exc


@app.get("/search")
def search_properties(
    city: Optional[str] = Query(default=None),
    area: Optional[str] = Query(default=None),
    property_type: Optional[str] = Query(default=None),
    min_price: Optional[float] = Query(default=None),
    max_price: Optional[float] = Query(default=None),
) -> list[PropertyResponse]:
    """Search properties with optional filters."""
    try:
        properties = service.search_properties(
            city=city,
            area=area,
            property_type=property_type,
            min_price=min_price,
            max_price=max_price,
        )
        return [property_to_response(property_obj) for property_obj in properties]
    except Exception as exc:  # pragma: no cover - defensive logging
        logger.exception("Failed to search properties: %s", exc)
        raise HTTPException(status_code=500, detail="Unable to search properties") from exc


def property_to_response(property_obj: Property) -> PropertyResponse:
    """Convert a Property dataclass to a response model."""
    return PropertyResponse(**property_obj.to_dict())


if __name__ == "__main__":
    print("==============================================")
    print("API Module Loaded Successfully")
    print("==============================================")
    print("FastAPI Application:")
    print("SUCCESS")
    print("\nAvailable Routes:")
    print("/")
    print("GET /properties")
    print("GET /properties/{id}")
    print("POST /properties")
    print("PUT /properties/{id}")
    print("DELETE /properties/{id}")
    print("GET /statistics")
    print("GET /search")
    print("==============================================")
