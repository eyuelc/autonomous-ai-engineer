from sqlalchemy import Column, Integer, Text, Float, DateTime, func
from sqlalchemy.orm import declarative_base, Session
from sqlalchemy import create_engine
from contextlib import contextmanager
from datetime import datetime

# Base model for SQLAlchemy
Base = declarative_base()

class Calculation(Base):
    __tablename__ = "calculations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    operation = Column(Text, nullable=False)
    operand_a = Column(Float, nullable=False)
    operand_b = Column(Float, nullable=False)
    result = Column(Float, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=func.now())

# Create SQLite engine
engine = create_engine("sqlite:///calculus.db", echo=False, connect_args={"check_same_thread": False})
Base.metadata.create_all(bind=engine)

@contextmanager
def get_session() -> Session:
    session = Session(bind=engine)
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

def create_calculation(operation: str, operand_a: float, operand_b: float, result: float) -> Calculation:
    """
    Persist a new calculation record and return the created Calculation instance.
    """
    with get_session() as session:
        calculation = Calculation(
            operation=operation,
            operand_a=operand_a,
            operand_b=operand_b,
            result=result,
            timestamp=datetime.utcnow()
        )
        session.add(calculation)
        session.flush()
        return calculation

def get_history(limit: int = 100, offset: int = 0):
    """
    Retrieve a paginated list of calculation history sorted by most recent first.
    """
    with get_session() as session:
        query = (
            session.query(Calculation)
            .order_by(Calculation.timestamp.desc())
            .offset(offset)
            .limit(limit)
        )
        return query.all()