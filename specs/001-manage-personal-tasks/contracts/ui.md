# Contrato de interacción

| Ruta | Acción y resultado |
|---|---|
| /register | Nombre, correo y contraseña con validación en español. Tras el alta abrir /login sin iniciar sesión automáticamente. |
| /login | Mostrar error genérico o espera restante según la respuesta. Tras autenticar abrir /tasks. |
| /tasks | Guard funcional, lista personal, filtros y paginador Material en español. Ofrecer crear, editar, marcar, eliminar y cerrar sesión. |

Usar formularios reactivos y componentes standalone. Signals mantienen sesión, filtros, página, carga, resultados y errores. Renderizar con @if y @for siguiendo cada id. El paginador usa índice desde cero y envía page desde uno. Reiniciar a la primera página al cambiar filtros. Traducir low/medium/high a Baja/Media/Alta y pending/completed a Pendiente/Completada.

Mostrar carga antes de indicar lista vacía. Si hay filtros y cero resultados, ofrecer quitarlos. Descartar respuestas antiguas al cambiar filtros o sesión. Tras guardar, actualizar con filtros activos y retroceder a la última página válida si corresponde. La casilla envía solo el nuevo status. En el formulario permitir limpiar descripción y fecha. Mantener la fecha como día local sin conversión UTC.

El diálogo de eliminación identifica el título y advierte «Esta acción no se puede deshacer». Enfocar Cancelar. Escape, cierre y cancelación no envían DELETE. Etiquetar controles, admitir teclado y anunciar errores. Si se pierde la respuesta, ofrecer «Volver a consultar» sin repetir escrituras ni anunciar éxito.

El interceptor funcional adjunta el token solo al origen y rutas privadas de la API. Centralizar errores y distinguir el 401 de login del 401 privado. Guardar JWT solo en memoria. Al vencer, salir o recibir 401 privado de la sesión actual, cerrar diálogos, vaciar datos y reemplazar la ruta con /login. Programar el vencimiento absoluto y volver a comprobarlo al recuperar visibilidad o navegar atrás. Propagar cierre manual entre pestañas sin transmitir el token. Recargar exige autenticarse de nuevo.
