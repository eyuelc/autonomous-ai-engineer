from pydantic import BaseModel, Field, validator
from typing import List, Literal
from datetime import datetime

class OperationRequest(BaseModel):
    operand_a: float = Field(..., description="First operand")
    operand_b: float = Field(..., description="Second operand")

    @validator("operand_a", "operand_b")
    def check_number(cls, v):
        if not isinstance(v, (int, float)):
            raise ValueError("Operands must be numbers")
        return float(v)

class OperationResponse(BaseModel):
    operation: Literal["add", "subtract", "multiply", "divide"]
    operand_a: float
    operand_b: float
    result: float
    timestamp: datetime

class HistoryItem(BaseModel):
    id: int
    operation: Literal["add", "subtract", "multiply", "divide"]
    operand_a: float
    operand_b: float
    result: float
    timestamp: datetime

class HistoryResponse(BaseModel):
    calculations: List[HistoryItem]
    total: int
    page: int
    size: int
    has_next: bool
    has_previous: bool

class ErrorResponse(BaseModel):
    detail: str
    code: int | None = None

class APIKeyHeader(BaseModel):
    authorization: str = Field(..., description="API key in Authorization header")