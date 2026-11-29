import asyncio
import json
import os
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func
from app.core.database import engine
from app.models.country import Country

# BASE_DIR указывает на корневую папку проекта
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Указываем точный путь к файлу с детальной картой 10m
FILE_PATH = os.path.join(BASE_DIR, "app", "scripts", "ne_10m_admin_0_countries.geojson")


async def seed_detailed_countries():
    if not os.path.exists(FILE_PATH):
        print(f"File not found exactly at: {FILE_PATH}")
        return

    with open(FILE_PATH, 'r', encoding='utf-8') as file:
        geojson_data = json.load(file)

    async with AsyncSession(engine) as session:
        countries_updated = 0
        not_found = 0

        for feature in geojson_data.get("features", []):
            properties = feature.get("properties", {})
            geometry = feature.get("geometry")

            name = properties.get("NAME")

            if not name or not geometry:
                continue

            stmt = select(Country).where(Country.name == name)
            result = await session.execute(stmt)
            country = result.scalar_one_or_none()

            if country:
                geometry_str = json.dumps(geometry)

                # Безусловно перезаписываем колонку чистыми данными, без агрессивного ST_MakeValid,
                # который ломает 180-й меридиан и выворачивает карту наизнанку.
                update_stmt = (
                    update(Country)
                    .where(Country.id == country.id)
                    .values(
                        detailed_geometry=func.ST_Multi(
                            func.ST_SetSRID(func.ST_GeomFromGeoJSON(geometry_str), 4326)
                        )
                    )
                )
                await session.execute(update_stmt)
                countries_updated += 1
            else:
                not_found += 1
                print(f"[ПРОПУСК] Страна не найдена в базе: {name}")

        await session.commit()
        print(f"{countries_updated} детальных границ успешно перезаписаны!")
        print(f"{not_found} стран пропущено (не совпали имена).")


if __name__ == "__main__":
    asyncio.run(seed_detailed_countries())