from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.orm import Session

from app.application.services import habito_service
from app.presentation.dependencies import get_db, get_usuario_actual, require_owner_or_admin
from app.presentation.schemas.habito_schema import (
    HabitoCreate,
    HabitoPaginadoResponse,
    HabitoResponse,
    HabitoUpdate,
    ProgresoSemanalResponse,
)

router = APIRouter(
    prefix="/habitos",
    tags=["Habitos"],
)


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=HabitoResponse,
    summary="Crear hábito",
    description="Crea un hábito para el usuario autenticado. Un administrador puede seleccionar otro usuario mediante el parámetro de consulta usuario_id.",
    responses={
        201: {"description": "Hábito creado exitosamente."},
        400: {"description": "Violación de regla de negocio (ej. categoría inactiva)."},
        404: {"description": "Usuario o categoría no encontrados."},
        409: {"description": "El hábito con ese nombre ya existe para el usuario."},
    },
)
def crear_habito(
    datos: HabitoCreate,
    usuario_id: int | None = Query(None, ge=1, description="Target user ID (admin only)"),
    db: Session = Depends(get_db),
    usuario_actual=Depends(get_usuario_actual),
):
    if usuario_actual.role != "admin" and usuario_id is not None:
        raise HTTPException(status_code=403, detail="Only administrators can select another user.")
    owner_id = (
        usuario_id
        if usuario_actual.role == "admin" and usuario_id is not None
        else usuario_actual.id
    )
    return habito_service.crear_habito(
        usuario_id=owner_id,
        categoria_id=datos.categoria_id,
        nombre=datos.nombre,
        frecuencia_semanal=datos.frecuencia_semanal,
        db=db,
    )


@router.get(
    "/{habito_id}/progreso-semanal",
    response_model=ProgresoSemanalResponse,
    summary="Consultar progreso semanal de un hábito",
    description=(
        "Compara los registros completados de la semana calendario actual "
        "con la frecuencia semanal del hábito."
    ),
)
def progreso_semanal_habito(
    habito_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
    usuario_actual=Depends(get_usuario_actual),
):
    habito = habito_service.obtener_habito(habito_id, db=db)
    require_owner_or_admin(usuario_actual, habito.usuario_id)
    return habito_service.obtener_progreso_semanal(habito_id, db=db)


@router.get(
    "/",
    response_model=HabitoPaginadoResponse,
    summary="Listar hábitos con filtros, ordenamiento y paginación",
    description="Devuelve la colección paginada de hábitos permitiendo filtrar por usuario, categoría y estado, ordenar por atributos permitidos y paginar con metadatos según el punto 5.5 de la rúbrica.",
    responses={
        200: {"description": "Colección paginada de hábitos con metadatos."},
        400: {"description": "Parámetro de paginación, dirección u orden inválido."},
    },
)
def listar_habitos(
    usuario_id: int | None = Query(None, ge=1, description="Filtrar por ID de usuario"),
    categoria_id: int | None = Query(None, ge=1, description="Filtrar por ID de categoría"),
    estado: str | None = Query(None, description="Filtrar por estado (ACTIVO, PAUSADO, ARCHIVADO)"),
    ordenar_por: str | None = Query(
        None, description="Atributo para ordenar: nombre, frecuencia_semanal, fecha_creacion"
    ),
    orden: str | None = Query(None, description="Alias compatible de ordenar_por"),
    direccion: str = Query("asc", description="Dirección del ordenamiento: asc o desc"),
    pagina: int = Query(
        1,
        description=f"Número de página (1 a {habito_service.MAX_PAGINA})",
    ),
    limite: int | None = Query(None, description="Cantidad de elementos por página (1 a 100)"),
    tamano_pagina: int | None = Query(None, description="Alias compatible de limite"),
    db: Session = Depends(get_db),
    usuario_actual=Depends(get_usuario_actual),
):
    filtro_usuario = usuario_id
    if usuario_actual.role != "admin":
        filtro_usuario = usuario_actual.id
    return habito_service.listar_habitos_paginado(
        usuario_id=filtro_usuario,
        categoria_id=categoria_id,
        estado=estado,
        ordenar_por=ordenar_por,
        orden=orden,
        direccion=direccion,
        pagina=pagina,
        limite=limite,
        tamano_pagina=tamano_pagina,
        db=db,
    )


@router.get(
    "/{habito_id}",
    response_model=HabitoResponse,
    summary="Obtener hábito por ID",
    description="Devuelve el detalle de un hábito por su identificador.",
    responses={
        200: {"description": "Hábito encontrado."},
        404: {"description": "Hábito no encontrado."},
    },
)
def obtener_habito(
    habito_id: int = Path(..., description="ID del hábito", ge=1),
    db: Session = Depends(get_db),
    usuario_actual=Depends(get_usuario_actual),
):
    habito = habito_service.obtener_habito(habito_id, db=db)
    require_owner_or_admin(usuario_actual, habito.usuario_id)
    return habito


@router.put(
    "/{habito_id}",
    response_model=HabitoResponse,
    summary="Actualizar hábito",
    description="Modifica los datos editables de un hábito (nombre, frecuencia, categoría o estado).",
    responses={
        200: {"description": "Hábito actualizado exitosamente."},
        400: {"description": "Regla de negocio inválida."},
        404: {"description": "Hábito o categoría no encontrados."},
        409: {"description": "Nombre duplicado para este usuario."},
    },
)
def actualizar_habito(
    habito_id: int = Path(..., description="ID del hábito a actualizar", ge=1),
    datos: HabitoUpdate = ...,
    db: Session = Depends(get_db),
    usuario_actual=Depends(get_usuario_actual),
):
    habito = habito_service.obtener_habito(habito_id, db=db)
    require_owner_or_admin(usuario_actual, habito.usuario_id)
    return habito_service.actualizar_habito(
        habito_id,
        campos_modificados=datos.model_fields_set,
        nombre=datos.nombre,
        frecuencia_semanal=datos.frecuencia_semanal,
        categoria_id=datos.categoria_id,
        estado=datos.estado,
        db=db,
    )


@router.delete(
    "/{habito_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar o archivar hábito",
    description="Archiva un hábito aplicando soft-delete para conservar el historial de cumplimiento.",
    responses={
        204: {"description": "Hábito archivado exitosamente."},
        404: {"description": "Hábito no encontrado."},
    },
)
def eliminar_habito(
    habito_id: int = Path(..., description="ID del hábito a archivar", ge=1),
    db: Session = Depends(get_db),
    usuario_actual=Depends(get_usuario_actual),
):
    habito = habito_service.obtener_habito(habito_id, db=db)
    require_owner_or_admin(usuario_actual, habito.usuario_id)
    habito_service.eliminar_habito(habito_id, db=db)


@router.post("/{habito_id}/desarchivar", response_model=HabitoResponse)
def desarchivar_habito(
    habito_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
    usuario_actual=Depends(get_usuario_actual),
):
    habito = habito_service.obtener_habito(habito_id, db=db)
    require_owner_or_admin(usuario_actual, habito.usuario_id)
    return habito_service.desarchivar_habito(habito_id, db=db)
