from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.domain.exceptions import ConflictoError, RecursoNoEncontradoError, ReglaNegocioError
from app.domain.habito import EstadoHabito, Habito
from app.infrastructure.repositories import (
    categoria_repository,
    habito_repository,
    registro_repository,
    usuario_repository,
)

MAX_PAGINA = 10_000


def crear_habito(
    usuario_id: int,
    categoria_id: int,
    nombre: str,
    frecuencia_semanal: int,
    db: Session | None = None,
) -> Habito:
    if not usuario_repository.existe(usuario_id, db=db):
        raise RecursoNoEncontradoError("Usuario no encontrado.")

    categoria = categoria_repository.obtener(categoria_id, db=db)
    if categoria is None:
        raise RecursoNoEncontradoError("Categoría no encontrada.")

    if not categoria.activa:
        raise ReglaNegocioError("No se puede asociar un hábito a una categoría inactiva.")

    habitos_usuario = habito_repository.listar_por_usuario(usuario_id, db=db)
    if any(h.nombre.casefold() == nombre.casefold() for h in habitos_usuario):
        raise ConflictoError("El hábito con este nombre ya existe para este usuario.")

    habito = Habito(
        id=0,
        usuario_id=usuario_id,
        categoria_id=categoria_id,
        nombre=nombre,
        frecuencia_semanal=frecuencia_semanal,
    )
    return habito_repository.guardar(habito, db=db)


def listar_habitos_paginado(
    usuario_id: int | None = None,
    categoria_id: int | None = None,
    estado: str | None = None,
    ordenar_por: str | None = None,
    orden: str | None = None,
    direccion: str = "asc",
    pagina: int = 1,
    limite: int | None = None,
    tamano_pagina: int | None = None,
    db: Session | None = None,
) -> dict:
    cant_limite = (
        limite if limite is not None else (tamano_pagina if tamano_pagina is not None else 10)
    )
    criterio_orden = ordenar_por or orden or "nombre"

    if pagina < 1 or pagina > MAX_PAGINA:
        raise ReglaNegocioError(f"pagina debe estar entre 1 y {MAX_PAGINA}.")

    if cant_limite < 1 or cant_limite > 100:
        raise ReglaNegocioError("limite (o tamano_pagina) debe estar entre 1 y 100.")

    dir_limpia = str(direccion).strip().lower()
    if dir_limpia not in {"asc", "desc"}:
        raise ReglaNegocioError("direccion debe ser 'asc' o 'desc'.")

    if criterio_orden not in {"nombre", "frecuencia_semanal", "fecha_creacion"}:
        raise ReglaNegocioError("El orden debe ser nombre, frecuencia_semanal o fecha_creacion.")

    if estado is not None:
        estado_limpio = estado.strip().upper()
        if estado_limpio not in {"ACTIVO", "PAUSADO", "ARCHIVADO"}:
            raise ReglaNegocioError(f"Estado '{estado}' no es válido.")
        estado_filtro = estado_limpio
    else:
        estado_filtro = None

    items, total, total_paginas = habito_repository.buscar_paginado(
        usuario_id=usuario_id,
        categoria_id=categoria_id,
        estado=estado_filtro,
        ordenar_por=criterio_orden,
        direccion=dir_limpia,
        pagina=pagina,
        limite=cant_limite,
        db=db,
    )

    return {
        "items": items,
        "total": total,
        "pagina": pagina,
        "limite": cant_limite,
        "total_paginas": total_paginas,
    }


def obtener_habito(habito_id: int, db: Session | None = None) -> Habito:
    habito = habito_repository.obtener(habito_id, db=db)
    if habito is None:
        raise RecursoNoEncontradoError("Hábito no encontrado.")
    return habito


def obtener_progreso_semanal(habito_id: int, db: Session | None = None) -> dict:
    habito = obtener_habito(habito_id, db=db)
    usuario = usuario_repository.obtener(habito.usuario_id, db=db)
    if usuario is None:
        raise RecursoNoEncontradoError("Usuario del hábito no encontrado.")

    zona = ZoneInfo(usuario.zona_horaria or "UTC")
    hoy = datetime.now(zona).date()
    semana_inicio = hoy - timedelta(days=hoy.weekday())
    semana_fin = semana_inicio + timedelta(days=6)
    completados = registro_repository.contar_completados_en_periodo(
        habito_id=habito_id,
        desde=semana_inicio,
        hasta=semana_fin,
        db=db,
    )
    meta = habito.frecuencia_semanal
    porcentaje = min(round(completados / meta * 100, 2), 100.0)

    return {
        "habito_id": habito_id,
        "semana_inicio": semana_inicio,
        "semana_fin": semana_fin,
        "completados": completados,
        "meta_semanal": meta,
        "porcentaje": porcentaje,
    }


def actualizar_habito(
    habito_id: int,
    *,
    campos_modificados: set[str],
    nombre: str | None = None,
    frecuencia_semanal: int | None = None,
    categoria_id: int | None = None,
    estado: EstadoHabito | None = None,
    db: Session | None = None,
) -> Habito:
    habito = habito_repository.obtener(habito_id, db=db)
    if habito is None:
        raise RecursoNoEncontradoError("Hábito no encontrado.")

    if habito.estado == EstadoHabito.ARCHIVADO:
        raise ReglaNegocioError("Un hábito archivado es de solo lectura; usa desarchivar.")

    if "nombre" in campos_modificados and nombre is not None:
        habitos_usuario = habito_repository.listar_por_usuario(habito.usuario_id, db=db)
        if any(
            h.nombre.casefold() == nombre.casefold() and h.id != habito_id for h in habitos_usuario
        ):
            raise ConflictoError("El hábito con este nombre ya existe para este usuario.")
        habito.nombre = nombre

    if "frecuencia_semanal" in campos_modificados and frecuencia_semanal is not None:
        habito.frecuencia_semanal = frecuencia_semanal

    if "categoria_id" in campos_modificados and categoria_id is not None:
        categoria = categoria_repository.obtener(categoria_id, db=db)
        if categoria is None:
            raise RecursoNoEncontradoError("Categoría no encontrada.")
        if not categoria.activa:
            raise ReglaNegocioError("No se puede asociar un hábito a una categoría inactiva.")
        habito.categoria_id = categoria_id

    if "estado" in campos_modificados and estado is not None:
        habito.estado = estado

    return habito_repository.actualizar(habito_id, habito, db=db)


def eliminar_habito(habito_id: int, db: Session | None = None) -> None:
    habito = habito_repository.obtener(habito_id, db=db)
    if habito is None:
        raise RecursoNoEncontradoError("Hábito no encontrado.")

    habito.archivar()
    habito_repository.actualizar(habito_id, habito, db=db)


def desarchivar_habito(habito_id: int, db: Session | None = None) -> Habito:
    habito = habito_repository.obtener(habito_id, db=db)
    if habito is None:
        raise RecursoNoEncontradoError("Hábito no encontrado.")
    habito.desarchivar()

    categoria = categoria_repository.obtener(habito.categoria_id, db=db)
    if categoria is None or not categoria.activa:
        raise ReglaNegocioError("No se puede desarchivar un hábito de una categoría inactiva.")

    return habito_repository.actualizar(habito_id, habito, db=db)
