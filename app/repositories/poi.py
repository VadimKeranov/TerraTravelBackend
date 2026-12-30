import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, update, func
from app.models.poi import PointsOfInterest
from app.models.country import Country
from app.schemas.poi import POICreate
from app.core.exceptions import GeometryValidationError, NotFoundError

class POIRepository:


    async def get_poi_by_id(self, db: AsyncSession, poi_id: int):
        stmt = select(
            PointsOfInterest.id,
            PointsOfInterest.name,
            PointsOfInterest.country_id,
            PointsOfInterest.description,
            PointsOfInterest.category,
            PointsOfInterest.points_value,
            func.ST_AsGeoJSON(PointsOfInterest.location).label("location")
        ).where(PointsOfInterest.id == poi_id)

        result = await db.execute(stmt)
        row = result.first()

        if not row:
            return None

        return {
            "id": row.id,
            "name": row.name,
            "country_id": row.country_id,
            "description": row.description,
            "category": row.category.value,  # Достаем значение из Enum
            "points_value": row.points_value,
            "location": self._parse_location(row.location)
        }


    async def get_all_pois(self, db: AsyncSession):
        stmt = select(
            PointsOfInterest.id,
            PointsOfInterest.name,
            PointsOfInterest.country_id,
            PointsOfInterest.description,
            PointsOfInterest.category,
            PointsOfInterest.points_value,
            func.ST_AsGeoJSON(PointsOfInterest.location).label("location")
        )
        result = await db.execute(stmt)
        rows = result.all()
        return [
            {
                "id": row.id,
                "name": row.name,
                "country_id": row.country_id,
                "description": row.description,
                "category": row.category.value,
                "points_value": row.points_value,
                "location": self._parse_location(row.location)
            }
            for row in rows
        ]

    async def create_poi(self, db: AsyncSession, data: dict) -> dict:
        country_id = data["country_id"]
        location = data["location"]  # ожидается {"type": "Point", "coordinates": [lng, lat]}

        if not location or location.get("type") != "Point":
            raise GeometryValidationError("Location must be a GeoJSON Point")

        coords = location.get("coordinates")
        if not isinstance(coords, (list, tuple)) or len(coords) != 2:
            raise GeometryValidationError("Point coordinates must be [lng, lat]")

        lng, lat = coords
        if not (-180 <= lng <= 180 and -90 <= lat <= 90):
            raise GeometryValidationError("Coordinates are out of WGS84 bounds")

        country_geom = func.coalesce(Country.detailed_geometry, Country.geometry)
        poi_geom = func.ST_SetSRID(
            func.ST_GeomFromGeoJSON(json.dumps({"type": "Point", "coordinates": [lng, lat]})),
            4326,
        )

        stmt = (
            select(
                Country.id,
                country_geom.isnot(None).label("has_geom"),
                func.ST_Covers(country_geom, poi_geom).label("is_inside"),
            )
            .where(Country.id == country_id)
        )
        row = (await db.execute(stmt)).first()

        if row is None:
            raise NotFoundError(f"Country with id={country_id} not found")
        if not row.has_geom:
            raise GeometryValidationError(f"Country id={country_id} has no geometry")
        if not bool(row.is_inside):
            raise GeometryValidationError("POI location is outside the selected country boundaries")

        poi = PointsOfInterest(
            name=data["name"],
            country_id=country_id,
            description=data.get("description"),
            category=data["category"],
            points_value=data.get("points_value", 10),
            location=poi_geom,
        )
        db.add(poi)
        await db.commit()
        await db.refresh(poi)

        return await self.get_poi_by_id(db, poi.id)

    @staticmethod
    def _parse_location(raw_location: str | None) -> dict | None:
        if not raw_location:
            return None
        return json.loads(raw_location)


    async def update_poi(self, db: AsyncSession, poi_id: int, update_data: dict):
        if not update_data:
            return await self.get_poi_by_id(db, poi_id)

        if "location" in update_data and update_data["location"]:
            location_str = json.dumps(update_data["location"])
            update_data["location"] = func.ST_SetSRID(func.ST_GeomFromGeoJSON(location_str), 4326)

        # Добавляем .returning(PointsOfInterest.id)
        stmt = (
            update(PointsOfInterest)
            .where(PointsOfInterest.id == poi_id)
            .values(**update_data)
            .returning(PointsOfInterest.id)
        )

        result = await db.execute(stmt)
        # Получаем ID, если строка была обновлена, иначе None
        updated_id = result.scalar_one_or_none()
        await db.commit()

        if updated_id:
            return await self.get_poi_by_id(db, updated_id)

        return None

    async def delete_poi(self, db: AsyncSession, poi_id: int) -> bool:
        # Добавляем .returning(PointsOfInterest.id)
        stmt = (
            delete(PointsOfInterest)
            .where(PointsOfInterest.id == poi_id)
            .returning(PointsOfInterest.id)
        )

        result = await db.execute(stmt)
        # Если ID вернулся, значит точка была удалена
        deleted_id = result.scalar_one_or_none()
        await db.commit()

        return deleted_id is not None


poi_repo = POIRepository()