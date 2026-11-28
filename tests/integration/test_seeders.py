import pytest

from app.infrastructure.models import (
    CategoriaModel,
    HabitoModel,
    RegistroHabitoModel,
    UsuarioModel,
)
from app.infrastructure.seeders.seed import SemillaError, ejecutar_seeders

ENTORNO = {
    "SEED_ADMIN_PASSWORD": "clave-admin-de-prueba",
    "SEED_USER_PASSWORD": "clave-usuario-de-prueba",
}


def contar(session) -> tuple[int, ...]:
    """Cantidad de usuarios, categorías, hábitos y registros."""
    modelos = (UsuarioModel, CategoriaModel, HabitoModel, RegistroHabitoModel)
    return tuple(session.query(modelo).count() for modelo in modelos)


def hashes(session) -> list[str]:
    usuarios = session.query(UsuarioModel).order_by(UsuarioModel.id)
    return [usuario.password_hash for usuario in usuarios]


@pytest.mark.integration
def test_seed_creates_admin_and_user_with_hashed_passwords(session):
    ejecutar_seeders(db=session, entorno=ENTORNO)

    accounts = {u.email: u for u in session.query(UsuarioModel).all()}
    assert accounts["admin@example.com"].role == "admin"
    assert accounts["demo@example.com"].role == "usuario"
    assert all(u.password_hash.startswith("$argon2id$") for u in accounts.values())
    assert contar(session) == (2, 3, 3, 2)


@pytest.mark.integration
def test_seed_twice_keeps_data_and_passwords(session):
    ejecutar_seeders(db=session, entorno=ENTORNO)
    before = hashes(session)

    ejecutar_seeders(
        db=session,
        entorno={**ENTORNO, "SEED_ADMIN_PASSWORD": "otra-clave-distinta"},
    )

    assert contar(session) == (2, 3, 3, 2)
    assert hashes(session) == before


@pytest.mark.integration
@pytest.mark.parametrize(
    "entorno",
    [
        {},
        {**ENTORNO, "SEED_ADMIN_PASSWORD": "corta"},
        {**ENTORNO, "SEED_USER_PASSWORD": " " * 12},
        {**ENTORNO, "SEED_USER_EMAIL": "admin@example.com"},
    ],
    ids=["missing_passwords", "short_password", "blank_password", "same_email"],
)
def test_seed_with_invalid_configuration_creates_nothing(session, entorno):
    with pytest.raises(SemillaError):
        ejecutar_seeders(db=session, entorno=entorno)

    assert contar(session) == (0, 0, 0, 0)


@pytest.mark.integration
@pytest.mark.parametrize(
    ("email", "role"),
    [("admin@example.com", "usuario"), ("demo@example.com", "admin")],
    ids=["admin_email_taken", "demo_email_taken"],
)
def test_seed_never_changes_the_role_of_an_existing_account(
    session, create_user, email, role
):
    create_user(email=email, role=role)

    with pytest.raises(SemillaError):
        ejecutar_seeders(db=session, entorno=ENTORNO)

    assert session.query(UsuarioModel).one().role == role
    assert contar(session) == (1, 0, 0, 0)


@pytest.mark.integration
def test_seeded_accounts_show_401_403_and_admin_access(client_sin_login, session):
    ejecutar_seeders(db=session, entorno=ENTORNO)

    def headers(email: str, password: str) -> dict:
        login = client_sin_login.post(
            "/auth/login", json={"email": email, "password": password}
        )
        assert login.status_code == 200, login.text
        return {"Authorization": f"Bearer {login.json()['access_token']}"}

    user = headers("demo@example.com", ENTORNO["SEED_USER_PASSWORD"])
    admin = headers("admin@example.com", ENTORNO["SEED_ADMIN_PASSWORD"])
    body = {"nombre": "Descanso", "descripcion": "Pausas durante el día"}

    anonymous = client_sin_login.post("/categorias/", json=body)
    forbidden = client_sin_login.post("/categorias/", json=body, headers=user)
    created = client_sin_login.post("/categorias/", json=body, headers=admin)

    assert anonymous.status_code == 401
    assert forbidden.status_code == 403
    assert created.status_code == 201