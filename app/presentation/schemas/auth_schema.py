from pydantic import BaseModel, ConfigDict, EmailStr, Field

CORREO_EJEMPLO = "ana.perez@example.com"
CLAVE_EJEMPLO = "clave-segura-2026"


class LoginRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": [{"email": CORREO_EJEMPLO, "password": CLAVE_EJEMPLO}]},
    )
    email: EmailStr = Field(max_length=100)
    password: str = Field(..., min_length=12, max_length=128)


class ForgotPasswordRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": [{"email": CORREO_EJEMPLO}]},
    )
    email: EmailStr = Field(max_length=100)


class ResetPasswordRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "token": "pegar-aqui-el-token-del-enlace-del-correo",
                    "password": "nueva-clave-segura-2026",
                }
            ]
        },
    )
    token: str = Field(..., min_length=20)
    password: str = Field(..., min_length=12, max_length=128)


class TokenResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {"access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...", "token_type": "bearer"}
            ]
        }
    )
    access_token: str
    token_type: str = "bearer"


class AuthMeResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "id": 4,
                    "name": "Ana Pérez",
                    "email": CORREO_EJEMPLO,
                    "zona_horaria": "America/Santiago",
                    "role": "usuario",
                }
            ]
        }
    )
    id: int
    name: str
    email: EmailStr = Field(max_length=100)
    zona_horaria: str
    role: str
