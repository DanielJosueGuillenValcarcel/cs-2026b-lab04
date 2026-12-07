# HU-13 — Lista diaria de sensores para revisar en campo

> Borrador generado por el asistente con `/nueva-historia`; pendiente de revisión del equipo (ver "Dudas para el equipo" al final).

## Historia de usuario

**Como** técnico de campo,
**quiero** la lista diaria de sensores que no reportaron o reportaron poco,
**para** salir a revisarlos antes de que falten datos en el boletín.

Drivers (`docs/architecture/drivers.md`):

- **RF-01** (una lectura por minuto): base de lo que se espera de cada sensor.
- **RF-02** (reenvío tras corte de red): los reenvíos no cuentan como horas extra.
- **RF-05** (reportes; boletín de HU-12): la lista usa el mismo criterio de suficiencia que el boletín.
- **RF-06** (registro y baja de sensores): solo se revisan los sensores en servicio del inventario.
- **RF-07** (aviso de sensor sin reporte > 10 min): complemento diario, no lo reemplaza.
- **Atributo 1, Fiabilidad de la ingesta:** "un vacío en la serie invalida los promedios que usa la municipalidad".
- **R-04:** 40 sensores con conectividad intermitente.

## Reglas que se reutilizan

| Regla | Fuente en el código |
|---|---|
| Código de sensor válido `AQP-NN` y mensaje de error que no repite la entrada | `airemisti.reportes.boletin.validar_codigo` (`CODIGO_SENSOR`) |
| Solo mediciones del día, sin reenvíos repetidos (RF-02) y dentro del rango físico; conteo de descartadas por sensor | `airemisti.reportes.boletin.separar_lecturas` (usa `sin_duplicados` y `en_rango_fisico` → `PM_MAXIMO_FISICO`) |
| Horas distintas con datos válidos por sensor | `airemisti.reportes.boletin.horas_con_dato(validas, "pm10")` |
| Mínimo de horas para que el boletín clasifique (18 de 24, 75 %) | `airemisti.reportes.boletin.HORAS_MINIMAS` |
| El código de cada sensor del inventario también se valida | `airemisti.reportes.boletin.validar_codigo` |
| Sensor en servicio (ACTIVO, SIN_SENAL, SINCRONIZANDO); MANTENIMIENTO y BAJA no se listan | `airemisti.sensores.dominio.Sensor.esta_habilitado` |
| Estructura de una medición | `airemisti.reportes.resumen.Medicion` |

Regla nueva (se deriva de `HORAS_MINIMAS`, sin números sueltos):

- **Horas evaluadas:** horas completas del día anteriores al corte (`corte` lo pasa quien llama; nada de hora del sistema).
  Corte en un día posterior → 24. Una medición de la hora en curso no cuenta.
- **Mínimo esperado** = ⌈horas evaluadas × `HORAS_MINIMAS` / 24⌉. Con el día completo es 18, igual que el boletín.
- **Motivo:** `sin reporte` si tiene 0 horas con datos; `reporte bajo` si tiene 1 o más, pero menos que el mínimo.

## Formato de la salida (Markdown)

```
# Sensores para revisar — Arequipa, 2026-12-03

Horas evaluadas: 24 de 24 (mínimo esperado: 18 horas con datos).

| Sensor | Distrito | Horas con datos | Última lectura | Descartadas | Motivo |
|---|---|---|---|---|---|
| AQP-02 | Cayma | 0/24 | ninguna | 0 | sin reporte |
| AQP-03 | Cerro Colorado | 12/24 | 11:00 | 0 | reporte bajo |

Sensores para revisar: 2 de 4 en servicio.
```

- Orden: horas con datos ascendente y luego código (primero los que no reportaron).
- "Última lectura": hora `HH:MM` de la última medición válida del día antes del corte; si no hay, `ninguna`.
- El distrito se escapa con `html.escape` y `|` → `\|` antes de entrar en la tabla.
- Si nadie está por debajo del mínimo, en lugar de la tabla: `Todos los sensores en servicio reportaron lo suficiente.`
- Si todavía no hay horas evaluadas: `Aún no hay horas cerradas del 2026-12-03.`

## Escenarios

```gherkin
# language: es
Característica: Lista diaria de sensores para revisar en campo

  Antecedentes:
    Dado el inventario de sensores:
      | código | distrito       | estado        |
      | AQP-01 | Yanahuara      | ACTIVO        |
      | AQP-02 | Cayma          | SIN_SENAL     |
      | AQP-03 | Cerro Colorado | ACTIVO        |
      | AQP-04 | Paucarpata     | ACTIVO        |
      | AQP-05 | Hunter         | MANTENIMIENTO |

  Escenario: Lista del día completo
    Dado que el 2026-12-03 AQP-01 reportó las 24 horas, AQP-02 ninguna, AQP-03 de 00:00 a 11:00 (12 horas)
    Y AQP-04 de 00:00 a 17:00 (18 horas) y AQP-05 ninguna
    Cuando el técnico pide la lista del 2026-12-03 con corte 2026-12-04 00:00
    Entonces la lista dice "Horas evaluadas: 24 de 24 (mínimo esperado: 18 horas con datos)."
    Y la tabla tiene exactamente estas filas, en este orden:
      | Sensor | Distrito       | Horas con datos | Última lectura | Descartadas | Motivo       |
      | AQP-02 | Cayma          | 0/24            | ninguna        | 0           | sin reporte  |
      | AQP-03 | Cerro Colorado | 12/24           | 11:00          | 0           | reporte bajo |
    Y AQP-04 no aparece (18 horas alcanzan el mínimo) ni AQP-05 (está en mantenimiento)
    Y la última línea dice "Sensores para revisar: 2 de 4 en servicio."

  Escenario: Lista a media mañana, antes de que el boletín pierda datos
    Dado que el 2026-12-03 AQP-01 reportó de 00:00 a 06:00 (7 horas) y además a las 10:15
    Y AQP-03 reportó de 00:00 a 07:00 (8 horas)
    Cuando el técnico pide la lista del 2026-12-03 con corte 2026-12-03 10:30
    Entonces la lista dice "Horas evaluadas: 10 de 24 (mínimo esperado: 8 horas con datos)."
    Y AQP-01 aparece con "7/10", última lectura "06:00" y motivo "reporte bajo" (la lectura de las 10:15 no cuenta)
    Y AQP-02 y AQP-04 aparecen con "0/10" y motivo "sin reporte"
    Y AQP-03 no aparece

  Escenario: Reenvíos y lecturas fuera de rango no cuentan como horas (RF-02)
    Dado que el 2026-12-03 AQP-03 reportó de 00:00 a 09:00 (10 horas)
    Y reenvió 6 veces la medición de las 03:00
    Y a las 20:00, 21:00 y 22:00 envió PM10 1500, PM10 -5 y PM2.5 60 con PM10 50
    Cuando el técnico pide la lista del 2026-12-03 con corte 2026-12-04 00:00
    Entonces AQP-03 aparece con "10/24", última lectura "09:00", descartadas "3" y motivo "reporte bajo"

  Escenario: Caso borde: corte al inicio del día
    Cuando el técnico pide la lista del 2026-12-03 con corte 2026-12-03 00:00
    Entonces la salida es el título y "Aún no hay horas cerradas del 2026-12-03." y no se lanza error

  Escenario: Caso borde: corte anterior al día pedido
    Cuando el técnico pide la lista del 2026-12-03 con corte 2026-12-02 23:00
    Entonces se lanza ValueError con un mensaje que pide un corte igual o posterior al 2026-12-03 00:00

  Escenario: Caso borde: nadie para revisar y mediciones de sensores fuera del inventario
    Dado que el 2026-12-03 AQP-01, AQP-02, AQP-03 y AQP-04 reportaron las 24 horas
    Y AQP-99, que no está en el inventario, reportó 3 horas
    Cuando el técnico pide la lista del 2026-12-03 con corte 2026-12-04 00:00
    Entonces la lista dice "Todos los sensores en servicio reportaron lo suficiente."
    Y AQP-99 no aparece en la salida

  Escenario: Seguridad: código de sensor no confiable en las mediciones
    Dado una medición del 2026-12-03 08:00 cuyo sensor es "AQP-01 | <script>alert(1)</script>"
    Cuando el técnico pide la lista del 2026-12-03 con corte 2026-12-04 00:00
    Entonces se lanza ValueError con un mensaje que indica el formato válido "AQP-NN"
    Y el mensaje no contiene "<" ni "script"

  Escenario: Seguridad: distrito con marcado en el inventario
    Dado que el distrito de AQP-02 está registrado como "<b>Cayma</b> | x"
    Cuando el técnico pide la lista del 2026-12-03 con corte 2026-12-04 00:00
    Entonces la fila de AQP-02 tiene 6 celdas y el distrito se muestra como "&lt;b&gt;Cayma&lt;/b&gt; \| x"
```

## Fuera de alcance

- Enviar la lista al técnico (correo, Telegram, app), programar su ejecución o escribir archivos: lo hace quien llama.
- Avisos en tiempo real de sensor sin señal (RF-07, `airemisti.alertas`) y cambios de estado del sensor
  (marcar SIN_SENAL, enviar a mantenimiento): la lista solo informa.
- Rutas, mapa o coordenadas para la visita; asignación de técnicos.
- Listar sensores con suficientes horas pero muchas lecturas descartadas (posible falla de calibración).
- Cambiar el criterio de 18 horas del boletín (HU-12) o el boletín mismo.
- Zonas horarias: mediciones y corte llegan en hora de Lima, sin zona.
- Cambios en `agentes/` o en el servidor MCP.

## Dudas para el equipo

1. **Criterio de "reportó poco":** se usa el de HU-12 (75 %, `HORAS_MINIMAS`) proporcional a las horas evaluadas. ¿El técnico quiere un aviso más temprano (por ejemplo, 2 horas seguidas sin datos)?
2. **Momento de uso:** se pide un `corte` para generar la lista durante el día. ¿Basta con una lista del día cerrado (corte = medianoche siguiente)?
3. **Unidad de medida:** horas con al menos una lectura válida, no lecturas por minuto (RF-01 espera 60 por hora). Un sensor con 1 lectura por hora no aparece.
4. **Inventario:** se listan ACTIVO, SIN_SENAL y SINCRONIZANDO (`esta_habilitado`). ¿Debe aparecer un sensor en MANTENIMIENTO que no se ha reparado?
5. **Sensores fuera del inventario** (por ejemplo, dados de baja que siguen enviando): se ignoran sin aviso.
6. **Lecturas fuera de rango:** solo se informan en "Descartadas"; un sensor con 24 horas válidas y muchas descartadas no se lista.
7. **"Última lectura":** se toma de las mediciones del día, no de `Sensor.ultima_lectura_en`; un sensor sin datos muestra "ninguna" en lugar de "sin datos desde el 2026-12-01 14:20".
8. **Distrito:** se escapa (`html.escape`, `|` → `\|`) en lugar de rechazarlo, porque viene del registro del analista (RF-06) y no de un sensor.
9. **Mediciones con código inválido después del corte:** no bloquean la lista (se filtran por corte antes de validar), igual que HU-12 con las de otro día.
10. **Formato:** Markdown como el boletín. ¿El técnico lo lee en el celular, donde una tabla de 6 columnas se ve mal?
