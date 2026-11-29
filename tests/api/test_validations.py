from datetime import date

import pytest

from tests.conftest import CLAVE_VALIDA


@pytest.mark.parametrize("value", ["NaN", "Infinity", "-Infinity", -1, 1_000_001])
def test_invalid_measured_values_return_422(client, habito, value):
    response = client.post(
        "/registros/",
        json={
            "habito_id": habito["id"],
            "fecha_registro": date.today().isoformat(),
            "valor_medido": value,
        },
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    ("method", "description"),
    [("create", ""), ("create", "   "), ("update", ""), ("update", "   ")],
)
def test_empty_category_descriptions_return_422(client, categoria, method, description):
    if method == "create":
        response = client.post(
            "/categorias/",
            json={"nombre": "Another category", "descripcion": description},
        )
    else:
        response = client.put(f"/categorias/{categoria['id']}", json={"descripcion": description})

    assert response.status_code == 422


@pytest.mark.parametrize(
    ("method", "priority"),
    [("create", 0), ("create", 6), ("update", 0), ("update", 6)],
)
def test_category_priority_out_of_range_returns_422(client, categoria, method, priority):
    if method == "create":
        response = client.post(
            "/categorias/",
            json={
                "nombre": "Priority category",
                "descripcion": "Valid",
                "orden_prioridad": priority,
            },
        )
    else:
        response = client.put(f"/categorias/{categoria['id']}", json={"orden_prioridad": priority})

    assert response.status_code == 422


def test_email_longer_than_100_characters_returns_422(client_sin_login):
    email = "x@" + "a." * 50 + "com"
    assert len(email) > 100

    response = client_sin_login.post(
        "/usuarios/",
        json={"name": "Valid User", "email": email, "password": CLAVE_VALIDA},
    )

    assert response.status_code == 422


def test_invalid_iana_timezone_returns_422(client, usuario):
    response = client.put(f"/usuarios/{usuario['id']}", json={"zona_horaria": "Not/A_Real_Zone"})

    assert response.status_code == 422


def test_names_collapse_internal_whitespace_without_changing_password(client, client_sin_login):
    password = "  my-password-value  "
    registration = client_sin_login.post(
        "/usuarios/",
        json={
            "name": "  Ana\t María   Pérez  ",
            "email": "spacing-user@x.cl",
            "password": password,
        },
    )
    assert registration.status_code == 201, registration.text
    assert registration.json()["name"] == "Ana María Pérez"

    updated_user = client.put(
        f"/usuarios/{registration.json()['id']}",
        json={"name": "  Ana\t María   Pérez  "},
    )
    assert updated_user.status_code == 200, updated_user.text
    assert updated_user.json()["name"] == "Ana María Pérez"

    login_user = client.post(
        "/auth/login", json={"email": "spacing-user@x.cl", "password": password}
    )
    assert login_user.status_code == 200, login_user.text

    category = client.post(
        "/categorias/",
        json={"nombre": "  Aire\t libre  ", "descripcion": "Valid description"},
    )
    assert category.status_code == 201, category.text
    assert category.json()["nombre"] == "Aire libre"

    updated_category = client.put(
        f"/categorias/{category.json()['id']}", json={"nombre": "  Aire\t libre  "}
    )
    assert updated_category.status_code == 200, updated_category.text
    assert updated_category.json()["nombre"] == "Aire libre"

    habit = client.post(
        "/habitos/",
        json={
            "categoria_id": category.json()["id"],
            "nombre": "  Caminata\t diaria  ",
            "frecuencia_semanal": 3,
        },
        params={"usuario_id": registration.json()["id"]},
    )
    assert habit.status_code == 201, habit.text
    assert habit.json()["nombre"] == "Caminata diaria"

    updated_habit = client.put(
        f"/habitos/{habit.json()['id']}", json={"nombre": "  Caminata\t diaria  "}
    )
    assert updated_habit.status_code == 200, updated_habit.text
    assert updated_habit.json()["nombre"] == "Caminata diaria"
