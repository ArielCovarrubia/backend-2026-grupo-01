from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from threading import Barrier

import pytest
from sqlalchemy.orm import sessionmaker

from app.domain.exceptions import ConflictoError


@pytest.mark.integration
def test_case_insensitive_duplicate_email_is_rejected(session):
    from app.application.services.usuario_service import crear_usuario

    crear_usuario(name="Ana One", email="ana@x.cl", password="clave-de-prueba-123", db=session)

    with pytest.raises(ConflictoError):
        crear_usuario(name="Ana Two", email="ANA@X.CL", password="clave-de-prueba-123", db=session)


@pytest.mark.integration
@pytest.mark.xfail(
    reason=(
        "revoke_all_sessions revokes the refresh tokens but does not increment token_version; "
        "token_version is only incremented when a password is reset."
    )
)
def test_global_logout_increments_token_version_and_revokes_refresh_tokens(session, user):
    from app.application.services.auth_service import (
        create_refresh_token,
        revoke_all_sessions,
    )
    from app.infrastructure.models.refresh_token_model import RefreshTokenModel
    from app.infrastructure.models.usuario_model import UsuarioModel

    create_refresh_token(user.id, session)
    create_refresh_token(user.id, session)
    revoke_all_sessions(user.id, session)

    stored_user = session.query(UsuarioModel).filter_by(id=user.id).one()
    tokens = session.query(RefreshTokenModel).filter_by(usuario_id=user.id).all()
    assert stored_user.token_version == 1
    assert all(token.revocado_en is not None for token in tokens)


@pytest.mark.integration
def test_repository_persists_lockout_and_token_version(session, user):
    from app.infrastructure.repositories import usuario_repository

    for _ in range(5):
        user.registrar_fallo()
    user.incrementar_token_version()
    usuario_repository.actualizar(user.id, user, db=session)
    session.expire_all()

    stored = usuario_repository.obtener(user.id, db=session)
    assert stored.intentos_fallidos == 5
    assert stored.esta_bloqueado()
    assert stored.token_version == 1


@pytest.mark.integration
def test_five_failed_logins_persist_future_lockout(session, user):
    from app.domain.usuario import Usuario
    from app.infrastructure.models.usuario_model import UsuarioModel

    domain_user = Usuario(id=user.id, name=user.name, email=user.email)
    for _ in range(5):
        domain_user.registrar_fallo()

    stored = session.query(UsuarioModel).filter_by(id=user.id).one()
    stored.bloqueado_hasta = domain_user.bloqueado_hasta
    session.commit()
    assert stored.bloqueado_hasta is not None
    assert stored.bloqueado_hasta > datetime.now()


@pytest.mark.integration
def test_failed_login_update_does_not_restore_password_changed_after_verification(session, user):
    from app.application.services.auth_service import hash_password
    from app.infrastructure.models.usuario_model import UsuarioModel
    from app.infrastructure.repositories.auth_repository import registrar_fallo_login

    nuevo_hash = hash_password("new-password-after-reset")
    stored = session.query(UsuarioModel).filter_by(id=user.id).one()
    stored.password_hash = nuevo_hash
    stored.intentos_fallidos = 0
    session.commit()

    actualizado = registrar_fallo_login(
        usuario_id=user.id,
        password_hash_verificado=user.password_hash,
        db=session,
    )

    session.refresh(stored)
    assert not actualizado
    assert stored.password_hash == nuevo_hash
    assert stored.intentos_fallidos == 0


@pytest.mark.integration
def test_concurrent_failed_logins_increment_atomically_and_lock_account(session, user):
    from app.infrastructure.models.usuario_model import UsuarioModel
    from app.infrastructure.repositories.auth_repository import registrar_fallo_login

    engine = session.get_bind()
    if engine.dialect.name != "postgresql":
        pytest.skip("Concurrent lockout regression requires PostgreSQL.")

    session_factory = sessionmaker(bind=engine)
    worker_count = 10
    barrier = Barrier(worker_count)

    def failed_login():
        barrier.wait(timeout=10)
        with session_factory() as worker_session:
            return registrar_fallo_login(
                usuario_id=user.id,
                password_hash_verificado=user.password_hash,
                db=worker_session,
            )

    with ThreadPoolExecutor(max_workers=worker_count) as executor:
        updates = list(executor.map(lambda _: failed_login(), range(worker_count)))

    session.expire_all()
    stored = session.query(UsuarioModel).filter_by(id=user.id).one()
    assert sum(updates) == 5
    assert stored.intentos_fallidos == 5
    assert stored.bloqueado_hasta is not None
    assert stored.bloqueado_hasta > datetime.now(UTC).replace(tzinfo=None)
