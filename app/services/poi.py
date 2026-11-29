from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.poi import poi_repo
from app.schemas.poi import POICreate, PoiUpdateDTO # Убедись, что импортировал POIUpdate

class POIService:
    async def create_poi(self, db: AsyncSession, poi_in: POICreate):
        return await poi_repo.create_poi(db, poi_in)

    async def update_poi(self, db: AsyncSession, poi_id: int, poi_in: PoiUpdateDTO):
        # exclude_unset=True гарантирует, что мы не перезапишем непереданные поля значениями None
        update_data = poi_in.model_dump(exclude_unset=True)
        return await poi_repo.update_poi(db, poi_id, update_data)

    async def delete_poi(self, db: AsyncSession, poi_id: int) -> bool:
        return await poi_repo.delete_poi(db, poi_id)

    async def get_poi(self, db: AsyncSession, poi_id: int):
        return await poi_repo.get_poi_by_id(db, poi_id)

    async def get_all_pois(self, db: AsyncSession):
        return await poi_repo.get_all_pois(db)

poi_service = POIService()