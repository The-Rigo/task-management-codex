# Fase 0 · Decisiones técnicas

La revisión inicial de los cinco principios permite continuar con el diseño. Las decisiones siguientes resuelven las opciones abiertas de la especificación.

## Interfaz

**Decisión** — Angular y CLI 19.2.x, Material y CDK 19.2.x, Node 22.x, TypeScript 5.8.x y RxJS 7.8.x. Fijar parches en package-lock.json.

**Motivo** — Material reúne diálogo, paginador y campos de formulario. Tailwind CSS exigiría definir aparte el comportamiento accesible del diálogo. Según la [matriz de Angular](https://angular.dev/reference/versions), la rama 19 ya no recibe soporte. Mantenerla por mandato del proyecto y revisar con los responsables la actualización y la enmienda constitucional antes de producción.

## API y sesión

**Decisión** — Python 3.12, FastAPI, Uvicorn, Pydantic 2 con email-validator, psycopg 3 con pool síncrono y consultas parametrizadas. Rutas síncronas para el acceso bloqueante. Comparar con SQLAlchemy en futuras ampliaciones si crece la complejidad de las consultas. Hoy el SQL explícito permite revisar los filtros de propiedad junto a cada escritura.

**Motivo** — [FastAPI](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/) documenta PyJWT y pwdlib con Argon2. Elegir Argon2id frente a bcrypt. Validar HS256 con algoritmo fijo, clave aleatoria externa de 32 bytes como mínimo, emisor, audiencia, sujeto UUID, emisión y expiración a 3.600 segundos. Usar HTTPS en producción. Evitar sesiones de servidor y renovación automática por la vigencia fija.

**Alternativas** — Guardar el token en memoria limita su persistencia frente a almacenamiento local. Recargar exige entrar de nuevo. Al cerrar, borrar el estado y avisar a las pestañas del mismo origen. Una copia del JWT sigue siendo válida hasta expirar, limitación de la [revocación sin estado](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html#no-built-in-token-revocation-by-the-user). El contador de intentos es independiente de la sesión. PostgreSQL permite compartirlo entre procesos sin desplegar Redis.

## Persistencia y migraciones

**Decisión** — PostgreSQL 16 y [Flyway](https://documentation.red-gate.com/flyway/reference/database-driver-reference/postgresql-database) en Compose. Fijar una imagen con soporte PostgreSQL en el archivo Compose y probarla sobre una base limpia. Copiar los archivos SQL de backend/migrations a /flyway/sql al construir la imagen. Durante la implementación, el montaje directo del directorio en Windows bloqueó la creación del contenedor.

**Motivo** — Las [versiones y sumas de comprobación](https://documentation.red-gate.com/flyway/flyway-concepts/migrations/versioned-migrations) permiten detectar cambios y actualizar volúmenes existentes. Los scripts de inicialización por sí solos solo cubren bases nuevas. Alembic añadiría una capa Python para cambios escritos en SQL. Aplicar el [orden de arranque de Compose](https://docs.docker.com/compose/how-tos/startup-order/) mediante pg_isready y service_healthy.

## Listados y concurrencia

**Decisión** — LIMIT/OFFSET facilita saltar a una página numerada, frente a cursores orientados al recorrido secuencial. Resolver empates por identificador. Si la lista cambia entre consultas, actualizar total y página. El recorrido estable se garantiza sobre datos sin cambios.

**Motivo** — PATCH modifica solo campos enviados. En dos ediciones del mismo campo prevalece la última escritura confirmada. Enviar un estado concreto evita invertirlo dos veces. El control de versiones con diálogo de conflicto queda fuera del alcance inicial. Una actualización nunca recrea una fila borrada.
