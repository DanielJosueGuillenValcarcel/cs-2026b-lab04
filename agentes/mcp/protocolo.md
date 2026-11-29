# Análisis del protocolo y del costo de contexto (E6)

## 1. Diagrama de secuencia generado

Generado con `python agentes/mcp/cliente/traza_mcp.py agentes/mcp/trazas/analista` a partir del tráfico real que
guardó el espía en la corrida del agente (E4, catálogo v1: `python mcp/analista.py` desde `agentes/`). Imagen: `trazas/analista/secuencia.png`.

```mermaid
sequenceDiagram
    autonumber
    participant H as Agente analista (host)
    participant S as Servidor airemisti (stdio)
    H->>S: server/discover
    S-->>H: versiones y capacidades [586.58 ms]
    H->>S: tools/list
    S-->>H: 5 herramientas [2.9 ms]
    H->>S: tools/call resumen_diario(dia=2026-11-21, distrito=cerro colorado)
    S-->>H: resultado (908 bytes) [4.19 ms]
    H->>S: tools/call lecturas_sensor(codigo=AQP-03, dia=2026-11-21)
    S-->>H: resultado (3518 bytes) [3.97 ms]
    H->>S: tools/call registrar_incidencia_sensor(codigo=AQP-03, titulo=…, descripcion=…)
    S-->>H: resultado (345 bytes) [2.77 ms]
```

La corrida con error (`trazas/analista-error/secuencia.png`) muestra la flecha `--x` con `isError` y la llamada
corregida inmediatamente después.

## 2. Métricas (`metricas.json`)

| Métrica | analista | analista-error |
|---|---|---|
| Mensajes JSON-RPC | 10 | 12 |
| Bytes | 13 510 | 13 052 |
| `server/discover` | 587 ms (1) | 671 ms (1) |
| `tools/list` | 2,9 ms | 3,3 ms |
| `tools/call` (media / máx.) | 3,6 / 4,2 ms (3) | 5,6 / 10,8 ms (4) |
| Errores de negocio (`isError`) | 0 | 1 |
| Errores JSON-RPC | 0 | 0 |

Casi todo el tiempo está en el primer mensaje: arrancar Python e importar el SDK y el dominio. Cada llamada después
cuesta milisegundos, así que en stdio la latencia no es el problema; el costo real es el **contexto** del modelo.

## 3. Ciclo de vida: 2025-11-25 frente a 2026-07-28

| `trazas/legacy` (cliente forzado a 2025-11-25) | `trazas/actual` (2026-07-28) |
|---|---|
| `initialize` → respuesta → `notifications/initialized` → `tools/list` | `server/discover` → `tools/list` → … |
| Hay sesión: el servidor recuerda la versión negociada | Sin sesión: cada petición lleva versión, cliente y capacidades en `_meta` |

Claude Code y nuestro cliente usan 2026-07-28; MCP Inspector 2.17 todavía usa 2025-11-25. El servidor atiende a los
dos sin cambios.

## 4. Costo del catálogo y optimización

Medido con `python agentes/mcp/cliente/costo_catalogo.py` (tokens estimados a 3,5 caracteres por token, criterio del
Lab 09). "Al modelo" es lo que el host pone en el prompt: nombre, descripción y `inputSchema`.

| Catálogo | Herramientas | Tokens del listado | Tokens al modelo | Respuesta de `lecturas_sensor` |
|---|---|---|---|---|
| v1 (E2) | 5 | 1 654 | 781 | 3 518 bytes (JSON estructurado) |
| v2 (E6) | 4 | 1 172 | **553 (−29 %)** | **1 139 bytes (−68 %)** |

Cambios aplicados en v2:
1. `listar_sensores` pasó a ser el recurso `airemisti://sensores` (dato estable, no acción).
2. Descripciones más cortas: formato de cada parámetro en una línea, sin repetir lo que dice el esquema.
3. `lecturas_sensor` devuelve texto compacto (`HH:MM PM10 PM2.5`) en lugar de una lista de objetos JSON: es la
   respuesta más grande y la que más se repite en una conversación.

![Latencia y tokens por herramienta](trazas/metricas.png)

**¿Siguió eligiendo bien?** Sí. Las pruebas de contrato siguen en verde (18) y al repetir las consultas en Claude Code
(`uso-en-host.md`, tabla de v2) el host eligió las herramientas correctas; en la consulta 2 incluso hizo dos llamadas
menos, porque leyó el recurso de sensores en lugar de pedir lecturas para confirmar ubicaciones. Además, Claude Code
carga las herramientas con `ToolSearch` bajo demanda, lo que reduce aún más el costo: solo las elegidas entran al
contexto.

## 5. Reto B: varias vueltas (MRTR)

`trazas/reto-mrtr.jsonl` muestra la misma petición `tools/call` en dos rondas, sin sesión:

1. `tools/call registrar_incidencia_confirmada(...)` → resultado con `inputRequests` (`elicitation/create`:
   "¿Crear la incidencia … para AQP-03?") y un `requestState` opaco.
2. El cliente repite `tools/call` con `inputResponses` (`accept`, `confirmar: true`) y el mismo `requestState` →
   `resultType: complete`, "Creada INC-01.md".
