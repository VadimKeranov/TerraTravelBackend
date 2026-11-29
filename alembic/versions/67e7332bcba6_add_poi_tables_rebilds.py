"""Add POI tables rebilds

Revision ID: 67e7332bcba6
Revises: 82195e77cdde
Create Date: 2026-10-20 22:44:23.494044

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import geoalchemy2
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '67e7332bcba6'
down_revision: Union[str, Sequence[str], None] = '82195e77cdde'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Жестко чистим базу от ВСЕХ остатков предыдущих неудачных миграций
    op.execute("DROP TABLE IF EXISTS user_poi_status CASCADE;")
    op.execute("DROP TABLE IF EXISTS points_of_interest CASCADE;")
    op.execute("DROP TYPE IF EXISTS poicategory CASCADE;")
    op.execute("DROP TYPE IF EXISTS poistatus CASCADE;")

    # Создаем таблицы
    op.create_table('points_of_interest',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=255), nullable=False),
    sa.Column('country_id', sa.Integer(), nullable=False),
    sa.Column('description', sa.Text(), nullable=True),
    sa.Column('category', sa.Enum('NATURE', 'ARCHITECTURE', 'CULTURE', 'ENTERTAINMENT', 'FOOD', name='poicategory'), nullable=False),
    sa.Column('points_value', sa.Integer(), nullable=False),
    sa.Column('location', geoalchemy2.types.Geometry(geometry_type='POINT', srid=4326, dimension=2, from_text='ST_GeomFromEWKT', name='geometry', nullable=False), nullable=False),
    sa.ForeignKeyConstraint(['country_id'], ['countries.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )

    # Индексы GeoAlchemy2 иногда создаются автоматически, поэтому используем IF NOT EXISTS
    op.execute("CREATE INDEX IF NOT EXISTS idx_points_of_interest_location ON points_of_interest USING gist (location);")

    op.create_index(op.f('ix_points_of_interest_id'), 'points_of_interest', ['id'], unique=False)

    op.create_table('user_poi_status',
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('poi_id', sa.Integer(), nullable=False),
    sa.Column('status', sa.Enum('VISITED', 'PLANNED', 'IGNORED', name='poistatus'), nullable=False),
    sa.ForeignKeyConstraint(['poi_id'], ['points_of_interest.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('user_id', 'poi_id')
    )


def downgrade() -> None:
    op.drop_table('user_poi_status')
    op.drop_index(op.f('ix_points_of_interest_id'), table_name='points_of_interest')
    op.execute("DROP INDEX IF EXISTS idx_points_of_interest_location;")
    op.drop_table('points_of_interest')

    op.execute("DROP TYPE IF EXISTS poicategory CASCADE;")
    op.execute("DROP TYPE IF EXISTS poistatus CASCADE;")