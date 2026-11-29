# Pruebas manuales y control de calidad

Este directorio conserva los casos manuales y el historial unificado de defectos de la API.

## Artefactos vigentes

- `postman/backend-grupo-01.postman_collection.json`: colección Postman vigente. No se mantiene una copia duplicada en `test_manual/`.
- `postman/backend-grupo-01.postman_environment.json`: variables para la URL de la API y Mailpit, credenciales de prueba del administrador, credenciales temporales, tokens e IDs generados al ejecutar la colección.
- `casos_prueba_e5.md`: casos manuales cotejados con las rutas expuestas por OpenAPI.
- `bugs_found.md`: historial unificado de bugs manuales y de pruebas automatizadas.

Configura `admin_email` y `admin_password` con las credenciales de prueba del usuario administrador sembrado. La colección genera un correo único por ejecución, guarda tokens e IDs en el environment y lee el token de recuperación desde Mailpit.

## Preparación

Desde la raíz del repositorio:

```bash
uv sync --group dev
uv run alembic upgrade head
uv run python -m app.infrastructure.seeders.seed
uv run uvicorn app.main:app --reload
```

Para ejecutar la colección, inicia también Mailpit y configura `base_url` y `mailpit_url` en el environment de Postman. Completa `admin_email` y `admin_password` con los valores de `SEED_ADMIN_EMAIL` y `SEED_ADMIN_PASSWORD`. En HTTP local, ajusta `COOKIE_SECURE=false`; en HTTPS conserva `true`.

## Pruebas automatizadas

```bash
uv run pytest tests/api -q
uv run pytest -m integration -q
uv run pytest tests/e2e -m e2e -q
uv run pytest -q
```

Las pruebas están organizadas en `tests/api/`, `tests/integration/`, `tests/unit/` y `tests/e2e/`. La suite de persistencia que reinicia un servidor está en `tests/integration/test_persistencia.py`.
