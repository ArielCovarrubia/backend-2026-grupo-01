from datetime import UTC, datetime

from sqlalchemy import and_, case, or_, update
from sqlalchemy.orm import Session

from app.domain.usuario import DURACION_BLOQUEO, MAX_INTENTOS_FALLIDOS
from app.infrastructure.models.password_reset_token_model import PasswordResetTokenModel
from app.infrastructure.models.refresh_token_model import RefreshTokenModel
from app.infrastructure.models.usuario_model import UsuarioModel


def registrar_fallo_login(
    *,
    usuario_id: int,
    password_hash_verificado: str | None,
    db: Session,
) -> bool:
    ahora = datetime.now(UTC).replace(tzinfo=None)

    bloqueo_vencido = and_(
        UsuarioModel.bloqueado_hasta.is_not(None),
        UsuarioModel.bloqueado_hasta <= ahora,
    )
    bloqueo_disponible = or_(
        UsuarioModel.bloqueado_hasta.is_(None),
        UsuarioModel.bloqueado_hasta <= ahora,
    )

    intentos_nuevos = case(
        (bloqueo_vencido, 1),
        else_=UsuarioModel.intentos_fallidos + 1,
    )
    bloqueo_nuevo = case(
        (intentos_nuevos >= MAX_INTENTOS_FALLIDOS, ahora + DURACION_BLOQUEO),
        (bloqueo_vencido, None),
        else_=UsuarioModel.bloqueado_hasta,
    )

    consulta = (
        update(UsuarioModel)
        .where(
            UsuarioModel.id == usuario_id,
            UsuarioModel.password_hash == password_hash_verificado,
            bloqueo_disponible,
        )
        .values(
            intentos_fallidos=intentos_nuevos,
            bloqueado_hasta=bloqueo_nuevo,
        )
        .execution_options(synchronize_session=False)
    )

    try:
        resultado = db.execute(consulta)
        db.commit()
        return resultado.rowcount == 1
    except Exception:
        db.rollback()
        raise


def reiniciar_intentos_login(
    *,
    usuario_id: int,
    password_hash_verificado: str,
    db: Session,
) -> bool:
    consulta = (
        update(UsuarioModel)
        .where(
            UsuarioModel.id == usuario_id,
            UsuarioModel.password_hash == password_hash_verificado,
        )
        .values(intentos_fallidos=0, bloqueado_hasta=None)
        .execution_options(synchronize_session=False)
    )

    try:
        resultado = db.execute(consulta)
        db.commit()
        return resultado.rowcount == 1
    except Exception:
        db.rollback()
        raise


def guardar_refresh_token(
    *,
    jti: str,
    usuario_id: int,
    token_hash: str,
    expira_en: datetime,
    db: Session,
) -> None:
    db.add(
        RefreshTokenModel(
            jti=jti,
            usuario_id=usuario_id,
            token_hash=token_hash,
            expira_en=expira_en,
        )
    )
    db.commit()


def rotar_refresh_token(
    *,
    jti_actual: str,
    hash_actual: str,
    jti_nuevo: str,
    hash_nuevo: str,
    expira_nuevo: datetime,
    db: Session,
) -> bool:
    registro = db.query(RefreshTokenModel).filter(RefreshTokenModel.jti == jti_actual).first()
    if registro is None:
        return False

    ahora = datetime.now(UTC).replace(tzinfo=None)
    if registro.revocado_en is not None or registro.token_hash != hash_actual:
        db.query(RefreshTokenModel).filter(
            RefreshTokenModel.familia_id == registro.familia_id,
            RefreshTokenModel.revocado_en.is_(None),
        ).update({"revocado_en": ahora})
        db.commit()
        return False

    actualizados = (
        db.query(RefreshTokenModel)
        .filter(
            RefreshTokenModel.jti == jti_actual,
            RefreshTokenModel.revocado_en.is_(None),
            RefreshTokenModel.token_hash == hash_actual,
        )
        .update({"revocado_en": ahora})
    )
    if actualizados != 1:
        db.rollback()
        return False

    db.add(
        RefreshTokenModel(
            jti=jti_nuevo,
            familia_id=registro.familia_id,
            usuario_id=registro.usuario_id,
            token_hash=hash_nuevo,
            expira_en=expira_nuevo,
        )
    )
    db.commit()
    return True


def revocar_refresh_token(*, jti: str, token_hash: str, db: Session) -> bool:
    registro = (
        db.query(RefreshTokenModel)
        .filter(
            RefreshTokenModel.jti == jti,
            RefreshTokenModel.revocado_en.is_(None),
            RefreshTokenModel.token_hash == token_hash,
        )
        .first()
    )
    if registro is None:
        return False
    registro.revocado_en = datetime.now(UTC).replace(tzinfo=None)
    db.commit()
    return True


def incrementar_token_version(usuario_id: int, db: Session, commit: bool = True) -> None:
    """Invalida todos los access token emitidos con la versión anterior."""
    db.query(UsuarioModel).filter(UsuarioModel.id == usuario_id).update(
        {"token_version": UsuarioModel.token_version + 1}
    )
    if commit:
        db.commit()


def revocar_todas_las_sesiones(usuario_id: int, db: Session, commit: bool = True) -> None:
    db.query(RefreshTokenModel).filter(
        RefreshTokenModel.usuario_id == usuario_id,
        RefreshTokenModel.revocado_en.is_(None),
    ).update({"revocado_en": datetime.now(UTC).replace(tzinfo=None)})
    if commit:
        db.commit()


def guardar_token_reset(*, jti: str, usuario_id: int, expira_en: datetime, db: Session) -> None:
    db.add(
        PasswordResetTokenModel(
            jti=jti,
            usuario_id=usuario_id,
            expira_en=expira_en,
        )
    )
    db.commit()


def consumir_token_reset(
    *,
    jti: str,
    usuario_id: int,
    password_hash: str,
    db: Session,
) -> bool:
    ahora = datetime.now(UTC).replace(tzinfo=None)
    consumidos = (
        db.query(PasswordResetTokenModel)
        .filter(
            PasswordResetTokenModel.jti == jti,
            PasswordResetTokenModel.usuario_id == usuario_id,
            PasswordResetTokenModel.usado_en.is_(None),
        )
        .update({"usado_en": ahora})
    )
    if consumidos != 1:
        db.rollback()
        return False

    usuario = db.query(UsuarioModel).filter(UsuarioModel.id == usuario_id).first()
    if usuario is None:
        db.rollback()
        return False

    usuario.password_hash = password_hash
    usuario.token_version += 1
    usuario.intentos_fallidos = 0
    usuario.bloqueado_hasta = None
    db.query(PasswordResetTokenModel).filter(
        PasswordResetTokenModel.usuario_id == usuario_id,
        PasswordResetTokenModel.usado_en.is_(None),
    ).update({"usado_en": ahora})
    revocar_todas_las_sesiones(usuario_id, db, commit=False)
    db.commit()
    return True


def contar_solicitudes_reset_recientes(usuario_id: int, desde: datetime, db: Session) -> int:
    return (
        db.query(PasswordResetTokenModel)
        .filter(
            PasswordResetTokenModel.usuario_id == usuario_id,
            PasswordResetTokenModel.expira_en >= desde,
        )
        .count()
    )
