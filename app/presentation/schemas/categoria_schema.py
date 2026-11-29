from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.presentation.schemas.common import normalizar_espacios


class CategoriaCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={
            "examples": [
                {
                    "nombre": "Nutrición",
                    "descripcion": "Hábitos de alimentación saludable",
                    "orden_prioridad": 1,
                }
            ]
        },
    )

    nombre: str = Field(..., min_length=3, max_length=30)
    descripcion: str = Field(..., min_length=1, max_length=200)
    orden_prioridad: int = Field(default=1, ge=1, le=5)

    @field_validator("nombre", mode="before")
    @classmethod
    def normalizar_nombre(cls, value: str) -> str:
        return normalizar_espacios(value)


class CategoriaUpdate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={
            "examples": [{"descripcion": "Alimentación y nutrición diaria", "activa": True}]
        },
    )

    nombre: str | None = Field(None, min_length=3, max_length=30)
    descripcion: str | None = Field(None, min_length=1, max_length=200)
    activa: bool | None = None
    orden_prioridad: int | None = Field(default=None, ge=1, le=5)

    @field_validator("nombre", mode="before")
    @classmethod
    def normalizar_nombre(cls, value: str | None) -> str | None:
        return normalizar_espacios(value) if value is not None else None


class CategoriaResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "id": 4,
                    "nombre": "Nutrición",
                    "descripcion": "Hábitos de alimentación saludable",
                    "activa": True,
                    "orden_prioridad": 1,
                }
            ]
        }
    )

    id: int
    nombre: str
    descripcion: str
    activa: bool
    orden_prioridad: int
