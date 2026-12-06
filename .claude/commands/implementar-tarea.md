---
description: Implementa UNA tarea de specs/<hu>/tasks.md con TDD y compuertas de calidad
argument-hint: <hu> <tarea>   (por ejemplo: hu-12 T2)
---
Historia y tarea: $ARGUMENTS

Lee AGENTS.md y los archivos specs/<hu>/spec.md, plan.md y tasks.md de esa historia.
Implementa SOLO esa tarea:
1. Si la tarea es de pruebas, escríbelas y verifica que FALLAN. Si es de código, escribe lo mínimo para que pasen
   las pruebas de esa tarea (las de tareas siguientes pueden seguir fallando).
2. Ejecuta `python -m pytest -q tests/test_<hu sin guion>*.py` y
   `python calidad/verificar.py <modulo> --pruebas <esas pruebas>`.
3. No agregues importaciones fuera de calidad/dependencias_aprobadas.txt; no modifiques pruebas existentes.
4. Termina con: archivos cambiados, por qué, salida de las compuertas y dudas para el humano.
