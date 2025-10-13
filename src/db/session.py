from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from config import config

engine = create_async_engine(
    config.DB_URL.unicode_string(),
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=5,
)
Session = async_sessionmaker(engine, expire_on_commit=False)
