# Reto opcional B: comando del equipo `/nueva-historia`

**Comando:** [`.claude/commands/nueva-historia.md`](../../.claude/commands/nueva-historia.md) (Claude Code) y
[`.github/prompts/nueva-historia.prompt.md`](../../.github/prompts/nueva-historia.prompt.md) (Copilot). Recibe la
historia y genera `spec.md`, `plan.md` y `tasks.md` siguiendo `AGENTS.md`, y termina con "Dudas para el equipo".

**Demostración con una segunda historia:**

```
/nueva-historia hu-13 "Como técnico de campo, quiero la lista diaria de sensores que no reportaron o reportaron poco,
para salir a revisarlos antes de que falten datos en el boletín"
```

Resultado en [`specs/hu-13/`](../../specs/hu-13/), sin editar por el equipo:

| Criterio del comando | Resultado |
|---|---|
| Historia y drivers | Sí: RF-01, RF-02, RF-05, RF-06, RF-07, fiabilidad y R-04 |
| Reglas que se reutilizan con su función exacta | Sí: `validar_codigo`, `separar_lecturas`, `horas_con_dato`, `HORAS_MINIMAS`, `Sensor.esta_habilitado`: reutiliza lo construido en la HU-12 |
| 4+ escenarios, uno de seguridad y uno de caso borde | 8 escenarios: 3 de caso borde y 2 de seguridad |
| Plan con contrato de import-linter y complejidad B | Sí: `airemisti/reportes/revision.py`, FF-05 existente y propone un FF-06 |
| 4+ tareas, T1 en rojo | 5 tareas |
| Dudas para el equipo | 10 dudas (por ejemplo, qué es "reportar poco" y si se lista un sensor en mantenimiento) |

**Evaluación del equipo:** el comando ahorra el armado de la spec y obliga a pensar en seguridad y casos borde desde
el inicio. La parte valiosa son las dudas: el asistente tomó decisiones que la historia no decía (una hora de
"corte", escapar el distrito con `html.escape` en lugar de rechazarlo). Antes de implementar la HU-13, el equipo debe
responder esas dudas y revisar la spec como se hizo con la HU-12.
