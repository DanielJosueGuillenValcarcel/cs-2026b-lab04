---
description: Genera specs/<hu>/spec.md, plan.md y tasks.md de una historia de usuario a partir de AGENTS.md
argument-hint: <hu> "<historia de usuario>"   (por ejemplo: hu-13 "Como técnico ... quiero ... para ...")
---
Historia: $ARGUMENTS

1. Lee AGENTS.md completo y el código de los módulos que la historia toca. No escribas código de producción ni pruebas.
2. Crea `specs/<hu>/spec.md` con: la historia (Como/quiero/para), los drivers de docs/architecture/drivers.md que
   aplica, una tabla de reglas que se reutilizan (con la función o constante exacta del código), el formato de la
   salida, 4 o más escenarios Gherkin en español (al menos uno de seguridad y uno de caso borde) con datos concretos
   y verificables, y una sección "Fuera de alcance".
3. Crea `specs/<hu>/plan.md`: módulo nuevo o modificado, qué se reutiliza, qué no se hace, contrato de import-linter
   que lo protege, dependencias (solo de calidad/dependencias_aprobadas.txt) y complejidad máxima B.
4. Crea `specs/<hu>/tasks.md` con 4 o más tareas pequeñas en tabla (Tarea | Qué | Hecho cuando). T1 siempre son las
   pruebas en rojo; cada tarea debe caber en un commit verificable.
5. Termina con una lista de "Dudas para el equipo": todo lo que decidiste sin que la historia lo dijera.
