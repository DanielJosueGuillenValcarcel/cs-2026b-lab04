# INC-01: AQP-06 en MANTENIMIENTO envió 24 lecturas el 21/11/2026

- Sensor: AQP-06

Observado: el sensor AQP-06 (Yanahuara, Av. Bolognesi) figura en estado MANTENIMIENTO, pero el 2026-11-21 reportó 24 lecturas horarias completas (00:00 a 23:00), sin duplicados descartados.

Esperado: un sensor en MANTENIMIENTO no debería transmitir lecturas, o su estado debería actualizarse si ya volvió a operar.

Evidencia (2026-11-21):
- PM10: mín. 71.0 μg/m3, máx. 90.2 μg/m3 (07:00), promedio aprox. 77.0 μg/m3.
- PM2.5: mín. 29.8 μg/m3, máx. 37.9 μg/m3 (07:00).
- Picos: 07:00-09:00 (PM10 90.2 / 86.3 / 88.9) y 18:00-20:00 (86.3 / 88.9 / 85.0).
- Ejemplos: 00:00 PM10 71.0 / PM2.5 29.8; 12:00 76.2 / 32.0; 23:00 72.3 / 30.4.
- Además, la secuencia 71.0, 73.6, 76.2, 72.3, 74.9 se repite varias veces en el día con PM2.5 idéntico para cada valor de PM10, lo que podría indicar datos de prueba o valores generados.

Solicitud: verificar en campo si el equipo está instalado y transmitiendo, si es una unidad de prueba o de reemplazo, y corregir el estado en el sistema o marcar estas lecturas como no válidas según corresponda.

_Registrada vía MCP._
