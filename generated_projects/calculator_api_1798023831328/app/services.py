from typing import List

from sqlalchemy.orm import Session
from pydantic import ValidationError

from app.models import Calculation
from app.persistence import get_calculation_repository
from app.exceptions import ValidationError as CalcValidationError, DivisionByZeroError
from app.schemas import CalculationCreate, CalculationResponse


class CalculatorService:
    def __init__(self, db_session: Session):
        self.repo = get_calculation_repository(db_session)

    def _store(self, operation: str, a: float, b: float, result: float) -> CalculationResponse:
        calculation = CalculationCreate(
            operation=operation,
            operand_a=a,
            operand_b=b,
            result=result,
        )
        stored = self.repo.create(calculation)
        return CalculationResponse.from_orm(stored)

    def add(self, a: float, b: float) -> CalculationResponse:
        try:
            calc_a = float(a)
            calc_b = float(b)
        except Exception as exc:
            raise CalcValidationError("Operands must be numbers") from exc
        result = calc_a + calc_b
        return self._store("add", calc_a, calc_b, result)

    def subtract(self, a: float, b: float) -> CalculationResponse:
        try:
            calc_a = float(a)
            calc_b = float(b)
        except Exception as exc:
            raise CalcValidationError("Operands must be numbers") from exc
        result = calc_a - calc_b
        return self._store("subtract", calc_a, calc_b, result)

    def multiply(self, a: float, b: float) -> CalculationResponse:
        try:
            calc_a = float(a)
            calc_b = float(b)
        except Exception as exc:
            raise CalcValidationError("Operands must be numbers") from exc
        result = calc_a * calc_b
        return self._store("multiply", calc_a, calc_b, result)

    def divide(self, a: float, b: float) -> CalculationResponse:
        try:
            calc_a = float(a)
            calc_b = float(b)
        except Exception as exc:
            raise CalcValidationError("Operands must be numbers") from exc
        if calc_b == 0:
            raise DivisionByZeroError("Cannot divide by zero")
        result = calc_a / calc_b
        return self._store("divide", calc_a, calc_b, result)

    def history(self, limit: int = 100) -> List[CalculationResponse]:
        calculations = self.repo.list(limit=limit)
        return [CalculationResponse.from_orm(c) for c in calculations]