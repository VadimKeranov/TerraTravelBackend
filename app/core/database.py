from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.core.config import settings

# echo=True можно включить для дебага, чтобы видеть сырые SQL-запросы в консоли
engine = create_async_engine(settings.DATABASE_URL, echo=True)

AsyncSessionLocal =  async_sessionmaker(bind=engine,
                            class_=AsyncSession,
                            autocommit=False,
                            autoflush=False)

async def get_db():
    db = AsyncSessionLocal()
    try:
        yield db
    finally:
        await db.close()
        