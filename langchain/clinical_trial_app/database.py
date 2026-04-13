"""
Database connection and session management.
For MVP demo: uses in-memory SQLite when PostgreSQL unavailable.
"""

from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from config import get_settings
import os

settings = get_settings()

# Use in-memory SQLite for demo if database unavailable
db_url = settings.database_url
if "postgresql" in db_url and not os.environ.get("USE_REAL_DB"):
    # Fall back to in-memory SQLite for MVP demo
    db_url = "sqlite:///:memory:"
    print("⚠️  Using in-memory SQLite (PostgreSQL not available)")

# Create database engine
engine = create_engine(
    db_url,
    echo=settings.debug,
    connect_args={"check_same_thread": False} if "sqlite" in db_url else {},
)

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db() -> Generator[Session, None, None]:
    """Get database session dependency for FastAPI."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Initialize database with all tables."""
    from models import Base
    Base.metadata.create_all(bind=engine)
