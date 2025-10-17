from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from uuid import UUID
from datetime import datetime

class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: UUID
    firstName: Optional[str] = None
    lastName: Optional[str] = None
    role: str
    tenantId: Optional[UUID] = None
    isActive: bool = True
    createdAt: datetime
    
    class Config:
        from_attributes = True
        populate_by_name = True

class SuperAdminRegister(BaseModel):
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    accessToken: str
    tokenType: str = "bearer"
    user: UserResponse
    
    class Config:
        populate_by_name = True

class AdminRegister(BaseModel):
    email: EmailStr
    password: str
    firstName: Optional[str] = None
    lastName: Optional[str] = None
    organizationId: UUID = Field(alias="organization_id")
