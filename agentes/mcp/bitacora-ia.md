# Bitácora de uso de IA (E7)

Asistente: Claude (Anthropic), usado como asistente de programación. Las decisiones del agente en
`trayectorias/` se obtuvieron con `ModeloInteractivo`: cada decisión la tomó una instancia nueva del asistente que
solo veía el prompt del agente y las observaciones, sin conocer el código del servidor.

| # | Etapa | Lo que pedimos | Lo que sugirió | Qué hicimos |
|---|---|---|---|---|
| 1 | E1 | Elegir primitivas a partir de `src/` | 5 herramientas, incluida `listar_sensores`, y los ADR como plantilla de recurso | Aceptado en E1; en E6 la medición mostró que `listar_sensores` era un dato estable y pasó a recurso. |
| 2 | E3 | Capturas de MCP Inspector | Asumir que Inspector usaría el protocolo 2026-07-28 | Inspector 2.17 negoció 2025-11-25 (`initialize`); lo dejamos documentado y comprobamos que el servidor atiende ambas versiones (`trazas/legacy` y `trazas/actual`). |
| 3 | E3 | Prueba de que la incidencia queda dentro de la carpeta | `ruta.relative_to(RAIZ)` en el mensaje de respuesta | **Corregido:** fallaba con la carpeta temporal de pytest (fuera de la raíz); ahora se usa `is_relative_to` y, si no, solo el nombre. |
| 4 | E4 | Adaptador síncrono para que el agente del Lab 10 llame al cliente MCP | Abrir el `Client` con `__aenter__` en un hilo y cerrarlo con `__aexit__` desde otra corrutina | **Corregido:** anyio lanzó "cancel scope in a different task"; reescribimos el adaptador con una sola tarea `vivir()` que abre y cierra el cliente y espera un evento. |
| 5 | E4 | Revisar la trayectoria del analista | El agente notó que la ruta devuelta por la herramienta no coincidía con la que decía la descripción | Hallazgo real: la descripción tenía la carpeta fija; en v2 se quitó la ruta de la descripción. |
| 6 | E7 | Regla R6 para el auditor | Buscar verbos destructivos en la descripción de herramientas que escriben | **Código corregido:** la regla marcaba nuestro propio servidor por "nunca modifica **ni borra**". Agregamos la expresión `NEGACIONES` y la prueba `test_r6_ignora_negaciones`. |
| 7 | E6 | Etiquetas del diagrama de secuencia | Cortar el mensaje de error en el primer `:` | **Corregido:** cortaba "2026-11-21 15:30" en "15"; ahora se corta al final del valor citado (`"': "`). |
| 8 | E6 | Contar tokens con `tiktoken` | Instalar `tiktoken` | No disponible sin red; usamos 3,5 caracteres por token, el mismo criterio del Lab 09. |

## Reflexión

El asistente aceleró el código repetitivo (servidor, pruebas, espía) pero varias de sus sugerencias tenían errores que
solo aparecieron al ejecutar: concurrencia en anyio, rutas temporales, falsos positivos del auditor y el corte de
etiquetas. Las pruebas de contrato y las trazas fueron las que los detectaron. La herramienta de escritura, los
permisos y lo que no se expone los decidimos nosotros.
