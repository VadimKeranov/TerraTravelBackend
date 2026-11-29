import os
import sys
import asyncio
from sqlalchemy.ext.asyncio import async_engine_from_config
from logging.config import fileConfig
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import pool

from alembic import context

from app.models.base import Base
from app.models.poi import PointsOfInterest, UserPOIStatus
from app.models.country import Country
from app.models.user import User

sys.path.append(str(Path(__file__).parent.parent))

load_dotenv()

config = context.config

db_url = os.getenv("DATABASE_URL")
if not db_url:
    raise ValueError("DATABASE_URL not found in .env file.")

db_url = db_url.replace("%", "%%")

config.set_main_option("sqlalchemy.url", db_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        include_object=include_object
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        include_object = include_object
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations():
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def include_object(object, name, type_, reflected, compare_to):
    if type_ == "table" and name in {
        "spatial_ref_sys", "topology", "layer", "street_type_lookup",
        "geocode_settings", "loader_lookuptables", "county", "edges",
        "addr", "countysub_lookup", "addrfeat", "tabblock20", "pagc_lex",
        "secondary_unit_lookup", "tabblock", "bg", "zip_state", "featnames",
        "direction_lookup", "county_lookup", "pagc_rules", "tract",
        "loader_variables", "cousub", "zip_lookup_base", "place",
        "loader_platform", "zip_state_loc", "place_lookup", "state",
        "pagc_gaz", "zip_lookup_all", "zip_lookup", "faces",
        "geocode_settings_default", "zcta5", "state_lookup"
    }:
        return False
    return True

def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()