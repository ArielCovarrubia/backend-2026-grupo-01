from datetime import datetime
from typing import Annotated
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator

NombreUsuario = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=2, max_length=60)
]


class UsuarioCreate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=False,
        json_schema_extra={
            "examples": [
                {
                    "name": "Ana Pérez",
                    "email": "ana.perez@example.com",
                    "password": "clave-segura-2026",
                }
            ]
        },
    )

    name: NombreUsuario
    email: EmailStr = Field(max_length=100)
    password: str = Field(..., min_length=12, max_length=128)

    @field_validator("name", mode="before")
    @classmethod
    def normalizar_nombre(cls, value: str) -> str:
        return " ".join(value.split())


class UsuarioUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        json_schema_extra={"examples": [{"name": "Ana María Pérez"}]},
    )

    name: str | None = Field(default=None, min_length=2, max_length=60)
    email: EmailStr | None = Field(default=None, max_length=100)
    zona_horaria: str | None = Field(default=None, min_length=1, max_length=50)

    @field_validator("zona_horaria")
    @classmethod
    def validar_zona_horaria(cls, value: str | None) -> str | None:
        if value is not None:
            try:
                ZoneInfo(value)
            except ZoneInfoNotFoundError as exc:
                raise ValueError("zona_horaria debe ser una zona horaria IANA válida.") from exc
        return value

    @field_validator("name", mode="before")
    @classmethod
    def normalizar_nombre(cls, value: str | None) -> str | None:
        return " ".join(value.split()) if value is not None else None


class UsuarioResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "id": 4,
                    "name": "Ana Pérez",
                    "email": "ana.perez@example.com",
                    "fecha_registro": "2026-11-02T10:30:00",
                    "zona_horaria": "America/Santiago",
                }
            ]
        }
    )

    id: int
    name: str
    email: EmailStr
    fecha_registro: datetime
    zona_horaria: str
    role: str = "usuario"
