# Claro · Tareas personales

Organiza tus pendientes en una lista privada. Combina estado y prioridad para decidir qué hacer primero, añade fechas límite y marca las tareas terminadas sin salir de la lista.

**[Abrir Claro](https://task-management-codex-319q.vercel.app/tasks)** · [Crear cuenta](https://task-management-codex-319q.vercel.app/register) · [Explorar la API en Swagger](https://task-management-codex-production.up.railway.app/docs)

![Angular 19](https://img.shields.io/badge/Angular-19-B91C45?style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-00796B?style=flat-square)
![Python 3.12](https://img.shields.io/badge/Python-3.12-315F85?style=flat-square)
![PostgreSQL 16](https://img.shields.io/badge/PostgreSQL-16-336791?style=flat-square)
![Docker Compose](https://img.shields.io/badge/Docker-Compose-1769AA?style=flat-square)

![Lista de tareas con filtros de estado y prioridad, fechas límite y una tarea completada](docs/screenshots/tareas.png)

<details>
<summary>Ver el formulario de edición</summary>

![Formulario para editar el título, la descripción, la prioridad y la fecha límite](docs/screenshots/editar.png)

</details>

*Capturas de la aplicación local con datos ficticios.*

## Cómo probar Claro

1. Crea una cuenta e inicia sesión. La primera tarea solo necesita un título.
2. Elige prioridad **Alta** y combina los filtros **Pendientes** y **Alta**.
3. Marca la tarea como terminada. Desaparecerá de esa vista y podrás encontrarla en **Completadas**.

Las tareas se conservan entre sesiones. El token de acceso se guarda en memoria durante una hora como máximo. Si recargas la página, tendrás que iniciar sesión de nuevo.

## Arquitectura de producción

```mermaid
flowchart LR
    A["Navegador"] -->|HTTPS| B["Vercel · Angular 19"]
    B -->|"/api/v1/*"| C["Railway · FastAPI en Docker"]
    C -->|SQL sobre TLS| D[("Neon · PostgreSQL 16")]
    E["Flyway"] -->|Migraciones| D
```

- **[Frontend](frontend/src/app)**. Angular Material y Signals mantienen la lista y los filtros. Vercel reenvía las solicitudes de la API a Railway mediante [estas reglas](frontend/vercel.json).
- **[Backend](backend/app)**. FastAPI valida el JWT y obtiene de él la identidad del usuario. Los repositorios limitan las consultas y los cambios al propietario de cada tarea.
- **[Base de datos](backend/migrations)**. Flyway versiona el esquema y los índices. La API usa un rol separado con permisos limitados.

[Docker local](#arranque-rápido-con-docker-desktop) · [Despliegue](#publicar-con-neon-railway-y-vercel) · [Pruebas](#verificación) · [Especificación](specs/001-manage-personal-tasks/spec.md)

## Arranque rápido con Docker Desktop

Usa Docker Desktop con contenedores Linux y Docker Compose v2 o posterior. Ejecuta los comandos desde la raíz del proyecto en PowerShell. Docker instala las dependencias de Python y Node dentro de las imágenes.

### Primera configuración

Si ya tienes un `.env` funcional, pasa al arranque. Conserva las credenciales del volumen existente.

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Completa `.env` según [la plantilla](.env.example). Usa cuatro secretos hexadecimales distintos para `POSTGRES_PASSWORD`, `APP_PASSWORD`, `JWT_SECRET` y `LOGIN_KEY_SECRET`. Sustituye `REEMPLAZAR` por la contraseña de aplicación en `DATABASE_URL` y por la de administración en `TEST_DATABASE_URL`. Mantén `.env` privado.

### Arrancar y comprobar los servicios

```powershell
docker compose up -d --build --wait
docker compose ps -a
```

| Servicio | Acceso predeterminado | Estado esperado |
|---|---|---|
| Angular 19 con Nginx (`frontend`) | [Abrir Claro](http://127.0.0.1:4201/) | `healthy` |
| FastAPI (`backend`) | [Probar la API en Swagger](http://127.0.0.1:8001/docs) | `healthy` |
| PostgreSQL 16 (`db`) | `127.0.0.1:5432` | `healthy` |
| Flyway (`migrate`) | Ejecución automática | `Exited (0)` |

Flyway termina con código 0 cuando las migraciones se completan correctamente. Después arranca FastAPI y, cuando responde, se inicia Nginx. Para comprobar el flujo completo, [registra una cuenta](http://127.0.0.1:4201/register), inicia sesión, crea una tarea y verifica que sigue ahí al volver a entrar.

Nginx reenvía `/api/` a `backend:8000`. FastAPI se conecta a `db:5432` con el rol `tasks_app` y `APP_PASSWORD`. El servidor iniciado fuera de Docker usa `DATABASE_URL`.

### Puertos y diagnóstico

Docker usa los puertos **4201 y 8001** para que puedas mantener Angular y FastAPI locales en 4200 y 8000. Ambos modos comparten la base de desarrollo por defecto.

- Si aparece `ports are not available`, cambia `FRONTEND_PORT` o `BACKEND_PORT` en `.env` por un puerto libre y repite el arranque. Usa ese puerto en el enlace correspondiente.
- Si falla la conexión al motor, comprueba que Docker Desktop esté iniciado y que `docker info` muestre la sección del servidor.
- Si un servicio falla, revisa sus registros con `docker compose logs --tail 100 backend frontend migrate db`.

### Detener o actualizar

Ejecuta `docker compose down` para detener los servicios y conservar los datos. **Evita añadir `-v` si quieres conservar las tareas**, porque elimina el volumen `pgdata`. Después de cambiar el código, repite `docker compose up -d --build --wait` para reconstruir las imágenes.

## Desarrollo local con Angular y FastAPI en PowerShell

Instala Python 3.12 de 64 bits, Docker Compose v2 o posterior, Node 22 y npm. Completa la primera configuración de `.env` descrita arriba. Desde la raíz del proyecto, prepara PostgreSQL y arranca FastAPI.

```powershell
docker compose up -d --wait db
docker compose build migrate
docker compose run --rm migrate migrate
docker compose run --rm migrate validate
Set-Location backend
if (!(Test-Path .venv/Scripts/python.exe)) { py -3.12 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --no-access-log
```

Si el entorno se creó con uv sin pip, sustituye la instalación por `uv pip install --python .venv/Scripts/python.exe -e ".[test]"`. En otra terminal desde la raíz ejecuta lo siguiente.

```powershell
Set-Location frontend
npm ci
npm start
```

Abre [la aplicación](http://localhost:4200/register). El proxy de desarrollo reenvía /api al puerto 8000. Consulta [OpenAPI](http://127.0.0.1:8000/docs) para probar las rutas.

## Publicar con Neon, Railway y Vercel

Usa un proyecto Neon dedicado. Conserva `.env` para desarrollo y mantén las credenciales de producción fuera de Git. Publica los cambios del repositorio antes de conectar Railway y Vercel.

### 1. Neon y Flyway

Con Docker Desktop activo y el entorno Python de desarrollo instalado, ejecuta desde la raíz en PowerShell lo siguiente.

```powershell
.\backend\.venv\Scripts\python.exe backend/prepare_neon.py
```

En **Connect** de Neon elige la base y su propietario. Pega la URL completa en el campo oculto del script. Se utiliza la conexión directa y se verifica el certificado con `certifi`. El script genera los tres secretos en `.env.railway`, crea el rol si falta y ejecuta Flyway. Conserva ese archivo privado para reintentos y migraciones futuras. Git lo ignora. Nunca compartas su contenido ni la URL del propietario.

### 2. Railway para FastAPI

Conecta el repositorio de GitHub en la rama `main`. Configura **Root Directory** como `/backend` y **Config as Code** como `/backend/railway.toml`. Importa el contenido de `.env.railway` en **Variables → Raw Editor** del servicio. El Dockerfile usa el puerto asignado por Railway. Deja vacío el comando de inicio personalizado.

| Variable | Valor |
|---|---|
| `DATABASE_URL` | URL de Neon con usuario `tasks_app` |
| `JWT_SECRET` | Generado automáticamente |
| `LOGIN_KEY_SECRET` | Generado automáticamente |
| `JWT_ISSUER` | `personal-tasks` |
| `JWT_AUDIENCE` | `personal-tasks-web` |

Despliega, abre **Networking → Generate Domain** y comprueba `/docs`. El control de salud en `/openapi.json` verifica que FastAPI responde. El registro de una cuenta permite comprobar también la base.

### 3. Vercel para Angular

Importa el mismo repositorio, selecciona Angular y configura **Root Directory** como `frontend`. El nombre sugerido por Vercel es válido. No se requieren variables de entorno para el frontend. Las credenciales de Neon y las claves de sesión quedan en Railway.

El archivo `frontend/vercel.json` configura la compilación en `dist/frontend`, reenvía `/api/` al dominio público de Railway y permite abrir directamente las rutas de Angular. Las vistas previas también usan la API de producción. Si cambia el dominio, actualiza el primer campo `destination` conservando `/api/:path*` y vuelve a desplegar. En Vercel abre `/register`, crea una cuenta, inicia sesión y guarda una tarea. Vuelve a entrar para comprobar que se conserva.

## Verificación

- En backend ejecuta `.\.venv\Scripts\python.exe -m pytest`. La suite comprueba que personal_tasks_test pertenece al contenedor local. Requiere acceso administrativo exclusivamente para preparar las pruebas y ejecutar Flyway.
- En frontend ejecuta `npm run build`, `npx playwright install chromium` y `npm test -- --watch=false --browsers=ChromeHeadless`. Si falta Chrome configura CHROME_BIN con la ruta que imprime `node -p "require('playwright').chromium.executablePath()"`.
- Para las pruebas de navegador usa una base aislada. Con el servidor local detenido ejecuta desde la raíz los comandos siguientes. Crea la base solo la primera vez. El cambio de DATABASE_URL se limita a esta terminal. Ciérrala después de las pruebas.

```powershell
docker compose exec -T db createdb -U tasks_admin personal_tasks_e2e
docker compose run --rm -e FLYWAY_URL=jdbc:postgresql://db:5432/personal_tasks_e2e migrate migrate
$env:DATABASE_URL = (Get-Content .env | Where-Object { $_ -match '^DATABASE_URL=' }).Substring(13).Replace('/personal_tasks','/personal_tasks_e2e')
Set-Location backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --no-access-log
```

Con Angular activo, ejecuta `npm run e2e` desde frontend. Playwright crea cuentas de prueba. El ensayo de carga y los criterios de aceptación se describen en [quickstart.md](specs/001-manage-personal-tasks/quickstart.md).

## Operación

- Compose conserva pgdata. El script de inicio crea tasks_app y la base de pruebas únicamente sobre un volumen nuevo. El rol de aplicación carece de privilegios administrativos. Nunca uses la URL administrativa en la aplicación normal.
- Añade migraciones versionadas sin modificar las ya aplicadas y reconstruye la imagen migrate cuando cambie el SQL. Si falla una migración, detén el despliegue y revisa el historial, los registros y la transacción. Prueba la restauración de una copia aislada antes de cambios destructivos. Corrige cambios publicados con una versión posterior.
- En producción publica interfaz y API bajo el mismo origen con HTTPS. Limita el acceso al servidor y a PostgreSQL a la red privada. Evita registrar credenciales, encabezados o cuerpos. Revisa el soporte de Angular 19 y acuerda una actualización antes de publicar.
- El JWT dura una hora y solo se guarda en memoria. Recargar exige entrar otra vez. Cerrar sesión borra el acceso local y avisa a las pestañas del mismo origen. Una copia previa del token sigue siendo válida hasta su vencimiento.
