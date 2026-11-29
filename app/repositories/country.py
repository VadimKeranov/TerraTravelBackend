import json
from abc import update_abstractmethods

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, update
from app.models.country import Country
from app.schemas.country import CountryProperties, CountryFeature

class CountryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def get_all_countries(self):
        query = select(
            Country.id,
            Country.name,
            Country.iso2,
            Country.iso3,
            func.ST_AsGeoJSON(Country.buffered_geometry).label("geojson")
        )

        countries = (await self.db.execute(query)).all()

        features = []
        for row in countries:
            if not row.geojson:
                continue

            geometry_dict = json.loads(row.geojson)

            properties = CountryProperties(
                id=row.id,
                name=row.name,
                iso2=row.iso2,
                iso3=row.iso3
            )

            feature = CountryFeature(
                properties=properties,
                geometry=geometry_dict
            )
            features.append(feature)

        return features


    async def get_country_by_id(self, country_id: int):
        query = select(Country.id, Country.name, Country.iso2, Country.iso3).where(Country.id == country_id)
        result = await self.db.execute(query)
        return result.first()


    async def update_country(self, country_id: int, data: dict):
        if not data:
            return await self.get_country_by_id(country_id)

        update_values = {}

        if "name" in data: update_values["name"] = data["name"]
        if "iso2" in data: update_values["iso2"] = data["iso2"]
        if "iso3" in data: update_values["iso3"] = data["iso3"]

        if "geometry" in data and data["geometry"]:
            geometry_str = json.dumps(data["geometry"])
            update_values["geometry"] = func.ST_Multi(
                func.ST_CollectionExtract(
                    func.ST_MakeValid(
                        func.ST_SetSRID(func.ST_GeomFromGeoJSON(geometry_str), 4326)
                    ),
                    3
                )
            )

        if "detailed_geometry" in data and data["detailed_geometry"]:
            detailed_geometry_str = json.dumps(data["detailed_geometry"])
            # Жестко оборачиваем в ST_Multi и задаем SRID, без агрессивного "лечения"
            update_values["detailed_geometry"] = func.ST_Multi(
                func.ST_SetSRID(func.ST_GeomFromGeoJSON(detailed_geometry_str), 4326)
            )

        stmt = update(Country).where(Country.id == country_id).values(**update_values)
        await self.db.execute(stmt)
        await self.db.commit()

        return await self.get_country_by_id(country_id)


    async def get_raw_country_raw(self, country_id: int):
        query = select(
            Country.id,
            Country.name,
            func.ST_AsGeoJSON(Country.geometry).label('geometry')
        ).where(Country.id == country_id)

        result = await self.db.execute(query)
        row = result.first()

        if row and row.geometry:
            return {
                "type": "Feature",
                "properties": {"id": row.id, "name": row.name},
                "geometry": json.loads(row.geometry)
            }
        return None


    async def get_all_raw_countries(self):
        query = select(
            Country.id,
            Country.name,
            func.ST_AsGeoJSON(Country.geometry).label('geometry')
        )
        result = await self.db.execute(query)

        features = []
        for row in result:
            if row.geometry:
                features.append({
                    "type": "Feature",
                    "properties": {"id": row.id, "name": row.name},
                    "geometry": json.loads(row.geometry)
                })
        return {"type": "FeatureCollection", "features": features}

    async def get_raw_detailed_country(self, country_id: int):
        # Используем coalesce, чтобы если детальной нет, загрузилась обычная в редактор
        geom_col = func.coalesce(Country.detailed_geometry, Country.geometry)
        query = select(
            Country.id,
            Country.name,
            func.ST_AsGeoJSON(geom_col).label('geometry')
        ).where(Country.id == country_id)

        result = await self.db.execute(query)
        row = result.first()

        if row and row.geometry:
            return {
                "type": "Feature",
                "properties": {"id": row.id, "name": row.name},
                "geometry": json.loads(row.geometry)
            }
        return None

    async def get_all_raw_detailed_countries(self):
        geom_col = func.coalesce(Country.detailed_geometry, Country.geometry)
        query = select(
            Country.id,
            Country.name,
            func.ST_AsGeoJSON(geom_col).label('geometry')
        )
        result = await self.db.execute(query)

        features = []
        for row in result:
            if row.geometry:
                features.append({
                    "type": "Feature",
                    "properties": {"id": row.id, "name": row.name},
                    "geometry": json.loads(row.geometry)
                })
        return {"type": "FeatureCollection", "features": features}
