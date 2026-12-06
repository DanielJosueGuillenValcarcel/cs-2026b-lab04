# Sesión con el asistente · HU-12 (E3)

**Asistente:** Claude Code (modelo Claude), en modo agente, con `AGENTS.md`, `CLAUDE.md` y el comando del equipo
`/implementar-tarea` (`.claude/commands/implementar-tarea.md`; la versión para Copilot está en
`.github/prompts/implementar-tarea.prompt.md`). Cada tarea se pidió en una sesión nueva, sin la conversación anterior.
Las pruebas de T1 las escribió el equipo sin IA.

| # | Tarea | Prompt (resumen) | Respuesta del asistente (resumen) | Decisión del equipo y motivo |
|---|---|---|---|---|
| 1 | E2 · spec | "Escribe un borrador de specs/hu-12/spec.md para esta historia… mínimo 4 escenarios Gherkin, uno de seguridad, y 'Fuera de alcance'" | 7 escenarios, tabla de reglas que se reutilizan con la función exacta del código y 4 dudas (suficiencia de datos, `NormaCalidad.clasificar` falla con PM2.5 ausente, umbral frente a ECA, zona horaria) | **Corregida.** Se adoptó la regla de 18 de 24 horas (duda 1) y no usar `clasificar` (duda 2). Se quitó el escenario "fecha no indicada" (lo cubre el tipo `date`) y se fijó el formato Markdown de una fila por sensor. |
| 2 | T1 | Sin IA | — | El equipo escribió 13 pruebas de los 6 escenarios con la variable `MODULO`; fallaban porque el módulo no existía (rojo). |
| 3 | T2 | `/implementar-tarea hu-12 T2` | `validar_codigo` (AQP-NN), `en_rango_fisico` con `PM_MAXIMO_FISICO`, `separar_lecturas`; 4 de 12 pruebas en verde. Avisó que la prueba de rango físico lee la tabla de T4 | **Corregida.** Contaba cada reenvío fuera de rango como una descartada más: se reutilizó `sin_duplicados` (RF-02). El mensaje de error repetía la entrada completa: se acortó. Se ajustó el criterio de T2 en `tasks.md` (no la prueba). |
| 4 | T3 | `/implementar-tarea hu-12 T3` | `resumir` sobre `resumen_diario`, horas distintas con datos y `clasificar_eca` con límites tomados de `monitoreo.indices.ECA` | **Aceptada.** Reutiliza la regla en lugar de copiarla. Se confirmaron sus dudas: horas distintas (no lecturas) y un promedio igual al límite CUMPLE, como en `NormaCalidad`. |
| 5 | T4 | `/implementar-tarea hu-12 T4` + decisión: PM2.5 ausente se muestra "sin dato" | Markdown, línea final y día sin mediciones; registró el módulo en `calidad/modulos.txt`; 12/12 pruebas y 8/8 compuertas | **Corregida.** El propio asistente avisó que un sensor con todas sus lecturas fuera de rango desaparecía del boletín: justo el caso borde obligatorio. El equipo agregó la prueba `test_sensor_con_todas_sus_lecturas_descartadas_aparece` (roja) y corrigió el código. |

## Resultado de las compuertas después de cada tarea

| Después de | Pruebas HU-12 | Compuertas (`verificar.py`) |
|---|---|---|
| T1 | 0 / 13 (no existe el módulo) | — |
| T2 | 4 / 12 | Falla solo "Pruebas" |
| T3 | 4 / 12 | Falla solo "Pruebas"; cobertura 100 % |
| T4 + corrección | 13 / 13 | 7 / 7 |

La revisión del Pull Request (E4) agregó 7 pruebas más y sus correcciones: ver [revision-pr.md](revision-pr.md).
