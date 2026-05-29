"""
CropGuard AI — Database Engine
Async SQLAlchemy engine + session factory for SQLite persistence.
"""

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase

from config import settings


# ---------------------------------------------------------------------------
# Base class for ORM models
# ---------------------------------------------------------------------------
class Base(DeclarativeBase):
    pass


# ---------------------------------------------------------------------------
# Async engine + session
# ---------------------------------------------------------------------------
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    connect_args={"check_same_thread": False},  # SQLite requires this
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# ---------------------------------------------------------------------------
# Dependency: get a DB session for a request
# ---------------------------------------------------------------------------
async def get_db():
    """FastAPI dependency — yields an async session, auto-closes after."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


# ---------------------------------------------------------------------------
# Init: create all tables on startup
# ---------------------------------------------------------------------------
async def init_db():
    """Create all tables defined in models.py if they don't exist yet."""
    from models import Base as _  # noqa: ensure models are imported
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("[DB] SQLite database initialized at:", settings.DATABASE_URL)
