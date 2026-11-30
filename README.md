# Proyecto grupal: diseño e implementación de una API backend 

## Curso y grupo 

Desarrollo_de_Backend (ICINF1108) 2026 - grupo 01

## Integrantes y Responsabilidades

| Estudiante | Responsabilidad |
| --- | --- |
| Beatriz Martin | Coordinación, integración, dominio y datos, esquemas, contenedores y documentación |
| Ariel Covarrubias | API, lógica de negocio, autenticación, repositorios, contrato OpenAPI y despliegue en Kubero |
| Patricio Salazar | Calidad, pruebas, validaciones, CI, retroalimentación y evidencias |

### Redistribución por la salida de una integrante

La distribución se actualizó para trabajar con tres integrantes. La salida de Josefa no elimina sus aportes ya integrados: el mantenimiento de dominio y esquemas queda a cargo de Beatriz, mientras que Ariel asume también los repositorios y su conexión con la base de datos. Patricio conserva QA y agrega la matriz de aceptación para que cada requisito tenga una prueba asociada. En la Entrega III, el despliegue en Kubero pasó a Ariel.

Área o archivo | Responsable principal | Apoyo y revisión |
| --- | --- | --- |
| `app/domain/` y `app/presentation/schemas/` | Beatriz | Ariel revisa compatibilidad con services |
| `app/infrastructure/` (BD, modelos, mappers), `migrations/` y seeders | Beatriz | Ariel valida integración ORM |
| `app/infrastructure/repositories/` y `app/application/services/` | Ariel | Beatriz revisa consistencia de datos |
| `app/presentation/routers/`, `app/main.py` y seguridad (JWT, refresh, recuperación) | Ariel | Patricio verifica con pruebas |
| Swagger/OpenAPI | Ariel | Beatriz revisa el contrato |
| `tests/`, `postman/` y `test_manual/` | Patricio | Ariel reproduce los casos técnicos |
| `.github/workflows/`, `docs/retroalimentacion.md` y `docs/evidencias/` | Patricio | Beatriz revisa |
| `Dockerfile` y `docker-compose.yml` | Beatriz | Patricio verifica desde una copia limpia |
| Kubero UCT | Ariel | Beatriz revisa la configuración |
| `README.md` | Beatriz | Patricio revisa requisitos y enlaces |

### Plan de trabajo de la Entrega III

| Tarea | Responsable | Evidencia de término |
| --- | --- | --- |
| Corregir Docker y completar visor de BD, correo y `/health` | Beatriz | `docker compose up --build` desde una copia limpia |
| Dominio, modelo, capa de seguridad, integridad de datos y política de contraseña | Beatriz | Migraciones y pruebas de integración |
| Recuperación segura, control de propietario, JWT, refresh, límite de intentos y reglas de negocio | Ariel | Pruebas de API, integración y E2E |
| Despliegue en Kubero UCT | Ariel | URL, revisión desplegada y logs |
| Linter, validaciones, pruebas en tres niveles, cobertura y pipeline | Patricio | CI en verde y reporte de cobertura |
| Retroalimentación, Postman y evidencias | Patricio | `docs/retroalimentacion.md` y `docs/evidencias/` |
| README y diagramas finales | Beatriz | Proyecto reproducible usando solo este README |

La evidencia de contribución debe mantenerse en commits separados por tarea, ramas personales y pull requests revisadas. Revisión cruzada: Ariel revisa a Beatriz, Beatriz a Patricio y Patricio a Ariel. No se deben crear commits a nombre de Josefa después de su salida.

## Descripción breve del proyecto
Este proyecto está centralizado en solucionar la dificultad de medir el progreso del bienestar diario (ejercicio, sueño, alimentación) a causa de registros desorganizados en notas sueltas, llevándose a cabo con la ayuda de una API REST en Python y FastAPI que permite gestionar usuarios, registrar el cumplimiento diario y consultar el historial mediante filtros y paginación. En la versión final, el acceso está protegido con JWT, las cuentas se pueden recuperar mediante un enlace de un solo uso y la API se ejecuta en contenedores con pruebas automatizadas y CI/CD.

### Problemática

| Punto | Descripción |
| --- | --- |
| P1. Situación actual | Registros dispersos: quienes intentan mejorar hábitos de bienestar (dormir mejor, hidratarse, hacer ejercicio) anotan su avance en notas sueltas y en apps distintas. No existe un registro único, día a día, de lo que realmente cumplieron. |
| P2. Actores | **Usuario regular**: anota cada día si cumplió su hábito, con un valor medido y una nota. **Usuario analítico**: revisa su historial filtrando por categoría y estado para evaluar su constancia. **Administrador** (Entrega III): gestiona las categorías y puede operar sobre cualquier usuario. |
| P3. Consecuencias | Abandonan sus metas al no ver un avance concreto y no pueden saber cuántos días de la semana cumplieron cada hábito. |
| P4. Información | Cuatro recursos: **usuarios** (nombre, correo y zona horaria), **categorías** (salud, estudio, deporte…), **hábitos** (frecuencia semanal y estado) y **registros** (cumplimiento diario, valor y nota). En la Entrega III se suman las credenciales, el rol y las sesiones (refresh y recuperación, guardados como hash). |
| P5. Requisitos | El sistema debe permitir: (1) registrar usuarios con un correo único; (2) crear, editar, desactivar y eliminar categorías; (3) crear hábitos de un usuario en una categoría, con frecuencia de 1 a 7 días; (4) registrar el cumplimiento diario con valor medido y nota; (5) consultar hábitos filtrando por usuario, categoría y estado; (6) ordenar y paginar la lista de hábitos; (7) archivar un hábito sin perder su historial; (8) actualizar y eliminar registros de cumplimiento. En la Entrega III: iniciar sesión, renovar y cerrar la sesión, recuperar la contraseña por correo, reactivar lo archivado o inactivo y consultar el progreso semanal. |
| P6. Exclusiones | Interfaz gráfica (frontend), recordatorios o notificaciones, estadísticas de rachas, MFA y aprobación administrativa de registros. La autenticación con cuentas y contraseña, excluida en las entregas anteriores, se implementó en la Entrega III. |
| P7. Criterios de aceptación | (1) Un correo ya registrado, con o sin mayúsculas, responde 409. (2) Un registro con fecha futura responde 400 y no se guarda. (3) Datos inválidos (por ejemplo, frecuencia 9) responden 422 con el error uniforme. (4) `GET /habitos/` filtra, ordena y pagina con `total` y `total_paginas` correctos. (5) Los datos siguen disponibles después de reiniciar el servidor. En la Entrega III: (6) sin token o con un token inválido responde 401 y sin permiso, 403; (7) el enlace de recuperación es de un solo uso e invalida las sesiones previas. |

El rol `admin` solo se crea con el seeder: el registro público siempre crea un `usuario` y rechaza campos extra como `role`. Cada operación sobre hábitos, registros y usuarios verifica que quien la ejecuta sea el dueño o un administrador.

## Tecnologias utilizadas
- Python (3.14.7)
- FastAPI
- Pydantic
- Uvicorn
- SQLAlchemy (ORM)
- Alembic (Migraciones)
- PostgreSQL 16
- pwdlib con Argon2id (hash de contraseñas)
- PyJWT (firma y validación de tokens)
- Ruff (linter y formateador)
- pytest, pytest-cov y httpx (pruebas)
- Docker / Docker Compose
- Adminer 
- Mailpit
- GitHub Actions (CI) y GitHub Container Registry

Las versiones exactas de las dependencias quedan fijadas en `uv.lock`.

## Arquitectura por Capas
El proyecto implementa una estricta separación por responsabilidades para garantizar la modularidad, testeabilidad y mantenimiento:
- **Presentation (`app/presentation/`)**: Gestiona la interacción HTTP mediante `routers` y valida estructuras de entrada/salida utilizando esquemas DTO con Pydantic. Se encarga también de la inyección de dependencias (`get_db`, usuario actual y permisos en `dependencies.py`) y del transporte de la cookie de refresh (`security/cookies.py`).
- **Application (`app/application/`)**: Contiene los `services` que coordinan la lógica de negocio y los casos de uso, conectando las peticiones HTTP con las reglas del dominio y la persistencia. `auth_service.py` coordina la emisión, rotación, revocación y consumo de tokens.
- **Domain (`app/domain/`)**: Aloja las entidades puras del dominio, enumeraciones, excepciones y reglas de negocio (bloqueo por intentos, versión de token, archivado de hábitos), siendo completamente independiente del framework y de la base de datos.
- **Infrastructure (`app/infrastructure/`)**: Implementa la conexión y gestión de la base de datos con SQLAlchemy (`database.py`), los modelos ORM (`models/`), los mappers de conversión (`mappers/`), el acceso a datos (`repositories/`), los seeders iniciales (`seeders/`), la seguridad técnica (`security/`: hashing, firma de tokens y correo) y las migraciones versionadas con Alembic (`migrations/`).

### Por qué Arquitectura Limpia

Separamos estas responsabilidades para mantener las reglas del negocio aisladas de los detalles técnicos y facilitar las pruebas y el mantenimiento:

| Capa | Por qué existe |
| --- | --- |
| Presentación | Traduce HTTP y valida los DTO; así, los detalles de FastAPI y del transporte no se mezclan con las reglas del negocio. |
| Aplicación | Coordina los casos de uso y aplica el orden del trabajo; los routers no contienen los flujos de negocio. |
| Dominio | Mantiene las entidades y reglas en Python puro, sin depender de FastAPI ni SQLAlchemy; así se pueden probar sin levantar la API ni la base de datos. |
| Infraestructura | Concentra PostgreSQL, SQLAlchemy, migraciones, correo y mecanismos criptográficos; cambiar una tecnología no obliga a reescribir las reglas del dominio. |

La Arquitectura Limpia busca que las decisiones de negocio permanezcan estables mientras evolucionan la API o las herramientas de persistencia e integración. Cada capa tiene una responsabilidad explícita y los detalles técnicos quedan fuera del dominio.

### Separación de la seguridad

| Responsabilidad | Archivo |
| --- | --- |
| Hash y verificación de contraseñas (Argon2id) | `app/infrastructure/security/passwords.py` |
| Firma y validación de JWT (firma, algoritmo, `exp`, `sub`, `jti`, `type`) | `app/infrastructure/security/tokens.py` |
| Envío del correo de recuperación (SMTP) | `app/infrastructure/security/email.py` |
| Persistencia de refresh y tokens de recuperación | `app/infrastructure/repositories/auth_repository.py` |
| Emitir, rotar, revocar y consumir tokens | `app/application/services/auth_service.py` |
| Bloqueo por intentos y versión de token | `app/domain/usuario.py` |
| Usuario actual (401) y permisos (403) | `app/presentation/dependencies.py` |
| Cookie del refresh (HttpOnly, Secure, SameSite) | `app/presentation/security/cookies.py` |
| Rutas `/auth/*` | `app/presentation/routers/auth.py` |

## Recorrido de una Petición
Para seguir el flujo de una solicitud protegida a través de las capas de la aplicación (ej. `POST /registros/`):
1. **Presentación**: La solicitud llega al `router` en `app/presentation/routers/registros.py`, que valida el body con el DTO `RegistroHabitoCreate` (`app/presentation/schemas/registro_schema.py`).
2. **Autenticación**: `get_usuario_actual` (`app/presentation/dependencies.py`) lee el header `Authorization: Bearer`, valida el access token y compara su versión. Sin token o con un token inválido responde **401**.
3. **Autorización**: El router obtiene el hábito y llama a `require_owner_or_admin`. Si el hábito es de otro usuario y quien llama no es administrador, responde **403**.
4. **Aplicación**: El router delega la ejecución al servicio `app/application/services/registro_service.py`.
5. **Dominio / Lógica**: El servicio aplica las reglas de negocio (hábito no archivado ni pausado, fecha no futura según la zona horaria del usuario, un registro por día) usando las entidades de `app/domain/`.
6. **Infraestructura**: El servicio invoca al repositorio con la sesión de base de datos que el router recibe por inyección de dependencias (`Depends(get_db)`). El repositorio persiste con SQLAlchemy, los `mappers` traducen el modelo ORM al objeto de dominio y el esquema DTO serializa la respuesta final (201).

Los errores del dominio se traducen en `app/main.py` a un formato uniforme:

```json
{"error": {"code": "VALIDATION_ERROR", "message": "…", "details": [{"field": "email", "message": "…"}]}}
```

| HTTP | `code` | Cuándo |
| --- | --- | --- |
| 400 | `BUSINESS_RULE_ERROR` | Regla de negocio incumplida |
| 401 / 403 / 503 | `HTTP_ERROR` | Sin credencial o token inválido / sin permiso / BD no disponible |
| 404 | `RESOURCE_NOT_FOUND` | Recurso inexistente |
| 409 | `CONFLICT` | Duplicado detectado por el servicio o por una restricción de la BD |
| 422 | `VALIDATION_ERROR` | Esquema o validaciones del DTO |
| 500 | `INTERNAL_ERROR` | Error no controlado (sin detalles internos) |

## Diagrama de Clases (Dominio)
```mermaid
classDiagram
    class Usuario {
        +int id
        +string name
        +string email
        +datetime fecha_registro
        +string zona_horaria
        +string password_hash
        +string role
        +int intentos_fallidos
        +datetime bloqueado_hasta
        +int token_version
        +esta_bloqueado() bool
        +registrar_fallo()
        +reiniciar_intentos()
        +incrementar_token_version()
    }
    class Categoria {
        +int id
        +string nombre
        +string descripcion
        +bool activa
        +int orden_prioridad
        +activar()
        +desactivar()
    }
    class Habito {
        +int id
        +int usuario_id
        +int categoria_id
        +string nombre
        +int frecuencia_semanal
        +EstadoHabito estado
        +datetime fecha_creacion
        +esta_activo() bool
        +archivar()
        +desarchivar()
    }
    class RegistroHabito {
        +int id
        +int habito_id
        +date fecha_registro
        +bool completado
        +float valor_medido
        +string nota
        +datetime creado_en
        +es_fecha_futura() bool
    }
    class EstadoHabito {
        <<enumeration>>
        ACTIVO
        PAUSADO
        ARCHIVADO
    }

    Usuario "1" -- "*" Habito : posee
    Categoria "1" -- "*" Habito : categoriza
    Habito "1" -- "*" RegistroHabito : tiene
    Habito ..> EstadoHabito
```
## Diagrama Entidad-Relación (Base de datos)
Tablas resultantes de aplicar todas las migraciones de `migrations/versions/` (`alembic upgrade head`) a partir de los modelos ORM de `app/infrastructure/models/`.

```mermaid
erDiagram
    usuarios ||--o{ habitos : "posee"
    categorias ||--o{ habitos : "clasifica"
    habitos ||--o{ registros_habito : "registra"
    usuarios ||--o{ refresh_tokens : "sesiones"
    usuarios ||--o{ password_reset_tokens : "recuperaciones"

    usuarios {
        INTEGER id PK
        VARCHAR(60) name "NOT NULL"
        VARCHAR(100) email UK "NOT NULL"
        DATETIME fecha_registro "NOT NULL"
        VARCHAR(50) zona_horaria "NOT NULL, default America/Santiago"
        VARCHAR(255) password_hash "Argon2id"
        VARCHAR(20) role "NOT NULL, usuario o admin"
        INTEGER intentos_fallidos "NOT NULL, default 0"
        DATETIME bloqueado_hasta "NULL"
        INTEGER token_version "NOT NULL, default 0"
    }
    categorias {
        INTEGER id PK
        VARCHAR(30) nombre UK "NOT NULL"
        VARCHAR(120) nombre_normalizado UK "NOT NULL"
        VARCHAR(200) descripcion "NOT NULL"
        BOOLEAN activa "NOT NULL, default true"
        INTEGER orden_prioridad "NOT NULL, default 1"
    }
    habitos {
        INTEGER id PK
        INTEGER usuario_id FK "usuarios.id, ON DELETE RESTRICT"
        INTEGER categoria_id FK "categorias.id, ON DELETE RESTRICT"
        VARCHAR(50) nombre "NOT NULL, UK con usuario_id"
        INTEGER frecuencia_semanal "NOT NULL"
        VARCHAR(20) estado "NOT NULL, default ACTIVO"
        DATETIME fecha_creacion "NOT NULL"
    }
    registros_habito {
        INTEGER id PK
        INTEGER habito_id FK "habitos.id, ON DELETE CASCADE"
        DATE fecha_registro "NOT NULL, UK con habito_id"
        BOOLEAN completado "NOT NULL, default true"
        FLOAT valor_medido "NULL"
        VARCHAR(200) nota "NULL"
        DATETIME creado_en "NOT NULL"
    }
    refresh_tokens {
        INTEGER id PK
        VARCHAR(36) jti UK "NOT NULL"
        VARCHAR(36) familia_id "NOT NULL"
        INTEGER usuario_id FK "usuarios.id, ON DELETE CASCADE"
        VARCHAR(255) token_hash "SHA-256"
        DATETIME expira_en "NOT NULL"
        DATETIME revocado_en "NULL"
    }
    password_reset_tokens {
        INTEGER id PK
        VARCHAR(36) jti UK "NOT NULL"
        INTEGER usuario_id FK "usuarios.id, ON DELETE CASCADE"
        DATETIME expira_en "NOT NULL"
        DATETIME usado_en "NULL"
    }
```

| Relación 1:N | Clave foránea | Al eliminar el padre |
| --- | --- | --- |
| Un usuario tiene muchos hábitos | `habitos.usuario_id` → `usuarios.id` | `RESTRICT`: no se puede borrar un usuario con hábitos |
| Una categoría agrupa muchos hábitos | `habitos.categoria_id` → `categorias.id` | `RESTRICT`: no se puede borrar una categoría con hábitos |
| Un hábito tiene muchos registros | `registros_habito.habito_id` → `habitos.id` | `CASCADE`: al borrar un hábito se borran sus registros |
| Un usuario tiene muchas sesiones y recuperaciones | `refresh_tokens.usuario_id` y `password_reset_tokens.usuario_id` → `usuarios.id` | `CASCADE`: al borrar la cuenta se borran sus tokens |

Restricciones de integridad en la base de datos: un nombre de hábito por usuario, un registro por hábito y fecha, y un nombre de categoría único sin distinguir mayúsculas ni forma Unicode (`nombre_normalizado`, por ejemplo "Éxito" y "éxito"). En SQLite se activan las claves foráneas en cada conexión y se usa `AUTOINCREMENT` para no reutilizar IDs eliminados.

## Estructura del proyecto
El proyecto sigue una arquitectura por capas para evitar que las rutas contengan la lógica principal o consultas a la base de datos. Las cuatro capas se agrupan dentro del paquete `app/`.

```text
app/
  main.py                 # Crea y ensambla la API (CORS, manejo de errores, routers y OpenAPI)
  presentation/
    dependencies.py       # Sesión de BD, usuario actual (401) y permisos (403)
    routers/              # Endpoints HTTP de negocio y autenticación
    schemas/              # DTO de entrada/salida y validaciones (Pydantic)
    security/             # Cookie HttpOnly del refresh token
  application/
    services/             # Casos de uso, reglas de negocio, autenticación y recuperación
  domain/                 # Entidades, enums, excepciones y reglas del dominio
  infrastructure/
    database.py           # Conexión y sesiones de BD (SQLAlchemy)
    models/               # Modelos ORM
    mappers/              # Conversión dominio <-> ORM
    repositories/         # Acceso y persistencia de datos (negocio y tokens)
    seeders/              # Carga inicial de datos
    security/             # Hashing, firma de tokens y correo
migrations/               # Migraciones Alembic
  env.py                  # Configuración de migraciones
  versions/               # Cambios versionados del esquema
tests/
  unit/                   # Reglas y servicios aislados
  integration/            # Repositorios y BD real preparada con migraciones
  api/                    # Contrato HTTP con TestClient
  e2e/                    # Cliente HTTP externo contra la API en ejecución
docs/
  retroalimentacion.md    # Observaciones del docente y su seguimiento
  ci.md                   # Detalle del pipeline
  evidencias/             # Reportes de verificación ligados a commits
postman/                  # Colección y entorno de Postman
test_manual/              # Casos de prueba manuales y registro de bugs
.github/workflows/        # CI (ci.yml) y publicación de la imagen (publish-ghcr.yml)
.env.example              # Variables de entorno sin secretos
Dockerfile              # Imagen multi-etapa (Python 3.14-slim + uv sin root)
docker-compose.yml      # Orquestación de API, PostgreSQL, Adminer y Mailpit
.dockerignore           # Exclusiones del contexto de construcción Docker
alembic.ini               # Configuración de Alembic
pyproject.toml            # Dependencias y configuración de Ruff, pytest y cobertura
uv.lock                   # Versiones bloqueadas de dependencias
README.md                 # Documentación principal
```
## Requerimientos
- [uv](https://docs.astral.sh/uv/) (probado con 0.12.24, la versión fijada en el Dockerfile y en CI).
- Python >= 3.14 (probado con 3.14.7).
- Docker y Docker Compose (para el entorno contenedorizado y las pruebas E2E).
> No es necesario instalar Python aparte: al ejecutar `uv sync`, uv descarga automáticamente una versión compatible si no la tienes.

## Ejecución con Docker (Recomendado)

El entorno contenedorizado levanta la API (con endpoint de salud `/health`), PostgreSQL con volumen persistente, **Adminer** como visor de base de datos y **Mailpit** como servidor de correo de prueba.

### 1. Configurar variables de entorno
Antes de construir o levantar los contenedores, crea el archivo `.env` a partir de la plantilla (sin este archivo `docker compose` fallará al iniciar):

```bash
cp .env.example .env
```

Edita `.env` y completa las dos variables obligatorias (sin dejar espacios ni caracteres especiales en la contraseña de PostgreSQL, ya que se inserta en la URL de conexión):
- `POSTGRES_PASSWORD`: clave alfanumérica para PostgreSQL.
- `JWT_SECRET_KEY`: clave secreta para firmar tokens JWT. Sin ella la API no inicia. Puedes generarla con:
  ```bash
  python -c "import secrets; print(secrets.token_urlsafe(48))"
  ```
- `COOKIE_SECURE`: debe permanecer en `true` para enviar la cookie de refresh solo por HTTPS. Usa `false` únicamente en desarrollo local sin HTTPS.

El archivo `.env` real está excluido de Git (`.gitignore`) y de la imagen (`.dockerignore`). Variables opcionales:

| Variable | Por defecto | Uso |
| --- | --- | --- |
| `POSTGRES_USER` / `POSTGRES_DB` | `postgres` / `habitos` | Usuario y base de PostgreSQL |
| `DATABASE_URL` | `sqlite:///./habitos.db` | Conexión a la BD. En Docker la arma `docker-compose.yml` |
| `ALGORITHM` | `HS256` | Algoritmo JWT permitido |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `15` | Vigencia del access token |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Vigencia del refresh token y su cookie |
| `RESET_TOKEN_EXPIRE_MINUTES` | `15` | Vigencia del token de recuperación |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Orígenes permitidos con credenciales, separados por coma |
| `SMTP_HOST` / `SMTP_PORT` | `mailpit` / `1025` | Servidor de correo de recuperación |
| `EMAIL_FROM` | `no-reply@habitos.local` | Remitente del correo |
| `PASSWORD_RESET_URL` | `http://localhost:8000/reset-password` | Base del enlace de recuperación (se agrega `?token=…`) |
| `API_PORT` / `ADMINER_PORT` / `MAILPIT_PORT` | `8000` / `8080` / `8025` | Puertos publicados |
| `SEED_ADMIN_EMAIL` / `SEED_ADMIN_PASSWORD` | `admin@example.com` / sin valor | Cuenta administradora del seeder |
| `SEED_USER_EMAIL` / `SEED_USER_PASSWORD` | `demo@example.com` / sin valor | Cuenta de usuario del seeder |

### 2. Construir e iniciar los servicios
Para construir las imágenes y levantar todos los contenedores en segundo plano:

```bash
docker compose up --build -d
```

Si ya construiste las imágenes previamente y solo quieres iniciar los servicios:
`````bash
docker compose up -d
`````
Al iniciar, el contenedor de la API ejecuta automáticamente `alembic upgrade head` para aplicar las migraciones sobre PostgreSQL. Para comprobar el estado de los servicios:

```bash
docker compose ps
curl http://localhost:8000/health     # {"status":"ok","database":"ok"}
```

### 3. Servicios y puertos disponibles
Con la configuración por defecto de `.env`, los servicios quedan accesibles en:
- **API (Swagger / OpenAPI):** `http://localhost:8000/docs`
- **Healthcheck de la API:** `http://localhost:8000/health`
- **Adminer (Visor de BD):** `http://localhost:8080` (Sistema: `PostgreSQL`, Servidor: `db`, Usuario y BD según `.env`)
- **Mailpit (Bandeja de correo de prueba):** `http://localhost:8025`

Adminer y Mailpit solo escuchan en `127.0.0.1` y PostgreSQL no publica puertos fuera de la red de Compose.

### 4. Cargar datos iniciales (Seeders) y migraciones manuales
Define en `.env` las claves `SEED_ADMIN_PASSWORD` y `SEED_USER_PASSWORD` (ver [Cuentas de demostración](#cuentas-de-demostración)). Luego reconstruye la API, para que lea los cambios, y carga los datos:
`````bash
docker compose up --build -d
docker compose exec api python -m app.infrastructure.seeders.seed
`````

Si necesitas ejecutar o revisar migraciones manualmente dentro del contenedor:
```bash
docker compose exec api alembic upgrade head
docker compose exec api alembic current
```

### 5. Revisar logs y detener los contenedores
Para ver los registros en tiempo real de todos los servicios o solo de la API:
```bash
docker compose logs -f
docker compose logs -f api
```

Para detener y eliminar los contenedores conservando los datos de PostgreSQL:
```bash
docker compose down
```

Los datos viven en el volumen `postgres_data`, por lo que recrear la API no los borra:
```bash
docker compose up -d --force-recreate api
```

Para detener los contenedores y borrar también el volumen de la base de datos (reinicio limpio):
```bash
docker compose down -v
```

## Publicar la imagen en GitHub Container Registry (GHCR)

El workflow `.github/workflows/publish-ghcr.yml` construye la imagen usando el `Dockerfile` y la publica en GHCR **solo después de que el CI termina con éxito** sobre un push a `main`, o al crear una etiqueta `v*` cuyo commit ya tiene un CI exitoso. La imagen se etiqueta con el SHA del commit que el CI validó. No hace falta crear un Personal Access Token: GitHub Actions usa `GITHUB_TOKEN` con permiso de escritura para paquetes.

### Pasos para publicarla
1. Guarda y sube el workflow junto con cualquier otro cambio a una rama de tu repositorio.
2. Abre un pull request hacia `main` y fusiónalo. La publicación no ocurre al subir cambios a una rama distinta de `main`.
3. En GitHub, abre la pestaña **Actions**: primero debe terminar en verde el workflow **CI** y después se ejecuta **Publish container image to GHCR**. Si el CI falla, la imagen no se publica.
4. Abre **Packages** en el perfil u organización que contiene el repositorio y selecciona `backend-2026-grupo-01`.
5. Para que cualquiera pueda descargar la imagen, entra a la configuración del paquete (**Package settings**), busca **Change visibility** y selecciona **Public**. La visibilidad del repositorio no hace público automáticamente el paquete.

La URL de la imagen es:

```text
ghcr.io/arielcovarrubia/backend-2026-grupo-01:latest
```

También se publica una etiqueta única `sha-...` para identificar cada build, y una etiqueta por cada tag (por ejemplo `v1.0`). Para descargar la imagen pública:

```bash
docker pull ghcr.io/arielcovarrubia/backend-2026-grupo-01:latest
```

Esta imagen contiene la API; PostgreSQL, Adminer y Mailpit no se publican en este paquete. Para ejecutar la API se deben configurar sus variables de entorno y una base de datos accesible.

## Ejecución del proyecto
Para ejecutar este proyecto localmente desde una copia limpia utilizando `uv`, sigue estos pasos en tu terminal:

### Clonar el repositorio y entrar a la carpeta:
```bash
git clone https://github.com/ArielCovarrubia/backend-2026-grupo-01.git
cd backend-2026-grupo-01
```

### Sincronizar e instalar las dependencias automáticamente con `uv`:
```bash
uv sync --group dev
```

### Activar entorno virtual del proyecto
la activación de entornos virtuales depende del Shell activo de su sistema operativo, se indicaron los dos casos más comunes para sistemas linux, macOS y Windows

- #### Sistemas Linux/macOS `(Bash / Zsh / Dash / Ksh)`
```bash
source  .venv/bin/activate
```

+ si es que utiliza `fish` utilice `source .venv/bin/activate.fish`
+ si es que utiliza `Csh / Tcsh` utilice `source .venv/bin/activate.csh`

- #### Sistemas Windows `PowerShell (POSIX)`
```bash
.venv\Scripts\Activate.ps1
```

### Configurar variables y base de datos
Crea el archivo `.env` como en [Configurar variables de entorno](#1-configurar-variables-de-entorno). Para desarrollo local sin HTTPS usa `COOKIE_SECURE=false`.

Por defecto la API usa SQLite en el archivo `habitos.db`, que se crea en la raíz del proyecto; no se requiere instalar nada adicional. La URL se lee de la variable de entorno `DATABASE_URL` (ver `.env.example`). Para usar PostgreSQL, defínala antes de ejecutar los comandos:

- #### Sistemas Linux/macOS
```bash
export DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/habitos
```
- #### Sistemas Windows `PowerShell`
```bash
$env:DATABASE_URL="postgresql+psycopg://postgres:postgres@localhost:5432/habitos"
```

### Aplicar migraciones (Alembic)
Crea todas las tablas desde cero según `migrations/versions/`:
```bash
uv run --env-file .env alembic upgrade head
```

Otros comandos útiles:
```bash
uv run --env-file .env alembic current      # ver la versión aplicada
uv run --env-file .env alembic history      # ver la cadena de migraciones
uv run --env-file .env alembic downgrade base   # deshacer todas las migraciones
```

### Ejecutar seeders (carga inicial)
Crea un administrador, un usuario de prueba, 3 categorías, 3 hábitos y 2 registros, con relaciones 1:N válidas. Las claves se leen del archivo `.env`:
`````bash
uv run --env-file .env python -m app.infrastructure.seeders.seed
`````

### Cuentas de demostración

| Cuenta | Correo por defecto | Variables | Rol |
| --- | --- | --- | --- |
| Administrador | `admin@example.com` | `SEED_ADMIN_EMAIL`, `SEED_ADMIN_PASSWORD` | `admin` |
| Usuario de prueba | `demo@example.com` | `SEED_USER_EMAIL`, `SEED_USER_PASSWORD` | `usuario` |

- Las claves no tienen valor por defecto y deben tener de 12 a 128 caracteres.
- Ejecutar el seeder otra vez no duplica datos ni cambia las claves ya guardadas.
- Si un correo ya existe con otro rol, el seeder se detiene sin escribir datos.
- Usa un dominio real o `example.com`: el inicio de sesión rechaza correos terminados en `.local` o `.test`.
- Las claves de evaluación se entregan por el canal privado autorizado, nunca en el repositorio ni en capturas.

Para comprobar los permisos, envía `POST /categorias/` con un nombre nuevo: sin token responde 401; con el token del usuario, 403; y con el del administrador, 201. Los tokens se obtienen en `POST /auth/login`.

Para reiniciar la base desde cero (SQLite):
```bash
rm habitos.db
uv run --env-file .env alembic upgrade head
uv run --env-file .env python -m app.infrastructure.seeders.seed
```

### Ejecutar el servidor de desarrollo:
La API necesita `JWT_SECRET_KEY`, así que se carga el archivo `.env`:
```bash
uv run --env-file .env uvicorn app.main:app --reload
```

## Acceso a Swagger/OpenAPI
la aplicación queda disponible en 
- `http://127.0.0.1:8000`
- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/openapi.json`

Las rutas protegidas declaran el esquema `bearerAuth` y documentan las respuestas 401 y 403 con el formato de error uniforme. Para probarlas en Swagger, inicia sesión en `POST /auth/login`, copia el `access_token` y pégalo en el botón **Authorize**.

## Autenticación y seguridad

### Registro e inicio de sesión
- `POST /usuarios/` es el registro público. Exige `name`, `email` y `password` (12 a 128 caracteres, sin recortar espacios) y rechaza campos extra, por lo que no se puede autoasignar `role`. El email es único sin distinguir mayúsculas.
- Solo se guarda el hash Argon2id. Ningún DTO, error ni log devuelve `password` o `password_hash`.
- `POST /auth/login` responde el mismo error genérico (401) si el correo no existe, la clave es incorrecta o la cuenta está bloqueada, y no emite tokens ante un fallo.
- 5 intentos fallidos bloquean la cuenta durante 15 minutos (`bloqueado_hasta` queda en la BD). Los fallos durante el bloqueo no lo extienden y un login correcto reinicia el contador.

### Tokens

| Token | Transporte | Vigencia | Contenido | Almacenamiento |
| --- | --- | --- | --- | --- |
| Access | `Authorization: Bearer` | 15 min | `sub`, `type=access`, `jti`, `iat`, `exp`, `tv` | No se guarda |
| Refresh | Cookie `refresh_token` | 7 días | `sub`, `type=refresh`, `jti`, `exp`, `tv` | Hash SHA-256, `jti` y `familia_id` en `refresh_tokens` |
| Recuperación | Enlace por correo | 15 min | `sub`, `type=reset`, `jti`, `exp` | `jti` y `usado_en` en `password_reset_tokens` |

- Los tokens se firman con PyJWT (HS256). Se valida la firma, el algoritmo permitido, `exp`, `sub`, `jti` y el propósito (`type`): un refresh o un token de recuperación no sirven como access, ni al revés. El payload no contiene datos sensibles.
- `tv` se compara con `usuarios.token_version`; al restablecer la contraseña se incrementa y todo access anterior deja de valer.
- `POST /auth/refresh` rota el refresh: revoca el actual y emite uno nuevo de la misma familia con una actualización condicional. Reutilizar un refresh ya rotado o revocado responde 401 y revoca toda la familia.
- `POST /auth/logout` revoca el refresh y borra la cookie. El access ya emitido sigue válido hasta su `exp` (máximo 15 minutos), según el enfoque visto en clase.

### Recuperación de contraseña
1. `POST /auth/forgot-password` responde siempre el mismo mensaje, exista o no la cuenta, y limita las solicitudes repetidas por cuenta sin bloquearla.
2. El enlace con el token se envía por correo (Mailpit en desarrollo); el token nunca aparece en la respuesta HTTP.
3. `POST /auth/reset-password` valida firma, algoritmo, `exp`, sujeto y propósito, y consume el `jti` con una actualización condicional. Un segundo uso responde 400 aunque el token no haya vencido.
4. La cuenta se toma del `sub` del token validado; el body no acepta un ID de usuario.
5. En una sola transacción se guarda el nuevo hash, se marcan como usados los demás tokens de recuperación pendientes, se incrementa `token_version`, se revocan todos los refresh y se limpia el bloqueo. El usuario debe iniciar sesión de nuevo.

### Transporte, CSRF y CORS
- La cookie del refresh es `HttpOnly`, `Secure` (según `COOKIE_SECURE`), `SameSite=Strict` y `Path=/auth`, así que solo viaja a las rutas de autenticación del mismo sitio.
- Las operaciones de negocio se autentican con el header `Authorization`, que el navegador no envía automáticamente; por eso no son vulnerables a CSRF. `SameSite=Strict` impide que un sitio ajeno dispare `/auth/refresh` o `/auth/logout` con la cookie.
- CORS acepta credenciales solo desde los orígenes explícitos de `CORS_ALLOWED_ORIGINS`, con métodos y headers acotados.

### Permisos

| Perfil | Puede |
| --- | --- |
| Sin token | Registrarse, iniciar sesión, renovar, cerrar sesión, recuperar la contraseña y consultar `/health` |
| `usuario` | Ver y modificar su perfil, sus hábitos y sus registros; listar categorías |
| `admin` | Todo lo anterior sobre cualquier usuario, listar usuarios y gestionar categorías |

Sin token o con un token inválido se responde **401**; con un token válido sin permiso sobre el recurso, **403**.

## Ejecución de pruebas

| Nivel | Carpeta | Casos | Qué cubre | Condiciones |
| --- | --- | --- | --- | --- |
| Unitarias | `tests/unit/` | 29 | Reglas de dominio, servicios, credenciales, permisos y validación de tokens | Sin BD, red ni correo |
| Integración | `tests/integration/` | 37 | Repositorios, unicidad, relaciones, refresh, consumo de recuperación, migraciones y seeders | BD aislada creada con `alembic upgrade head` y eliminada al terminar |
| API | `tests/api/` | 229 | Contrato HTTP, validaciones, permisos, OpenAPI y CORS | `TestClient` con SQLite en memoria |
| E2E | `tests/e2e/` | 3 | Acceso y negocio; recuperación leyendo Mailpit; permisos 401, 403 y éxito | `httpx` contra la API levantada y Mailpit |

Los datos de prueba son sintéticos y nunca se usan datos reales de usuarios. Los tokens vencidos se generan con tiempos controlados, sin esperas.

### Pruebas automatizadas (pytest)
```bash
uv sync --group dev
export JWT_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
uv run pytest
```
Ese comando ejecuta todo el conjunto y falla si alguna prueba falla o si la cobertura baja del 85 % (`fail_under` en `pyproject.toml`). Por nivel:
```bash
uv run pytest tests/unit
uv run pytest tests/integration
uv run pytest tests/api
```

Las pruebas usan una base SQLite temporal (definida en `tests/conftest.py`), por lo que no modifican `habitos.db`. Para correrlas contra PostgreSQL, como en CI, define `TEST_DATABASE_URL=postgresql+psycopg://usuario:clave@localhost:5432/habitos_test`.

### Pruebas E2E
Requieren la API y Mailpit levantados con Docker y el seeder ejecutado:
```bash
docker compose up -d
docker compose exec api python -m app.infrastructure.seeders.seed
export SEED_ADMIN_PASSWORD='<clave del admin definida en .env>'
export E2E_BASE_URL=http://localhost:8000 MAILPIT_URL=http://localhost:8025
uv run pytest tests/e2e -v
```
Si la API o Mailpit no responden, los escenarios se marcan como omitidos (`skipped`) indicando el motivo.

### Cobertura y reportes
```bash
uv run pytest --cov=app --cov-report=term-missing --cov-report=html --cov-report=xml
```
El reporte HTML queda en `htmlcov/index.html` y el XML en `coverage.xml`. En CI se publican como el artifact `coverage-report`. Los resultados del commit evaluado están en [`docs/evidencias/`](docs/evidencias/README.md).

### Linter y formateador
```bash
uv run ruff check .            # linter (reglas versionadas en pyproject.toml)
uv run ruff format --check .   # verifica el formato sin modificar archivos
uv run ruff format .           # aplica el formato
```

### Pruebas manuales (Postman)
1. Iniciar la API con migraciones y seeders aplicados.
2. Importar `postman/backend-grupo-01.postman_collection.json` y `postman/backend-grupo-01.postman_environment.json` en Postman o Thunder Client.
3. Ejecutar la colección. Los casos, resultados esperados y obtenidos están en `test_manual/casos_prueba_e5.md`, y los defectos en `test_manual/bugs_found.md`.

### Desactivar entorno virtual del proyecto:
```bash
deactivate
```

## Integración continua (CI/CD)
El workflow `.github/workflows/ci.yml` se ejecuta en cada pull request y en cada push a `main`. Tiene dos jobs secuenciales; un paso fallido detiene el job y los siguientes no se ejecutan:

**Job `verify`**
1. Instala las dependencias fijadas con `uv sync --frozen` y genera un secreto JWT de prueba propio del job.
2. Ejecuta Ruff (linter) y verifica el formato sin modificar archivos.
3. Ejecuta las pruebas unitarias, de integración y de API con cobertura (mínimo 85 %) contra PostgreSQL 16 como servicio.
4. Construye la imagen etiquetada con el SHA del commit.
5. Publica el reporte de cobertura como artifact `coverage-report`.

**Job `e2e`** (solo si `verify` terminó con éxito)
1. Levanta la API, PostgreSQL y Mailpit con Docker Compose, con secretos aleatorios y enmascarados.
2. La API aplica las migraciones al iniciar y luego se ejecuta el seeder.
3. Ejecuta los 3 escenarios E2E por HTTP con `E2E_REQUIRED=true`: si la API o Mailpit no responden, fallan en vez de omitirse.

**Publicación y despliegue**
1. `publish-ghcr.yml` publica la imagen `sha-<commit>` en GHCR solo si el CI terminó con éxito.
2. La promoción a Kubero UCT es manual: se actualiza la aplicación con una revisión que ya pasó el CI. Si cualquier control falla, la imagen no se publica en GHCR y esa revisión no se promueve.
El detalle y la reproducción local están en [`docs/ci.md`](docs/ci.md).

## Despliegue en Kubero UCT

> Despliegue activo. La promoción a Kubero se hace manualmente con una revisión que ya pasó el CI; no está conectada automáticamente al pipeline.

| Dato | Valor |
| --- | --- |
| URL base | `https://habitos-api.inf.uct.cl` |
| Aplicación | habitos-api |
| Imagen promovida en Kubero | `ghcr.io/arielcovarrubia/backend-2026-grupo-01:v1.0` |
| SHA publicado por el tag `v1.0` | `a512a9599cadb48f1cdcd7990a435a929914b771` |
| Salud | [GET /health](https://habitos-api.inf.uct.cl/health) — HTTP 200 (`{"status":"ok","database":"ok"}`) |
| Swagger/OpenAPI | [Abrir /docs](https://habitos-api.inf.uct.cl/docs) |
| Evidencia de salud | [`docs/evidencias/kubero_health.txt`](docs/evidencias/kubero_health.txt) |
| Evidencia de logs | [`docs/evidencias/kubero_logs.txt`](docs/evidencias/kubero_logs.txt) |

La ruta raíz `/` no tiene una página configurada y puede responder 404; esto es esperado. Para comprobar y usar la API, abre `/health` o `/docs`.

El panel muestra la imagen `v1.0`; el SHA de la tabla es el commit al que apunta ese tag. La respuesta pública no expone un SHA inmutable del pod.

Comprobación de disponibilidad:
```bash
curl https://habitos-api.inf.uct.cl/health     # {"status":"ok","database":"ok"}
```

Los logs se revisan en el panel de Kubero UCT, en la sección **Logs** de la aplicación `habitos-api`. La API registra el inicio del servidor y una línea de acceso por petición (método, ruta y código); no escribe contraseñas, tokens ni secretos. La evidencia exportada está en [`docs/evidencias/kubero_logs.txt`](docs/evidencias/kubero_logs.txt) e incluye el arranque y peticiones a `/docs`, `/openapi.json` y `/health`. Antes de publicar nuevas capturas o logs, comprueba que no contengan credenciales.

La configuración se define como variables secretas en Kubero, nunca en el repositorio: `DATABASE_URL`, `JWT_SECRET_KEY`, `COOKIE_SECURE=true` (HTTPS) y `CORS_ALLOWED_ORIGINS=https://habitos-api.inf.uct.cl`, de modo que solo el propio dominio de la API puede llamarla con credenciales desde el navegador. El proyecto no dispone de un servidor SMTP en Kubero UCT, por lo que en Kubero no se configuran `SMTP_HOST`, `SMTP_PORT`, `EMAIL_FROM` ni `PASSWORD_RESET_URL`: `POST /auth/forgot-password` responde igual (mensaje genérico), registra en los logs que no pudo enviar el correo y no expone el token. El flujo completo de recuperación por correo se demuestra con Docker Compose y Mailpit (ver [Recuperación de contraseña](#recuperación-de-contraseña) y `tests/e2e/test_password_recovery.py`).

El contenedor ejecuta `alembic upgrade head` al iniciar. Las migraciones no borran tablas ni recargan datos, y el seeder solo se ejecuta manualmente la primera vez.

### Volver a una versión anterior
1. Volver a desplegar la imagen anterior por su etiqueta `sha-<commit>` o tag.
2. Si esa versión usa un esquema más antiguo, bajar antes la migración con `alembic downgrade <revisión>` desde la imagen actual. Por ejemplo, volver a una versión previa a las restricciones de integridad requiere `alembic downgrade 9b3e6d1a4c58`, porque el código anterior no completa `categorias.nombre_normalizado`.
3. Comprobar `GET /health` y revisar los logs.

Un `downgrade` puede eliminar columnas y sus datos, por lo que se debe respaldar la base antes de revertir.

## Limitaciones conocidas

- **Ventana del access tras el logout:** `POST /auth/logout` revoca el refresh, pero el access ya emitido sigue válido hasta su `exp` (máximo 15 minutos), según el enfoque visto en clase. Restablecer la contraseña sí lo invalida al instante, porque incrementa `token_version`.
- **Progreso semanal acotado:** `GET /habitos/{id}/progreso-semanal` calcula solo la semana actual (lunes a domingo); no guarda rachas ni historial de semanas anteriores.
- **Correo de recuperación en Kubero:** el proyecto no dispone de un servidor SMTP en Kubero UCT, así que en producción la solicitud de recuperación no envía el correo; el canal se demuestra en local con Mailpit, igual que en las pruebas E2E y en el CI.
- **Trazabilidad en Kubero por tag:** el panel muestra la imagen `v1.0` y la respuesta pública no expone un SHA inmutable del pod; la revisión se identifica por el commit al que apunta ese tag.

## Contrato de endpoints
Acceso: **Público**; **Auth**, cualquier usuario autenticado; **Dueño**, dueño del recurso o administrador; **Admin**, solo administrador. Todas las rutas protegidas pueden responder además 401 y 403.

| Entidad | Método | URI | Acceso | Descripción | Parámetros | Respuesta |
| --- | --- | --- | --- | --- | --- | --- |
| Autenticación | POST | `/auth/login` | Público | Valida credenciales, devuelve el access token y fija la cookie del refresh | **Body**: `LoginRequest` | 200 OK<br>`TokenResponse` |
| Autenticación | POST | `/auth/refresh` | Cookie | Rota el refresh y devuelve un access token nuevo | **Cookie**: `refresh_token` | 200 OK<br>`TokenResponse` |
| Autenticación | POST | `/auth/logout` | Cookie | Revoca el refresh y borra la cookie | **Cookie**: `refresh_token` | 204 No Content |
| Autenticación | GET | `/auth/me` | Auth | Datos del usuario autenticado | *Ninguno* | 200 OK<br>`AuthMeResponse` |
| Autenticación | POST | `/auth/forgot-password` | Público | Envía el enlace de recuperación (respuesta genérica) | **Body**: `ForgotPasswordRequest` | 200 OK |
| Autenticación | POST | `/auth/reset-password` | Público (token) | Restablece la contraseña con el token de recuperación | **Body**: `ResetPasswordRequest` | 200 OK |
| Usuario | POST | `/usuarios/` | Público | Registrar un nuevo usuario | **Body**: `UsuarioCreate` | 201 Created<br>`UsuarioResponse` |
| Usuario | GET | `/usuarios/` | Admin | Obtener el listado completo de usuarios | *Ninguno* | 200 OK<br>`list[UsuarioResponse]` |
| Usuario | GET | `/usuarios/{usuario_id}` | Dueño | Obtener la información de un usuario por su ID | **Path**: `usuario_id` (int) | 200 OK<br>`UsuarioResponse` |
| Usuario | PUT | `/usuarios/{usuario_id}` | Dueño | Actualizar nombre, email o zona horaria | **Path**: `usuario_id` (int)<br>**Body**: `UsuarioUpdate` | 200 OK<br>`UsuarioResponse` |
| Usuario | DELETE | `/usuarios/{usuario_id}` | Dueño | Eliminar un usuario si no tiene hábitos activos o pausados; sus hábitos archivados y registros se eliminan junto con la cuenta | **Path**: `usuario_id` (int) | 204 No Content |
| Hábitos | POST | `/habitos/` | Auth | Registrar un hábito propio; el admin puede indicar otro usuario | **Body**: `HabitoCreate`<br>**Query**: `usuario_id` (int, solo admin) | 201 Created<br>`HabitoResponse` |
| Hábitos | GET | `/habitos/` | Auth | Consultar hábitos con filtro, orden y paginación (primero filtra, luego ordena y al final pagina). Un usuario solo ve los suyos | **Query**:<br>- `usuario_id` (int, opcional, solo admin)<br>- `categoria_id` (int, opcional)<br>- `estado` (`ACTIVO`, `PAUSADO` o `ARCHIVADO`, opcional)<br>- `ordenar_por` (`nombre`, `frecuencia_semanal` o `fecha_creacion`; default: `nombre`)<br>- `direccion` (`asc` o `desc`; default: `asc`)<br>- `pagina` (int entre 1 y 10.000, default: 1)<br>- `limite` (int entre 1 y 100, default: 10)<br>Alias aceptados: `orden` = `ordenar_por`, `tamano_pagina` = `limite` | 200 OK<br>`HabitoPaginadoResponse` (`items`, `total`, `pagina`, `limite`, `total_paginas`) |
| Hábitos | GET | `/habitos/{habito_id}` | Dueño | Obtener los detalles de un hábito específico | **Path**: `habito_id` (int) | 200 OK<br>`HabitoResponse` |
| Hábitos | GET | `/habitos/{habito_id}/progreso-semanal` | Dueño | Comparar los registros completados de lunes a domingo con la meta semanal del hábito; el porcentaje tiene un máximo de 100% | **Path**: `habito_id` (int) | 200 OK<br>`ProgresoSemanalResponse` (`habito_id`, `semana_inicio`, `semana_fin`, `completados`, `meta_semanal`, `porcentaje`) |
| Hábitos | PUT | `/habitos/{habito_id}` | Dueño | Modificar los datos de un hábito existente | **Path**: `habito_id` (int)<br>**Body**: `HabitoUpdate` | 200 OK<br>`HabitoResponse` |
| Hábitos | DELETE | `/habitos/{habito_id}` | Dueño | Archivar un hábito (borrado lógico: cambia su estado a `ARCHIVADO` y conserva sus registros) | **Path**: `habito_id` (int) | 204 No Content |
| Hábitos | POST | `/habitos/{habito_id}/desarchivar` | Dueño | Reactivar un hábito archivado | **Path**: `habito_id` (int) | 200 OK<br>`HabitoResponse` |
| Registros de Hábito | POST | `/registros/` | Dueño del hábito | Crear un nuevo registro de cumplimiento para un hábito | **Body**: `RegistroHabitoCreate` | 201 Created<br>`RegistroHabitoResponse` |
| Registros de Hábito | GET | `/registros/` | Auth | Listar los registros (un usuario solo ve los suyos) | *Ninguno* | 200 OK<br>`list[RegistroHabitoResponse]` |
| Registros de Hábito | GET | `/registros/{registro_id}` | Dueño | Obtener la información de un registro por su ID | **Path**: `registro_id` (int) | 200 OK<br>`RegistroHabitoResponse` |
| Registros de Hábito | PUT | `/registros/{registro_id}` | Dueño | Actualizar los datos de un registro existente | **Path**: `registro_id` (int)<br>**Body**: `RegistroHabitoUpdate` | 200 OK<br>`RegistroHabitoResponse` |
| Registros de Hábito | DELETE | `/registros/{registro_id}` | Dueño | Eliminar un registro de hábito | **Path**: `registro_id` (int) | 204 No Content |
| Categorías | GET | `/categorias/` | Auth | Listar todas las categorías disponibles | *Ninguno* | 200 OK<br>`list[CategoriaResponse]` |
| Categorías | POST | `/categorias/` | Admin | Crear una nueva categoría de hábitos | **Body**: `CategoriaCreate` | 201 Created<br>`CategoriaResponse` |
| Categorías | GET | `/categorias/{categoria_id}` | Auth | Obtener una categoría por su ID | **Path**: `categoria_id` (int) | 200 OK<br>`CategoriaResponse` |
| Categorías | PUT | `/categorias/{categoria_id}` | Admin | Actualizar nombre, descripción, estado o prioridad de una categoría | **Path**: `categoria_id` (int)<br>**Body**: `CategoriaUpdate` | 200 OK<br>`CategoriaResponse` |
| Categorías | DELETE | `/categorias/{categoria_id}` | Admin | Eliminar una categoría sin hábitos asociados | **Path**: `categoria_id` (int) | 204 No Content |
| Categorías | POST | `/categorias/{categoria_id}/activar` | Admin | Reactivar una categoría | **Path**: `categoria_id` (int) | 200 OK<br>`CategoriaResponse` |
| Salud | GET | `/health` | Público | Verificar que la API y la base de datos respondan | *Ninguno* | 200 OK<br>`HealthResponse` (503 si la BD no responde) |

En total: 23 endpoints de negocio (incluido el registro `POST /usuarios/`), 6 de autenticación y 1 de salud.

### Reglas de negocio
1. La fecha de un registro debe estar entre `2000-01-01` y hoy, calculado con la zona horaria del usuario.
2. Un hábito tiene como máximo un registro por fecha.
3. No se crean registros para hábitos archivados o pausados. Los registros de un hábito archivado no se editan ni se eliminan; el hábito debe desarchivarse primero.
4. Un usuario no repite nombres de hábito (sin distinguir mayúsculas).
5. No se asocian hábitos a categorías inactivas ni se desarchiva un hábito de una categoría inactiva.
6. No se elimina una categoría con hábitos (400). No se elimina un usuario con hábitos activos o pausados (409); si todos están archivados, la cuenta, sus hábitos y registros se eliminan permanentemente.
7. Eliminar un hábito lo archiva y conserva su historial.
8. El progreso semanal considera la semana calendario de lunes a domingo en la zona horaria del dueño del hábito. Solo cuenta registros completados y el porcentaje se limita a 100%.

### Validaciones (422)

| Campo | Regla |
| --- | --- |
| `email` | Formato válido, máximo 100 caracteres |
| `password` | 12 a 128 caracteres, al registrar y al restablecer |
| `name` | 2 a 60 caracteres, con espacios internos normalizados |
| `zona_horaria` | Zona horaria IANA válida |
| `nombre` de hábito / de categoría | 3 a 50 / 3 a 30 caracteres, con espacios normalizados |
| `frecuencia_semanal` | Entre 1 y 7 |
| `fecha_registro` | Desde `2000-01-01` hasta hoy en la zona horaria del usuario |
| `orden_prioridad` | Entre 1 y 5 |
| `valor_medido` | Entre 0 y 1.000.000, sin `NaN` ni `Infinity` |
| `nota` / `descripcion` | 1 a 200 caracteres |
| Campos no declarados | Rechazados al registrar y al crear (`extra="forbid"`) |

## Retroalimentación y evidencias
- Observaciones del docente, cambios aplicados y su comprobación: [`docs/retroalimentacion.md`](docs/retroalimentacion.md).
- Evidencias de verificación ligadas a commits (Ruff, pruebas por nivel, cobertura, migraciones y E2E): [`docs/evidencias/`](docs/evidencias/README.md).
- Ejecuciones del pipeline: pestaña **Actions** del repositorio. Capturas de una ejecución exitosa, de un fallo de Ruff que bloquea la publicación y de su corrección: [`docs/evidencias/capturas/`](docs/evidencias/capturas/).

## Estado de los criterios

| Criterio | Estado | Evidencia |
| --- | --- | --- |
| 1. Aplicación de retroalimentación | Listo: 4 observaciones registradas y corregidas | `docs/retroalimentacion.md` |
| 2. Continuidad, capas y documentación | Listo | Este README, `/docs` y diagramas |
| 3. Contenedores y configuración | Listo | `Dockerfile`, `docker-compose.yml`, `.env.example` y `docs/evidencias/docker_compose_verification.txt` |
| 4. Registro, login y permisos | Listo | `tests/api/test_auth_authorization.py`, `tests/e2e/test_permissions.py` |
| 5. JWT, refresh y logout | Listo | `tests/unit/test_auth_security.py`, `tests/integration/test_user_auth_persistence.py` |
| 6. Recuperación con JWT | Listo | `tests/api/test_auth_flows.py`, `tests/e2e/test_password_recovery.py` |
| 7. Pruebas unitarias | Listo (29 casos) | `tests/unit/` |
| 8. Pruebas de integración | Listo (37 casos) | `tests/integration/` |
| 9. Pruebas E2E | Listo (3 escenarios, también en CI) | `tests/e2e/`, `docs/evidencias/e2e_results.txt` |
| 10. Calidad y CI/CD | Listo: Ruff, formato, tres niveles de prueba, cobertura y publicación solo tras CI exitoso, con capturas del pipeline verde, del fallo bloqueado y de su corrección | `.github/workflows/`, `docs/evidencias/capturas/` |
| 11. Operación en Kubero UCT | Listo: API disponible en `https://habitos-api.inf.uct.cl` | [Despliegue en Kubero UCT](#despliegue-en-kubero-uct) |

## Apoyo externo
Durante el desarrollo se usó apoyo de herramientas de IA conforme a las indicaciones del curso, tales como:
- Codex / ChatGPT
- Copilot
- Claude

Cada integrante revisó, probó y puede explicar el código incorporado.