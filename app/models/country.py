from sqlalchemy import Column, Integer, String
from geoalchemy2 import Geometry
from app.models.base import Base

class Country(Base):
    __tablename__ = "countries"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    iso2 = Column(String(2),unique=True, index=True, nullable=False)
    iso3 = Column(String(3),unique=True, index=True, nullable=False)
    geometry = Column(Geometry('MULTIPOLYGON', srid=4326), nullable=False)
    buffered_geometry = Column(Geometry("MULTIPOLYGON", srid=4326), nullable=True)
    detailed_geometry = Column(Geometry('MULTIPOLYGON', srid=4326), nullable=True)
