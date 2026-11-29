# Integración continua

El workflow de GitHub Actions está en `.github/workflows/ci.yml`. Se ejecuta en cada pull request y en cada push a `main`. Los pasos son secuenciales: un fallo detiene los pasos siguientes.

## Pasos del pipeline

1. Descarga el repositorio y configura Python 3.14.
2. Instala uv `0.12.24` y sincroniza las dependencias fijadas con `uv sync --frozen`.
3. Genera una clave JWT aleatoria de prueba para el job.
4. Ejecuta Ruff y comprueba el formato.
5. Ejecuta las pruebas con cobertura; el mínimo de 85 % está definido en `pyproject.toml`. PostgreSQL 16 se inicia como servicio y `TEST_DATABASE_URL` apunta a esa instancia.
6. Construye la imagen `backend-grupo-01:<SHA>` sin publicarla.
7. Sube `htmlcov/` y `coverage.xml` como artifact del workflow.

La promoción a Kubero queda señalada al final de `.github/workflows/ci.yml` para conectarla cuando Beatriz entregue esa configuración. Por ahora no se publica la imagen.

## Reproducir localmente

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
uv run pytest --cov=app --cov-report=term-missing --cov-report=html --cov-report=xml
docker build -t backend-grupo-01:local .
```

El reporte HTML queda en `htmlcov/` y el XML en `coverage.xml`. No se deben usar secretos reales en los comandos de prueba ni en los archivos del repositorio.
