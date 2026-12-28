# Contrato HTTP v1

Base /api/v1. Cuerpos JSON. Los éxitos con cuerpo devuelven {"data": ...}. Las rutas de tareas exigen Authorization con Bearer JWT. Las rutas públicas no reciben credenciales Bearer.

| Método y ruta | Entrada | Resultado en data |
|---|---|---|
| POST /auth/register | name, email, password obligatorios | 201 con id, name, email |
| POST /auth/login | email, password obligatorios | 200 con access_token, token_type igual a Bearer, expires_in igual a 3600 |
| GET /tasks | page, status y priority opcionales | 200 con items (lista de Task), page, page_size, total |
| POST /tasks | CreateTask | 201 con Task |
| GET /tasks/{id} | UUID | 200 con Task |
| PATCH /tasks/{id} | UUID y TaskPatch | 200 con Task actualizada |
| DELETE /tasks/{id} | UUID | 204 sin cuerpo |

## Esquemas

- name y email son cadenas no vacías tras recorte. Validar correo y normalizar según el [modelo](../data-model.md). password es cadena de al menos ocho caracteres al registrar. En login una contraseña incorrecta no vacía cuenta como fallo.
- CreateTask exige title de 1 a 200 caracteres tras recorte. Admite description de hasta 2.000 caracteres o null, due_date en formato YYYY-MM-DD real o null y priority entre low, medium y high. Omitir opcionales aplica null, null y medium, respectivamente.
- TaskPatch admite al menos un campo de CreateTask o status entre pending y completed. Omitir conserva el valor. Solo description y due_date aceptan null. Rechazar claves desconocidas, incluido owner_id, y tipos incorrectos en todas las entradas.
- Task devuelve todos esos campos, status, id UUID y created_at en formato RFC 3339 UTC. Nunca exponer hashes ni claves internas.
- page entero positivo desde 1, page_size fijo 20. Omitir un filtro equivale a Todas. Filtrar por ambos valores válidos antes de ordenar por created_at e id descendentes. total cuenta coincidencias propias. Una página fuera del rango devuelve items vacío y total real.

## Errores

Formato común de ejemplo para 404

```json
{"error":{"code":"TASK_NOT_FOUND","message":"Tarea no encontrada"}}
```

| HTTP | code | Comportamiento |
|---|---|---|
| 400 | INVALID_JSON | Cuerpo ilegible |
| 401 | INVALID_CREDENTIALS | «Correo o contraseña incorrectos» en fallos 1 a 4 |
| 401 | UNAUTHORIZED | Bearer ausente, inválido o vencido en rutas privadas |
| 404 | TASK_NOT_FOUND | Mismo cuerpo para UUID ajeno o inexistente en las tres operaciones individuales |
| 409 | EMAIL_IN_USE | Indicar que el correo ya está registrado |
| 422 | VALIDATION_ERROR | error.fields asocia campos con mensajes en español sin incluir los valores recibidos |
| 429 | LOGIN_LOCKED | Desde el quinto fallo, Retry-After en segundos restantes redondeados hacia arriba y mensaje en español con la espera |
| 500 | INTERNAL_ERROR | Mensaje genérico sin detalles internos |

Al quinto fallo mostrar «Demasiados intentos. Inténtalo de nuevo en 15 minutos». No prolongar la espera. No almacenar respuestas privadas en caché (Cache-Control: no-store). El cierre de sesión ocurre en el cliente.

Si la base no está disponible, devolver 503 con código SERVICE_UNAVAILABLE y mensaje en español mediante el mismo formato de error.
