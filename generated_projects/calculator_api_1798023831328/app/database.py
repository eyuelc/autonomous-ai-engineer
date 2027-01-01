import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import StaticPool

# Retrieve database URL from environment or use default in-memory SQLite for simplicity
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./calculator.db")

# Configure engine with connect arguments for SQLite to allow multiple threads
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
    poolclass=StaticPool if DATABASE_URL.startswith("sqlite") else None,
    future=True,
)

# Create a declarative base for model definitions
Base = declarative_base()

# Configure session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db() -> None:
    """
    Create all tables in the database.
    """
    Base.metadata.create_all(bind=engine)

def get_session():
    """
    Dependency that yields a database session.
    """
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()