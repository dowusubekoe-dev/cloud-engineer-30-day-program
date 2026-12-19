"""Database engine and session configuration for Crewsite SmartLead."""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


# Define Base for ORM models
class Base(DeclarativeBase):
    pass


# Configurable database URL.
# Default: local SQLite file in the project root.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./smartlead.db")

# Connection pool settings for server databases (PostgreSQL), Day 12.
# SQLAlchemy defaults (pool_size=5, max_overflow=10, no recycle) are left
# implicit in most tutorials; here they are explicit and written down:
#   pool_size=10     connections kept open per replica
#   max_overflow=5   burst headroom, so one replica holds at most 15
#   pool_timeout=30  seconds a request waits for a connection before erroring
#   pool_recycle=1800  connections recycled every 30 min, before Azure drops them
#   pool_pre_ping=True  a connection is checked alive before it is handed out
# With max 3 replicas the worst case is 45 concurrent connections, sized to
# stay well inside the B2s server's budget. SQLite (local dev and tests)
# keeps its stock configuration; these settings apply to PostgreSQL only.
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        echo=False,
    )
else:
    engine = create_engine(
        DATABASE_URL,
        pool_size=10,
        max_overflow=5,
        pool_timeout=30,
        pool_recycle=1800,
        pool_pre_ping=True,
        echo=False,
    )

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def get_db():
    """Yield a database session for dependency injection."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
