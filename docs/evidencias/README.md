Commit SHA de referencia: `2b3b2dda9cd2b3885b3a25dc1420d8e6d361d27a`

# Matriz de evidencias

Cada salida indica el commit y el comando usados. Las evidencias de pruebas, migraciones y salud de Kubero se regeneraron para `v1.0` (`2b3b2dda`) en Linux con uv (la versión exacta de Python queda en la cabecera de `pytest_coverage.txt`). Los E2E se ejecutaron con `E2E_REQUIRED=true` en un Compose temporal aislado con PostgreSQL y Mailpit; las credenciales de prueba no se guardaron. Los commits de la matriz son referencias verificables en el repositorio.

| Requisito | Evidencia (archivo o enlace) | Commit | Estado |
| --- | --- | --- | --- |
| Retroalimentación | [docs/retroalimentacion.md](../retroalimentacion.md) | Commits y PR citados en cada fila | Completada con las 4 observaciones recibidas (R-01 a R-04), cada una con su cambio, commit o PR y prueba |
| Capas y documentación | `app/`, [README.md](../../README.md), [docs/ci.md](../ci.md) | `99d5bbe`, `af964ab`, `2b3b2dd` | Cumplido: README explica la responsabilidad y razón de cada capa y la elección de Arquitectura Limpia; el dominio no importa FastAPI ni SQLAlchemy |
| Contenedores | [Dockerfile](../../Dockerfile), [docker-compose.yml](../../docker-compose.yml), [verificación](docker_compose_verification.txt) | `9b2d38c` | Cumplido: build desde copia limpia, migraciones, seeder y datos persistentes al recrear la API |
| Registro, login y permisos | `tests/api/test_auth_flows.py`, `tests/api/test_auth_authorization.py`, `tests/e2e/test_permissions.py` | `c609a9d`, `2b3b2dd` | Cumplido: pruebas API y E2E de permisos pasan |
| JWT, refresh y logout | `tests/unit/test_auth_security.py`, `tests/integration/test_user_auth_persistence.py`, `tests/api/test_auth_flows.py` | `7dfb92a`, `c154920`, `11d53ed`, `2b3b2dd` | Cumplido: pruebas unitarias, de integración y API pasan; el cierre global de sesiones incrementa `token_version` y revoca los refresh (sin xfail) |
| Recuperación de contraseña | `tests/api/test_auth_flows.py`, `tests/integration/test_data_integrity.py`, `tests/e2e/test_password_recovery.py` | `c609a9d`, `11d53ed`, `2b3b2dd` | Cumplido: pruebas API, integración y E2E pasan |
| Pruebas unitarias | [tests_by_folder.txt](tests_by_folder.txt), `tests/unit/` | `c154920`, `2b3b2dd` | Cumplido: 29 casos unitarios recolectados; la suite no E2E pasó (295 aprobados, 1 omitido) |
| Pruebas de integración | [tests_by_folder.txt](tests_by_folder.txt), [Alembic upgrade](alembic_upgrade_head.txt), [Alembic downgrade](alembic_downgrade_base.txt), [suite](pytest_coverage.txt) | `3450f29`, `11d53ed`, `2b3b2dd` | Cumplido: 37 casos recolectados; `upgrade head` y `downgrade base` terminan con código 0 |
| Pruebas E2E | [e2e_results.txt](e2e_results.txt), `tests/e2e/` | `2b3b2dd` | Cumplido: los 3 escenarios pasan con `E2E_REQUIRED=true` en un Compose temporal aislado con PostgreSQL y Mailpit |
| Calidad y CI/CD | [Ruff check](ruff_check.txt), [Ruff format](ruff_format_check.txt), [pytest con cobertura](pytest_coverage.txt), [.github/workflows/ci.yml](../../.github/workflows/ci.yml) | `3c1f369`, `2fdb7fa`, `af964ab`, `2b3b2dd` | Cumplido: Ruff pasa y la cobertura medida en esta revisión es 87,63 % (mínimo 85 %); el pipeline verde y el fallo bloqueado están en la fila E6 |
| Kubero | [GET /health](kubero_health.txt), [logs](kubero_logs.txt), imagen `v1.0` en el panel y [OpenAPI](https://habitos-api.inf.uct.cl/openapi.json) | `2b3b2dd` | Cumplido: imagen `v1.0` republicada tras mover el tag, `CORS_ALLOWED_ORIGINS` configurado, salud HTTP 200, logs de inicio y peticiones del pod `web-5754484b5b-9thzk`, y la base conservó los datos al reiniciar la API. El panel no muestra el SHA inmutable del pod |
| Capturas del pipeline (E6) | [CI verde](capturas/ci_verde.png), [fallo de Ruff](capturas/ci_fallo_ruff.png), [resumen del fallo](capturas/ci_fallo_resumen.png), [publicación bloqueada](capturas/publish_bloqueado.png), [CI corregido](capturas/ci_corregido.png) y [publicación tras el CI](capturas/publish_tras_ci.png) | `b1a08ce`, `549a57c`, `24d55b9` | Cumplido: un import sin uso hizo fallar Ruff, el CI quedó en rojo y no se publicó la imagen; al revertirlo el CI pasó y la publicación se ejecutó |

## Resumen de verificaciones guardadas

- Ruff: `ruff check .` pasó y `ruff format --check .` confirmó los archivos formateados.
- Cobertura: `295 passed, 1 skipped, 3 deselected`; total **87,63 %**, sobre el mínimo configurado de 85 %.
- Inventario por carpeta: 230 casos API, 37 de integración, 29 unitarios y 3 E2E (299 recolectados en total).
- Migraciones: `alembic upgrade head` y `alembic downgrade base` terminaron con código 0 sobre SQLite temporal en `2b3b2dda`.
- E2E: los 3 escenarios pasaron (`3 passed`) en un Compose temporal aislado con PostgreSQL y Mailpit; no se usó la base de datos local ni producción.
- Kubero: el panel muestra el tag `v1.0`; el endpoint público devuelve HTTP 200. Se reinició la API (pod nuevo `web-5754484b5b-9thzk`) mientras PostgreSQL siguió en ejecución, y los datos se conservaron. Se guardaron los logs de inicio y las peticiones; el panel no muestra un SHA inmutable del pod.

## Revisión de secretos

Se ejecutó `git grep -nIi -E "(password|secret|api[_-]?key)\s*[=:]" -- . ':!uv.lock'` y se revisó `.env.example`.

El escaneo encontró coincidencias de prueba y configuración, no secretos reales observados: las asignaciones `POSTGRES_PASSWORD`, `JWT_SECRET_KEY`, `SEED_ADMIN_PASSWORD` y `SEED_USER_PASSWORD` de `.env.example` están vacías; `ci-test-password` es una contraseña ficticia de la base de CI usada en el workflow y en la guía local; las demás coincidencias son nombres de campos/variables y contraseñas sintéticas de fixtures de pruebas. No se copiaron valores de credenciales reales a los archivos de evidencia. La expresión solicitada no detecta por sí sola `JWT_SECRET_KEY=` por el guion bajo intermedio; ese campo también se revisó visualmente y está vacío.
