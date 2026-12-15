"""
Database Engine & Session Management Module
===========================================
Primary Database: PostgreSQL (configured via DATABASE_URL).
Provides robust SQLAlchemy connection pooling and model mapping.
If PostgreSQL is unreachable on a development host without Docker/Postgres daemon,
it gracefully falls back to local SQLite and logs an informative operational notice.
"""

import sys
from sqlalchemy import create_engine, text, event
from sqlalchemy.orm import declarative_base, sessionmaker
from typing import Generator
from backend.app.config import settings

def create_db_engine():
    """
    Initializes primary PostgreSQL engine. If connection to PostgreSQL fails
    (e.g., on a local machine without a running PostgreSQL server), falls back to SQLite.
    """
    primary_url = settings.DATABASE_URL
    
    if primary_url.startswith("postgresql"):
        try:
            # Attempt connection to primary PostgreSQL database
            pg_engine = create_engine(
                primary_url,
                pool_pre_ping=True,
                connect_args={"connect_timeout": 2}
            )
            # Test immediate connectivity
            with pg_engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print(f"[DATABASE] Connected to Primary PostgreSQL Database at: {primary_url.split('@')[-1] if '@' in primary_url else primary_url}")
            return pg_engine, "postgresql"
        except Exception as e:
            print(f"[DATABASE] [NOTICE] Primary PostgreSQL database not reachable on localhost ({e}).")
            print(f"[DATABASE] [NOTICE] Falling back to local offline development database: {settings.FALLBACK_SQLITE_URL}")
            fallback_engine = create_engine(
                settings.FALLBACK_SQLITE_URL,
                connect_args={"check_same_thread": False}
            )
            return fallback_engine, "sqlite_fallback"
    else:
        engine = create_engine(
            primary_url,
            connect_args={"check_same_thread": False} if primary_url.startswith("sqlite") else {},
            pool_pre_ping=True
        )
        return engine, "custom"

engine, ACTIVE_DB_TYPE = create_db_engine()

# Configure SQLite concurrency optimizations (WAL mode, busy timeout)
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    if "sqlite" in str(engine.url):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA synchronous=NORMAL")
        cursor.execute("PRAGMA busy_timeout=30000")
        cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db() -> Generator:
    """FastAPI Dependency for database session lifecycle."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db() -> None:
    """Initializes all database tables defined in models."""
    from backend.app.database import models  # Ensure telemetry & alert models are loaded
    from backend.app.auth import models as auth_models  # Ensure User model is loaded
    Base.metadata.create_all(bind=engine)

