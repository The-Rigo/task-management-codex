# Modelo relacional · PostgreSQL 16

## Migraciones SQL en backend/migrations

| Archivo | Estructura e invariantes |
|---|---|
| V001__create_users.sql | users con id UUID PK, name text, email text UNIQUE, password_hash text, created_at timestamptz |
| V002__create_tasks.sql | tasks con id UUID PK, owner_id UUID FK a users.id, title varchar(200), description varchar(2000), priority text, status text, due_date date, created_at timestamptz |
| V003__create_login_attempts.sql | login_attempts con email_key text PK, failures smallint, locked_until timestamptz opcional |
| V004__index_tasks.sql | Índice B-tree sobre (owner_id, created_at DESC, id DESC) y otro sobre (owner_id, status, priority, created_at DESC, id DESC) |

Solo description, due_date y locked_until admiten NULL. Generar UUID aleatorios y created_at en la base con gen_random_uuid() y now(). Mostrar instantes en UTC. Cada usuario tiene cero o más tareas. Prohibir transferencias y restringir el borrado de usuarios con tareas.

## Cuenta y acceso

Recortar nombre y correo, exigir nombre no vacío y correo válido. Normalizar correo a minúsculas antes de consultar y guardar. Reforzar con CHECK de normalización y UNIQUE, incluso ante registros simultáneos. Contraseña de al menos ocho caracteres sin recorte, persistir solo el hash Argon2id.

email_key es el HMAC-SHA256 del correo normalizado con clave propia, sin FK para cubrir correos desconocidos. Crear la fila si falta y bloquearla en una transacción por clave. Tomar la hora real tras adquirir el bloqueo. Con bloqueo vigente responder 429 sin modificar la fila. Al vencer, volver a cero antes de evaluar. Verificar contra un hash ficticio de igual coste si falta la cuenta. Un acierto reinicia el contador. Fallos 1 a 4 devuelven 401, el quinto fija locked_until a 15 minutos y devuelve 429. Confirmar también las transacciones de fallo antes de devolver el error. CHECK permite 0 a 4 sin bloqueo o 5 con fecha de desbloqueo. No persistir sesiones ni JWT.

## Tarea

Recortar título y rechazar vacío. Medir longitudes en puntos de código Unicode tanto en Angular como en la API. Validar antes de guardar y reforzar con CHECK de título no vacío, prioridad low, medium o high (predeterminada medium) y estado pending o completed (inicial pending). Fecha de calendario sin zona horaria, incluso pasada. Un valor nulo borra un campo opcional.

Solo el propietario puede efectuar pending → completed y completed → pending. Editar conserva id, owner_id y created_at. DELETE definitivo tras confirmación. Aplicar owner_id del JWT en todas las operaciones, incluidos conteos, y combinarlo con id en cada consulta individual, UPDATE o DELETE. Usar RETURNING para distinguir la ausencia de fila sin consultar otros propietarios. Obtener conteo y página en la misma instantánea de lectura.

## Evolución

Ejecutar validate y migrate en orden, sin modificar versiones aplicadas. Verificar una instalación limpia y una actualización con datos. Ante error detener el arranque, revisar la transacción y el historial, corregir con una versión nueva si el cambio ya fue aplicado. Antes de cambios destructivos comprobar restauración de una copia en una instancia aislada.
