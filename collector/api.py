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
    """Request model for updating property."""


app = FastAPI(
    title="House Price Prediction API",
    description="API for property data management",
    version="1.0"
)


service = PropertyService()


@app.get("/")
def read_root() -> dict[str, str]:
    return {
        "message": "House Price Prediction API is running"
    }


@app.get(
    "/properties",
    response_model=list[PropertyResponse]
)
def get_properties() -> list[PropertyResponse]:

    try:

        properties = service.get_all_properties()

        return [
            property_to_response(property_obj)
            for property_obj in properties
        ]

    except Exception as exc:

        logger.exception(
            "Failed to list properties: %s",
            exc
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to fetch properties"
        )


@app.get(
    "/properties/{property_id}",
    response_model=PropertyResponse
)
def get_property(property_id: int) -> PropertyResponse:

    try:

        property_obj = service.get_property(
            property_id
        )

        if property_obj is None:

            raise HTTPException(
                status_code=404,
                detail="Property not found"
            )

        return property_to_response(
            property_obj
        )

    except HTTPException:

        raise

    except Exception as exc:

        logger.exception(
            "Failed fetching property: %s",
            exc
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to fetch property"
        )


@app.post(
    "/properties",
    response_model=PropertyResponse,
    status_code=status.HTTP_201_CREATED
)
def create_property(
    payload: PropertyCreateRequest
) -> PropertyResponse:

    try:

        property_obj = Property(
            **payload.model_dump()
        )

        created = service.create_property(
            property_obj
        )

        if created is None:

            raise HTTPException(
                status_code=400,
                detail="Creation failed"
            )

        return property_to_response(
            created
        )

    except HTTPException:

        raise

    except Exception as exc:

        logger.exception(
            "Create failed: %s",
            exc
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to create property"
        )


@app.put(
    "/properties/{property_id}",
    response_model=PropertyResponse
)
def update_property(
    property_id: int,
    payload: PropertyUpdateRequest
):

    try:

        property_obj = Property(
            id=property_id,
            **payload.model_dump()
        )


        updated = service.update_property(
            property_obj
        )


        if updated is None:

            raise HTTPException(
                status_code=404,
                detail="Property not found"
            )


        return property_to_response(
            updated
        )


    except HTTPException:

        raise


    except Exception as exc:

        logger.exception(
            "Update failed: %s",
            exc
        )


        raise HTTPException(
            status_code=500,
            detail="Unable to update property"
        )



@app.delete(
    "/properties/{property_id}"
)
def delete_property(
    property_id:int
) -> dict[str,Any]:

    try:

        deleted = service.delete_property(
            property_id
        )


        if not deleted:

            raise HTTPException(
                status_code=404,
                detail="Property not found"
            )


        return {
            "deleted": True,
            "property_id": property_id
        }


    except HTTPException:

        raise


    except Exception as exc:

        logger.exception(
            "Delete failed: %s",
            exc
        )


        raise HTTPException(
            status_code=500,
            detail="Unable to delete property"
        )



@app.get("/statistics")
def get_statistics():

    return service.get_statistics()



@app.get("/search")
def search_properties(
    city: Optional[str]=None,
    area: Optional[str]=None,
    property_type: Optional[str]=None,
    min_price: Optional[float]=None,
    max_price: Optional[float]=None
):

    try:

        properties = service.search_properties(
            city=city,
            area=area,
            property_type=property_type,
            min_price=min_price,
            max_price=max_price
        )


        return [
            property_to_response(item)
            for item in properties
        ]


    except Exception as exc:

        logger.exception(
            "Search failed: %s",
            exc
        )

        raise HTTPException(
            status_code=500,
            detail="Search failed"
        )



def property_to_response(
    property_obj: Property
) -> PropertyResponse:
    """
    Convert database Property object safely.
    Handles NULL database values.
    """

    data = property_obj.to_dict()


    string_fields = [

        "house_id",
        "source",
        "listing_url",
        "collection_date",
        "city",
        "area",
        "garage",
        "furnished",
        "solar_system",
        "electricity_backup",
        "nearby_school",
        "nearby_hospital",
        "nearby_market",
        "property_type",
        "description",
        "created_at",
        "updated_at"

    ]


    for field in string_fields:

        if data.get(field) is None:

            data[field] = ""



    number_fields = [

        "area_sqft",
        "bedrooms",
        "bathrooms",
        "floors",
        "age",
        "road_width",
        "distance_city",
        "house_price"

    ]


    for field in number_fields:

        if data.get(field) is None:

            data[field] = 0



    return PropertyResponse(
        **data
    )



if __name__ == "__main__":

    print(
        "=============================================="
    )

    print(
        "API Module Loaded Successfully"
    )

    print(
        "=============================================="
    )

    print(
        "FastAPI Application:"
    )

    print(
        "SUCCESS"
    )


    print("\nAvailable Routes:")

    print("/")
    print("GET /properties")
    print("GET /properties/{id}")
    print("POST /properties")
    print("PUT /properties/{id}")
    print("DELETE /properties/{id}")
    print("GET /statistics")
    print("GET /search")


    print(
        "=============================================="
    )