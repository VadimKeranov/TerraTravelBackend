import json
import os
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import engine
from app.models.country import Country

# BASE_DIR указывает на корневую папку проекта (например, D:\TerraTravelBackend)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Исправлено имя файла на точное (согласно датасету 110m)
FILE_PATH = os.path.join(BASE_DIR, "app", "scripts", "ne_110m_admin_0_countries.geojson")

def seed_countries():
    if not os.path.exists(FILE_PATH):
        print(f"File not found exactly at: {FILE_PATH}")
        return

    with open(FILE_PATH, 'r', encoding='utf-8') as file:
        geojson_data = json.load(file)

    with Session(engine) as session:
        # Очищаем таблицу перед сидингом, чтобы избежать дубликатов (опционально)
        session.query(Country).delete()
        session.commit()

        countries_added = 0
        invalid_count = 0

        for feature in geojson_data.get("features", []):
            properties = feature["properties"]
            geometry = feature["geometry"]

            # Берём данные из свойств GeoJSON в верхнем регистре
            name = properties.get("NAME")
            iso2 = properties.get("ISO_A2")
            iso3 = properties.get("ISO_A3")

            if not name:
                continue

            # Обработка некорректных или пустых кодов (в Natural Earth часто заменяются на "-99")
            if not iso2 or len(iso2) > 2 or iso2 == "-99" or not iso3 or len(iso3) > 3 or iso3 == "-99":
                invalid_count += 1
                iso2 = f"{invalid_count:02d}"
                iso3 = f"{invalid_count:03d}"

            geometry_str = json.dumps(geometry)

            country = Country(
                name=name,
                iso2=iso2,
                iso3=iso3,
                geometry=func.ST_Multi(func.ST_SetSRID(func.ST_GeomFromGeoJSON(geometry_str), 4326))
            )
            session.add(country)
            countries_added += 1

        session.commit()
        print(f"{countries_added} countries added successfully!")

if __name__ == "__main__":
    seed_countries()