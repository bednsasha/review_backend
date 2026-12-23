import uuid
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from datetime import datetime


class UserCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    username: str = Field(min_length=2, max_length=50)
    email: EmailStr
    password: str = Field(min_length=6, max_length=50)

    

class UserResponse(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid", from_attributes=True)
    id: uuid.UUID
    username: str
    email: EmailStr
    role: str
    created_at: datetime

class UserLogin(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    email: EmailStr
    password: str 
    
class TokenResponse(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    access_token: str
    token_type: str