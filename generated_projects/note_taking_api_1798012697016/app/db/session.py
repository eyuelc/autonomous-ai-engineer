import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session, Session
from sqlalchemy.ext.declarative import DeclarativeMeta

# Database URL – SQLite file in the project root
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./notes.db")

# Create the engine with appropriate options for SQLite
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)

# Create a configurable session factory
SessionLocal = scoped_session(sessionmaker(autocommit=False, autoflush=False, bind=engine))


def get_db() -> Session:
    """Dependency that provides a transactional scope around a series of operations."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()