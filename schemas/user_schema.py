from pydantic import BaseModel, EmailStr
from enum import Enum

class UserRoleEnum(str, Enum):
    USER = "USER"
    ADMIN = "ADMIN"

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: UserRoleEnum

class UserLogin(BaseModel):
    email: EmailStr
    password: str