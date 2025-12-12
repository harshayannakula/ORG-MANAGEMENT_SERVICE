from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional

class OrgCreate(BaseModel):
    organization_name: str = Field(..., min_length=2)
    email: EmailStr
    password: str = Field(..., min_length=6)

    @validator("organization_name")
    def normalize(cls, v):
        return v.strip()

class OrgGet(BaseModel):
    organization_name: str

class OrgUpdate(BaseModel):
    organization_name: str
    new_organization_name: str

class OrgDelete(BaseModel):
    organization_name: str

class AdminLogin(BaseModel):
    email: EmailStr
    password: str

