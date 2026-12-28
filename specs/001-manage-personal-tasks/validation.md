# Validación local · 2026-12-27

T001–T051 completadas. T052 sigue abierta por las mediciones con personas y la revalidación del backend. Consultar [instrucciones](../../README.md) y [escenarios](quickstart.md).

## Entorno y comprobaciones técnicas

| Control | Resultado observado |
|---|---|
| Plataforma | Windows, Python 3.12.16 x64, Node 24.22.0, Angular 19.2, Chromium 149. Se usó el Node instalado en lugar del 22 previsto. |
| Base | PostgreSQL 16.16 en Compose. Flyway 11.8.2 aplicó cuatro migraciones, validó las cuatro y confirmó que repetir migrate no cambia el esquema. |
| Persistencia | Al recrear db con el volumen existente, personal_tasks_e2e conservó 21 tareas, la misma suma de comprobación de identificadores y títulos y cuatro entradas de historial. |
| Backend | pytest 8/8, 30,13 s. Starlette avisa que la integración de TestClient con httpx está obsoleta. |
| Frontend | npm run build completado. Karma y Jasmine informaron 4/4 en ChromeHeadless. La ejecución directa de npm test terminó con código 0. |
| Navegador | Playwright 3/3 en 58,4 s sobre personal_tasks_e2e. Se revisó también la pantalla de acceso en Chromium. |
| Carga | Servidor local exclusivo y personal_tasks_test. Diez cuentas con 1.000 tareas cada una. Diez clientes, pausa de 150 ms por cliente, 60 s de calentamiento y 300 s medidos. 8.463 solicitudes correctas, 0 errores, p95 de 391 ms frente al objetivo inferior a 500 ms. |

## Criterios de la especificación

| Criterio | Evidencia |
|---|---|
| SC-001 | Pendiente de observación con diez participantes. El flujo automatizado verifica el registro y la primera tarea. |
| SC-002 | test_all_filter_combinations compara contenido, total y orden de las doce combinaciones sobre seis tareas. test_pages cubre 20/20/1. |
| SC-003 | test_protection comprueba las cinco operaciones privadas sin token, con token inválido y vencido, aislamiento en ambos sentidos y conservación de datos. |
| SC-004 | Guard, temporizador, comunicación de cierre, retorno, recarga y vencimiento durante una edición comprobados con Angular y Playwright. |
| SC-005 | Diez ciclos de alta, edición, cambio de estado, cancelación, reingreso y eliminación. Pruebas adicionales de escrituras concurrentes, respuesta perdida y edición obsoleta. |
| SC-006 | Pendiente de observación humana. Playwright comprueba cancelar y confirmar. |

## Cierre pendiente

En una sesión con diez participantes nuevos, cronometrar desde registro hasta primera tarea sin ayuda. Antes de confirmar un borrado pedir a cada persona que identifique la tarea y explique cómo cancelar. Registrar por participante un identificador anónimo, tiempo, necesidad de ayuda y acierto en ambas preguntas. Calcular los dos resultados por separado. SC-001 exige al menos nueve personas sin ayuda en menos de tres minutos. SC-006 exige al menos nueve que identifiquen tanto la tarea como la cancelación. No se han reclutado participantes ni estimado resultados.

## Revalidación del backend tras diferir la conexión

La ejecución anterior de 8/8 precede al cambio. En el entorno restringido de Windows pasaron dos pruebas unitarias con un bucle de eventos temporal en memoria para evitar el bloqueo de socketpair. Se simuló la falta de conexiones y se comprobó 422 para entradas inválidas en las siete operaciones, 503 para solicitudes válidas sin conexión y 204 con devolución de la conexión al recuperarse el pool simulado. Siete pruebas de contrato e integración se bloquearon al conectar con PostgreSQL (WinError 10013). Queda pendiente repetirlas con PostgreSQL 16 y Docker disponibles, junto con los recorridos integrados y la carga.