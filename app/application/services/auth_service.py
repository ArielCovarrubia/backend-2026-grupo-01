import os
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.domain.exceptions import TokenInvalido
from app.domain.usuario import Usuario
from app.infrastructure.repositories import auth_repository, usuario_repository
from app.infrastructure.security.passwords import hash_password, verify_password
from app.infrastructure.security.tokens import decode_token, encode_token, hash_token

ACCESS_TOKEN_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15"))
REFRESH_TOKEN_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
RESET_TOKEN_MINUTES = int(os.getenv("RESET_TOKEN_EXPIRE_MINUTES", "15"))

__all__ = [
    "ACCESS_TOKEN_MINUTES",
    "REFRESH_TOKEN_DAYS",
    "RESET_TOKEN_MINUTES",
    "authenticate_user",
    "create_access_token",
    "create_refresh_token",
    "create_reset_token",
    "decode_token",
    "hash_password",
    "reset_password",
    "revoke_all_sessions",
    "revoke_refresh_token",
    "recent_reset_requests",
    "rotate_refresh_token",
    "verify_password",
]


def authenticate_user(email: str, password: str, db: Session) -> Usuario | None:
    usuario = usuario_repository.obtener_por_email(email, db=db)
    if usuario is None or usuario.esta_bloqueado():
        return None

    if not usuario.password_hash or not verify_password(password, usuario.password_hash):
        auth_repository.registrar_fallo_login(
            usuario_id=usuario.id,
            password_hash_verificado=usuario.password_hash,
            db=db,
        )
        return None

    if not auth_repository.reiniciar_intentos_login(
        usuario_id=usuario.id,
        password_hash_verificado=usuario.password_hash,
        db=db,
    ):
        return None

    return usuario


def _now() -> datetime:
    return datetime.now(UTC)


def _expiration(token: str, token_type: str) -> datetime:
    """Vencimiento de un token propio, en UTC sin zona para la base de datos."""
    exp = decode_token(token, token_type)["exp"]
    return datetime.fromtimestamp(exp, tz=UTC).replace(tzinfo=None)


def create_access_token(usuario_id: int, token_version: int = 0) -> str:
    return encode_token(
        usuario_id,
        "access",
        timedelta(minutes=ACCESS_TOKEN_MINUTES),
        token_version=token_version,
    )


def create_refresh_token(
    usuario_id: int,
    db: Session,
    token_version: int = 0,
) -> str:
    jti = str(uuid.uuid4())
    token = encode_token(
        usuario_id,
        "refresh",
        timedelta(days=REFRESH_TOKEN_DAYS),
        jti,
        token_version,
    )
    auth_repository.guardar_refresh_token(
        jti=jti,
        usuario_id=usuario_id,
        token_hash=hash_token(token),
        expira_en=_expiration(token, "refresh"),
        db=db,
    )
    return token


def rotate_refresh_token(token: str, db: Session) -> tuple[str, str] | None:
    try:
        payload = decode_token(token, "refresh")
    except TokenInvalido:
        return None
    jti_nuevo = str(uuid.uuid4())
    nuevo = encode_token(
        int(payload["sub"]),
        "refresh",
        timedelta(days=REFRESH_TOKEN_DAYS),
        jti_nuevo,
        int(payload.get("tv", 0)),
    )
    creado = auth_repository.rotar_refresh_token(
        jti_actual=payload["jti"],
        hash_actual=hash_token(token),
        jti_nuevo=jti_nuevo,
        hash_nuevo=hash_token(nuevo),
        expira_nuevo=_expiration(nuevo, "refresh"),
        db=db,
    )
    if not creado:
        return None
    return nuevo, payload["sub"]


def revoke_refresh_token(token: str, db: Session) -> bool:
    try:
        payload = decode_token(token, "refresh")
    except TokenInvalido:
        return False
    return auth_repository.revocar_refresh_token(
        jti=payload["jti"],
        token_hash=hash_token(token),
        db=db,
    )


def revoke_all_sessions(usuario_id: int, db: Session, commit: bool = True) -> None:
    """Cierra todas las sesiones: revoca los refresh y deja inválidos los access vigentes."""
    auth_repository.incrementar_token_version(usuario_id, db, commit=False)
    auth_repository.revocar_todas_las_sesiones(usuario_id, db, commit=commit)


def create_reset_token(usuario: Usuario, db: Session) -> str:
    jti = str(uuid.uuid4())
    token = encode_token(usuario.id, "reset", timedelta(minutes=RESET_TOKEN_MINUTES), jti)
    auth_repository.guardar_token_reset(
        jti=jti,
        usuario_id=usuario.id,
        expira_en=_expiration(token, "reset"),
        db=db,
    )
    return token


def reset_password(token: str, new_password: str, db: Session) -> bool:
    try:
        payload = decode_token(token, "reset")
    except TokenInvalido:
        return False
    return auth_repository.consumir_token_reset(
        jti=payload["jti"],
        usuario_id=int(payload["sub"]),
        password_hash=hash_password(new_password),
        db=db,
    )


def recent_reset_requests(usuario_id: int, db: Session) -> int:
    cutoff = _now().replace(tzinfo=None) - timedelta(minutes=RESET_TOKEN_MINUTES)
    return auth_repository.contar_solicitudes_reset_recientes(usuario_id, cutoff, db)
