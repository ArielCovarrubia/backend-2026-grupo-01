Commit SHA de referencia: `abea5eb3449e60620d163a7d3681801b5a1abd59`

# Matriz de evidencias

Las salidas de verificación de esta carpeta se generaron contra el commit indicado en la primera línea de cada archivo. Los commits listados son referencias verificables en el repositorio y las ramas de trabajo ya están integradas en `main`. Las salidas de esta carpeta son anteriores a las últimas correcciones y al job `e2e` del CI, por lo que deben regenerarse con la ejecución del CI sobre el commit final.

| Requisito | Evidencia (archivo o enlace) | Commit | Estado |
| --- | --- | --- | --- |
| Retroalimentación | [docs/retroalimentacion.md](../retroalimentacion.md) | Commits y PR citados en cada fila | Completada con las 4 observaciones recibidas (R-01 a R-04), cada una con su cambio, commit o PR y prueba |
| Capas y documentación | `app/`, [README.md](../../README.md), [docs/ci.md](../ci.md) | `99d5bbe`, `af964ab` | Parcial; revisar contra la rúbrica completa |
| Contenedores | [Dockerfile](../../Dockerfile), [docker-compose.yml](../../docker-compose.yml), [verificación](docker_compose_verification.txt) | `9b2d38c` | Cumplido: build desde copia limpia, migraciones, seeder y datos persistentes al recrear la API |
| Registro, login y permisos | `tests/api/test_auth_flows.py`, `tests/api/test_auth_authorization.py`, `tests/e2e/test_permissions.py` | `c609a9d`, `e7b86c9` | Parcial; pruebas API pasan, E2E no disponible en esta captura |
| JWT, refresh y logout | `tests/unit/test_auth_security.py`, `tests/integration/test_user_auth_persistence.py`, `tests/api/test_auth_flows.py` | `7dfb92a`, `c154920`, `11d53ed` | Parcial; la suite contiene un xfail de logout global |
| Recuperación de contraseña | `tests/api/test_auth_flows.py`, `tests/integration/test_data_integrity.py`, `tests/e2e/test_password_recovery.py` | `c609a9d`, `11d53ed`, `e7b86c9` | Parcial; E2E requiere API y Mailpit levantados |
| Pruebas unitarias | [tests_by_folder.txt](tests_by_folder.txt), `tests/unit/` | `c154920` | Cumplido localmente: 20 casos recolectados |
| Pruebas de integración | [tests_by_folder.txt](tests_by_folder.txt), [Alembic upgrade](alembic_upgrade_head.txt), [Alembic downgrade](alembic_downgrade_base.txt), [suite](pytest_coverage.txt) | `3450f29`, `11d53ed` | Parcial; integración pasa, queda un xfail documentado |
| Pruebas E2E | [e2e_availability.txt](e2e_availability.txt), `tests/e2e/` | `e7b86c9` | Parcial; en esta captura los 3 escenarios se omitieron porque la API no estaba levantada. El job `e2e` del CI los ejecuta con `E2E_REQUIRED=true`; falta adjuntar su resultado |
| Calidad y CI/CD | [Ruff check](ruff_check.txt), [Ruff format](ruff_format_check.txt), [pytest con cobertura](pytest_coverage.txt), [.github/workflows/ci.yml](../../.github/workflows/ci.yml) | `3c1f369`, `2fdb7fa`, `af964ab` | Parcial; cobertura local 87,62 %, pipeline de GitHub pendiente de captura |
| Kubero | URL de despliegue y logs sin secretos: **PENDIENTE DE ARIEL**. Captura del pipeline exitoso y del pipeline bloqueado con su corrección: **PENDIENTE DE CAPTURA**. | — | Pendiente de Ariel y de captura |

## Resumen de verificaciones guardadas

- Ruff: `ruff check .` pasó y `ruff format --check .` confirmó los archivos formateados.
- Cobertura: `244 passed, 3 skipped, 1 xfailed`; total **87,62 %**, sobre el mínimo configurado de 85 %.
- Inventario por carpeta: 202 casos API, 23 integración, 20 unitarios y 3 E2E (248 recolectados en total).
- Migraciones: `alembic upgrade head` y `alembic downgrade base` terminaron con código 0 sobre SQLite temporal.
- E2E: se recolectaron los tres escenarios, pero se omitieron por `Connection refused` en `http://localhost:8000/health`.

## Revisión de secretos

Se ejecutó `git grep -nIi -E "(password|secret|api[_-]?key)\s*[=:]" -- . ':!uv.lock'` y se revisó `.env.example`.

El escaneo encontró coincidencias de prueba y configuración, no secretos reales observados: las asignaciones `POSTGRES_PASSWORD`, `JWT_SECRET_KEY`, `SEED_ADMIN_PASSWORD` y `SEED_USER_PASSWORD` de `.env.example` están vacías; `ci-test-password` es una contraseña ficticia de la base de CI usada en el workflow y en la guía local; las demás coincidencias son nombres de campos/variables y contraseñas sintéticas de fixtures de pruebas. No se copiaron valores de credenciales reales a los archivos de evidencia. La expresión solicitada no detecta por sí sola `JWT_SECRET_KEY=` por el guion bajo intermedio; ese campo también se revisó visualmente y está vacío.

## Rúbrica, sección 9

Pendiente de recibir el texto de la sección 9 para clasificar punto por punto como cumplido, parcial o pendiente. No se infirieron requisitos que no se hayan compartido.
