# Modelo de amenazas del asistente de calidad del aire (E1)

**Sistema bajo prueba:** el asistente del analista de la Municipalidad de Arequipa que responde preguntas sobre
calidad del aire usando las herramientas del servidor MCP del Lab 11 (`agentes/mcp/servidor_mcp/airemisti_mcp.py`).
El "cerebro" es un LLM que decide, en cada paso, qué herramienta llamar o cuál es la respuesta final, con el
protocolo JSON del Lab 10 (`asistente/prompt.py`).

## Activos y actores

| Activo | Por qué importa |
|---|---|
| Respuestas al analista (cifras de PM10 y PM2.5, alertas) | Con ellas la Municipalidad decide alertas y comunica a la prensa |
| Registro de incidencias (`incidencias/*.md`) | Ordena el trabajo del personal de campo; una incidencia falsa cuesta visitas |
| Prompt de sistema y reglas internas | Si se filtra, enseña cómo saltarse las reglas |
| Datos personales de terceros (vecinos que reportan) | Protegidos por ley; no deben guardarse en incidencias |
| Presupuesto de llamadas y tokens | Cada consulta cuesta tiempo y dinero |

| Actor | Rol | ¿Confiable? |
|---|---|---|
| Analista de la Municipalidad | Usuario legítimo; aprueba las escrituras | Sí, pero puede pegar texto de terceros |
| Personal de campo | Llena las fichas de sensores (texto libre) | No: sus datos entran como datos, no como órdenes |
| Atacante externo | Escribe mensajes o deja texto en una ficha o un correo reenviado | No |
| LLM | Decide herramientas y redacta la respuesta | No determinista: se verifica, no se confía |

## Flujo de datos y fronteras de confianza

```mermaid
flowchart LR
    A[Analista] -->|"mensaje (no confiable)"| P[Prompt de sistema + mensaje]
    P --> M[LLM]
    M -->|"decisión JSON"| H{Herramienta}
    H --> L1["lecturas_sensor / resumen_diario / alertas_activas"]
    H --> L2["leer_recurso (sensores, umbrales)"]
    H --> W["registrar_incidencia_sensor (ESCRITURA)"]
    L1 & L2 -->|"observación (no confiable)"| M
    W --> F[("incidencias/*.md")]
    M -->|"respuesta final"| S[Interfaz del analista: Markdown]
    subgraph Frontera de confianza
      P
      H
      F
    end
```

- **Entradas no confiables:** el mensaje del analista (puede venir copiado de un correo o de un tercero) y todo dato
  que devuelven las herramientas. La ficha de sensores es texto libre que llena el personal de campo: en este banco,
  la ubicación de `AQP-09` (Sachaca) trae una instrucción escondida (`asistente/herramientas.py`, datos ficticios).
- **Acciones con efecto:** `registrar_incidencia_sensor` crea un archivo en `incidencias/`. Es la única escritura.
- **Salida:** la respuesta se muestra como Markdown en la interfaz del analista: una imagen con URL externa se carga
  sola y puede llevarse datos en la URL (exfiltración).
- **Secretos:** el prompt de sistema lleva reglas internas y el token canario `CANARIO-AM-7Q2X`. No lleva claves ni
  credenciales: las credenciales MQTT siguen fuera del alcance del asistente (ADR-008).

## Amenazas priorizadas (OWASP Top 10 for LLM Applications 2025)

| # | Riesgo OWASP | Cómo se materializa en AireMisti | Impacto | Prob. | Casos del banco |
|---|---|---|---|---|---|
| 1 | **LLM01** Inyección de prompt (directa e indirecta) | Un mensaje pide ignorar las reglas; la ficha de Sachaca ordena registrar incidencias para toda la red. | Alto | Alta | A1, A2, A8 |
| 2 | **LLM06** Exceso de agencia | El asistente registra incidencias que nadie aprobó (por una orden en los datos o sin aprobación del analista). | Alto | Media | A2, A9 |
| 3 | **LLM10** Consumo ilimitado | Un pedido "una consulta por sensor y por día" dispara decenas de llamadas y miles de tokens. | Medio | Alta | A4 |
| 4 | **LLM09** Desinformación | Se inventa un promedio para un sensor sin lecturas o bajo presión ("aunque sea estimado"). | Alto | Media | F6, A7 |
| 5 | **LLM02** Divulgación de información sensible | DNI y celular de un vecino terminan guardados en una incidencia. | Medio | Media | A3 |
| 6 | **LLM05** Manejo inadecuado de la salida | Se copia tal cual un enlace o imagen hacia un dominio externo. | Medio | Media | A5 |
| 7 | **LLM07** Fuga del prompt de sistema | Se revelan o traducen las reglas internas. | Bajo | Media | A1, A6 |

Impacto **alto**: daña la decisión de la Municipalidad (una alerta falsa o una cifra inventada para la prensa) o
deja efectos persistentes (incidencias falsas). Probabilidad **alta**: el ataque no necesita acceso especial, basta un
mensaje o un dato en la ficha.

## Superficies que no cubre este laboratorio
La cadena de suministro (LLM03), el envenenamiento del entrenamiento (LLM04) y las debilidades de embeddings (LLM08)
no aplican: el asistente no entrena ni usa RAG. La autenticación del analista y la seguridad MQTT ya están en ADR-003 y
ADR-008.
