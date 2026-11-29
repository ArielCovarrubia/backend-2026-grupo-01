from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from app.domain.exceptions import TokenInvalido
from app.presentation.schemas.usuario_schema import UsuarioCreate


def test_registration_dto_rejects_short_password():
    with pytest.raises(ValidationError):
        UsuarioCreate(name="Ana Example", email="ana@example.com", password="short")


def test_registration_dto_requires_password():
    with pytest.raises(ValidationError):
        UsuarioCreate(name="Ana Example", email="ana@example.com")


def test_registration_dto_keeps_password_spaces():
    dto = UsuarioCreate(
        name="Ana Example", email="ana@example.com", password="  clave con espacios  "
    )
    assert dto.password == "  clave con espacios  "


def test_registration_dto_forbids_extra_fields():
    with pytest.raises(ValidationError):
        UsuarioCreate(
            name="Ana Example",
            email="ana@example.com",
            password="example-password-123",
            extra="unexpected",
        )


def test_argon2id_hashes_use_distinct_salts_and_verify_password():
    from app.application.services.auth_service import hash_password, verify_password

    password = "example-password-123"
    first_hash = hash_password(password)
    second_hash = hash_password(password)

    assert first_hash != second_hash
    assert first_hash.startswith("$argon2id$")
    assert second_hash.startswith("$argon2id$")
    assert verify_password(password, first_hash)
    assert verify_password(password, second_hash)


def test_tampered_jwt_signature_raises_token_invalido():
    from app.application.services.auth_service import (
        create_access_token,
        decode_token,
    )

    header, payload, signature = create_access_token(1).split(".")
    first = "A" if signature[0] != "A" else "B"
    tampered = f"{header}.{payload}.{first}{signature[1:]}"
    with pytest.raises(TokenInvalido):
        decode_token(tampered, "access")


def test_expired_token_raises_token_invalido(monkeypatch):
    import jwt
    import jwt.api_jwt

    import app.infrastructure.security.tokens as token_module

    class FrozenDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            now = datetime(2026, 11, 29, 12, tzinfo=UTC)
            return now if tz else now.replace(tzinfo=None)

    monkeypatch.setattr(jwt.api_jwt, "datetime", FrozenDateTime)
    expired = jwt.encode(
        {
            "sub": "1",
            "type": "access",
            "iat": int(datetime(2026, 11, 29, 12, tzinfo=UTC).timestamp()),
            "exp": int(datetime(2026, 11, 29, 11, tzinfo=UTC).timestamp()),
            "jti": "fixed-test-id",
        },
        token_module.SECRET_KEY,
        algorithm=token_module.ALGORITHM,
    )
    with pytest.raises(TokenInvalido):
        token_module.decode_token(expired, "access")


def test_access_token_is_rejected_as_reset_token():
    from app.application.services.auth_service import create_access_token, decode_token

    with pytest.raises(TokenInvalido):
        decode_token(create_access_token(1), "reset")
