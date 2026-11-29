from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.core.database import get_db
from app.services.user_poi import user_poi_service
from app.schemas.user_poi import UserStatsResponse, UserPOIDetail
from app.core.dependencies import get_current_user # Исправь путь, если функция лежит в другом модуле
from app.models.user import User

router = APIRouter()

@router.get("/me/stats", response_model=UserStatsResponse)
async def get_my_stats(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    stats = await user_poi_service.get_user_stats(db, current_user.id)
    return stats

@router.get("/me/pois", response_model=List[UserPOIDetail])
async def get_my_pois(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    pois = await user_poi_service.get_user_pois(db, current_user.id)
    return pois