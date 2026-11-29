# ADR-011: Exposición del sistema mediante MCP

- Estado: Aceptado
- Fecha: 2026-11-28
- Decisores: Daniel Josué Guillén Valcárcel y Brigitte Noelia Mengoa Valeriano

## Contexto
El analista municipal quiere consultar lecturas, resúmenes (RF-05) y alertas (RF-04) desde el asistente que ya usa
(VS Code con Copilot, Claude Code o el agente del Lab 10) y reportar fallas de sensores sin abrir el código. Cada
host integra herramientas a su manera: con N hosts y M sistemas serían N × M integraciones. El agente del Lab 10 no
debe tocar producción, credenciales de sensores ni la ingesta MQTT (ADR-003, ADR-008, ADR-010).

## Alternativas consideradas
1. **API REST directa:** cada host necesitaría un conector propio y el modelo no recibiría descripciones ni esquemas
   pensados para él; además abre un puerto que hoy no necesitamos.
2. **Function calling dentro del agente (Lab 10):** funciona solo para nuestro agente; Copilot o Claude Code no
   podrían usar las mismas herramientas y la lógica quedaría atada a un proveedor.
3. **Servidor MCP con el SDK oficial (elegida):** un servidor sirve a cualquier host compatible (N + M), descubre su
   catálogo en tiempo de ejecución y separa herramientas, recursos y prompts.

## Decisión
Expondremos AireMisti IoT con un servidor MCP en `agentes/mcp/servidor_mcp/airemisti_mcp.py`.
- **Qué se expone:** 4 herramientas (`lecturas_sensor`, `resumen_diario`, `alertas_activas` de solo lectura y
  `registrar_incidencia_sensor`, la única que escribe), recursos `airemisti://sensores`, `umbrales`, `drivers` y la
  plantilla `airemisti://adr/{numero}`, y los prompts `boletin_diario` y `explicar_alerta` (Lab 09). Las herramientas
  llaman a `src/`, no duplican la lógica.
- **Qué no:** ingesta MQTT, credenciales por sensor, edición o borrado de lecturas y sensores, envío por Telegram.
- **Transporte:** stdio local (el host lanza el proceso). Streamable HTTP queda para cuando haya autenticación.
- **Versión del protocolo:** 2026-07-28 (sin sesión, `server/discover`); se acepta 2025-11-25 para hosts antiguos
  como MCP Inspector 2.17.
- **Controles:** mínimo privilegio, validación con mensajes útiles (`ToolError`), anotaciones en todas las
  herramientas, rutas fijas en recursos, sin secretos, aprobación humana de la escritura en tres niveles (política del
  agente, permiso del host, confirmación MRTR del Reto B), auditor de catálogos en CI y prohibición de conectar
  servidores de terceros sin auditar.

## Consecuencias
- Positivas: el mismo servidor lo usaron el agente del Lab 10, Claude Code y MCP Inspector sin cambios. 26 pruebas de
  contrato sin LLM ni red corren en CI. El catálogo optimizado cuesta 553 tokens (−29 %) y la respuesta más grande
  bajó 68 %. El host detectó una inconsistencia real de los datos (AQP-06 en mantenimiento con lecturas).
- Negativas / riesgos: las anotaciones son pistas; el control real es la aprobación humana. Cada host decide cuánto
  del catálogo pone en contexto, así que las descripciones deben mantenerse breves. Si se publica por HTTP harán falta
  autenticación, límite de peticiones y registro de llamadas. Un servidor de terceros puede envenenar descripciones o
  cambiar su catálogo después de aprobado.
