# Registro histórico de bugs

Registro unificado de los hallazgos de `test_manual/bugs_found.md` y `tests/bugs_found.md`. Las referencias de commit corresponden a objetos existentes en `git log`; los hallazgos iniciales conservan también las referencias que constaban en el reporte original.

## Bugs reportados en las pruebas manuales

### BUG-01 — Routers de hábitos, categorías y registros no conectados

- **Descripción:** La aplicación inicialmente solo registraba el router de usuarios.
- **Pasos para reproducir:** Iniciar la API en la versión inicial y enviar `GET /habitos/`, `GET /categorias/` o `GET /registros/`.
- **Esperado:** Las rutas registradas responden con el recurso o con un error propio de la ruta.
- **Obtenido:** `404 Not Found`.
- **Estado:** Corregido — commit `1525146`.

### BUG-02 — Parámetros de body de usuarios interpretados como query

- **Descripción:** Los parámetros `datos` de crear y actualizar usuario no tenían el tipo de schema declarado.
- **Pasos para reproducir:** Enviar JSON válido a `POST /usuarios/` o `PUT /usuarios/{usuario_id}` en la versión afectada.
- **Esperado:** El body se valida y la operación responde `201` o `200`.
- **Obtenido:** `422` solicitando un parámetro de query.
- **Estado:** Corregido — commit `99d5bbe`.

### BUG-03 — Dependencia email-validator ausente

- **Descripción:** Pydantic usa `EmailStr`, pero faltaba instalar el validador opcional.
- **Pasos para reproducir:** Instalar las dependencias de la versión afectada e importar/iniciar la API.
- **Esperado:** La aplicación inicia con la validación de correo disponible.
- **Obtenido:** Error de importación indicando que falta `email-validator`.
- **Estado:** Corregido — commit `8271ef7`.

### BUG-04 — Desajuste entre repositorio y servicio de usuarios

- **Descripción:** El servicio llamaba operaciones con nombres que el repositorio no exponía.
- **Pasos para reproducir:** Ejecutar operaciones CRUD de usuarios en la versión afectada.
- **Esperado:** El servicio persiste, lista, obtiene, actualiza y elimina usuarios.
- **Obtenido:** Importaciones u operaciones incompatibles entre servicio y repositorio.
- **Estado:** Corregido — commit `497139a`.

### BUG-05 — Errores de validación y campos de registros

- **Descripción:** El contrato de creación y respuesta de registros no coincidía con los campos requeridos por el servicio.
- **Pasos para reproducir:** Crear un registro omitiendo `completado` o consultar su respuesta en la versión afectada.
- **Esperado:** `completado` usa su valor por defecto y la respuesta incluye `creado_en`.
- **Obtenido:** `422` o error al construir la respuesta por falta de atributos.
- **Estado:** Corregido — commit `99d5bbe`.

### BUG-06 — Correo duplicado con diferencias de mayúsculas

- **Descripción:** Se podían registrar direcciones equivalentes con distinto uso de mayúsculas.
- **Pasos para reproducir:** Registrar `Ana@x.cl` y luego `ana@x.cl`.
- **Esperado:** La segunda alta responde `409`.
- **Obtenido:** En la versión reportada se creaban ambas cuentas.
- **Estado:** Corregido — commit `577b2ba`; regresión en `tests/api/test_bugs_conocidos.py`.

### BUG-07 — Eliminación de usuario con hábitos relacionados

- **Descripción:** El borrado podía dejar datos relacionados huérfanos.
- **Pasos para reproducir:** Crear usuario y hábito; intentar `DELETE /usuarios/{usuario_id}`.
- **Esperado:** Se rechaza la operación con conflicto/regla de negocio o se eliminan relaciones de manera íntegra.
- **Obtenido:** En la versión reportada el usuario se eliminaba y quedaban hábitos/registros sin dueño.
- **Estado:** Corregido — PR #40, conservado en el historial original; regresión en `tests/api/test_bugs_conocidos.py`.

### BUG-08 — Hábito creado en categoría inactiva

- **Descripción:** Se aceptaba una nueva relación con una categoría desactivada.
- **Pasos para reproducir:** Desactivar una categoría y enviar `POST /habitos/` usando su ID.
- **Esperado:** La creación se rechaza con error de regla de negocio.
- **Obtenido:** Se creaba el hábito.
- **Estado:** Corregido — commit `99d5bbe`; regresión en `tests/api/test_bugs_conocidos.py`.

### BUG-09 — Registro creado para hábito archivado

- **Descripción:** Se aceptaban registros nuevos sobre hábitos archivados.
- **Pasos para reproducir:** Archivar un hábito y enviar `POST /registros/` con su ID.
- **Esperado:** La creación se rechaza.
- **Obtenido:** Se creaba el registro.
- **Estado:** Corregido — commit `99d5bbe`; regresión en `tests/api/test_bugs_conocidos.py`.

### BUG-10 — Filtro de estado de hábito aceptaba valor inválido

- **Descripción:** El filtro `estado` aceptaba valores ajenos a los estados del dominio.
- **Pasos para reproducir:** Consultar `GET /habitos/?estado=xyz`.
- **Esperado:** Error `400` por regla de negocio o `422` por validación.
- **Obtenido:** `200` con una lista vacía en la versión reportada.
- **Estado:** Corregido — commit `0d6c433`; regresión en `tests/api/test_bugs_conocidos.py`.

### BUG-11 — Nota de registro compuesta solo por espacios

- **Descripción:** La nota se aceptaba sin contenido significativo.
- **Pasos para reproducir:** Enviar `POST /registros/` o `PUT /registros/{registro_id}` con `nota` de espacios.
- **Esperado:** `422` o normalización documentada.
- **Obtenido:** La nota se aceptaba en la versión reportada.
- **Estado:** Corregido — commit `b628267`; regresión en `tests/api/test_bugs_conocidos.py` y `tests/api/test_registros.py`.

### BUG-12 — Contrato de formato de errores discrepante

- **Descripción:** Un reporte previo esperaba `detail` mientras el contrato acordado usa `error` con `code`, `message` y `details`.
- **Pasos para reproducir:** Provocar un error HTTP o de validación y comparar el JSON con el contrato vigente.
- **Esperado:** Respuesta uniforme `{"error":{"code":"...","message":"...","details":[]}}`.
- **Obtenido:** En versiones anteriores variaba el formato de errores.
- **Estado:** Corregido — commit `188324a`; el formato está documentado en `app/main.py`.

### BUG-13 — Los datos no persistían tras reiniciar el servidor

- **Descripción:** Los repositorios iniciales usaban estructuras en memoria.
- **Pasos para reproducir:** Crear datos, detener y reiniciar el servidor, y consultar los mismos recursos.
- **Esperado:** Los datos sobreviven al reinicio y las cuentas sembradas son visibles.
- **Obtenido:** Los datos se perdían al reiniciar.
- **Estado:** Corregido — PR #40 y commit `dbf56fc`; prueba actual en `tests/integration/test_persistencia.py`.

## Hallazgos históricos registrados en `tests/bugs_found.md`

### HIST-01 — DTO de registro de cuenta ausente

- **Descripción:** El reporte indicaba que no existía un DTO que validara nombre, correo, contraseña y campos adicionales.
- **Pasos para reproducir:** Revisar `app/presentation/schemas/auth_schema.py` y probar el registro con contraseña corta o campos extra.
- **Esperado:** DTO de registro con contraseña mínima y rechazo de campos extra.
- **Obtenido:** El DTO faltaba en la versión reportada.
- **Estado:** Corregido — commit `2ec5d87`; cubierto en `tests/unit/test_auth_security.py`.

### HIST-02 — Excepción de token inválido ausente

- **Descripción:** El reporte señalaba que errores JWT escapaban como excepciones de PyJWT.
- **Pasos para reproducir:** Decodificar un JWT alterado, vencido o de propósito incorrecto.
- **Esperado:** Error de dominio controlado.
- **Obtenido:** La excepción de dominio no estaba disponible en la versión reportada.
- **Estado:** Corregido — commit `28573de`; cubierto en `tests/unit/test_auth_security.py`.

### HIST-03 — Pruebas esperaban una clase AuthService inexistente

- **Descripción:** Las pruebas antiguas requerían una clase de servicio con repositorios inyectados y una entidad `RefreshToken` con `esta_vigente()`, mientras la implementación expone funciones de módulo y persiste tokens como modelos.
- **Pasos para reproducir:** Ejecutar los antiguos casos xfail que importaban `AuthService`.
- **Esperado:** Pruebas alineadas con la interfaz existente y sin llamadas externas.
- **Obtenido:** Los imports de la clase inexistente fallaban.
- **Estado:** Corregido como expectativa obsoleta — commit `c154920`; pruebas actuales en `tests/unit/test_login_flow.py`.

### HIST-04 — Bloqueo de cuenta y familia de refresh tokens ausentes

- **Descripción:** La implementación inicial carecía del estado persistente de bloqueo y de agrupación de refresh tokens.
- **Pasos para reproducir:** Probar cinco fallos de autenticación y reutilizar un refresh token revocado.
- **Esperado:** Bloqueo persistente y revocación de la familia al detectar reutilización.
- **Obtenido:** Los campos y comportamiento no existían en la versión reportada.
- **Estado:** Corregido — commits `43c43cf` y `f978f67`; pruebas en `tests/unit/` y `tests/integration/test_user_auth_persistence.py`.

### HIST-05 — Colección usaba rutas de autenticación inexistentes

- **Descripción:** La colección incluía `POST /auth/logout-todos`; el reporte también decía erróneamente que faltaban `/auth/me` y `/health`.
- **Pasos para reproducir:** Comparar rutas de la colección con `app.openapi()` o consultar `GET /openapi.json`.
- **Esperado:** La colección usa solo rutas registradas.
- **Obtenido:** `POST /auth/logout-todos` no existe; `/auth/me` y `/health` sí están implementadas.
- **Estado:** Corregido — commit `de04473`; colección vigente en `postman/backend-grupo-01.postman_collection.json`.

### HIST-06 — Desarchivado repetido y acceso a hábito ajeno

- **Descripción:** Se reportó que un hábito activo podía desarchivarse otra vez y que faltaba comprobar la propiedad al desarchivar.
- **Pasos para reproducir:** Repetir `POST /habitos/{habito_id}/desarchivar` en un hábito activo; repetir con el token de otro usuario.
- **Esperado:** La operación repetida se rechaza y el recurso ajeno no se modifica.
- **Obtenido:** En la versión reportada se aceptaba el cambio o faltaba control de propietario.
- **Estado:** Corregido — commits `48f4513` y `e5ec645`; pruebas normales en `tests/api/test_archive_and_category_rules.py`.

### HIST-07 — Logout global no invalida toda la sesión

- **Descripción:** El test de persistencia global espera incremento de `token_version` y revocación de todos los refresh tokens.
- **Pasos para reproducir:** Crear refresh tokens, llamar `revoke_all_sessions` y comprobar usuario/tokens almacenados.
- **Esperado:** `token_version` aumenta y todos los refresh tokens quedan revocados.
- **Obtenido:** `revoke_all_sessions` revocaba los refresh tokens pero no incrementaba `token_version`, por lo que el access token vigente seguía válido; la prueba estaba marcada `xfail`.
- **Estado:** Corregido — `revoke_all_sessions` ahora incrementa `token_version` y revoca los refresh en una sola transacción; se quitó el `xfail` de `tests/integration/test_account_state_persistence.py`.

### HIST-08 — Relación entre completado, medición y unidad pendiente de acuerdo

- **Descripción:** Se dejó pendiente definir restricciones cruzadas entre `completado`, `valor_medido` y la unidad del hábito.
- **Pasos para reproducir:** Acordar casos permitidos con la responsable del DTO/regla y luego probarlos en creación/actualización de registros.
- **Esperado:** Contrato de negocio acordado y cubierto por validación/pruebas.
- **Obtenido:** La validación cruzada no se modificó mientras falta el acuerdo.
- **Estado:** Abierto — pendiente de definición compartida.

## Notas del historial manual

- En el reporte original, BUG-13 se verificó después del PR #40; la prueba automatizada ahora está en `tests/integration/test_persistencia.py`.
- Los antiguos bugs 6 a 11 se conservan como casos de regresión `test_corregido_*` en `tests/api/test_bugs_conocidos.py`.
- BUG-12 se había cerrado como discrepancia de contrato; el formato `error` es el contrato vigente.
- Observaciones históricas, no defectos: categorías con hábitos asociados no se eliminan; hábitos archivados conservan su nombre por usuario; `PUT /usuarios/{usuario_id}` vacío no cambia datos; categorías no tienen filtros/paginación; borrar usuario con hábitos archivados también se rechaza.
