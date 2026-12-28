<!-- Sync Impact Report
Versión inicial sin asignar → 1.0.0
Principios incorporados
I. Monorepo e infraestructura
II. API REST por capas
III. Autenticación y propiedad de las tareas
IV. Aplicación web reactiva
V. Idioma y gestión de errores
Secciones añadidas: principios, contrato HTTP, verificación y gobernanza.
Sin principios anteriores, secciones eliminadas ni pendientes.
-->

# Task Management Codex Constitution

## Core Principles

### I. Monorepo e infraestructura

El monorepo debe separar la API REST en `/backend` y la aplicación web en `/frontend`.
El archivo `docker-compose.yml` de la raíz debe ejecutar PostgreSQL 16 con un volumen
persistente que conserve los datos al recrear el contenedor. Para reproducir el entorno,
`.env.example` debe documentar el propósito de cada variable, indicar si es obligatoria
y ofrecer valores de ejemplo sin secretos reales.

### II. API REST por capas

Las rutas y los controladores deben validar estrictamente tipos, formatos, campos permitidos
y restricciones de ruta, consulta y cuerpo antes de invocar los servicios. Los servicios
deben aplicar las reglas de negocio y depender de interfaces de repositorio. Solo los
repositorios pueden acceder directamente a la base de datos. Esta separación permite
probar la lógica de negocio sin un servidor HTTP ni una base de datos activa.

### III. Autenticación y propiedad de las tareas

La API debe autenticar cada solicitud protegida sin mantener sesiones en el servidor.
Debe verificar la firma y la vigencia del token de acceso JWT antes de usar su identidad.
Las contraseñas solo pueden almacenarse como hashes generados con bcrypt o Argon2.

Al crear una tarea, el servicio debe asignar como propietario al usuario autenticado.
Los repositorios deben limitar cada listado, consulta, actualización y eliminación al
propietario autenticado. El cliente no puede asignar ni cambiar el propietario.
Conocer el identificador de una tarea ajena no debe revelar su existencia ni permitir
su modificación.

### IV. Aplicación web reactiva

El frontend debe usar Angular 19 con componentes standalone, Signals para el estado
reactivo y `@if` y `@for` para condiciones e iteraciones en plantillas.
Los interceptores HTTP funcionales deben adjuntar el JWT como token Bearer únicamente
a solicitudes protegidas dirigidas a la API del proyecto. Los guards funcionales deben
proteger las rutas privadas. La API debe verificar los permisos incluso cuando una
solicitud omita por completo la interfaz web.

### V. Idioma y gestión de errores

El código, las variables, los identificadores, los endpoints y las claves JSON deben
estar en inglés. Los textos de interfaz y todos los mensajes de validación y error
visibles para el usuario deben estar en español.

El backend debe centralizar la conversión de excepciones y fallos de validación a
respuestas HTTP. El frontend debe centralizar la interpretación de errores HTTP y de
red para presentar mensajes coherentes. Ninguna respuesta o mensaje visible puede
exponer trazas internas, contraseñas ni tokens de autenticación en errores.

## Contrato HTTP

La API debe documentar y aplicar una estructura JSON común para los éxitos con cuerpo
y otra para los errores. Cada error debe incluir un código estable en inglés y un mensaje
en español para que el frontend pueda actuar sin interpretar texto traducido.

- Usar `200` para lecturas y operaciones exitosas con representación, `201` para creación
  y `204` cuando el éxito no incluya cuerpo.
- Usar `400` para solicitudes mal formadas y `422` para datos que incumplan el esquema.
- Usar `401` si falta el token requerido, es inválido o ha caducado.
- Usar `404` tanto para tareas inexistentes como para tareas ajenas, con el mismo error.
- Usar `500` para fallos internos inesperados con un mensaje genérico.

## Verificación de cambios

Cada plan debe identificar los principios aplicables. Antes de integrar un cambio,
la revisión debe registrar los resultados de las comprobaciones correspondientes.

- **Infraestructura**. Iniciar PostgreSQL con la configuración documentada, guardar un
  dato y comprobar que persiste tras recrear el contenedor conservando el volumen.
- **API y seguridad**. Probar entradas válidas e inválidas y solicitudes sin token,
  con token inválido y con token vencido. Con dos usuarios, verificar que cada uno
  gestiona sus tareas y que el otro no puede listarlas, leerlas, cambiarlas ni borrarlas.
  Comprobar que una operación denegada deja intactos los datos.
- **Frontend**. Verificar el bloqueo de rutas privadas sin autenticación, el destino
  de las solicitudes que incluyen el JWT y los mensajes en español ante errores de
  validación, de la API y de red.

## Governance

Esta constitución prevalece sobre los planes y prácticas del proyecto. Quien revise
un cambio debe comprobar su cumplimiento y bloquear la integración si hay infracciones.

Toda enmienda debe documentar su motivo, las reglas afectadas y la migración necesaria.
Requiere aprobación de los responsables del proyecto antes de integrarse. Al aprobarla,
se debe actualizar la versión y la fecha de última enmienda, conservando la ratificación
original.

Se incrementa MAJOR al eliminar o redefinir reglas de forma incompatible, MINOR al
incorporar principios o ampliar obligaciones compatibles y PATCH al aclarar la redacción
sin cambiar obligaciones.

**Version**: 1.0.0 | **Ratified**: 2026-12-27 | **Last Amended**: 2026-12-27
