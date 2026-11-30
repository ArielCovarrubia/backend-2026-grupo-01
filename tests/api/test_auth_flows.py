import pytest


@pytest.mark.api
def test_register_login_bearer_logout_and_reject_refresh(client_sin_login, monkeypatch):
    monkeypatch.setenv("COOKIE_SECURE", "true")
    registration = client_sin_login.post(
        "/usuarios/",
        json={
            "name": "Ana Example",
            "email": "e2e-access@x.cl",
            "password": "example-password-123",
        },
    )
    assert registration.status_code == 201, registration.text

    login = client_sin_login.post(
        "/auth/login",
        json={"email": "e2e-access@x.cl", "password": "example-password-123"},
    )
    assert login.status_code == 200, login.text
    cookie = login.headers["set-cookie"].lower()
    assert "httponly" in cookie
    assert "secure" in cookie
    access_token = login.json()["access_token"]

    response = client_sin_login.get(
        "/categorias/", headers={"Authorization": f"Bearer {access_token}"}
    )
    assert response.status_code == 200

    logout = client_sin_login.post("/auth/logout")
    assert logout.status_code == 204
    refresh = client_sin_login.post("/auth/refresh")
    assert refresh.status_code == 401


@pytest.mark.api
def test_password_recovery_is_single_use_and_updates_login(client_sin_login, session):
    from app.application.services.auth_service import create_reset_token
    from app.infrastructure.repositories import usuario_repository

    client_sin_login.post(
        "/usuarios/",
        json={
            "name": "Ana Example",
            "email": "e2e-recovery@x.cl",
            "password": "old-password-123",
        },
    )

    recovery = client_sin_login.post("/auth/forgot-password", json={"email": "e2e-recovery@x.cl"})
    assert recovery.status_code == 200
    assert "token" not in recovery.json()
    usuario = usuario_repository.obtener_por_email("e2e-recovery@x.cl", db=session)
    reset_token = create_reset_token(usuario, session)
    reset_body = {"token": reset_token, "password": "new-password-123"}

    changed = client_sin_login.post("/auth/reset-password", json=reset_body)
    assert changed.status_code == 200
    reused = client_sin_login.post("/auth/reset-password", json=reset_body)
    assert reused.status_code == 400

    old_login = client_sin_login.post(
        "/auth/login",
        json={"email": "e2e-recovery@x.cl", "password": "old-password-123"},
    )
    new_login = client_sin_login.post(
        "/auth/login",
        json={"email": "e2e-recovery@x.cl", "password": "new-password-123"},
    )
    assert old_login.status_code == 401
    assert new_login.status_code == 200


@pytest.mark.api
def test_admin_category_route_requires_admin_access(client_sin_login, user, admin_user):
    from app.application.services.auth_service import create_access_token

    route = "/categorias/"
    body = {"nombre": "Admin category", "descripcion": "Created in API test"}
    assert client_sin_login.post(route, json=body).status_code == 401

    regular = client_sin_login.post(
        route,
        json=body,
        headers={"Authorization": f"Bearer {create_access_token(user.id)}"},
    )
    assert regular.status_code == 403

    admin = client_sin_login.post(
        route,
        json=body,
        headers={"Authorization": f"Bearer {create_access_token(admin_user.id)}"},
    )
    assert admin.status_code == 201


def _registrar_y_obtener(client, session, email, password):
    from app.infrastructure.repositories import usuario_repository

    registro = client.post(
        "/usuarios/", json={"name": "Ana Example", "email": email, "password": password}
    )
    assert registro.status_code == 201, registro.text
    return usuario_repository.obtener_por_email(email, db=session)


def _login_status(client, email, password):
    return client.post("/auth/login", json={"email": email, "password": password}).status_code


@pytest.mark.api
def test_reset_password_rejects_altered_expired_or_wrong_purpose_token(client_sin_login, session):
    from datetime import timedelta

    from app.application.services.auth_service import create_access_token, create_reset_token
    from app.infrastructure.security.tokens import encode_token

    email, original, nueva = "reset-invalid@x.cl", "original-password-123", "attacker-password-123"
    usuario = _registrar_y_obtener(client_sin_login, session, email, original)

    valido = create_reset_token(usuario, session)
    cabecera, cuerpo, firma = valido.split(".")
    tokens_invalidos = {
        "alterado": f"{cabecera}.{cuerpo}.{firma[:-4]}{'AAAA' if firma[-4:] != 'AAAA' else 'BBBB'}",
        "vencido": encode_token(usuario.id, "reset", timedelta(minutes=-1)),
        "otro_proposito": create_access_token(usuario.id, usuario.token_version),
    }

    for caso, token in tokens_invalidos.items():
        respuesta = client_sin_login.post(
            "/auth/reset-password", json={"token": token, "password": nueva}
        )
        assert respuesta.status_code == 400, f"{caso}: {respuesta.text}"

    assert _login_status(client_sin_login, email, original) == 200
    assert _login_status(client_sin_login, email, nueva) == 401


@pytest.mark.api
def test_reset_password_cannot_target_another_account(client_sin_login, session):
    from app.application.services.auth_service import create_reset_token

    email_a, clave_a = "reset-owner@x.cl", "owner-password-123"
    email_b, clave_b = "reset-victim@x.cl", "victim-password-123"
    usuario_a = _registrar_y_obtener(client_sin_login, session, email_a, clave_a)
    usuario_b = _registrar_y_obtener(client_sin_login, session, email_b, clave_b)
    token_a = create_reset_token(usuario_a, session)
    nueva = "changed-password-123"

    for campo_extra in ({"usuario_id": usuario_b.id}, {"email": email_b}):
        respuesta = client_sin_login.post(
            "/auth/reset-password", json={"token": token_a, "password": nueva, **campo_extra}
        )
        assert respuesta.status_code == 422, respuesta.text

    cambio = client_sin_login.post(
        "/auth/reset-password", json={"token": token_a, "password": nueva}
    )
    assert cambio.status_code == 200, cambio.text

    assert _login_status(client_sin_login, email_b, clave_b) == 200
    assert _login_status(client_sin_login, email_b, nueva) == 401
    assert _login_status(client_sin_login, email_a, nueva) == 200
