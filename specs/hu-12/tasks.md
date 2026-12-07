
# Tareas · HU-12 (un commit por tarea)

| Tarea | Qué | Hecho cuando |
|---|---|---|
| T1 | Pruebas de los 6 escenarios en `tests/test_hu12_boletin.py` | Las pruebas fallan porque el módulo no existe (rojo) |
| T2 | `separar_lecturas(mediciones, dia)`: valida el código de sensor (seguridad) y separa las lecturas válidas de las fuera de rango físico, contando las descartadas por sensor | Pasan las pruebas de seguridad y `separar_lecturas` cuenta bien las descartadas (la prueba de rango físico lee la tabla, que llega en T4) |
| T3 | `resumir(validas, dia)`: reutiliza `resumen_diario`, cuenta horas con datos y clasifica frente al ECA con la regla de 18 horas | `resumir` da bien duplicados, 12/24 h, "sin dato" y el umbral de 18 h al ejecutarla directamente (las pruebas leen la tabla de T4) |
| T4 | `generar_boletin(mediciones, dia)`: arma el Markdown, la línea final y el caso sin mediciones; registra el módulo en `calidad/modulos.txt` | Pasan las 6 pruebas y las compuertas en verde |
