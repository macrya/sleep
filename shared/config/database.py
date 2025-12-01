"""
Database configuration and connection management.
"""

from typing import Generator
from contextlib import contextmanager
from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
import logging

from shared.config.settings import get_settings

logger = logging.getLogger(__name__)

# Base class for all models
Base = declarative_base()

# Database engines
_engine = None
_read_replica_engine = None
SessionLocal = None


def get_engine():
    """Get or create the main database engine."""
    global _engine
    if _engine is None:
        settings = get_settings()
        _engine = create_engine(
            settings.database_url,
            poolclass=QueuePool,
            pool_size=settings.database_pool_size,
            max_overflow=settings.database_max_overflow,
            pool_pre_ping=True,  # Verify connections before using
            pool_recycle=3600,   # Recycle connections after 1 hour
            echo=settings.database_echo,
        )

        # Add event listeners
        @event.listens_for(_engine, "connect")
        def receive_connect(dbapi_conn, connection_record):
            logger.debug("Database connection established")

        @event.listens_for(_engine, "checkout")
        def receive_checkout(dbapi_conn, connection_record, connection_proxy):
            logger.debug("Database connection checked out from pool")

    return _engine


def get_read_replica_engine():
    """Get or create the read replica database engine."""
    global _read_replica_engine
    settings = get_settings()

    if _read_replica_engine is None and settings.database_read_replica_url:
        _read_replica_engine = create_engine(
            settings.database_read_replica_url,
            poolclass=QueuePool,
            pool_size=settings.database_pool_size,
            max_overflow=settings.database_max_overflow,
            pool_pre_ping=True,
            pool_recycle=3600,
            echo=settings.database_echo,
        )
        logger.info("Read replica database engine created")

    return _read_replica_engine or get_engine()


def init_db():
    """Initialize database session factory."""
    global SessionLocal
    engine = get_engine()
    SessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )
    logger.info("Database session factory initialized")


def get_db() -> Generator[Session, None, None]:
    """
    Dependency for getting database session.
    Use this in FastAPI route dependencies.

    Example:
        @app.get("/items")
        def get_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    if SessionLocal is None:
        init_db()

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_read_db() -> Generator[Session, None, None]:
    """
    Dependency for getting read-only database session.
    Uses read replica if configured, otherwise uses main database.

    Example:
        @app.get("/analytics")
        def get_analytics(db: Session = Depends(get_read_db)):
            return db.query(Transaction).all()
    """
    engine = get_read_replica_engine()
    ReadSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    db = ReadSessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def db_session() -> Generator[Session, None, None]:
    """
    Context manager for database sessions.
    Use when you need a session outside of FastAPI dependencies.

    Example:
        with db_session() as db:
            user = db.query(User).first()
    """
    if SessionLocal is None:
        init_db()

    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        logger.error(f"Database session error: {e}")
        raise
    finally:
        session.close()


def create_tables():
    """Create all database tables."""
    engine = get_engine()
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")


def drop_tables():
    """Drop all database tables. Use with caution!"""
    engine = get_engine()
    Base.metadata.drop_all(bind=engine)
    logger.warning("Database tables dropped")


def close_db_connections():
    """Close all database connections."""
    global _engine, _read_replica_engine

    if _engine:
        _engine.dispose()
        logger.info("Main database connections closed")

    if _read_replica_engine:
        _read_replica_engine.dispose()
        logger.info("Read replica database connections closed")
