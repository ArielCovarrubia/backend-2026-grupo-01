import pytest

from app.presentation.schemas import (
    CategoriaCreate,
    CategoriaResponse,
    CategoriaUpdate,
    HabitoCreate,
    HabitoResponse,
    HabitoUpdate,
    RegistroHabitoCreate,
    RegistroHabitoResponse,
    RegistroHabitoUpdate,
    UsuarioCreate,
    UsuarioResponse,
    UsuarioUpdate,
)
from app.presentation.schemas.auth_schema import (
    AuthMeResponse,
    ForgotPasswordRequest,
    LoginRequest,
    ResetPasswordRequest,
    TokenResponse,
)
from app.presentation.schemas.habito_schema import HabitoPaginadoResponse, ProgresoSemanalResponse

ESQUEMAS = [
    AuthMeResponse,
    CategoriaCreate,
    CategoriaResponse,
    CategoriaUpdate,
    ForgotPasswordRequest,
    HabitoCreate,
    HabitoPaginadoResponse,
    HabitoResponse,
    HabitoUpdate,
    LoginRequest,
    ProgresoSemanalResponse,
    RegistroHabitoCreate,
    RegistroHabitoResponse,
    RegistroHabitoUpdate,
    ResetPasswordRequest,
    TokenResponse,
    UsuarioCreate,
    UsuarioResponse,
    UsuarioUpdate,
]


@pytest.fixture
def openapi(client):
    r = client.get("/openapi.json")
    assert r.status_code == 200
    return r.json()


def test_titulo_y_version_de_la_api(openapi):
    assert openapi["info"]["title"] == "API de Seguimiento de Hábitos de Bienestar"
    assert openapi["info"]["version"] == "1.0.0"


def test_documentacion_swagger_disponible(client):
    assert client.get("/docs").status_code == 200


@pytest.mark.parametrize("esquema", ESQUEMAS, ids=lambda e: e.__name__)
def test_esquema_tiene_ejemplo_en_openapi(openapi, esquema):
    componente = openapi["components"]["schemas"][esquema.__name__]
    assert componente.get("examples"), f"{esquema.__name__} no tiene ejemplos"


@pytest.mark.parametrize("esquema", ESQUEMAS, ids=lambda e: e.__name__)
def test_ejemplos_son_validos_para_su_esquema(esquema):
    for ejemplo in esquema.model_config["json_schema_extra"]["examples"]:
        esquema.model_validate(ejemplo)


def test_todos_los_errores_documentados_tienen_ejemplo(openapi):
    total = 0
    for ruta, operaciones in openapi["paths"].items():
        for metodo, operacion in operaciones.items():
            for codigo, respuesta in operacion["responses"].items():
                if codigo in ("400", "404", "409", "422"):
                    total += 1
                    contenido = respuesta["content"]["application/json"]
                    assert "error" in contenido["example"], f"{metodo} {ruta} {codigo}"
    assert total > 0


def test_ejemplo_de_creacion_funciona_contra_la_api(client):
    ejemplo = UsuarioCreate.model_config["json_schema_extra"]["examples"][0]
    assert client.post("/usuarios/", json=ejemplo).status_code == 201


def test_ejemplos_de_registro_y_login_funcionan_juntos(client_sin_login):
    registro = UsuarioCreate.model_config["json_schema_extra"]["examples"][0]
    login = LoginRequest.model_config["json_schema_extra"]["examples"][0]
    assert client_sin_login.post("/usuarios/", json=registro).status_code == 201

    respuesta = client_sin_login.post("/auth/login", json=login)

    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["token_type"] == "bearer"


def test_swagger_conserva_la_autorizacion_entre_recargas(client):
    assert "persistAuthorization" in client.get("/docs").text


def test_operaciones_protegidas_usan_un_esquema_de_seguridad_publicado(client):
    esquema = client.get("/openapi.json").json()
    publicados = set(esquema["components"]["securitySchemes"])

    referenciados = {
        nombre
        for operaciones in esquema["paths"].values()
        for operacion in operaciones.values()
        for requisito in operacion.get("security", [])
        for nombre in requisito
    }

    assert referenciados <= publicados
    assert esquema["paths"]["/categorias/"]["get"]["security"] == [{"bearerAuth": []}]
    assert esquema["paths"]["/auth/me"]["get"]["security"] == [{"bearerAuth": []}]
