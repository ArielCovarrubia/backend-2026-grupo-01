from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from fastapi import HTTPException
from starlette.responses import Response

from app.domain.usuario import DURACION_BLOQUEO, Usuario
from app.presentation.routers import auth as auth_router
from app.presentation.schemas.auth_schema import LoginRequest


def _request(password="example-password-123"):
    return LoginRequest(email="ana@example.com", password=password)


def _patch_login(monkeypatch, user):
    authenticate = Mock(return_value=user)
    monkeypatch.setattr(auth_router.auth_service, "authenticate_user", authenticate)
    monkeypatch.setattr(
        auth_router.auth_service, "create_refresh_token", lambda *_args, **_kwargs: "refresh.test"
    )
    access_token = Mock(return_value="access.test")
    monkeypatch.setattr(auth_router.auth_service, "create_access_token", access_token)
    return authenticate, access_token


def _user():
    return Usuario(
        id=11,
        name="Ana",
        email="ana@example.com",
        password_hash="stored-hash",
    )


def test_correct_credentials_return_access_and_refresh_tokens(monkeypatch):
    user = _user()
    authenticate, access_token = _patch_login(monkeypatch, user)

    tokens = auth_router.login(_request(), Response(), db=None)

    assert tokens == {"access_token": "access.test", "token_type": "bearer"}
    authenticate.assert_called_once()
    assert access_token.call_count == 1


def test_incorrect_password_returns_unauthorized_and_records_failure(monkeypatch):
    authenticate, access_token = _patch_login(monkeypatch, None)

    with pytest.raises(HTTPException) as error:
        auth_router.login(_request("incorrect-password"), Response(), db=None)

    assert error.value.status_code == 401
    authenticate.assert_called_once()
    access_token.assert_not_called()


def test_sixth_attempt_on_locked_account_does_not_issue_tokens(monkeypatch):
    user = _user()
    now = datetime.now(UTC).replace(tzinfo=None)
    for _ in range(5):
        user.registrar_fallo(ahora=now)
    assert user.bloqueado_hasta == now + DURACION_BLOQUEO
    authenticate, access_token = _patch_login(monkeypatch, None)

    with pytest.raises(HTTPException) as error:
        auth_router.login(_request(), Response(), db=None)

    assert error.value.status_code == 401
    authenticate.assert_called_once()
    access_token.assert_not_called()
