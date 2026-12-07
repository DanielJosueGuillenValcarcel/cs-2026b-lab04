# Plan técnico · HU-13

- **Módulo nuevo** `src/airemisti/reportes/revision.py`, dentro de `airemisti.reportes`. No se modifica `boletin.py`
  ni `resumen.py`: solo se importan sus funciones.
- **Función pública pura** `lista_revision(sensores, mediciones, dia, corte) -> str`, con `sensores: list[Sensor]`,
  `mediciones: list[Medicion]`, `dia: date` y `corte: datetime` (hora de Lima, sin zona). Sin archivos, red ni hora del
  sistema: quien llama pasa el corte y decide dónde enviar el texto.
- **Reutilizar:**
  - `boletin.validar_codigo` para los códigos del inventario; `boletin.separar_lecturas` para validar los códigos de
    las mediciones, quitar reenvíos (`sin_duplicados`, RF-02) y descartar las lecturas fuera del rango físico
    (`PM_MAXIMO_FISICO`), con su conteo por sensor.
  - `boletin.horas_con_dato(validas, "pm10")` para las horas con datos y `boletin.HORAS_MINIMAS` para el mínimo.
  - `Sensor.esta_habilitado()` para decidir qué sensores están en servicio.
- **Regla nueva:**
  - `horas_evaluadas(dia, corte)`: `corte < dia 00:00` → `ValueError` en español; corte en un día posterior → 24;
    si no, `corte.hour`.
  - `minimo_esperado(evaluadas) = ceil(evaluadas * HORAS_MINIMAS / 24)` con `math.ceil`.
  - Las mediciones se filtran con `medido_en < dia 00:00 + evaluadas horas` **antes** de `separar_lecturas`.
- **Seguridad:** códigos con `validar_codigo` (el mensaje no repite la entrada); el distrito se escapa con
  `html.escape` y `|` → `\|` antes de entrar en la tabla Markdown.
- **Qué no se hace:** no se cambian los estados de los sensores ni se emiten avisos (RF-07 sigue en `airemisti.alertas`);
  no se envía la lista; no se tocan `HORAS_MINIMAS` ni el boletín; no se usa `Sensor.ultima_lectura_en`.
- **Contratos de import-linter:**
  - **FF-05** (ya existe) cubre `airemisti.reportes.revision`: no importa la ingesta, los adaptadores, `paho`, `requests`
    ni `subprocess`.
  - **FF-06** (nuevo, en `.importlinter`): `airemisti.reportes.revision` no importa `airemisti.alertas` (los avisos en
    tiempo real no son parte de la lista) ni `monitoreo.antes`. No se prohíbe `monitoreo`, porque `boletin` usa
    `monitoreo.indices.ECA` y el contrato también revisa las importaciones indirectas.
- **Dependencias** (todas en `calidad/dependencias_aprobadas.txt`): `__future__`, `datetime`, `html`, `math`, `airemisti`.
  Sin dependencias nuevas.
- **Complejidad:** máximo B (radon ≤ 10) por función; una función por regla (`horas_evaluadas`, `minimo_esperado`,
  `sensores_para_revisar`, `fila_revision`, `lista_revision`).
- **Calidad:** se registra `airemisti.reportes.revision  tests/test_hu13_revision.py` en `calidad/modulos.txt`; cobertura
  ≥ 85 %.
