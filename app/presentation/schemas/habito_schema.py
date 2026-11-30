from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.domain.habito import EstadoHabito
from app.presentation.schemas.common import normalizar_espacios


class HabitoCreate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        json_schema_extra={
            "examples": [
                {
                    "categoria_id": 1,
                    "nombre": "Dormir 8 horas",
                    "frecuencia_semanal": 7,
                }
            ]
        },
    )

    categoria_id: int = Field(..., ge=1)
    nombre: str = Field(..., min_length=3, max_length=50)
    frecuencia_semanal: int = Field(..., ge=1, le=7)

    @field_validator("nombre", mode="before")
    @classmethod
    def normalizar_nombre(cls, value: str) -> str:
        return normalizar_espacios(value)


class HabitoUpdate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={"examples": [{"frecuencia_semanal": 5, "estado": "PAUSADO"}]},
    )

    nombre: str | None = Field(default=None, min_length=3, max_length=50)
    frecuencia_semanal: int | None = Field(default=None, ge=1, le=7)
    categoria_id: int | None = Field(default=None, ge=1)
    estado: EstadoHabito | None = None

    @field_validator("nombre", mode="before")
    @classmethod
    def normalizar_nombre(cls, value: str | None) -> str | None:
        return normalizar_espacios(value) if value is not None else None


class HabitoResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "usuario_id": 1,
                    "categoria_id": 1,
                    "nombre": "Beber 2 litros de agua",
                    "frecuencia_semanal": 7,
                    "estado": "ACTIVO",
                    "fecha_creacion": "2026-11-02T10:30:00",
                }
            ]
        }
    )

    id: int
    usuario_id: int
    categoria_id: int
    nombre: str
    frecuencia_semanal: int
    estado: EstadoHabito
    fecha_creacion: datetime


class HabitoPaginadoResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "items": [
                        {
                            "id": 1,
                            "usuario_id": 1,
                            "categoria_id": 1,
                            "nombre": "Beber 2 litros de agua",
                            "frecuencia_semanal": 7,
                            "estado": "ACTIVO",
                            "fecha_creacion": "2026-11-02T10:30:00",
                        }
                    ],
                    "total": 2,
                    "pagina": 2,
                    "limite": 1,
                    "total_paginas": 2,
                }
            ]
        }
    )

    items: list[HabitoResponse]
    total: int
    pagina: int
    limite: int
    total_paginas: int


class ProgresoSemanalResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "habito_id": 1,
                    "semana_inicio": "2026-11-30",
                    "semana_fin": "2026-12-06",
                    "completados": 3,
                    "meta_semanal": 5,
                    "porcentaje": 60.0,
                }
            ]
        }
    )

    habito_id: int
    semana_inicio: date
    semana_fin: date
    completados: int
    meta_semanal: int
    porcentaje: float
