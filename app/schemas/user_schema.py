import re
from pydantic import BaseModel, Field, EmailStr, field_validator


class RegisterRequest(BaseModel):
    """Schema untuk POST /auth/register."""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    role: str = Field(default="mahasiswa")

    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v: str) -> str:
        v = v.strip().lower()
        if not re.match(r"^[a-z0-9_]+$", v):
            raise ValueError(
                "Username hanya boleh berisi huruf kecil, angka, dan underscore"
            )
        return v

    @field_validator("password")
    @classmethod
    def password_cukup_kuat(cls, v: str) -> str:
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password harus mengandung minimal 1 huruf kapital")
        if not re.search(r"\d", v):
            raise ValueError("Password harus mengandung minimal 1 angka")
        return v

    @field_validator("role")
    @classmethod
    def role_valid(cls, v: str) -> str:
        allowed = {"mahasiswa", "dosen", "admin"}
        if v not in allowed:
            raise ValueError(f"Role harus salah satu dari: {', '.join(allowed)}")
        return v

    model_config = {"json_schema_extra": {"example": {
        "username": "budi_santoso",
        "email": "budi@kampus.ac.id",
        "password": "Rahasia123",
        "role": "mahasiswa",
    }}}


class LoginRequest(BaseModel):
    """Schema untuk POST /auth/login."""
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)

    model_config = {"json_schema_extra": {"example": {
        "username": "budi_santoso",
        "password": "Rahasia123",
    }}}


class RefreshRequest(BaseModel):
    """Schema untuk POST /auth/refresh — kirim refresh token di body."""
    refresh_token: str = Field(..., description="Refresh token yang didapat saat login")