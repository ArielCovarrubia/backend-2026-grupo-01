# Integración continua

Hay dos workflows de GitHub Actions: `.github/workflows/ci.yml` (verificación) y `.github/workflows/publish-ghcr.yml` (publicación de la imagen). La imagen solo se publica si el CI terminó en éxito.

## Workflow de CI

Se ejecuta en cada pull request y en cada push a `main`. Tiene dos jobs; el segundo solo corre si el primero pasó, y un fallo detiene los pasos siguientes.

### Job `verify`

1. Descarga el repositorio y configura Python 3.14.
2. Instala uv `0.12.24` y sincroniza las dependencias fijadas con `uv sync --frozen`.
3. Genera una clave JWT aleatoria de prueba para el job.
4. Ejecuta Ruff y comprueba el formato.
5. Ejecuta las pruebas unitarias, de integración y de API con cobertura (`pytest -m "not e2e"`); el mínimo de 85 % está definido en `pyproject.toml`. PostgreSQL 16 se inicia como servicio y `TEST_DATABASE_URL` apunta a esa instancia.
6. Construye la imagen `backend-grupo-01:<SHA>` sin publicarla.
7. Sube `htmlcov/` y `coverage.xml` como artifact del workflow.

### Job `e2e`

Prueba la API real por HTTP, con los mismos contenedores que usa el proyecto:

1. Instala Python 3.14 y uv, y sincroniza las dependencias.
2. Crea un `.env` a partir de `.env.example` con secretos aleatorios generados en ese momento (clave de PostgreSQL, clave JWT y claves de las cuentas sembradas). Los valores se enmascaran en los logs y nunca se guardan en el repositorio.
3. Levanta la API, PostgreSQL y Mailpit con `docker compose up --build --wait api mailpit` y espera a que `/health` responda.
4. Ejecuta el seeder dentro del contenedor de la API para crear el administrador y el usuario de prueba.
5. Ejecuta `pytest tests/e2e -m e2e` con `E2E_REQUIRED=true`. Con esa variable, si la API o Mailpit no responden, la prueba falla en lugar de omitirse, así que los tres escenarios no pueden pasar en silencio sin ejecutarse.
6. Si algo falla, muestra los logs de los contenedores. Sube `e2e-results.xml` como artifact y apaga los contenedores siempre, incluso tras un fallo.

La promoción a Kubero queda señalada al final de `ci.yml` para conectarla cuando Beatriz entregue esa configuración.

## Publicación de la imagen

`publish-ghcr.yml` publica la imagen en `ghcr.io/arielcovarrubia/backend-2026-grupo-01` y no se ejecuta por sí solo en cada push:

- **Después de un CI exitoso en `main`:** se dispara con `workflow_run` cuando el workflow `CI` termina, y solo continúa si su conclusión es `success` y se originó en un push. Si el CI falla, no se publica nada.
- **Con un tag `v*` o de forma manual:** antes de construir comprueba con `gh run list` que exista una ejecución exitosa del CI para ese mismo commit. Si no existe, el workflow falla y no publica.

Etiquetas generadas:

- `sha-<commit completo>`: siempre, con el commit que el CI validó. En un `workflow_run`, `github.sha` apunta al último commit de `main`, que puede ser distinto del validado, por eso se usa `head_sha`.
- `latest`: solo cuando la publicación viene de un CI exitoso en `main`.
- El nombre del tag (por ejemplo `v1.0`) cuando se publica por un tag.

Un workflow con `workflow_run` solo se ejecuta desde la versión que está en la rama por defecto. Por eso el comportamiento completo se comprueba después de integrar este cambio a `main`: un push con CI verde debe disparar la publicación, y uno con CI en rojo no.

## Reproducir localmente

### Verificación

Con Docker disponible, levanta PostgreSQL para pruebas en una terminal:

```bash
docker run --rm --name habitos-ci-db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=ci-test-password \
  -e POSTGRES_DB=habitos_test \
  -p 5432:5432 postgres:16-alpine
```

En otra terminal, desde la raíz del repositorio, ejecuta los pasos equivalentes:

```bash
uv sync --frozen
export TEST_DATABASE_URL='postgresql+psycopg://postgres:ci-test-password@localhost:5432/habitos_test'
export JWT_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
uv run ruff check .
uv run ruff format --check .
uv run pytest -m "not e2e" --cov=app --cov-report=term-missing --cov-report=html --cov-report=xml
docker build -t backend-grupo-01:local .
```

El reporte HTML queda en `htmlcov/` y el XML en `coverage.xml`.

### Pruebas E2E

Copia `.env.example` a `.env`, completa `POSTGRES_PASSWORD`, `JWT_SECRET_KEY`, `SEED_ADMIN_PASSWORD` y `SEED_USER_PASSWORD` con valores de prueba, y levanta el stack:

```bash
cp .env.example .env
docker compose up --build --wait api mailpit
docker compose exec -T api python -m app.infrastructure.seeders.seed
```

Luego ejecuta los tres escenarios con las mismas variables que usa el CI:

```bash
export E2E_REQUIRED=true
export E2E_BASE_URL=http://localhost:8000
export MAILPIT_URL=http://localhost:8025
export ADMIN_EMAIL=admin@example.com
export ADMIN_PASSWORD='<el valor de SEED_ADMIN_PASSWORD>'
uv run pytest tests/e2e -m e2e -v -rs
docker compose down -v
```

Sin `E2E_REQUIRED`, los E2E se omiten cuando la API no está levantada, lo que permite correr la suite completa en local sin Docker.

No se deben usar secretos reales en los comandos de prueba ni en los archivos del repositorio.
