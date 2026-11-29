from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from app.models.poi import POICategory

class POICreate(BaseModel):
    name: str
    country_id: int
    description: Optional[str] = None
    category: POICategory
    points_value: int = 10
    location: Dict[str, Any] = Field(..., description="GeoJSON Point, e.g. {'type': 'Point', 'coordinates': [lng, lat]}")

class PoiUpdateDTO(BaseModel):
    name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = None

class POIResponse(POICreate):
    id: int

    class Config:
        from_attributes = True