# ADR-012: Política de uso de IA en el desarrollo

- Estado: Aceptado
- Fecha: 2026-11-28
- Decisores: Daniel Josué Guillén Valcárcel y Brigitte Noelia Mengoa Valeriano

## Contexto
Desde el Lab 10 usamos asistentes de programación. En el Lab 12 construimos la HU-12 (boletín diario) con un
asistente en modo agente y medimos el efecto: el borrador de un prompt vago aprobó 4 de 8 compuertas y 0 de 20
pruebas, publicaba `<script>` tal cual y daba una falsa excedencia; la versión hecha con spec, TDD y revisión aprobó
8 de 8. La revisión del PR encontró un error bloqueante que la cobertura del 100 % no vio. Necesitamos reglas claras
de qué se delega, cómo se verifica y quién responde.

## Alternativas consideradas
1. **Prohibir la IA:** evita el riesgo, pero perdemos los borradores de spec, la revisión automática (que encontró 6
   defectos) y la velocidad en código repetitivo.
2. **Uso libre sin reglas ("vibe coding"):** rápido para prototipos desechables; en `src/` produce lo que vimos en
   `borrador_ia/`: dependencias no aprobadas, reglas duplicadas e inyección.
3. **Uso con especificación, pruebas antes, compuertas y revisión humana (elegida).**

## Decisión
- **Herramientas permitidas:** Claude Code (la que usamos en este laboratorio) y GitHub Copilot del plan educativo,
  siempre con `AGENTS.md` cargado (`CLAUDE.md` remite a él). Agentes en segundo plano solo sobre issues pequeños y
  bien especificados, y su PR pasa por las mismas reglas.
- **Se delega:** borradores de `spec.md`, `plan.md` y `tasks.md` (`/nueva-historia`); implementar una tarea cuyas
  pruebas ya existen (`/implementar-tarea`); revisión automática del PR; documentación y código repetitivo.
- **No se delega:** escribir o cambiar las pruebas de aceptación sin revisarlas línea por línea; aprobar
  dependencias; decisiones de arquitectura (ADR); credenciales MQTT y seguridad de la ingesta (ADR-003, ADR-008);
  fusionar.
- **Compuertas obligatorias:** `python calidad/verificar.py --todos` en la CI (dependencias aprobadas, pruebas,
  cobertura ≥ 85 %, ruff, bandit, radon máximo B, secretos e import-linter) más la revisión de otro integrante con
  `calidad/revision_pr.md`. Lo que el equipo no puede explicar, no se fusiona.
- **Cómo se indica la asistencia:** por tarea en `docs/<lab>/sesion-ia.md` (herramienta, prompt, resumen de la
  respuesta y decisión: aceptada, corregida o rechazada) y en la bitácora. Los commits nombran la tarea (`T2: …`) para
  enlazarlos con ese registro; no llevan líneas de coautoría ni firmas de herramientas.
- **Datos, secretos y licencias:** solo datos ficticios (sensores AQP-NN, distritos de ejemplo); ninguna clave, token
  ni dato personal en código, pruebas, prompts o historial; no se pega código de terceros sin licencia compatible;
  al aprobar una dependencia se revisa que exista en PyPI, quién la mantiene y su licencia.
- **Responsabilidad:** quien aprueba y fusiona el PR responde por el código, lo haya escrito una persona o la IA.

## Consecuencias
- Positivas: cada historia deja spec, pruebas y registro de la sesión; la CI bloquea dependencias inventadas,
  vulnerabilidades conocidas y violaciones de arquitectura; la revisión automática suma hallazgos que la humana no vio.
- Negativas: más pasos por historia (spec, plan, tareas, registro); las compuertas no ven reglas duplicadas ni
  problemas de uso real, así que la revisión humana sigue siendo obligatoria; el registro por tarea depende de la
  disciplina del equipo.
- Se revisa al final del semestre con los datos del experimento (`docs/lab12/experimento.md`).
