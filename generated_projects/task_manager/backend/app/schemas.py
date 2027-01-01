from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, validator


class Token(BaseModel):
    access_token: str
    token_type: str = Field(default="bearer")


class TokenData(BaseModel):
    username: Optional[str] = None


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    role: str = Field(..., min_length=3, max_length=20)


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserRead(UserBase):
    id: int
    is_active: bool = True

    class Config:
        orm_mode = True


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(TaskBase):
    completed: Optional[bool] = None


class TaskRead(TaskBase):
    id: int
    user_id: int
    completed: bool
    created_at: datetime

    class Config:
        orm_mode = True


class SearchParams(BaseModel):
    query: str = Field(..., min_length=1, max_length=200)


class FilterParams(BaseModel):
    completed: bool = Field(..., description="Filter by completion status")