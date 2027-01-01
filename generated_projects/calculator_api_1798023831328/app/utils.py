import math
from typing import Tuple

from pydantic import ValidationError, validator, BaseModel


class DivisionError(Exception):
    """Raised when division by zero is attempted."""


class Operands(BaseModel):
    operand_a: float
    operand_b: float

    @validator("operand_a", "operand_b")
    def check_number(cls, v: float) -> float:
        if not isinstance(v, (int, float)):
            raise ValueError("Operand must be a number")
        return v


def validate_division(operand_a: float, operand_b: float) -> Tuple[float, float]:
    """
    Validates operands for a division operation.
    Raises DivisionError if operand_b is zero.
    """
    try:
        Operands(operand_a=operand_a, operand_b=operand_b)
    except ValidationError as e:
        raise ValueError(str(e))
    if operand_b == 0:
        raise DivisionError("Division by zero is not allowed")
    return operand_a, operand_b


def safe_divide(a: float, b: float) -> float:
    """
    Performs division after validating operands.
    """
    validate_division(a, b)
    return a / b


def safe_multiply(a: float, b: float) -> float:
    """
    Validates operands and returns their product.
    """
    try:
        Operands(operand_a=a, operand_b=b)
    except ValidationError as e:
        raise ValueError(str(e))
    return a * b


def safe_add(a: float, b: float) -> float:
    """
    Validates operands and returns their sum.
    """
    try:
        Operands(operand_a=a, operand_b=b)
    except ValidationError as e:
        raise ValueError(str(e))
    return a + b


def safe_subtract(a: float, b: float) -> float:
    """
    Validates operands and returns the difference.
    """
    try:
        Operands(operand_a=a, operand_b=b)
    except ValidationError as e:
        raise ValueError(str(e))
    return a - b


def round_result(result: float, decimals: int = 6) -> float:
    """
    Rounds the result to the specified number of decimals.
    """
    return round(result, decimals)