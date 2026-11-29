"""add_buffer_geometry_trigger

Revision ID: 125a67674d76
Revises: 
Create Date: 2026-10-06 23:55:48.262366

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import geoalchemy2

# revision identifiers, used by Alembic.
revision: str = '125a67674d76'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('countries',
                  sa.Column('buffered_geometry', geoalchemy2.types.Geometry(geometry_type='MULTIPOLYGON', srid=4326),
                            nullable=True))

    # 2. Пишем функцию пересчета для триггера
    op.execute("""
               CREATE
               OR REPLACE FUNCTION calculate_buffered_geometry()
            RETURNS TRIGGER AS $$
               BEGIN
                NEW.buffered_geometry
               := ST_Multi(ST_Buffer(NEW.geometry, -0.03));
               RETURN NEW;
               END;
            $$
               LANGUAGE plpgsql;
               """)

    # 3. Вешаем триггер на обновление/вставку оригинальной геометрии
    op.execute("""
               CREATE TRIGGER trigger_update_buffered_geometry
                   BEFORE INSERT OR
               UPDATE OF geometry
               ON countries
                   FOR EACH ROW EXECUTE FUNCTION calculate_buffered_geometry();
               """)

    # 4. Триггерим апдейт для уже существующих строк в таблице
    op.execute("UPDATE countries SET geometry = geometry;")

def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trigger_update_buffered_geometry ON countries;")
    op.execute("DROP FUNCTION IF EXISTS calculate_buffered_geometry();")
    op.drop_column('countries', 'buffered_geometry')