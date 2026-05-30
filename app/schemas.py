from pydantic import BaseModel, HttpUrl
from datetime import datetime
from typing import Optional

class UserCreate(BaseModel):
    email: str
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    username: str

    model_config = {"from_attributes": True}

class Token(BaseModel):
    access_token: str
    token_type: str

class URLCreate(BaseModel):
    original_url: str
    custom_code: Optional[str] = None

class URLResponse(BaseModel):
    short_code: str
    original_url: str
    short_url: str
    click_count: int
    created_at: datetime

    model_config = {"from_attributes": True}

class URLStats(BaseModel):
    short_code: str
    original_url: str
    click_count: int
    created_at: datetime
    owner: str

    model_config = {"from_attributes": True}
