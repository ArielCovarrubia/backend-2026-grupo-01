from sqlalchemy.orm import Session

from app.application.services.auth_service import hash_password
from app.domain.exceptions import ConflictoError, RecursoNoEncontradoError
from app.domain.habito import EstadoHabito
from app.domain.usuario import Usuario
from app.infrastructure.repositories import habito_repository, usuario_repository


def crear_usuario(
    name: str,
    email: str,
    password: str,
    db: Session | None = None,
) -> Usuario:
    usuario_existente = usuario_repository.obtener_por_email(email, db=db)
    if usuario_existente is not None:
        raise ConflictoError("El usuario con este correo electrónico ya existe.")

    usuario = Usuario(
        id=0,
        name=name,
        email=email,
        password_hash=hash_password(password),
    )
    return usuario_repository.guardar(usuario, db=db)


def listar_usuarios(db: Session | None = None) -> list[Usuario]:
    return usuario_repository.listar(db=db)


def obtener_usuario(usuario_id: int, db: Session | None = None) -> Usuario:
    usuario = usuario_repository.obtener(usuario_id, db=db)
    if usuario is None:
        raise RecursoNoEncontradoError(f"No existe un usuario con el ID {usuario_id}.")
    return usuario


def actualizar_usuario(
    usuario_id: int,
    *,
    campos_modificados: set[str],
    name: str | None = None,
    email: str | None = None,
    zona_horaria: str | None = None,
    db: Session | None = None,
) -> Usuario:
    usuario_actual = usuario_repository.obtener(usuario_id, db=db)
    if usuario_actual is None:
        raise RecursoNoEncontradoError(f"No existe un usuario con el ID {usuario_id}.")

    if "name" in campos_modificados and name is not None:
        usuario_actual.name = name

    if "email" in campos_modificados and email is not None:
        usuario_con_email = usuario_repository.obtener_por_email(email, db=db)
        if usuario_con_email is not None and usuario_con_email.id != usuario_id:
            raise ConflictoError("El correo electrónico ya está en uso por otro usuario.")
        usuario_actual.email = email

    if "zona_horaria" in campos_modificados and zona_horaria is not None:
        usuario_actual.zona_horaria = zona_horaria

    return usuario_repository.actualizar(usuario_id, usuario_actual, db=db)


def eliminar_usuario(usuario_id: int, db: Session | None = None) -> None:
    usuario_existente = usuario_repository.obtener(usuario_id, db=db)
    if usuario_existente is None:
        raise RecursoNoEncontradoError(f"No existe un usuario con el ID {usuario_id}.")

    habitos_usuario = habito_repository.listar_por_usuario(usuario_id, db=db)
    habitos_no_archivados = [
        habito for habito in habitos_usuario if habito.estado != EstadoHabito.ARCHIVADO
    ]
    if habitos_no_archivados:
        raise ConflictoError(
            "No se puede eliminar el usuario mientras tenga hábitos activos o pausados."
        )

    usuario_repository.eliminar(usuario_id, db=db)
