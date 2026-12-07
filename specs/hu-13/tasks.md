# Tareas · HU-13 (un commit por tarea)

| Tarea | Qué | Hecho cuando |
|---|---|---|
| T1 | Pruebas de los 8 escenarios de `spec.md` en `tests/test_hu13_revision.py`, con la variable `MODULO` como en HU-12 | Las pruebas fallan porque `airemisti.reportes.revision` no existe (rojo) |
| T2 | `horas_evaluadas(dia, corte)` y `minimo_esperado(evaluadas)` con `HORAS_MINIMAS` y `math.ceil` | Pasan las pruebas del corte anterior al día (`ValueError`); 24 → 18, 10 → 8 y 0 → 0 al ejecutarlas directamente |
| T3 | `sensores_para_revisar(sensores, mediciones, dia, corte)`: valida los códigos, filtra por corte, reutiliza `separar_lecturas`, `horas_con_dato` y `esta_habilitado`; devuelve las filas ordenadas | Pasan las pruebas de código no confiable; da 12/24, 7/10, 10/24 con 3 descartadas e ignora AQP-05 y AQP-99 al ejecutarla directamente (las pruebas leen el Markdown de T4) |
| T4 | `lista_revision(...)`: arma el título, la línea de horas evaluadas, la tabla con el distrito escapado, el total y los mensajes "Aún no hay horas cerradas…" y "Todos los sensores…" | Pasan las 8 pruebas de `tests/test_hu13_revision.py` |
| T5 | Contrato FF-06 en `.importlinter` y registro del módulo en `calidad/modulos.txt` | `lint-imports` en verde y `python calidad/verificar.py airemisti.reportes.revision --pruebas tests/test_hu13_revision.py` en verde (cobertura ≥ 85 %, radon ≤ B) |
