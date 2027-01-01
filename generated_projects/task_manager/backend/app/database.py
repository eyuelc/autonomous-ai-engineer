from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import sessionmaker, declarative_base, Session

SQLALCHEMY_DATABASE_URL = "sqlite:///./task_manager.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base(metadata=MetaData(schema=None))

def init_db():
    """Create all tables in the database."""
    Base.metadata.create_all(bind=engine)

def get_db() -> Session:
    """Yield a database session for use in dependencies."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()