from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.user_poi import user_poi_repo
from app.models.poi import POIStatus

class UserPOIService:
    async def upsert_status(self, db: AsyncSession, user_id: int, poi_id: int, status: POIStatus):
        return await user_poi_repo.upsert_status(db, user_id, poi_id, status)

    async def get_user_stats(self, db: AsyncSession, user_id: int):
        return await user_poi_repo.get_user_stats(db, user_id)

    async def get_user_pois(self, db: AsyncSession, user_id: int):
        return await user_poi_repo.get_user_pois(db, user_id)

user_poi_service = UserPOIService()