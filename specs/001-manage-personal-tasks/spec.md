# Feature Specification: Gestión de tareas personales en una aplicación multiusuario

**Feature Branch** — Sin rama creada. Identificador de la funcionalidad `001-manage-personal-tasks`.

**Created** — 2026-12-27

**Status** — Borrador

**Input** — Cada persona necesita un espacio privado para registrar, organizar, completar y eliminar sus tareas.

## Clarifications

### Session 2026-12-27

- Q: ¿Cuánto dura la sesión? → A: Una hora desde el inicio de sesión, sin renovación por actividad.
- Q: ¿Qué longitud máxima tienen el título y la descripción? → A: 200 caracteres para el título y 2.000 para la descripción.
- Q: ¿Cómo se muestran las listas extensas? → A: En páginas de 20 tareas.
- Q: ¿Qué ocurre al confirmar la eliminación? → A: La tarea se elimina definitivamente, sin posibilidad de recuperación.
- Q: ¿Qué ocurre tras cinco intentos fallidos consecutivos de inicio de sesión? → A: Se bloquean los nuevos accesos durante 15 minutos.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Entrar y salir del espacio personal (Priority: P1)

Quiero crear mi cuenta y volver a mi lista sin dejarla expuesta al terminar la sesión.

**Why this priority** — La identidad determina a qué tareas puedo acceder.

**Independent Test** — Registrar una cuenta nueva, iniciar sesión y probar por separado el cierre y la expiración.

**Acceptance Scenarios**

1. Con un nombre válido y un correo nuevo, al usar siete caracteres de contraseña se explica el mínimo. Al corregirla a ocho, se crea una sola cuenta y se ofrece iniciar sesión.
2. Si el nombre está en blanco, el correo es inválido o ya está registrado, el registro indica qué corregir y no crea otra cuenta.
3. Sin bloqueo activo, con credenciales válidas se abre la lista personal. En los primeros cuatro fallos consecutivos, con correo desconocido o contraseña incorrecta se muestra «Correo o contraseña incorrectos» y se mantiene el inicio de sesión.
4. Al cerrar sesión o al cumplirse una hora desde el inicio de sesión, incluso con actividad, se vuelve automáticamente al inicio de sesión. Retroceder o recargar no revela la lista.
5. Tras cuatro fallos, un acceso correcto reinicia el contador. Al quinto fallo consecutivo para el mismo correo, se muestra «Demasiados intentos. Inténtalo de nuevo en 15 minutos». Una contraseña correcta a los 14 minutos no permite entrar. Al cumplirse 15 minutos, sí. Otra cuenta puede entrar durante ese tiempo.

---

### User Story 2 - Guardar tareas privadas (Priority: P1)

Quiero anotar una tarea con solo un título y poder añadir detalles cuando los conozca.

**Why this priority** — Una lista privada que conserva las tareas entre sesiones es el valor central.

**Independent Test** — Usar dos cuentas, Ana y Luis, y comparar sus listas después de volver a entrar.

**Acceptance Scenarios**

1. Ana entra por primera vez y ve una lista vacía. Crea «Pagar alquiler» solo con título y la ve pendiente, con prioridad Media y sin descripción ni fecha límite.
2. Ana crea después «Enviar informe» con descripción, prioridad Alta y fecha límite. Al volver a entrar, la encuentra primero y conserva todos los valores.
3. Luis no ve ninguna de las dos tareas, incluso con filtros. Si intenta consultar, editar, completar o borrar una por su identificador, obtiene el mismo mensaje que para una inexistente. Ana conserva ambas intactas.
4. Si Luis intenta crear una tarea a nombre de Ana o transferirle una propia, se rechaza la operación y ninguna lista cambia.

---

### User Story 3 - Encontrar y actualizar pendientes (Priority: P2)

Quiero identificar las tareas urgentes, ajustar sus detalles y registrar mi avance desde la lista.

**Why this priority** — Permite decidir qué hacer a continuación sin revisar cada tarea.

**Independent Test** — Preparar seis tareas propias, una por cada combinación de estado y prioridad.

**Acceptance Scenarios**

1. Al elegir Pendientes y Alta aparece solo la pendiente de prioridad Alta. Al cambiar a Todas aparecen ambas de prioridad Alta. Al quitar la prioridad vuelven las seis en orden de creación descendente.
2. Al marcar la pendiente como completada desde la lista de pendientes, desaparece de esa vista. Al desmarcarla desde Completadas, vuelve a Pendientes con sus datos originales.
3. Al cambiar título, descripción, prioridad y fecha, guardar, recargar y volver a entrar, se conservan los valores nuevos, el estado y la fecha de creación. Al borrar descripción y fecha, ambos quedan vacíos.
4. Si se cambia la prioridad de Alta a Baja bajo el filtro Alta, la tarea sale de la vista y aparece al elegir Baja.
5. Con 41 tareas propias, al avanzar se ven 20, 20 y 1 en orden de creación, sin repeticiones. Si desde la tercera página se aplica un filtro con 21 coincidencias, se vuelve a la primera y se ven 20 resultados allí y uno en la segunda.
6. Con la misma tarea abierta en dos ventanas autenticadas, Ana guarda un título en la primera y luego una descripción en la segunda. Al consultar de nuevo se conservan ambos cambios. Si ambas modifican el título, prevalece el último cambio confirmado por el servidor.

---

### User Story 4 - Eliminar con confirmación (Priority: P2)

Quiero comprobar qué tarea voy a eliminar y poder cancelar si elegí la equivocada.

**Why this priority** — Evita pérdidas accidentales al limpiar la lista.

**Independent Test** — Con dos tareas propias, cancelar una eliminación y confirmar después la misma.

**Acceptance Scenarios**

1. Al solicitar la eliminación, se muestra el título de la tarea. Al cancelar o cerrar el aviso, ambas tareas permanecen intactas.
2. Al confirmar, solo se elimina la tarea elegida y no se puede restaurar. Tras recargar y volver a entrar, no aparece bajo ningún filtro ni se puede consultar.

### Edge Cases

- Alternar mayúsculas o añadir espacios exteriores al correo no reinicia el conteo. El bloqueo afecta solo a nuevos accesos y no cierra sesiones vigentes.
- Al crear o editar, se aceptan títulos de 200 caracteres y descripciones de 2.000. Con 201 o 2.001 caracteres respectivamente, se indica el límite del campo en español y no se guarda ningún cambio.
- Con una lista sin coincidencias, se indica que los filtros no dieron resultados y se permite quitarlos.
- Un título compuesto por espacios, una prioridad desconocida o una fecha imposible impiden guardar. Al editar, se conservan los datos anteriores.
- Si vence la sesión antes de confirmar un cambio, se vuelve al inicio de sesión sin aplicar el cambio ni repetirlo al entrar.
- Si no se puede confirmar el guardado por pérdida de conexión, se informa de la incertidumbre y se permite volver a consultar la lista.
- Si una tarea ya fue eliminada desde otra ventana, al intentar actualizarla se muestra «Tarea no encontrada» y no se vuelve a crear.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001** — El registro debe exigir nombre no vacío tras quitar espacios exteriores, correo válido y único y contraseña de al menos ocho caracteres. Debe explicar los errores sin crear cuentas inválidas.
- **FR-002** — El inicio de sesión debe admitir correo y contraseña y abrir únicamente el espacio de la cuenta autenticada. Para cada correo normalizado, exista o no la cuenta, se debe mostrar el mismo error de credenciales en los cuatro primeros fallos consecutivos. El quinto inicia un bloqueo de nuevos accesos para ese correo durante 15 minutos. Durante el bloqueo se informa del tiempo restante sin prolongar el plazo. El contador vuelve a cero al iniciar sesión correctamente o al finalizar el bloqueo.
- **FR-003** — Toda consulta o cambio de tareas requiere sesión vigente. La sesión expira 60 minutos después de iniciar sesión. La actividad no prolonga ese plazo. Cada pestaña requiere su propio inicio de sesión. Recargar la aplicación descarta el acceso local y exige autenticarse de nuevo, aunque no haya transcurrido la hora. El cierre manual se propaga a las demás pestañas del mismo origen. Sin ella, al cerrar sesión o al expirar, se debe ocultar el contenido privado y volver automáticamente al inicio de sesión, incluso sin interacción.
- **FR-004** — Cada tarea debe pertenecer exclusivamente a quien la crea. Debe rechazarse cualquier intento de asignar o cambiar el propietario.
- **FR-005** — La lista y los filtros deben excluir tareas ajenas. Consultarlas, modificarlas o eliminarlas directamente debe producir «Tarea no encontrada», igual que para una inexistente, sin alterar datos.
- **FR-006** — Crear una tarea debe exigir título con contenido, permitir descripción y fecha límite opcionales, ofrecer prioridad Baja, Media o Alta e iniciar siempre en Pendiente.
- **FR-007** — La lista debe mostrar las tareas propias de más reciente a más antigua según su creación y distinguir una lista vacía de una búsqueda sin coincidencias.
- **FR-008** — Los filtros de estado (Todas, Pendientes, Completadas) y prioridad (Todas, Baja, Media, Alta) deben aplicarse simultáneamente, poder quitarse por separado y conservar el orden. Se debe filtrar y ordenar toda la lista propia antes de dividirla en páginas de 20 tareas, con una última página de hasta 20. El usuario puede avanzar y retroceder sin perder los filtros. Cambiar cualquier filtro devuelve a la primera página.
- **FR-009** — El propietario debe poder editar título, descripción, prioridad y fecha límite, incluso quitar ambos campos opcionales. Al crear o editar, el título admite hasta 200 caracteres y la descripción hasta 2.000. Crear y editar deben rechazar títulos vacíos, prioridades desconocidas y fechas inválidas.
- **FR-010** — Una sola acción desde la lista debe alternar entre Pendiente y Completada sin cambiar otros datos. Cada cambio guardado debe actualizar la vista según los filtros activos.
- **FR-011** — Eliminar debe requerir confirmación explícita con el título visible y un aviso de que la acción es irreversible. Al confirmar, se debe eliminar definitivamente la tarea, sin papelera ni opción de recuperación. Cancelar o cerrar el aviso debe conservar la tarea.
- **FR-012** — Los cambios confirmados deben persistir entre sesiones. Una edición no debe alterar la fecha de creación ni recuperar una tarea eliminada. En ediciones simultáneas se conservan los cambios de campos distintos. En un mismo campo prevalece la última escritura confirmada por el servidor.
- **FR-013** — La interfaz, las validaciones y los errores deben estar en español. Ante un resultado incierto se debe ofrecer consultar de nuevo la lista sin anunciar éxito.

### Key Entities *(include if feature involves data)*

- **Cuenta** — Identifica a una persona por su nombre y correo único. Su contraseña permite acreditar su identidad. Puede tener cero o más tareas.
- **Sesión** — Periodo de acceso de una cuenta que finaliza por cierre voluntario o vencimiento.
- **Tarea** — Elemento con identidad propia, un único propietario, título (máximo 200 caracteres), descripción opcional (máximo 2.000 caracteres), prioridad, estado, momento de creación y fecha límite opcional.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001** — En una prueba con diez personas nuevas, al menos nueve se registran, inician sesión y crean su primera tarea sin ayuda en menos de tres minutos.
- **SC-002** — Con las seis tareas de la historia 3, las doce combinaciones de filtros devuelven exactamente las tareas esperadas y en el orden correcto.
- **SC-003** — Al probar en ambos sentidos con dos cuentas, ninguna consulta, listado, edición, cambio de estado ni eliminación revela o altera tareas ajenas.
- **SC-004** — En los casos de cierre y vencimiento, el 100 % de los intentos de volver a la lista sin autenticarse terminan en el inicio de sesión sin mostrar datos privados.
- **SC-005** — En diez repeticiones del ciclo de creación, edición, marcado, desmarcado y eliminación, todos los cambios confirmados se conservan al volver a entrar y ninguna cancelación elimina datos.
- **SC-006** — Al menos nueve de diez participantes identifican sin ayuda qué tarea se eliminará y cómo cancelar antes de confirmar.

## Assumptions

- Tras registrarse, la persona inicia sesión manualmente. Los correos se comparan sin distinguir mayúsculas y omitiendo espacios exteriores, tanto al registrarse como al entrar.
- La prioridad inicial es Media salvo elección explícita. La vista inicial muestra todos los estados y prioridades, con las tareas más recientes primero.
- La fecha límite representa un día sin hora. Se admiten fechas pasadas y el vencimiento no cambia el estado.
- Se requiere conexión para consultar o guardar cambios.
- El alcance incluye solo tareas personales. Quedan fuera las listas compartidas, los recordatorios y la recuperación de contraseñas.
