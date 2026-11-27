from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    # bcrypt only uses the first 72 bytes, so cap the length
    password: str = Field(min_length=8, max_length=72)


class UserOut(BaseModel):
    """Public user data; intentionally has no password field."""
    id: int
    email: EmailStr

    # Allow building this schema directly from ORM objects
    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ScanOut(BaseModel):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class MetricOut(BaseModel):
    name: str
    value: float

    model_config = {"from_attributes": True}