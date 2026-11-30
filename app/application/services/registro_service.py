from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.domain.exceptions import ConflictoError, RecursoNoEncontradoError, ReglaNegocioError
from app.domain.habito import EstadoHabito
from app.domain.registro_habito import MIN_FECHA_REGISTRO, RegistroHabito
from app.infrastructure.repositories import (
    habito_repository,
    registro_repository,
    usuario_repository,
)


def _rechazar_habito_archivado(registro: RegistroHabito, db: Session | None) -> None:
    habito = habito_repository.obtener(registro.habito_id, db=db)
    if habito is None:
        raise RecursoNoEncontradoError("Hábito asociado no encontrado.")
    if habito.estado == EstadoHabito.ARCHIVADO:
        raise ReglaNegocioError("No se pueden modificar registros de un hábito archivado.")


def crear_registro_habito(
    habito_id: int,
    fecha_registro: date,
    completado: bool = True,
    valor_medido: float | None = None,
    nota: str | None = None,
    db: Session | None = None,
) -> RegistroHabito:
    habito = habito_repository.obtener(habito_id, db=db)
    if habito is None:
        raise RecursoNoEncontradoError("Hábito no encontrado.")

    if habito.estado == EstadoHabito.ARCHIVADO:
        raise ReglaNegocioError("No se pueden crear registros para un hábito archivado.")
    if habito.estado == EstadoHabito.PAUSADO:
        raise ReglaNegocioError("No se pueden crear registros para un hábito pausado.")

    usuario = usuario_repository.obtener(habito.usuario_id, db=db)
    zona = ZoneInfo(usuario.zona_horaria if usuario and usuario.zona_horaria else "UTC")
    hoy_usuario = datetime.now(zona).date()
    if fecha_registro < MIN_FECHA_REGISTRO:
        raise ReglaNegocioError("La fecha de registro no puede ser anterior a 2000-01-01.")
    if fecha_registro > hoy_usuario:
        raise ReglaNegocioError("La fecha de registro no puede ser futura.")

    if registro_repository.existe_registro_en_fecha(habito_id, fecha_registro, db=db):
        raise ConflictoError("Ya existe un registro para este hábito en la fecha especificada.")

    registro = RegistroHabito(
        id=0,
        habito_id=habito_id,
        fecha_registro=fecha_registro,
        completado=completado,
        valor_medido=valor_medido,
        nota=nota,
        creado_en=datetime.now(),
    )
    return registro_repository.guardar(registro, db=db)


def listar_registros_habito(
    usuario_id: int | None = None,
    db: Session | None = None,
) -> list[RegistroHabito]:
    if usuario_id is not None:
        return registro_repository.listar_por_usuario(usuario_id, db=db)
    return registro_repository.listar(db=db)


def obtener_registro_habito(registro_id: int, db: Session | None = None) -> RegistroHabito:
    registro = registro_repository.obtener(registro_id, db=db)
    if registro is None:
        raise RecursoNoEncontradoError("Registro no encontrado.")
    return registro


def actualizar_registro_habito(
    registro_id: int,
    *,
    campos_modificados: set[str],
    completado: bool | None = None,
    valor_medido: float | None = None,
    nota: str | None = None,
    db: Session | None = None,
) -> RegistroHabito:
    registro = registro_repository.obtener(registro_id, db=db)
    if registro is None:
        raise RecursoNoEncontradoError("Registro no encontrado.")

    _rechazar_habito_archivado(registro, db)

    if "completado" in campos_modificados and completado is not None:
        registro.completado = completado

    if "valor_medido" in campos_modificados:
        registro.valor_medido = valor_medido

    if "nota" in campos_modificados:
        registro.nota = nota

    return registro_repository.actualizar(registro_id, registro, db=db)


def eliminar_registro_habito(registro_id: int, db: Session | None = None) -> None:
    registro = registro_repository.obtener(registro_id, db=db)
    if registro is None:
        raise RecursoNoEncontradoError("Registro no encontrado.")

    _rechazar_habito_archivado(registro, db)
    registro_repository.eliminar(registro_id, db=db)
