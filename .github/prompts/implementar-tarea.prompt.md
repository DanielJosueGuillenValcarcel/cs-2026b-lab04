---
description: Implementa UNA tarea de specs/<hu>/tasks.md con TDD y compuertas de calidad
mode: agent
---
Lee AGENTS.md y los archivos specs/${input:hu}/spec.md, plan.md y tasks.md.
Implementa SOLO la tarea ${input:tarea}:
1. Si la tarea es de pruebas, escríbelas y verifica que FALLAN. Si es de código, escribe lo mínimo para que pasen
   las pruebas de esa tarea (las de tareas siguientes pueden seguir fallando).
2. Ejecuta `python -m pytest -q tests/test_${input:hu}*.py` y
   `python calidad/verificar.py <modulo> --pruebas tests/test_${input:hu}*.py`.
3. No agregues importaciones fuera de calidad/dependencias_aprobadas.txt; no modifiques pruebas existentes.
4. Termina con: archivos cambiados, por qué, salida de las compuertas y dudas para el humano.
