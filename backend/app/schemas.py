from pydantic import BaseModel, EmailStr, Field
from typing import Any, Dict, Optional

class UserCreate(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr
    password: str = Field(..., min_length=6)

class UserInDB(BaseModel):
    id: Optional[str]
    name: str
    email: EmailStr
    hashed_password: str

class UserOut(BaseModel):
    id: str
    name: str
    email: EmailStr

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class Report(BaseModel):
    task_id: str = Field(...)
    status: str = Field(...)
    static: Dict[str, Any] 
    dynamic: Dict[str, Any] 
    osint: Dict[str, Any] 