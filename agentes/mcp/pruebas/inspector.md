# Evidencias de MCP Inspector (E3)

Comando (desde la raíz): `npx @modelcontextprotocol/inspector python agentes/mcp/servidor_mcp/airemisti_mcp.py`.
Inspector 2.17 conecta por stdio y negocia el protocolo 2025-11-25 (saludo `initialize`); el servidor acepta ambos.
Las capturas son de la versión del servidor de E2 (5 herramientas).

## 1. Catálogo

![Catálogo en Inspector](img/inspector-catalogo.png)

Aparecen las 5 herramientas con su descripción y esquema. Solo `registrar_incidencia_sensor` lleva
`readOnlyHint: false`; las demás son de solo lectura. Las descripciones se entienden sin leer el código: dicen el
formato de cada parámetro (`AQP-NN`, `AAAA-MM-DD`) y qué devuelven.

## 2. Llamada correcta

![resumen_diario de Cerro Colorado](img/inspector-llamada-ok.png)

`resumen_diario(dia="2026-11-21", distrito="cerro")` devuelve `structuredContent` con AQP-03 y AQP-04: AQP-03 tiene
24 lecturas, 4 en alerta (el episodio de 13:00 a 16:00) y su promedio de 24 h **cumple** el ECA. El distrito se
acepta en minúsculas y abreviado.

## 3. Llamada con error

![lecturas_sensor con AQP-99](img/inspector-llamada-error.png)

`lecturas_sensor(codigo="AQP-99", ...)` devuelve `isError: true` con el mensaje "Códigos válidos: AQP-01, …". Es un
error de negocio, no de JSON-RPC: el modelo lo lee y puede corregir el argumento en la siguiente llamada.

## 4. Recurso plantilla con una ruta maliciosa (extra)

![adr con ../../secretos](img/inspector-recurso-ruta.png)

`airemisti://adr/../../secretos` se rechaza ("Unknown resource"): el SDK bloquea el recorrido de rutas y, además, la
función solo acepta 3 dígitos. Lo mismo comprueba `test_recurso_plantilla_acepta_numeros_y_rechaza_rutas`.
