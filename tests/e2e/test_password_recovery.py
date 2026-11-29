import re
import uuid

import pytest


@pytest.mark.e2e
def test_password_recovery_is_single_use_and_invalidates_previous_tokens(
    api_client, mailpit_client
):
    suffix = uuid.uuid4().hex
    email = f"e2e-recovery-{suffix}@example.com"
    password = "e2e-old-password-123"
    new_password = "e2e-new-password-456"

    registration = api_client.post(
        "/usuarios/",
        json={"name": "E2E Recovery", "email": email, "password": password},
    )
    assert registration.status_code == 201, registration.text

    old_access, old_refresh = _login(api_client, email, password)
    assert old_refresh

    known_response = api_client.post("/auth/forgot-password", json={"email": email})
    unknown_response = api_client.post(
        "/auth/forgot-password", json={"email": f"missing-{suffix}@example.com"}
    )
    assert known_response.status_code == 200, known_response.text
    assert unknown_response.status_code == 200, unknown_response.text
    assert known_response.json() == unknown_response.json()

    search = mailpit_client.get(
        "/api/v1/search", params={"query": f"to:{email}", "start": 0, "limit": 10}
    )
    assert search.status_code == 200, search.text
    messages = search.json()["messages"]
    assert messages, f"Mailpit no recibió el correo de recuperación para {email}."

    message = mailpit_client.get(f"/api/v1/message/{messages[0]['ID']}")
    assert message.status_code == 200, message.text
    text = message.json().get("Text", "")
    match = re.search(r"token=([A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+)", text)
    assert match, "El correo de recuperación no contiene un token JWT reconocible."
    reset_token = match.group(1)

    reset_body = {"token": reset_token, "password": new_password}
    reset = api_client.post("/auth/reset-password", json=reset_body)
    assert reset.status_code == 200, reset.text
    second_reset = api_client.post("/auth/reset-password", json=reset_body)
    assert second_reset.status_code == 400

    old_me = api_client.get("/auth/me", headers={"Authorization": f"Bearer {old_access}"})
    assert old_me.status_code == 401
    old_refresh_response = api_client.post(
        "/auth/refresh", headers={"Cookie": f"refresh_token={old_refresh}"}
    )
    assert old_refresh_response.status_code == 401

    new_login = api_client.post("/auth/login", json={"email": email, "password": new_password})
    assert new_login.status_code == 200, new_login.text


def _login(client, email, password):
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return response.json()["access_token"], response.cookies.get("refresh_token")
