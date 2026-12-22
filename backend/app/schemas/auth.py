from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserRegisterRequest(BaseModel):
    email: EmailStr = Field(..., description="User registration email address")
    password: str = Field(..., min_length=8, max_length=128, description="Password (min 8 characters)")
    full_name: Optional[str] = Field(None, max_length=120, description="Display name used on reports")

    @field_validator("password")
    @classmethod
    def validate_password_byte_length(cls, v: str) -> str:
        pwd_bytes = v.encode("utf-8")
        if len(pwd_bytes) > 72:
            raise ValueError("Password cannot exceed 72 UTF-8 bytes.")
        return v


class UserLoginRequest(BaseModel):
    email: str = Field(..., description="Registered email address")
    password: str = Field(..., description="User password")


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, description="Existing password")
    new_password: str = Field(..., min_length=8, max_length=128, description="New password (min 8 characters)")

    @field_validator("new_password")
    @classmethod
    def validate_password_byte_length(cls, v: str) -> str:
        if len(v.encode("utf-8")) > 72:
            raise ValueError("Password cannot exceed 72 UTF-8 bytes.")
        return v


class UpdateProfileRequest(BaseModel):
    full_name: Optional[str] = Field(None, max_length=120, description="Display name used on reports")


class DeleteAccountRequest(BaseModel):
    password: str = Field(..., min_length=1, description="Current password, required to confirm deletion")


class TokenResponse(BaseModel):
    access_token: str = Field(..., description="JWT Bearer access token")
    token_type: str = Field(default="bearer", description="Token type")


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str = Field(..., description="Unique user ID")
    email: str = Field(..., description="User email address")
    full_name: Optional[str] = Field(None, description="Display name used on reports")
    is_active: bool = Field(..., description="Account active status")
    created_at: datetime = Field(..., description="Registration timestamp")
