from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import RoleChecker, get_current_user
from app.core.exceptions import ConflictError, GeometryValidationError, NotFoundError
from app.models.user import User
from app.schemas.poi import POICreate, POIResponse, PoiUpdateDTO
from app.schemas.user_poi import POIStatusUpdate
from app.services.poi import poi_service
from app.services.user_poi import user_poi_service

router = APIRouter()
require_admin = RoleChecker(["admin"])


def _raise_http_from_domain(exc: Exception) -> None:
    if isinstance(exc, NotFoundError):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=exc.message) from exc
    if isinstance(exc, ConflictError):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.message) from exc
    if isinstance(exc, GeometryValidationError):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=exc.message) from exc


@router.get("")
async def get_all_pois(db: AsyncSession = Depends(get_db)):
    return await poi_service.get_all_pois(db)


@router.post("", response_model=POIResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_admin)])
async def create_poi(payload: POICreate, db: AsyncSession = Depends(get_db)):
    try:
        return await poi_service.create_poi(db, payload.model_dump())
    except (NotFoundError, ConflictError, GeometryValidationError) as exc:
        _raise_http_from_domain(exc)


@router.get("/{poi_id}")
async def get_poi(poi_id: int, db: AsyncSession = Depends(get_db)):
    poi = await poi_service.get_poi(db, poi_id)
    if not poi:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="POI not found")
    return poi


@router.patch(
    "/{poi_id}",
    response_model=POIResponse,
    dependencies=[Depends(require_admin)],
)
async def update_poi(poi_id: int, payload: PoiUpdateDTO, db: AsyncSession = Depends(get_db)):
    try:
        data = payload.model_dump(exclude_unset=True)
        return await poi_service.update_poi(db, poi_id, data)
    except (NotFoundError, ConflictError, GeometryValidationError) as exc:
        _raise_http_from_domain(exc)


@router.delete("/{poi_id}")
async def delete_poi(
    poi_id: int,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    deleted = await poi_service.delete_poi(db, poi_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="POI not found")
    return {"message": "POI deleted successfully"}


@router.post("/{poi_id}/status", status_code=status.HTTP_200_OK)
async def update_poi_status(
    poi_id: int,
    body: POIStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return await user_poi_service.upsert_status(db, current_user.id, poi_id, body.status)
    except (NotFoundError, ConflictError, GeometryValidationError) as exc:
        _raise_http_from_domain(exc)