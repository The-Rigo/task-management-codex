# Implementation Plan: Gestión privada de tareas

**Branch** — 001-manage-personal-tasks (identificador de Spec Kit) · 2026-12-27 · [Especificación](spec.md)

## Summary

Construir una API FastAPI y una aplicación Angular 19 con Material. El servidor determina el propietario desde el JWT. PostgreSQL 16 conserva cuentas, tareas e intentos de acceso. Docker Compose inicia la base y ejecuta Flyway antes de levantar la API local.

## Technical Context

- **Lenguajes y plataforma** — Python 3.12 y TypeScript 5.8, Node 22 para compilar, navegadores de escritorio y móviles. Monorepo web.
- **Dependencias** — FastAPI, Uvicorn, Pydantic 2, email-validator, psycopg 3 con pool, PyJWT, pwdlib con Argon2id. Angular, Material y CDK 19.2, RxJS 7.8. [Justificación y riesgos](research.md).
- **Persistencia** — postgres:16 en Compose con volumen nombrado pgdata en /var/lib/postgresql/data. Exponer solo en localhost para desarrollo. Separar credenciales de migración de las de la aplicación con permisos de datos. Mantener secretos fuera del repositorio.
- **Pruebas** — pytest, HTTPX, PostgreSQL 16 aislado, pruebas de componentes con Angular TestBed y recorridos Playwright. Comparar respuestas con el contrato HTTP. Ejecutar T024–T025, T033 y T040 por historia y T048–T051 con las cuatro historias integradas. Exigir evidencia de 401 para acceso ausente, inválido y vencido en todas las operaciones privadas.
- **Objetivo propuesto** — Con 10 usuarios concurrentes y 1.000 tareas por cuenta, p95 inferior a 500 ms para listar en una red local. Medir durante cinco minutos tras calentamiento. Es una referencia de diseño pendiente de medición.
- **Recuperación** — Si la base no está disponible, responder 503 SERVICE_UNAVAILABLE en español, impedir confirmaciones falsas y permitir reconsulta. Registrar identificador de solicitud, plantilla de ruta, estado y duración sin cuerpos, correos, contraseñas ni tokens.
- **Alcance** — Cuatro historias, cuentas personales, páginas de 20 y acceso de una hora. Sin colaboración, papelera ni renovación automática.

## Constitution Check

Evaluación de diseño frente a la [constitución 1.0.0](../../.specify/memory/constitution.md). Los controles iniciales y posteriores pasan sin excepciones. La comprobación en ejecución corresponde a la implementación.

| Principio | Antes de investigar | Evidencia posterior al diseño |
|---|---|---|
| I | Monorepo y PostgreSQL 16 | Compose, volumen, .env.example y prueba de recreación |
| II | Separación en capas | Contrato HTTP, validación estricta, servicios con interfaces de repositorio |
| III | JWT, Argon2id y aislamiento | Filtros por propietario, prueba cruzada y vencimiento |
| IV | Angular 19 standalone | Signals, @if, @for, interceptor y guard funcionales en el contrato de interfaz |
| V | Inglés técnico y español visible | Manejadores centrales de FastAPI y Angular, códigos estables y mensajes locales |

## Project Structure

### Documentation (this feature)

En specs/001-manage-personal-tasks/ se mantienen [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/api.md](contracts/api.md), [contracts/ui.md](contracts/ui.md) y [quickstart.md](quickstart.md).

### Source Code (repository root)

Estructura prevista para la implementación

```text
docker-compose.yml
.env.example
backend/
  pyproject.toml
  migrations/
  app/
    main.py
    api/              # routes, schemas, dependencies, errors
    services/         # auth, tasks, ports
    repositories/     # PostgreSQL
    core/             # settings, security
  tests/
    unit/
    integration/
    contract/
frontend/
  package.json
  src/app/
    core/             # auth, guards, interceptors, errors
    features/
      auth/
      tasks/
    shared/
  e2e/
```

La raíz de composición inyecta repositorios en servicios. Las rutas validan entrada y traducen resultados. Los servicios controlan reglas y límites transaccionales mediante interfaces. Solo los repositorios ejecutan SQL. Los modelos públicos excluyen campos privados por construcción.

## Secuencia de entrega y pruebas

1. Preparar Compose, migraciones y pruebas de persistencia. Configurar proxy local de /api hacia FastAPI.
2. FR-001 a FR-003. Registro y acceso, bloqueo transaccional y vencimiento. Probar reloj controlado y envío concurrente.
3. FR-004 a FR-007 y API de FR-008. Creación, consulta y listado por propietario. Probar las 12 combinaciones y la paginación.
4. Interfaz de FR-008 y FR-009 a FR-013. Edición parcial, cambio de estado, confirmación y gestión de errores. Verificar aislamiento en cada método y los seis criterios de éxito con la guía.

## Complexity Tracking

Sin desviaciones de la constitución. El soporte de Angular 19 requiere revisión antes de producción.
