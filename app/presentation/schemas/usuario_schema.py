from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints

NombreUsuario = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=2, max_length=60)
]


class UsuarioCreate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=False,
        json_schema_extra={"examples": [{"name": "Ana Pérez", "email": "ana.perez@uct.cl"}]},
    )

    name: NombreUsuario
    email: EmailStr
    password: str | None = Field(default=None, min_length=12, max_length=128)


class UsuarioUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        json_schema_extra={"examples": [{"name": "Ana María Pérez"}]},
    )

    name: str | None = Field(default=None, min_length=2, max_length=60)
    email: EmailStr | None = None


class UsuarioResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "id": 4,
                    "name": "Ana Pérez",
                    "email": "ana.perez@uct.cl",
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