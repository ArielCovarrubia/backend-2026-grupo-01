import os
import uuid
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from tests.e2e.support import skip_or_fail


def _admin_credentials():
    email = os.getenv("ADMIN_EMAIL") or os.getenv("SEED_ADMIN_EMAIL", "admin@example.com")
    password = os.getenv("ADMIN_PASSWORD") or os.getenv("SEED_ADMIN_PASSWORD")
    if not password:
        skip_or_fail("Define ADMIN_PASSWORD o SEED_ADMIN_PASSWORD para usar el admin sembrado.")
    return email, password


def _login(client, email, password):
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return response.json()["access_token"], response.cookies.get("refresh_token")


@pytest.mark.e2e
def test_user_can_register_track_habits_refresh_and_logout(api_client):
    admin_email, admin_password = _admin_credentials()
    suffix = uuid.uuid4().hex
    email = f"e2e-access-{suffix}@example.com"
    password = "e2e-password-12345"

    registration = api_client.post(
        "/usuarios/",
        json={"name": "E2E User", "email": email, "password": password},
    )
    assert registration.status_code == 201, registration.text
    user_id = registration.json()["id"]

    user_token, user_refresh = _login(api_client, email, password)
    user_headers = {"Authorization": f"Bearer {user_token}"}
    me = api_client.get("/auth/me", headers=user_headers)
    assert me.status_code == 200, me.text
    assert me.json()["id"] == user_id

    admin_token, _ = _login(api_client, admin_email, admin_password)
    category_response = api_client.post(
        "/categorias/",
        json={"nombre": f"E2E {suffix[:12]}", "descripcion": "Categoría de prueba E2E"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert category_response.status_code == 201, category_response.text
    category_id = category_response.json()["id"]

    habit_response = api_client.post(
        "/habitos/",
        json={
            "categoria_id": category_id,
            "nombre": f"Caminar {suffix[:12]}",
            "frecuencia_semanal": 3,
        },
        headers=user_headers,
    )
    assert habit_response.status_code == 201, habit_response.text
    habit_id = habit_response.json()["id"]

    record_response = api_client.post(
        "/registros/",
        json={
            "habito_id": habit_id,
            "fecha_registro": datetime.now(ZoneInfo("America/Santiago")).date().isoformat(),
            "completado": True,
            "nota": "Registro E2E",
        },
        headers=user_headers,
    )
    assert record_response.status_code == 201, record_response.text

    listed = api_client.get(
        "/habitos/",
        params={"categoria_id": category_id, "estado": "ACTIVO", "pagina": 1, "limite": 10},
        headers=user_headers,
    )
    assert listed.status_code == 200, listed.text
    payload = listed.json()
    assert payload["total"] == 1
    assert payload["pagina"] == 1
    assert [item["id"] for item in payload["items"]] == [habit_id]

    assert user_refresh
    refreshed = api_client.post(
        "/auth/refresh", headers={"Cookie": f"refresh_token={user_refresh}"}
    )
    assert refreshed.status_code == 200, refreshed.text
    rotated_refresh = refreshed.cookies.get("refresh_token")
    assert rotated_refresh

    logout = api_client.post("/auth/logout", headers={"Cookie": f"refresh_token={rotated_refresh}"})
    assert logout.status_code == 204
    rejected = api_client.post(
        "/auth/refresh", headers={"Cookie": f"refresh_token={rotated_refresh}"}
    )
    assert rejected.status_code == 401
