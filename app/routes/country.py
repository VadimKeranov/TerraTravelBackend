from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User
from app.schemas.country import CountryFeatureCollection, CountryUpdate
from app.services.country import CountryService
from app.core.dependencies import RoleChecker

router = APIRouter()

require_admin = RoleChecker(["admin"])

@router.get("/countries", response_model=CountryFeatureCollection)
async def get_countries(db: AsyncSession = Depends(get_db)):
    service = CountryService(db)
    return await service.get_countries_geojson()

@router.get("/countries/all/raw")
async def get_all_raw_countries(
        db: AsyncSession = Depends(get_db),
        _current_user: User = Depends(require_admin)
):
    service = CountryService(db)
    return await service.get_all_raw_countries()


@router.get("/countries/all/detailed/raw")
async def get_all_raw_detailed_countries(
        db: AsyncSession = Depends(get_db),
        _current_user: User = Depends(require_admin)
):
    service = CountryService(db)
    return await service.get_all_raw_detailed_countries()


@router.get("/countries/{country_id}")
async def get_country_by_id(country_id: int, db: AsyncSession = Depends(get_db)):
    service = CountryService(db)
    return await service.get_country_by_id(country_id)


@router.patch("/countries/{country_id}")
async def update_country(
        country_id: int,
        country_data: CountryUpdate,
        db: AsyncSession = Depends(get_db),
        _current_user: User = Depends(require_admin)
    ):
    service = CountryService(db)
    return await service.update_country(country_id, country_data)


@router.get("/countries/{country_id}/raw")
async def get_raw_country(
    country_id: int,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(require_admin) # Защита
):
    service = CountryService(db)
    result = await service.get_raw_country_geojson(country_id)
    if not result:
        raise HTTPException(status_code=404, detail="Страна не найдена")
    return result


@router.get("/countries/{country_id}/detailed")
async def get_detailed_country(country_id: int, db: AsyncSession = Depends(get_db)):
    service = CountryService(db)
    country = await service.get_raw_detailed_country(country_id)
    if not country:
        raise HTTPException(status_code=404, detail="Страна не найдена")
    return country


@router.get("/countries/{country_id}/detailed/raw")
async def get_raw_detailed_country(
    country_id: int,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(require_admin)
):
    service = CountryService(db)
    result = await service.get_raw_detailed_country(country_id)
    if not result:
        raise HTTPException(status_code=404, detail="Страна не найдена")
    return result

