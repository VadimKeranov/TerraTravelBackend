from pydantic import BaseModel
from typing import Dict, Any, List
from app.models.poi import POIStatus, POICategory

class POIStatusUpdate(BaseModel):
    status: POIStatus

class UserStatsResponse(BaseModel):
    visited_pois: int
    planned_pois: int
    visited_countries: int

class UserPOIDetail(BaseModel):
    id: int
    name: str
    category: POICategory
    status: POIStatus
    location: Dict[str, Any]

    