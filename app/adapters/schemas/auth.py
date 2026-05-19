from pydantic import BaseModel, EmailStr, field_validator
from app.domain.value_objects.role import UserRole


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    nombre: str
    rol: UserRole = UserRole.SALES

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "email": "admin@test.com",
                    "password": "Admin123!",
                    "nombre": "Admin Principal",
                    "rol": "admin",
                }
            ]
        }
    }

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    password: str | None = None
    nombre: str | None = None
    rol: UserRole | None = None
    activo: bool | None = None

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v: str | None) -> str | None:
        if v and len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class UserResponse(BaseModel):
    id_usuario: int
    email: str
    nombre: str
    rol: UserRole
    activo: bool


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "email": "admin@test.com",
                    "password": "Admin123!",
                }
            ]
        }
    }


class RefreshRequest(BaseModel):
    refresh_token: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                }
            ]
        }
    }
