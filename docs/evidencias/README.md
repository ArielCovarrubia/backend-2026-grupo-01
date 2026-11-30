Commit SHA de referencia: `6b9fc4de584ab4d161c227b7676fba06b3896776`

# Matriz de evidencias

Las salidas de verificación de esta carpeta se generaron contra el commit indicado en la primera línea de cada archivo, con Python 3.15.2 y uv; el CI usa Python 3.14. Los E2E se ejecutaron con Docker Compose y `E2E_REQUIRED=true`. Los commits listados son referencias verificables en el repositorio.

| Requisito | Evidencia (archivo o enlace) | Commit | Estado |
| --- | --- | --- | --- |
| Retroalimentación | [docs/retroalimentacion.md](../retroalimentacion.md) | Commits y PR citados en cada fila | Completada con las 4 observaciones recibidas (R-01 a R-04), cada una con su cambio, commit o PR y prueba |
| Capas y documentación | `app/`, [README.md](../../README.md), [docs/ci.md](../ci.md) | `99d5bbe`, `af964ab` | Parcial; revisar contra la rúbrica completa |
| Contenedores | [Dockerfile](../../Dockerfile), [docker-compose.yml](../../docker-compose.yml), [verificación](docker_compose_verification.txt) | `9b2d38c` | Cumplido: build desde copia limpia, migraciones, seeder y datos persistentes al recrear la API |
| Registro, login y permisos | `tests/api/test_auth_flows.py`, `tests/api/test_auth_authorization.py`, `tests/e2e/test_permissions.py` | `c609a9d`, `e7b86c9` | Cumplido: pruebas API y E2E de permisos pasan |
| JWT, refresh y logout | `tests/unit/test_auth_security.py`, `tests/integration/test_user_auth_persistence.py`, `tests/api/test_auth_flows.py` | `7dfb92a`, `c154920`, `11d53ed` | Cumplido: pruebas unitarias, de integración y API pasan; el cierre global de sesiones incrementa `token_version` y revoca los refresh (sin xfail) |
| Recuperación de contraseña | `tests/api/test_auth_flows.py`, `tests/integration/test_data_integrity.py`, `tests/e2e/test_password_recovery.py` | `c609a9d`, `11d53ed`, `e7b86c9` | Cumplido: pruebas API, integración y E2E pasan |
| Pruebas unitarias | [tests_by_folder.txt](tests_by_folder.txt), `tests/unit/` | `c154920` | Cumplido: 29 casos recolectados; la suite completa pasó (278 pruebas) |
| Pruebas de integración | [tests_by_folder.txt](tests_by_folder.txt), [Alembic upgrade](alembic_upgrade_head.txt), [Alembic downgrade](alembic_downgrade_base.txt), [suite](pytest_coverage.txt) | `3450f29`, `11d53ed` | Cumplido: 37 casos recolectados y migraciones con código 0; sin pruebas xfail |
| Pruebas E2E | [e2e_results.txt](e2e_results.txt), `tests/e2e/` | `e7b86c9` | Cumplido: 3 escenarios ejecutados con `E2E_REQUIRED=true` contra la API, PostgreSQL y Mailpit en Docker Compose (`3 passed`) |
| Calidad y CI/CD | [Ruff check](ruff_check.txt), [Ruff format](ruff_format_check.txt), [pytest con cobertura](pytest_coverage.txt), [.github/workflows/ci.yml](../../.github/workflows/ci.yml) | `3c1f369`, `2fdb7fa`, `af964ab` | Cumplido: Ruff y cobertura de 87,45 %; el pipeline verde y el fallo bloqueado están en la fila E6 |
| Kubero | Despliegue activo en `https://habitos-api.inf.uct.cl` (revisión indicada en el [README](../../README.md#despliegue-en-kubero-uct)). Evidencia por adjuntar: salida de `GET /health` en `kubero_health.txt` y logs del contenedor sin secretos en `kubero_logs.txt`. | — | Desplegado; falta adjuntar evidencia (Ariel) |
| Capturas del pipeline (E6) | [CI verde](capturas/ci_verde.png), [fallo de Ruff](capturas/ci_fallo_ruff.png), [resumen del fallo](capturas/ci_fallo_resumen.png), [publicación bloqueada](capturas/publish_bloqueado.png), [CI corregido](capturas/ci_corregido.png) y [publicación tras el CI](capturas/publish_tras_ci.png) | `b1a08ce`, `549a57c`, `24d55b9` | Cumplido: un import sin uso hizo fallar Ruff, el CI quedó en rojo y no se publicó la imagen; al revertirlo el CI pasó y la publicación se ejecutó |

## Resumen de verificaciones guardadas

- Ruff: `ruff check .` pasó y `ruff format --check .` confirmó los archivos formateados.
- Cobertura: `278 passed, 1 skipped, 3 deselected`; total **87,45 %**, sobre el mínimo configurado de 85 %.
- Inventario por carpeta: 213 casos API, 37 integración, 29 unitarios y 3 E2E (282 recolectados en total).
- Migraciones: `alembic upgrade head` y `alembic downgrade base` terminaron con código 0 sobre SQLite temporal.
- E2E: los 3 escenarios se ejecutaron y pasaron (`3 passed`) contra la API levantada con Docker Compose y `E2E_REQUIRED=true`.

## Revisión de secretos

Se ejecutó `git grep -nIi -E "(password|secret|api[_-]?key)\s*[=:]" -- . ':!uv.lock'` y se revisó `.env.example`.

El escaneo encontró coincidencias de prueba y configuración, no secretos reales observados: las asignaciones `POSTGRES_PASSWORD`, `JWT_SECRET_KEY`, `SEED_ADMIN_PASSWORD` y `SEED_USER_PASSWORD` de `.env.example` están vacías; `ci-test-password` es una contraseña ficticia de la base de CI usada en el workflow y en la guía local; las demás coincidencias son nombres de campos/variables y contraseñas sintéticas de fixtures de pruebas. No se copiaron valores de credenciales reales a los archivos de evidencia. La expresión solicitada no detecta por sí sola `JWT_SECRET_KEY=` por el guion bajo intermedio; ese campo también se revisó visualmente y está vacío.
