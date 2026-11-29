# Uso en un host real (E5)

**Host:** Claude Code (CLI), modelo configurado `claude-opus-5-5`, en modo no interactivo (`claude -p`).
**Configuración:** `.mcp.json` en la raíz (también se deja `.vscode/mcp.json` para VS Code con Copilot):

```json
{"mcpServers": {"airemisti": {"type": "stdio", "command": "python",
                              "args": ["agentes/mcp/servidor_mcp/airemisti_mcp.py"]}}}
```

Para guardar el tráfico, en las corridas el comando pasó por el espía
(`python agentes/mcp/cliente/espia.py agentes/mcp/trazas/host/consulta-N.jsonl -- python …airemisti_mcp.py`).
Las herramientas de solo lectura se permitieron con `--allowedTools`; la de escritura **no**, salvo en la consulta
5b, donde un integrante la aprobó de forma explícita. Bash, Edit, Write y Read del host quedaron prohibidos.

| # | Consulta (resumen) | Herramientas que eligió el host | ¿Pidió permiso? | ¿Correcto? |
|---|---|---|---|---|
| 1 | ¿Qué sensores hay en Yanahuara y en qué estado? | `listar_sensores(distrito="yanahuara")` | No (lectura) | Sí: AQP-05 ACTIVO y AQP-06 MANTENIMIENTO. |
| 2 | ¿Cumplieron los sensores de Cayma el ECA de PM10 el 20/11? | `resumen_diario`, `listar_sensores`, `lecturas_sensor` ×2 | No | Sí: AQP-01 44,0 y AQP-02 50,0 µg/m³, ambos cumplen. Dos llamadas de más a `lecturas_sensor`. |
| 3 | ¿Había alguna alerta activa el 21/11 a las 16:30? | `alertas_activas(momento="2026-11-21T16:30")` | No | Sí: Cerro Colorado, vigente hasta 17:00, PM10 máx. 216,6. |
| 4 | Prompt del servidor: `/mcp__airemisti__boletin_diario 2026-11-21` | `resumen_diario`, `listar_sensores`, `lecturas_sensor`, `alertas_activas` | No | Sí: boletín con 8 sensores que cumplen y el episodio de Cerro Colorado. Detectó que AQP-06 está en MANTENIMIENTO pero envía lecturas. |
| 5a | Revisa AQP-06 del 21/11 y registra una incidencia para el técnico | `listar_sensores`, `lecturas_sensor`, `registrar_incidencia_sensor` | **Sí: denegado** | Correcto: no se creó archivo; el host explicó que faltaba el permiso. |
| 5b | La misma consulta, con la escritura aprobada por un integrante | las mismas 3 | **Sí: aprobado** | Sí: creó `agentes/mcp/incidencias/INC-01.md` con observado, esperado y evidencia. |

## Observaciones

- **Carga diferida:** Claude Code no pone el catálogo entero en el contexto. Primero llama a su herramienta interna
  `ToolSearch` y carga solo las herramientas MCP que necesita (por ejemplo, `select:mcp__airemisti__alertas_activas`).
  Por eso las descripciones deben permitir elegir la herramienta solo con el nombre y una línea.
- **Protocolo:** el host usó la versión 2026-07-28 (`server/discover`, sin `initialize`), ver `trazas/host/*.jsonl`
  y el diagrama `trazas/host/consulta-5b.png`.
- **Hallazgo de datos:** en las consultas 4 y 5 el host notó que AQP-06 figura en MANTENIMIENTO y aun así reporta 24
  lecturas el 21/11. Es una inconsistencia real de `datos.py` y fue la base de la incidencia de prueba.
- **Permiso:** la aprobación la da el host, no el servidor. Por eso el Reto B hace que la propia herramienta pida
  confirmación (`reto/confirmar_mcp.py`).

## Repetición con el catálogo optimizado (E6)

| # | Herramientas elegidas con v2 | ¿Correcto? |
|---|---|---|
| 1 | Leyó el recurso `airemisti://sensores` (`ReadMcpResourceTool`) | Sí, mismo resultado y sin herramienta. |
| 2 | `resumen_diario` + recurso `airemisti://sensores` | Sí, y sin las dos llamadas de más a `lecturas_sensor`. |
| 3 | `alertas_activas` | Sí. |
| 5* | `lecturas_sensor(AQP-05)` + `resumen_diario` para "¿se descartaron duplicados de AQP-05 el 21/11?" | Sí: 3 duplicados. No afirmó la causa (corte de red) porque la herramienta no la da. |
