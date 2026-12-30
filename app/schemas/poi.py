from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.poi import POICategory, POIStatus


class GeoJSONPoint(BaseModel):
    type: Literal["Point"] = "Point"
    coordinates: tuple[float, float] = Field(..., description="[longitude, latitude]")

    @field_validator("coordinates")
    @classmethod
    def validate_coords(cls, value: tuple[float, float]) -> tuple[float, float]:
        lng, lat = value
        if not (-180.0 <= lng <= 180.0 and -90.0 <= lat <= 90.0):
            raise ValueError("Coordinates must be within [-180, 180] lng and [-90, 90] lat")
        return value


class POICreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    country_id: int
    description: Optional[str] = None
    category: POICategory
    points_value: int = Field(default=10, ge=0, le=10000)
    location: GeoJSONPoint


class PoiUpdateDTO(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    category: Optional[POICategory] = None
    status: Optional[POIStatus] = None
    points_value: Optional[int] = Field(default=None, ge=0, le=10000)
    location: Optional[GeoJSONPoint] = None


class POIResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    country_id: int
    description: Optional[str] = None
    category: POICategory
    points_value: int
    location: Optional[dict] = None