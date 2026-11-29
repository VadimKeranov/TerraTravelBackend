from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user, RoleChecker
from app.models.user import User
from app.schemas.poi import POICreate, PoiUpdateDTO
from app.schemas.user_poi import POIStatusUpdate
from app.services.poi import poi_service
from app.services.user_poi import user_poi_service

router = APIRouter()

# Инициализируем проверку на админа
require_admin = RoleChecker(["admin"])


@router.get("")
async def get_all_pois(db: AsyncSession = Depends(get_db)):
    return await poi_service.get_all_pois(db)


@router.post("")
async def create_poi(
    poi_in: POICreate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin)  # ЗАЩИТА: Только админ
):
    try:
        new_poi = await poi_service.create_poi(db, poi_in)

        return {
            "id": new_poi.id,
            "name": new_poi.name,
            "country_id": new_poi.country_id,
            "description": new_poi.description,
            "category": new_poi.category.value,
            "points_value": new_poi.points_value,
            "location": poi_in.location
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{poi_id}")
async def get_poi(poi_id: int, db: AsyncSession = Depends(get_db)):
    poi = await poi_service.get_poi(db, poi_id)
    if not poi:
        raise HTTPException(status_code=404, detail="POI not found")
    return poi


@router.patch("/{poi_id}")
async def update_poi(
    poi_id: int,
    poi_in: PoiUpdateDTO,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin)  # ЗАЩИТА: Только админ
):
    updated_poi = await poi_service.update_poi(db, poi_id, poi_in)
    if not updated_poi:
        raise HTTPException(status_code=404, detail="POI not found")
    return updated_poi


@router.delete("/{poi_id}")
async def delete_poi(
    poi_id: int,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin)  # ЗАЩИТА: Только админ
):
    deleted = await poi_service.delete_poi(db, poi_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="POI not found")
    return {"message": "POI deleted successfully"}


@router.post("/{poi_id}/status")
async def update_poi_status(
    poi_id: int,
    status_data: POIStatusUpdate,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user)  # ЗАЩИТА: Любой авторизованный юзер
):
    try:
        await user_poi_service.upsert_status(db, _current_user.id, poi_id, status_data.status)
        return {"message": "Статус успешно обновлен", "status": status_data.status.value}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))