import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv(os.path.join(BASE_DIR, ".env"))

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL не найден")

DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")


async def heal_geometries():
    engine = create_async_engine(DATABASE_URL)

    async with engine.begin() as conn:
        print("Начинаем лечение полигонов (ТОЛЬКО детальная геометрия)...")

        # Лечим только detailed_geometry (допуск 0.002 градуса ~ 200 метров)
        await conn.execute(text("""
                                UPDATE countries
                                SET detailed_geometry = ST_Multi(
                                        ST_CollectionExtract(
                                                ST_ForcePolygonCCW(
                                                        ST_MakeValid(
                                                                ST_SimplifyPreserveTopology(detailed_geometry, 0.002)
                                                        )
                                                ),
                                                3
                                        )
                                                        )
                                WHERE detailed_geometry IS NOT NULL;
                                """))
        print("[+] Детальная геометрия (10m) успешно вылечена.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(heal_geometries())