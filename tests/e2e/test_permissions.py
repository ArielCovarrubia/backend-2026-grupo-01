import os
import uuid

import pytest

from tests.e2e.support import skip_or_fail


@pytest.mark.e2e
def test_unauthenticated_user_owner_and_admin_permissions(api_client):
    admin_email = os.getenv("ADMIN_EMAIL") or os.getenv("SEED_ADMIN_EMAIL", "admin@example.com")
    admin_password = os.getenv("ADMIN_PASSWORD") or os.getenv("SEED_ADMIN_PASSWORD")
    if not admin_password:
        skip_or_fail("Define ADMIN_PASSWORD o SEED_ADMIN_PASSWORD para usar el admin sembrado.")

    suffix = uuid.uuid4().hex
    owner_email = f"e2e-owner-{suffix}@example.com"
    other_email = f"e2e-other-{suffix}@example.com"
    password = "e2e-permissions-password-123"

    anonymous = api_client.get("/auth/me")
    assert anonymous.status_code == 401

    owner = api_client.post(
        "/usuarios/",
        json={"name": "E2E Owner", "email": owner_email, "password": password},
    )
    other = api_client.post(
        "/usuarios/",
        json={"name": "E2E Other", "email": other_email, "password": password},
    )
    assert owner.status_code == 201, owner.text
    assert other.status_code == 201, other.text

    owner_token = _login(api_client, owner_email, password)
    other_token = _login(api_client, other_email, password)
    admin_token = _login(api_client, admin_email, admin_password)

    category = api_client.post(
        "/categorias/",
        json={"nombre": f"Perm {suffix[:12]}", "descripcion": "Categoría E2E permisos"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert category.status_code == 201, category.text

    habit = api_client.post(
        "/habitos/",
        json={
            "categoria_id": category.json()["id"],
            "nombre": f"Perm habit {suffix[:12]}",
            "frecuencia_semanal": 2,
        },
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    assert habit.status_code == 201, habit.text
    habit_id = habit.json()["id"]

    forbidden = api_client.get(
        f"/habitos/{habit_id}", headers={"Authorization": f"Bearer {other_token}"}
    )
    allowed = api_client.get(
        f"/habitos/{habit_id}", headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert forbidden.status_code == 403
    assert allowed.status_code == 200, allowed.text


def _login(client, email, password):
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return response.json()["access_token"]
