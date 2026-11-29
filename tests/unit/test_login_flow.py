from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from fastapi import HTTPException
from starlette.responses import Response

from app.domain.usuario import DURACION_BLOQUEO, Usuario
from app.presentation.routers import auth as auth_router
from app.presentation.schemas.auth_schema import LoginRequest


class MemoryUserRepository:
    def __init__(self, user):
        self.user = user
        self.updates = []

    def obtener_por_email(self, email, db=None):
        return self.user if self.user and self.user.email == email else None

    def actualizar(self, user_id, user, db=None):
        self.updates.append((user_id, user))
        return user


def _request(password="example-password-123"):
    return LoginRequest(email="ana@example.com", password=password)


def _patch_login(monkeypatch, user, password_is_valid):
    repository = MemoryUserRepository(user)
    monkeypatch.setattr(
        auth_router.usuario_repository, "obtener_por_email", repository.obtener_por_email
    )
    monkeypatch.setattr(auth_router.usuario_repository, "actualizar", repository.actualizar)
    monkeypatch.setattr(
        auth_router.auth_service, "verify_password", lambda *_args: password_is_valid
    )
    monkeypatch.setattr(
        auth_router.auth_service, "create_refresh_token", lambda *_args, **_kwargs: "refresh.test"
    )
    access_token = Mock(return_value="access.test")
    monkeypatch.setattr(auth_router.auth_service, "create_access_token", access_token)
    return repository, access_token


def _user():
    return Usuario(
        id=11,
        name="Ana",
        email="ana@example.com",
        password_hash="stored-hash",
    )


def test_correct_credentials_return_access_and_refresh_tokens(monkeypatch):
    user = _user()
    repository, access_token = _patch_login(monkeypatch, user, password_is_valid=True)

    tokens = auth_router.login(_request(), Response(), db=None)

    assert tokens == {"access_token": "access.test", "token_type": "bearer"}
    assert access_token.call_count == 1
    assert repository.updates[0][1].intentos_fallidos == 0


def test_incorrect_password_returns_unauthorized_and_records_failure(monkeypatch):
    user = _user()
    repository, access_token = _patch_login(monkeypatch, user, password_is_valid=False)

    with pytest.raises(HTTPException) as error:
        auth_router.login(_request("incorrect-password"), Response(), db=None)

    assert error.value.status_code == 401
    assert user.intentos_fallidos == 1
    assert repository.updates[0][0] == user.id
    access_token.assert_not_called()


def test_sixth_attempt_on_locked_account_does_not_issue_tokens(monkeypatch):
    user = _user()
    now = datetime.now(UTC).replace(tzinfo=None)
    for _ in range(5):
        user.registrar_fallo(ahora=now)
    assert user.bloqueado_hasta == now + DURACION_BLOQUEO
    repository, access_token = _patch_login(monkeypatch, user, password_is_valid=True)

    with pytest.raises(HTTPException) as error:
        auth_router.login(_request(), Response(), db=None)

    assert error.value.status_code == 401
    assert repository.updates == []
    access_token.assert_not_called()
