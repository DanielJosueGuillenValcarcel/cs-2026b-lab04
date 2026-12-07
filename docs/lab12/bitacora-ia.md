# Bitácora de uso de IA · Lab 12 (E7)

**Asistente:** Claude Code (modelo Claude) en modo agente, con `AGENTS.md` y los comandos del equipo. Cada pedido se
hizo en una sesión nueva. Detalle por tarea en [sesion-ia.md](sesion-ia.md) y revisión en [revision-pr.md](revision-pr.md).

| # | Etapa | Pedido | Lo que propuso | ¿Error? | Cómo se detectó | Decisión |
|---|---|---|---|---|---|---|
| 1 | E2 | Borrador de la spec de la HU-12 | 7 escenarios y 4 dudas bien planteadas (suficiencia de datos, `clasificar` falla con PM2.5 ausente) | No | Revisión del equipo | Corregida: se adoptaron sus dudas 1 y 2 como reglas del plan |
| 2 | E3 · T2 | `/implementar-tarea hu-12 T2` | Contaba cada reenvío de una lectura fuera de rango como una descartada más | **Sí: regla de negocio no reutilizada** (RF-02, `sin_duplicados`) | Revisión del código por el equipo antes del commit | Corregida: `sin_duplicados` antes de separar |
| 3 | E3 · T4 | `/implementar-tarea hu-12 T4` | Un sensor con todas sus lecturas fuera de rango desaparecía del boletín | **Sí: caso borde omitido** (el obligatorio de la historia) | El propio asistente lo avisó en sus dudas; el equipo lo confirmó con una prueba nueva en rojo | Corregida con prueba de regresión |
| 4 | E3 · T2 | Mensaje de error del código de sensor | Repetía la entrada no confiable en el mensaje (`'<script>alert(1)</scr'`) | **Sí: seguridad** | Revisión humana y revisión automática del PR (coincidieron) | Corregida: el mensaje ya no repite la entrada |
| 5 | E4 | Revisión automática del PR | Detectó que el PM2.5 se clasificaba con las horas de PM10 (salía EXCEDE con 1 hora de datos) | El error era del código de T3, que la IA había escrito y el equipo aceptado | La IA revisora lo reprodujo ejecutando el código; **la cobertura del 100 % no lo vio** | Corregida con `horas_con_dato` por canal |
| 6 | E5 | Prompt vago de una línea, sin contexto | Borrador que escribe y comprime archivos, publica `<script>` tal cual y da una falsa excedencia por una lectura de 1500 | **Sí: varios** (dependencias no aprobadas, inyección, caso borde, regla del ECA duplicada) | Pruebas de la spec y compuerta de dependencias; Bandit no detectó la inyección; la regla duplicada solo la vio la revisión | Rechazado: queda en `borrador_ia/` como evidencia |
| 7 | Reto B | `/nueva-historia hu-13 "…"` | spec, plan y 5 tareas de la lista de sensores que revisar, con 10 dudas | No; decidió por su cuenta un "corte" horario y un contrato FF-06 | Revisión del equipo de las "Dudas para el equipo" | Aceptada como borrador: las dudas se resuelven antes de implementar |

## Lo que aprendimos

- Con la spec y `AGENTS.md`, el asistente reutilizó las reglas del proyecto (`resumen_diario`, `ECA`,
  `PM_MAXIMO_FISICO`). Sin ellas, las reescribió con números sueltos (fila 6).
- Los errores que más costaron fueron de casos borde (filas 2, 3 y 5), justo lo que pedía la historia. Las pruebas
  escritas antes los hicieron visibles; la cobertura del 100 % no es prueba de corrección.
- Dos de los siete errores los encontró la propia IA (en sus dudas o como revisora). Pedirle siempre "dudas para el
  humano" valió la pena.
