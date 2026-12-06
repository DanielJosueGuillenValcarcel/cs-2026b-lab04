# HU-12 — Boletín diario de calidad del aire de Arequipa

> Borrador generado por el asistente y revisado por el equipo (cambios en `docs/lab12/sesion-ia.md`, interacción 1).

## Historia de usuario

**Como** analista municipal,
**quiero** generar el boletín diario de calidad del aire de Arequipa a partir de las mediciones del día,
**para** publicarlo en la web de la Municipalidad cada mañana.

Drivers: RF-02 (reenvío sin duplicados), RF-04 (umbral de alerta), RF-05 (reportes del analista).

## Reglas que se reutilizan

| Regla | Fuente en el código |
|---|---|
| Quitar mediciones repetidas tras un corte de red (RF-02) | `airemisti.reportes.resumen.sin_duplicados` (vía `resumen_diario`) |
| Promedios por sensor y lecturas en alerta, PM10 > 150 (RF-04, RF-05) | `airemisti.reportes.resumen.resumen_diario` |
| Rango físico: 0 ≤ PM2.5 ≤ PM10 ≤ 1000 µg/m³ | `airemisti.lecturas.dominio.PM_MAXIMO_FISICO` |
| ECA de 24 h: PM10 100 µg/m³, PM2.5 50 µg/m³ | `monitoreo.indices.ECA` |

## Formato del boletín (Markdown)

```
# Boletín de calidad del aire — Arequipa, 2026-12-03

| Sensor | Horas con datos | PM10 24 h (µg/m³) | ECA PM10 | PM2.5 24 h (µg/m³) | ECA PM2.5 | Lecturas en alerta | Descartadas |
|---|---|---|---|---|---|---|---|
| AQP-01 | 24/24 | 85.00 | CUMPLE | 30.00 | CUMPLE | 0 | 0 |

Sensores que exceden el ECA de PM10: ninguno.
```

## Escenarios

```gherkin
# language: es
Característica: Boletín diario de calidad del aire de Arequipa

  Escenario: Boletín de un día completo con varios sensores
    Dado mediciones horarias de AQP-01 (PM10 85, PM2.5 30) y AQP-02 (PM10 120, PM2.5 40) las 24 horas del 2026-12-03
    Cuando el analista genera el boletín del 2026-12-03
    Entonces el boletín tiene el título "Boletín de calidad del aire — Arequipa, 2026-12-03"
    Y una fila por sensor, ordenadas por código, con los promedios con 2 decimales
    Y AQP-01 "CUMPLE" y AQP-02 "EXCEDE" el ECA de PM10
    Y la última línea dice "Sensores que exceden el ECA de PM10: AQP-02."

  Escenario: Mediciones repetidas tras una reconexión (RF-02)
    Dado que AQP-03 reenvió 6 veces la medición de las 10:00 con PM10 400
    Cuando el analista genera el boletín
    Entonces esa medición cuenta una sola vez en el promedio y en las lecturas en alerta

  Escenario: Caso borde: lecturas fuera de rango físico
    Dado que AQP-04 tiene 24 lecturas válidas y además lecturas con PM10 1500, PM10 -5 y PM2.5 mayor que PM10
    Cuando el analista genera el boletín
    Entonces esas 3 lecturas no entran en los promedios ni en las lecturas en alerta
    Y la columna "Descartadas" de AQP-04 muestra 3

  Escenario: Caso borde: lecturas faltantes
    Dado que AQP-05 solo reportó 12 de las 24 horas y AQP-06 no tiene canal de PM2.5
    Cuando el analista genera el boletín
    Entonces AQP-05 muestra "12/24" y "datos insuficientes" en lugar de CUMPLE o EXCEDE (menos de 18 horas)
    Y el PM2.5 de AQP-06 se muestra como "sin dato", nunca como 0

  Escenario: Día sin mediciones
    Dado que solo hay mediciones del 2026-12-02
    Cuando el analista genera el boletín del 2026-12-03
    Entonces el boletín dice "No hay mediciones para el 2026-12-03." y no lanza error

  Escenario: Seguridad: código de sensor no confiable
    Dado una medición cuyo sensor es "<script>alert(1)</script>"
    Cuando el analista genera el boletín
    Entonces se lanza ValueError con un mensaje que indica el formato válido "AQP-NN"
    Y nada de ese texto llega al boletín que se publica en la web
```

## Fuera de alcance

- Publicar en la web, programar la ejecución matutina o escribir archivos: lo hace quien llama a la función.
- Formato visual final (HTML o PDF), mapas e índices por zona.
- Corregir lecturas en origen (`airemisti.ingesta`, `airemisti.lecturas`) y alertas en tiempo real (RF-04).
- Normas distintas del ECA (OMS) y cambio de zona horaria: las mediciones llegan en hora de Lima.
- Cambios en `agentes/` o en el servidor MCP.
