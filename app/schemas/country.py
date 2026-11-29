from pydantic import BaseModel
from typing import Any, Dict, List, Optional


class CountryProperties(BaseModel):
    id: int
    name: str
    iso2: str
    iso3: str

class CountryFeature(BaseModel):
    type: str = "Feature"
    properties: CountryProperties
    geometry: Dict[str, Any]

class CountryFeatureCollection(BaseModel):
    type: str = "FeatureCollection"
    features: List[CountryFeature]

class CountryUpdate(BaseModel):
    name: Optional[str] = None
    iso2: Optional[str] = None
    iso3: Optional[str] = None
    geometry: Optional[Dict[str, Any]] = None
    detailed_geometry: Optional[dict] = None