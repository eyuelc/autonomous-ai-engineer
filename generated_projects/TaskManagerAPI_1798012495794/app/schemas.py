from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, EmailStr, constr


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


class UserBase(BaseModel):
    username: constr(min_length=3, max_length=50)


class UserCreate(UserBase):
    password: constr(min_length=8)
    role: str = Field(..., description="User role e.g. 'user' or 'admin'")


class UserRead(UserBase):
    id: int
    role: str

    class Config:
        orm_mode = True


class UserInDB(UserBase):
    id: int
    hashed_password: str
    role: str

    class Config:
        orm_mode = True


class TaskBase(BaseModel):
    title: constr(min_length=1, max_length=200)
    description: Optional[str] = None
    status: constr(regex="^(pending|in_progress|completed)$") = "pending"


class TaskCreate(TaskBase):
    pass


class TaskUpdate(TaskBase):
    status: Optional[constr(regex="^(pending|in_progress|completed)$")] = None


class TaskRead(TaskBase):
    id: int
    created_at: datetime
    owner_id: int

    class Config:
        orm_mode = True


class TaskInDB(TaskRead):
    pass