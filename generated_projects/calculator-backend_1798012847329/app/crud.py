from datetime import datetime
from typing import List

from sqlalchemy import create_engine, Column, Integer, DateTime, Text, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# Database configuration
DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Calculation(Base):
    __tablename__ = "calculations"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    expression = Column(Text, nullable=False)
    result = Column(Float, nullable=False)


# Create tables
Base.metadata.create_all(bind=engine)


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_calculation(db: Session, expression: str, result: float) -> Calculation:
    calc = Calculation(
        expression=expression,
        result=result,
        timestamp=datetime.utcnow(),
    )
    db.add(calc)
    db.commit()
    db.refresh(calc)
    return calc


def get_history(db: Session, skip: int = 0, limit: int = 100) -> List[Calculation]:
    return db.query(Calculation).order_by(Calculation.timestamp.desc()).offset(skip).limit(limit).all()