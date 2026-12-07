# Revisión del Pull Request de la HU-12 (E4)

Pull Request: `feat/lab12-hu12-boletin` (spec, pruebas y `src/airemisti/reportes/boletin.py`).
Revisión automática: una sesión nueva del asistente como revisor, con `calidad/revision_pr.md`.
Revisión humana: Daniel, con la misma lista de verificación, sin ver antes la revisión automática.

## Lo que encontró cada uno

| # | Hallazgo | IA | Humano | Severidad | Qué se hizo |
|---|---|:---:|:---:|---|---|
| 1 | El PM2.5 se clasificaba con las horas de PM10: un sensor con PM2.5 en 1 sola hora salía "EXCEDE" | ✓ | | Bloqueante | Horas por canal (`horas_con_dato`); prueba `test_pm25_con_pocas_horas_no_se_clasifica` |
| 2 | Falta `docs/lab12/sesion-ia.md`, que citan la spec y una prueba | ✓ | ✓ | Bloqueante | Se agregó (estaba previsto en E3, pero aún no se había escrito) |
| 3 | Se clasificaba el promedio sin redondear y se publicaba redondeado: 100.004 salía "100.00 EXCEDE" | ✓ | | Sugerencia | `redondear` con `ROUND_HALF_UP` una sola vez; prueba `test_se_clasifica_el_mismo_valor_que_se_publica` |
| 4 | El mensaje de error repetía 20 caracteres del código no confiable (`'<script>alert(1)</scr'`) | ✓ | ✓ | Sugerencia | El mensaje ya no repite la entrada; prueba `test_el_error_no_repite_el_texto_no_confiable` |
| 5 | Un código inválido de otro día impedía generar el boletín de hoy | ✓ | | Sugerencia | Solo se validan las mediciones del día; prueba `test_codigo_invalido_de_otro_dia_no_bloquea_el_boletin` |
| 6 | `Decimal("NaN")` lanzaba `InvalidOperation` sin mensaje en español | ✓ | | Nit | Los valores no finitos se descartan; prueba `test_valores_no_finitos_se_descartan` |
| 7 | Faltaba una prueba del reenvío fuera de rango (el código ya lo hacía bien desde T2) | ✓ | | Sugerencia | Prueba `test_reenvio_fuera_de_rango_se_descarta_una_vez` (pasó al primer intento) |
| 8 | Un sensor con pocas horas y PM10 muy alto (por ejemplo 300) no aparecía en ninguna línea final: el boletín no avisaba que había un sensor que revisar | | ✓ | Sugerencia | Línea "Sensores con datos insuficientes: …"; prueba `test_sensores_con_datos_insuficientes_se_listan` |

## Comparación

- **Coincidieron** en 2 de 8 hallazgos (el archivo de la sesión y el mensaje de error con la entrada).
- **La IA encontró más defectos de lógica** (1, 3, 5, 6): los reprodujo ejecutando `generar_boletin` con casos que
  las pruebas no tenían. El 1 era bloqueante y la cobertura del 100 % no lo detectó.
- **La persona encontró lo que depende del uso real** (8): el boletín es para que alguien actúe, y un sensor con
  datos insuficientes y valores altos no puede quedar callado. Además, revisó que cada línea se pudiera explicar antes de aprobar.
- **Falsos positivos:** ninguno de lógica. El hallazgo 2 era válido en el momento de la revisión, aunque el archivo ya
  estaba planificado. El 6 (NaN) es poco probable con sensores reales, pero corregirlo costó una línea.

## Correcciones aplicadas

Se escribieron primero 7 pruebas nuevas (6 en rojo, 1 ya en verde) y después se corrigió el código. Resultado:
**20 de 20 pruebas** y **7 de 7 compuertas** en verde en la CI. Solo entonces se fusionó.
