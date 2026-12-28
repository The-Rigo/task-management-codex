# Tasks: Gestión privada de tareas

Fuentes: [plan](plan.md), [especificación](spec.md), [decisiones](research.md), [modelo](data-model.md), [API](contracts/api.md), [interfaz](contracts/ui.md) y [validación](quickstart.md).

## Formato y rutas

Cada ID identifica una entrega verificable. [P] permite ejecutar en paralelo las tareas consecutivas del mismo bloque una vez cumplidos sus requisitos. Las rutas de código parten de la raíz. Los documentos enlazados están junto a este archivo. Aplicar la [constitución](../../.specify/memory/constitution.md) en cada entrega.

## Fase 1 · Preparación

- [X] T001 [P] Configurar Python 3.12, FastAPI, Uvicorn, Pydantic, email-validator, psycopg con pool, PyJWT, pwdlib Argon2 y extras pytest/HTTPX en backend/pyproject.toml.
- [X] T002 [P] Inicializar Angular CLI standalone con las versiones de research.md, Material, CDK, TestBed y Playwright en frontend/package.json y frontend/package-lock.json. Configurar scripts start, build, test y e2e.
- [X] T003 [P] Documentar todas las variables de quickstart.md, credenciales separadas y valores ficticios en .env.example. Excluir secretos, entornos, dependencias y compilaciones en .gitignore.
- [X] T004 Configurar proxy de /api a FastAPI en frontend/proxy.conf.json y frontend/angular.json, y tema Material en frontend/src/styles.scss.

## Fase 2 · Base compartida obligatoria

- [X] T005 [P] Definir db y migrate en docker-compose.yml con PostgreSQL 16 local, pgdata, pg_isready, service_healthy, Flyway fijado y SQL de solo lectura. Aprovisionar roles y privilegios mínimos en backend/db/init.sh.
- [X] T006 [P] Crear backend/migrations/V001__create_users.sql aplicando [`users.id`](data-model.md), [`users.name`](data-model.md), [`users.email`](data-model.md), [`users.password_hash`](data-model.md), [`users.created_at`](data-model.md).
- [X] T007 [P] Crear backend/migrations/V002__create_tasks.sql aplicando [`tasks.id`](data-model.md), [`tasks.owner_id`](data-model.md), [`tasks.title`](data-model.md), [`tasks.description`](data-model.md), [`tasks.priority`](data-model.md), [`tasks.status`](data-model.md), [`tasks.due_date`](data-model.md), [`tasks.created_at`](data-model.md).
- [X] T008 [P] Crear backend/migrations/V003__create_login_attempts.sql aplicando [`login_attempts.email_key`](data-model.md), [`login_attempts.failures`](data-model.md), [`login_attempts.locked_until`](data-model.md).
- [X] T009 [P] Definir ambos índices de V004 del modelo en backend/migrations/V004__index_tasks.sql.
- [X] T010 [P] Validar configuración y claves independientes desde .env en backend/app/core/settings.py y gestionar el ciclo del pool en backend/app/repositories/database.py.
- [X] T011 [P] Centralizar errores HTTP, mensajes españoles, carga y resultados inciertos sin repetir escrituras en frontend/src/app/core/errors.ts.
- [X] T012 Ejecutar migrate, validate y repetición sin cambios según quickstart.md. Configurar aislamiento de TEST_DATABASE_URL y migraciones en backend/tests/conftest.py.
- [X] T013 Crear backend/app/main.py y backend/app/api/errors.py con ciclo de vida, prefijo v1, envoltorios, validación estricta, errores 400/422/500/503, no-store y registros sin datos privados.
- [X] T014 Configurar proveedores HTTP, rutas y localización española en frontend/src/app/app.config.ts y frontend/src/app/app.routes.ts.

## Fase 3 · US1 · Acceso personal (P1)

**Objetivo** — Registrar, autenticar y cerrar sesiones (FR-001 a FR-003). **Prueba independiente** — Con una cuenta nueva comprobar los pasos 1 y 4 de quickstart.md, incluidos bloqueo, retroceso y vencimiento sin actividad.

### Implementación

- [X] T015 [P] [US1] Definir entradas estrictas, normalización y salidas públicas de registro y login en backend/app/api/auth_schemas.py según [users.name](data-model.md), [users.email](data-model.md) y el contrato.
- [X] T016 [P] [US1] Implementar Argon2id, hash ficticio, HMAC del correo, emisión y validación JWT con reloj inyectable según research.md en backend/app/core/security.py.
- [X] T017 [P] [US1] Crear estado de sesión en memoria con Signals, temporizador absoluto, comprobación al recuperar visibilidad, limpieza y aviso de salida entre pestañas en frontend/src/app/core/session.ts.
- [X] T018 [US1] Definir puertos y transacción en backend/app/services/auth_ports.py e implementar unicidad concurrente, bloqueo por clave y confirmación incluso ante fallo en backend/app/repositories/auth.py.
- [X] T019 [US1] Orquestar registro, verificación uniforme, reinicio, espera sin extensión y emisión de acceso en backend/app/services/auth.py según el modelo.
- [X] T020 [US1] Publicar POST /auth/register y /auth/login con 409, 401, 429 y Retry-After en backend/app/api/auth.py. Inyectar identidad Bearer en backend/app/api/dependencies.py y registrar rutas en backend/app/main.py.
- [X] T021 [US1] Crear guard e interceptor funcionales para origen privado, 401 de sesión actual y redirección en frontend/src/app/core/auth.guard.ts y frontend/src/app/core/auth.interceptor.ts.
- [X] T022 [US1] Implementar formularios de alta y acceso, validaciones, espera restante y navegación en frontend/src/app/features/auth/register.ts y frontend/src/app/features/auth/login.ts.
- [X] T023 [US1] Conectar proveedores y rutas públicas y privadas en frontend/src/app/app.config.ts y frontend/src/app/app.routes.ts. Crear espacio protegido con salida y vista inicial vacía en frontend/src/app/features/tasks/workspace.ts.

### Verificación automatizada

- [X] T024 [P] [US1] Crear backend/tests/unit/test_auth.py con pytest, reloj y repositorios simulados. Cubrir registro duplicado, credenciales indistinguibles, reinicio, quinto fallo, bloqueo sin extensión y vencimiento de acceso.
- [X] T025 [P] [US1] Crear frontend/src/app/core/auth.spec.ts con TestBed y HTTP simulado. Comprobar formularios, guard, destino de Bearer, 401 público y privado, temporizador, reinicio sin credenciales y salida entre pestañas.

## Fase 4 · US2 · Guardar tareas privadas (P1) · MVP funcional

**Objetivo** — Crear y consultar tareas propias (FR-004 a FR-007 y API de FR-008). **Prueba independiente** — Crear tareas mínima y completa con Ana, volver a entrar y comparar lista y consulta directa con Luis. Verificar límites y rechazo de propietario inyectado. Repetir el aislamiento para cada escritura al incorporarla.

### Implementación

- [X] T026 [P] [US2] Definir CreateTask, Task y página estrictos en backend/app/api/task_schemas.py validando [`tasks.title`](data-model.md), [`tasks.description`](data-model.md), [`tasks.priority`](data-model.md), [`tasks.due_date`](data-model.md) según el modelo.
- [X] T027 [P] [US2] Crear tipos y cliente para crear, listar y consultar en frontend/src/app/features/tasks/task-api.ts según contracts/api.md.
- [X] T028 [US2] Definir puertos en backend/app/services/task_ports.py y consultas parametrizadas en backend/app/repositories/tasks.py para alta, detalle y listado con propietario, filtros, orden estable y conteo en una instantánea.
- [X] T029 [US2] Implementar creación con identidad autenticada, valores iniciales y ausencia indistinguible en backend/app/services/tasks.py.
- [X] T030 [US2] Publicar POST y GET /tasks y GET /tasks/{id} con filtros y paginación en backend/app/api/tasks.py. Conectar dependencias y router en backend/app/main.py.
- [X] T031 [US2] Crear formulario reactivo reutilizable con validación Unicode y fecha local en frontend/src/app/features/tasks/task-form.ts.
- [X] T032 [US2] Implementar lista y paginación Material con Signals, @if y @for, descarte de respuestas obsoletas y limpieza al salir en frontend/src/app/features/tasks/task-store.ts y frontend/src/app/features/tasks/workspace.ts. Conectar alta y reconsulta ante errores. Centralizar en task-store.ts la recarga tras escrituras conservando filtros y ajustando a la última página válida si la actual ya no existe.

### Verificación automatizada

- [X] T033 [US2] Crear backend/tests/integration/test_postgres.py sobre PostgreSQL 16 aislado. Verificar migración limpia, actualización con datos, unicidad concurrente, bloqueo por correo, persistencia, propietario, orden estable, doce combinaciones de filtros y páginas 20/20/1 mediante la API.

## Fase 5 · US3 · Filtrar y actualizar (P2)

**Objetivo** — Completar la interfaz de FR-008 y modificar tareas (FR-009, FR-010 y FR-012). **Prueba independiente** — Preparar seis tareas propias y una ajena. Verificar las doce combinaciones, marcado reversible, limpieza de campos, conservación del orden y rechazo de cambios ajenos. Repetir con 41 tareas según quickstart.md.

### Implementación

- [X] T034 [P] [US3] Definir TaskPatch en backend/app/api/task_schemas.py según [tasks.status](data-model.md) y los validadores de T026. Distinguir omisión de null y rechazar cuerpos vacíos o campos protegidos.
- [X] T035 [P] [US3] Crear controles de estado y prioridad independientes con etiquetas españolas y opción Todas en frontend/src/app/features/tasks/task-filters.ts.
- [X] T036 [US3] Extender backend/app/services/task_ports.py y backend/app/repositories/tasks.py con UPDATE parcial parametrizado por propietario e id, columnas permitidas y RETURNING sin reinserción.
- [X] T037 [US3] Aplicar cambios explícitos de estado y edición concurrente según research.md en backend/app/services/tasks.py. Exponer PATCH /tasks/{id} en backend/app/api/tasks.py con 404 uniforme.
- [X] T038 [US3] Añadir PATCH al cliente frontend/src/app/features/tasks/task-api.ts y reiniciar a la primera página al cambiar filtros y reutilizar la recarga de T032 tras editar o marcar en frontend/src/app/features/tasks/task-store.ts.
- [X] T039 [US3] Integrar edición de campos modificados, limpieza de opcionales, filtros y casilla de una acción en frontend/src/app/features/tasks/task-form.ts y frontend/src/app/features/tasks/workspace.ts. Descartar borradores al vencer la sesión.

### Verificación automatizada

- [X] T040 [US3] Crear backend/tests/integration/test_concurrency.py con dos conexiones y orden de confirmación controlado para campos iguales y distintos. Configurar frontend/playwright.config.ts para pruebas aisladas y en frontend/e2e/recovery.spec.ts simular pérdida de respuesta al editar, verificar reconsulta sin éxito falso ni reenvío y expiración antes de guardar.

## Fase 6 · US4 · Eliminación confirmada (P2)

**Objetivo** — Borrar solo la tarea elegida (FR-011 y FR-012). **Prueba independiente** — Con dos tareas propias cancelar, cerrar y confirmar. Volver a entrar y verificar que solo falta la confirmada. Comparar DELETE ajeno con inexistente y comprobar que el propietario conserva sus datos.

### Implementación

- [X] T041 [P] [US4] Añadir borrado definitivo con propietario e id y RETURNING en backend/app/repositories/tasks.py y su interfaz en backend/app/services/task_ports.py.
- [X] T042 [P] [US4] Crear diálogo Material con título, aviso irreversible, foco en Cancelar y cierre seguro con Escape en frontend/src/app/features/tasks/delete-dialog.ts.
- [X] T043 [US4] Resolver ausencia uniforme en backend/app/services/tasks.py y publicar DELETE /tasks/{id} con 204 sin cuerpo o 404 en backend/app/api/tasks.py.
- [X] T044 [US4] Conectar DELETE en frontend/src/app/features/tasks/task-api.ts y reutilizar la recarga de T032 tras borrar en frontend/src/app/features/tasks/task-store.ts.
- [X] T045 [US4] Integrar diálogo en frontend/src/app/features/tasks/workspace.ts. Enviar una sola solicitud tras confirmación explícita con sesión vigente y cerrar el diálogo al salir.

## Fase 7 · Calidad transversal y entrega

- [X] T046 [P] Completar FR-013 en frontend/src/app/core/errors.ts y frontend/src/app/features/tasks/workspace.ts. Revisar textos, teclado, anuncios de error, recuperación tras desconexión y distinción entre lista vacía y filtros sin resultados.
- [X] T047 [P] Documentar instalación local, roles, configuración HTTPS, recuperación tras fallo de migración, limitaciones del JWT y revisión de soporte de Angular 19 antes de producción en README.md.
### Pruebas transversales tras US3 y US4

- [X] T048 [P] Crear backend/tests/integration/test_access.py con HTTPX. Exigir 401 UNAUTHORIZED sin token, con token inválido y con token vencido en cada operación privada. Probar aislamiento bidireccional, conteos, 404 idénticos, rechazo de owner_id y ausencia de cambios tras denegación.
- [X] T049 [P] Crear backend/tests/contract/test_api.py para las siete operaciones de contracts/api.md. Comprobar esquemas, límites, tipos, claves extra, 200/201/204, errores 400/401/404/409/422/429/500/503, Retry-After, no-store y mensajes españoles sin secretos.
- [X] T050 [P] Crear frontend/e2e/tasks.spec.ts con cuentas aisladas. Cubrir registro, acceso, filtros, paginación, diez ciclos CRUD, cancelación, borrado, edición de tarea ya eliminada, recarga con reingreso, cierre y caducidad. Ejecutar también recovery.spec.ts.
- [X] T051 [P] Crear backend/tests/load/list_tasks.py con HTTPX, datos sintéticos reproducibles, instancia exclusiva con TEST_DATABASE_URL, un minuto de calentamiento y controles que impidan usar desarrollo o producción. Preparar la carga de plan.md, alternar páginas y filtros, excluir el calentamiento y publicar p95, volumen y errores.

### Cierre

- [ ] T052 Ejecutar las comprobaciones de specs/001-manage-personal-tasks/quickstart.md y registrar resultados, entorno y pendientes en specs/001-manage-personal-tasks/validation.md. Cubrir SC-001 a SC-006, persistencia, carga y aislamiento en ambos sentidos. Diferenciar evidencia manual de automatizada y señalar suites ausentes.

## Dependencias y orden de ejecución

### Fases e historias

```text
T001–T004 → T005–T014 → US1 (T015–T025) → US2 (T026–T033)
                                            ├→ US3 (T034–T040) ─┐
                                            └→ US4 (T041–T045) ─┴→ T046–T052
```

La fase 2 bloquea todas las historias. Crear los archivos SQL en paralelo y aplicarlos por versión en T012. US1 se demuestra con la vista protegida vacía. US2 requiere identidad. US3 y US4 requieren las operaciones básicas de US2 y pueden entregarse en cualquier orden. Ambas reutilizan la recarga definida en T032. Las pruebas transversales requieren las dos historias completas.

### Dentro de cada historia

Seguir el orden numérico salvo bloques [P]. Completar cada bloque antes de integrar. Ejecutar el criterio independiente al terminar cada historia y registrar evidencia en la revisión. No fusionar cambios concurrentes sobre los mismos archivos sin reconciliar los contratos.

### Ejemplos de ejecución paralela

| Historia | Trabajo simultáneo | Punto de integración |
|---|---|---|
| US1 | T015 esquemas, T016 seguridad y T017 sesión | T018–T025 |
| US2 | T026 esquemas y T027 cliente | T028–T033 |
| US3 | T034 actualización y T035 filtros | T036–T040 |
| US4 | T041 persistencia y T042 diálogo | T043–T045 |

## Estrategia de implementación

1. Demostrar acceso y salida con US1. Completar US2 para entregar el MVP privado.
2. Incorporar filtros y edición con US3 y borrado con US4. Coordinar en serie los cambios compartidos de repositorio, servicio, rutas, cliente, estado y vista.
3. Cerrar con la fase 7. Ejecutar todas las suites y los escenarios manuales. Una suite ausente, vacía o fallida impide acreditar el control correspondiente.

