import enum
from sqlalchemy import Column, Integer, String, ForeignKey, Enum, Text
from geoalchemy2 import Geometry
from app.models.base import Base

class POICategory(enum.Enum):
    NATURE = "Nature"
    ARCHITECTURE = "Architecture"
    CULTURE = "Culture"
    ENTERTAINMENT = "Entertainment"
    FOOD = "Food"

class POIStatus(enum.Enum):
    VISITED = "visited"
    PLANNED = "planned"
    IGNORED = "ignored"

class PointsOfInterest(Base):
    __tablename__ = "points_of_interest"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    country_id = Column(Integer, ForeignKey("countries.id", ondelete="CASCADE"), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(Enum(POICategory), nullable=False)
    points_value = Column(Integer, nullable=False, default=10) # Сколько очков дает посещение
    location = Column(Geometry('POINT', srid=4326), nullable=False)

class UserPOIStatus(Base):
    __tablename__ = "user_poi_status"

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    poi_id = Column(Integer, ForeignKey("points_of_interest.id", ondelete="CASCADE"), primary_key=True)
    status = Column(Enum(POIStatus), nullable=False)