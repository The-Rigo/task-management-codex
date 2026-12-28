# Validación después de implementar

Guía prevista para PowerShell desde la raíz. Los comandos dependen de los archivos de aplicación que se crearán durante la implementación. Requiere Docker Compose v2, Python 3.12, Node 22 y npm.

## Preparación

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Documentar en .env.example y completar en .env los valores de POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD, DATABASE_URL para el rol de aplicación local, TEST_DATABASE_URL para la base de pruebas independiente, JWT_SECRET, JWT_ISSUER, JWT_AUDIENCE y LOGIN_KEY_SECRET. Usar secretos aleatorios independientes. El servicio migrate usa credenciales de migración y el host db. Configurar el rol de aplicación y permisos de datos en el aprovisionamiento de Compose. El backend lee .env de la raíz.

```powershell
docker compose config --quiet
docker compose up -d --wait db
docker compose build migrate
docker compose run --rm migrate migrate
docker compose run --rm migrate validate
docker compose run --rm migrate migrate
```

El servicio migrate usa Flyway como punto de entrada. Exigir código cero en cada paso y cero migraciones pendientes al repetir. Revisar el [modelo](data-model.md).

## Ejecución

Terminal 1 desde la raíz

```powershell
Set-Location backend
if (!(Test-Path .venv/Scripts/python.exe)) { py -3.12 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

Para entornos uv sin pip, consultar [README.md](../../README.md). La preparación de pytest debe usar una base de prueba exclusiva, aplicar las migraciones y rechazar una URL igual a la de desarrollo. Esperar pruebas unitarias, de contrato e integración en verde.

Terminal 2 desde la raíz

```powershell
Set-Location frontend
npm ci
npm test -- --watch=false
npm run build
npm start
```

Abrir http://localhost:4200 con proxy de /api a http://localhost:8000. En otra terminal desde frontend ejecutar `npx playwright install chromium` y `npm run e2e` con ambas aplicaciones activas en un entorno de pruebas.

## Criterios de aceptación

1. Registrar a Ana y Luis. Comprobar contraseña de siete y ocho caracteres, nombre en blanco y correo duplicado con otras mayúsculas. Probar cuatro fallos y acierto, luego cinco fallos y bloqueo. Con reloj simulado comprobar rechazo al minuto 14 y acceso al 15, también para intentos concurrentes. Verificar mensajes equivalentes para correo desconocido.
2. Crear una tarea con solo título y otra completa. Probar 200/201 y 2.000/2.001 caracteres, fecha imposible y pasada. Con seis tareas que cubran todos los estados y prioridades, verificar las 12 combinaciones de SC-002. Con 41 tareas esperar páginas 20/20/1 y con 21 coincidencias 20/1.
3. SC-003. Con dos cuentas intentar en ambas direcciones GET, PATCH y DELETE sobre un UUID ajeno. Comparar 404 con UUID inexistente. Comprobar totales, rechazo de owner_id y que los datos originales permanecen intactos. Ver [contrato HTTP](contracts/api.md).
   Para cada método privado de contracts/api.md repetir una entrada válida sin Bearer, con token inválido y con token vencido. Exigir 401 UNAUTHORIZED, sin datos privados ni cambios. Verificar con el propietario que el contenido y los totales siguen intactos.

4. SC-004. Con reloj controlado verificar acceso a los 59 minutos y redirección al minuto 60 aun con actividad. Recargar antes del vencimiento y comprobar que se exige iniciar sesión. Volver a entrar en dos pestañas, salir manualmente en una y verificar que ambas ocultan los datos incluso tras retroceder. Revisar que no se envía Bearer a otros destinos.
5. SC-005. Repetir diez veces crear, editar, limpiar opcionales, completar y reabrir. Cancelar el borrado y después confirmarlo. Volver a entrar tras recargar. Con dos ventanas autenticadas, guardar cambios de campos distintos y comprobar que ambos persisten. Repetir con el mismo campo y verificar que gana la última escritura confirmada. Borrar en una ventana e intentar editar en la otra, esperando 404 sin recreación. Simular desconexión durante guardado y comprobar reconsulta sin reenvío. Revisar [interacción](contracts/ui.md).
6. Con una tarea guardada ejecutar `docker compose up -d --force-recreate --wait db`. Tras reconectar, verificar la tarea y el historial de migraciones. Conservar el volumen.
7. SC-001 y SC-006. Con diez participantes nuevos, registrar tiempo hasta la primera tarea y comprensión del diálogo. Al menos nueve deben completar el primer flujo sin ayuda en menos de tres minutos y al menos nueve deben identificar tarea y cancelación.
8. Con datos sintéticos ejecutar la carga descrita en [plan.md](plan.md) alternando páginas y filtros. Desde backend ejecutar `.\.venv\Scripts\python.exe tests/load/list_tasks.py` contra una instancia exclusiva iniciada por el script con TEST_DATABASE_URL, sin otras suites activas. Preparar diez cuentas con 1.000 tareas cada una. Calentar un minuto y medir cinco minutos con diez usuarios concurrentes. Registrar entorno, solicitudes, p95 y errores. Comparar el p95 con el objetivo de menos de 500 ms y reportar por separado las respuestas fallidas.

Registrar en validation.md los resultados de pytest, Angular, Playwright, carga y comprobaciones manuales. Las mediciones con participantes de SC-001 y SC-006 requieren observación humana. Una suite sin casos ejecutados queda pendiente. Documentar resultados de cada control antes de integrar.
