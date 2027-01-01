from datetime import datetime
from typing import List

from pydantic import BaseModel, Field, validator


class CalculateRequest(BaseModel):
    expression: str = Field(..., example="2 + 3 * 4")

    @validator("expression")
    def expression_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("expression must not be empty")
        return v


class CalculateResponse(BaseModel):
    expression: str
    result: float
    timestamp: datetime


class HistoryItem(BaseModel):
    id: int
    timestamp: datetime
    expression: str
    result: float

    class Config:
        orm_mode = True


class HistoryResponse(BaseModel):
    calculations: List[HistoryItem]
    total: int
    page: int
    page_size: int
    last_page: int
    has_next: bool
    has_prev: bool
    next_page: int | None
    prev_page: int | None

    class Config:
        orm_mode = True