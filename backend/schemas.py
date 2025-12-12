from typing import Optional

from pydantic import BaseModel, Field


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=255)


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)
    role: str | None = Field(default=None, pattern="^(user|admin)$")


class UserLogin(UserBase):
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    completed: bool = False


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    completed: Optional[bool] = None


class Task(TaskBase):
    id: int
    owner_id: int

    class Config:
        from_attributes = True

