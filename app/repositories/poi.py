import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, update, func
from app.models.poi import PointsOfInterest
from app.models.country import Country
from app.schemas.poi import POICreate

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
            "location": json.loads(row.location)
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
                "location": json.loads(row.location)
            }
            for row in rows
        ]


    async def create_poi(self, db: AsyncSession, poi_in: POICreate) -> PointsOfInterest:
        # Обращаемся к location через точку, как к атрибуту Pydantic-модели
        location_str = json.dumps(poi_in.location)
        geom = func.ST_SetSRID(func.ST_GeomFromGeoJSON(location_str), 4326)

        check_statement = select(
            func.ST_Intersects(Country.detailed_geometry, Country.geometry),
            geom
        ).where(Country.id == poi_in.country_id)

        result = await db.execute(check_statement)
        is_inside = result.scalar()

        if is_inside is None:
            raise ValueError("Country geometry does found in DB")

        if not is_inside:
            raise ValueError("POI location is outside the country geometry")

        new_poi = PointsOfInterest(
            name=poi_in.name,
            country_id=poi_in.country_id,
            description=poi_in.description,
            category=poi_in.category,
            points_value=poi_in.points_value,
            location=geom
        )

        db.add(new_poi)
        await db.commit()
        await db.refresh(new_poi)
        return new_poi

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