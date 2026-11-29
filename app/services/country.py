from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.country import CountryRepository
from app.schemas.country import CountryFeatureCollection, CountryUpdate

from app.core.redis import redis_client

class CountryService:
    def __init__(self, db: AsyncSession):
        self.repo = CountryRepository(db)
        self.cache_key = "countries_geojson"

    async def get_countries_geojson(self) -> CountryFeatureCollection:

        cached_data = await redis_client.get(self.cache_key)
        if cached_data:
            return CountryFeatureCollection.model_validate_json(cached_data)

        features = await self.repo.get_all_countries()
        collections = CountryFeatureCollection(features=features)

        await redis_client.setex(
            self.cache_key,
            86400,
            collections.model_dump_json()
        )

        return collections


    async def update_country(self, country_id: int, country_data: CountryUpdate):
        update_data = country_data.model_dump(exclude_unset=True)

        updated_row = await self.repo.update_country(country_id, update_data)

        await redis_client.delete(self.cache_key)

        if updated_row:
            return {
                "id": updated_row.id,
                "name": updated_row.name,
                "iso2": updated_row.iso2,
                "iso3": updated_row.iso3
            }
        return None


    async def get_country_by_id(self, country_id: int):
        row = await self.repo.get_country_by_id(country_id)
        if row:
            return {
                "id": row.id,
                "name": row.name,
                "iso2": row.iso2,
                "iso3": row.iso3
            }
        return None


    async def get_raw_country_geojson(self, country_id: int):
        return await self.repo.get_raw_country_raw(country_id)


    async def get_all_raw_countries(self):
        return await self.repo.get_all_raw_countries()


    async def get_raw_detailed_country(self, country_id: int):
        return await self.repo.get_raw_detailed_country(country_id)


    async def get_all_raw_detailed_countries(self):
        return await self.repo.get_all_raw_detailed_countries()