from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Calculation
from ..schemas import CalculationCreate, CalculationOut, CalculationHistoryOut
from ..business_logic import evaluate_expression
from datetime import datetime

router = APIRouter()


@router.post("/calculate", response_model=CalculationOut, status_code=status.HTTP_201_CREATED)
def calculate(
    payload: CalculationCreate,
    db: Session = Depends(get_db)
):
    """
    Perform a mathematical calculation.
    """
    try:
        result = evaluate_expression(payload.expression)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid expression: {exc}"
        )
    calculation = Calculation(
        timestamp=datetime.utcnow(),
        expression=payload.expression,
        result=result,
    )
    db.add(calculation)
    db.commit()
    db.refresh(calculation)
    return CalculationOut(
        id=calculation.id,
        timestamp=calculation.timestamp,
        expression=calculation.expression,
        result=calculation.result
    )


@router.get("/history", response_model=list[CalculationHistoryOut])
def get_history(
    db: Session = Depends(get_db)
):
    """
    Retrieve all past calculations.
    """
    calculations = db.query(Calculation).order_by(Calculation.timestamp.desc()).all()
    return [
        CalculationHistoryOut(
            id=calc.id,
            timestamp=calc.timestamp,
            expression=calc.expression,
            result=calc.result
        )
        for calc in calculations
    ]