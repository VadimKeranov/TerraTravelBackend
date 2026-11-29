import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert
from app.models.poi import UserPOIStatus, PointsOfInterest, POIStatus

class UserPOIRepository:

    async def upsert_status(self, db: AsyncSession, user_id: int, poi_id: int, status: POIStatus):
        stmt = insert(UserPOIStatus).values(
            user_id=user_id,
            poi_id=poi_id,
            status=status
        )

        stmt = stmt.on_conflict_do_update(
            index_elements=['user_id', 'poi_id'],
            set_={'status': stmt.excluded.status}
        )

        await db.execute(stmt)
        await db.commit()
        return True


    async def get_user_stats(self, db: AsyncSession, user_id: int):
        stmt = select(
            func.count(UserPOIStatus.poi_id).filter(UserPOIStatus.status == POIStatus.VISITED).label("visited_pois"),
            func.count(UserPOIStatus.poi_id).filter(UserPOIStatus.status == POIStatus.PLANNED).label("planned_pois"),
            func.count(func.distinct(PointsOfInterest.country_id)).filter(
                UserPOIStatus.status == POIStatus.VISITED).label("visited_countries")
        ).select_from(UserPOIStatus).outerjoin(
            PointsOfInterest, UserPOIStatus.poi_id == PointsOfInterest.id
        ).where(UserPOIStatus.user_id == user_id)

        result = await db.execute(stmt)
        row = result.first()

        return {
            "visited_pois": row.visited_pois or 0,
            "planned_pois": row.planned_pois or 0,
            "visited_countries": row.visited_countries or 0
        }


    async def get_user_pois(self, db: AsyncSession, user_id: int):
        stmt = select(
            PointsOfInterest.id,
            PointsOfInterest.name,
            PointsOfInterest.category,
            UserPOIStatus.status,
            func.ST_AsGeoJSON(PointsOfInterest.location).label("location")
        ).join(
            UserPOIStatus, PointsOfInterest.id == UserPOIStatus.poi_id
        ).where(UserPOIStatus.user_id == user_id)

        result = await db.execute(stmt)
        rows = result.all()

        return [
            {
                "id": row.id,
                "name": row.name,
                "category": row.category.value,
                "status": row.status.value,
                "location": json.loads(row.location)
            }
            for row in rows
        ]


user_poi_repo = UserPOIRepository()