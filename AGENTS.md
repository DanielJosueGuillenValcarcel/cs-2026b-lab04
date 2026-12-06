# AGENTS.md — AireMisti IoT (reglas para asistentes y agentes de código)

## Contexto
Monitoreo de calidad del aire de Arequipa con sensores IoT de PM10 y PM2.5 (caso N.º 3).
Monolito modular en Python 3.10+ (ADR-001). Código de producción en `src/`:
- `airemisti.ingesta`, `airemisti.alertas`, `airemisti.lecturas`, `airemisti.sensores`, `airemisti.compartido`:
  capas del Lab 08, vigiladas por `.importlinter` (FF-01 a FF-04).
- `airemisti.reportes`: reportes para el analista municipal (RF-05). `resumen.py` ya tiene `sin_duplicados`,
  `supera_umbral`, `promedio` y `resumen_diario`.
- `monitoreo`: patrones del Lab 07; `monitoreo.indices.ECA` es la norma peruana (PM10 100, PM2.5 50 µg/m³, 24 h).
- Regla física de una lectura: 0 ≤ PM2.5 ≤ PM10 ≤ 1000 µg/m³ (`airemisti.lecturas.dominio.PM_MAXIMO_FISICO`).
- Agentes y servidor MCP (Labs 10 y 11) en `agentes/`; no los modifiques en una historia de `src/`.

Cada historia tiene `specs/<hu>/spec.md`, `plan.md` y `tasks.md`: léelos antes de escribir código.

## Forma de trabajo
1. Una tarea de `tasks.md` a la vez. Primero la prueba (debe fallar), luego el código mínimo para que pase.
2. Reutiliza antes de crear: `sin_duplicados`, `resumen_diario`, `PM_MAXIMO_FISICO`, `ECA`. Ninguna regla de
   negocio (umbral 150, ECA, rango físico) se vuelve a escribir con números sueltos.
3. Funciones puras en `src/`: sin red, sin archivos, sin hora del sistema; quien llama decide dónde escribir.
4. Mensajes de error en español que digan cómo corregir la entrada.
5. Termina con un resumen: archivos cambiados, por qué, salida de las compuertas y dudas para el humano.

## Compuertas de calidad (todas deben pasar)
`python calidad/verificar.py <modulo> --pruebas <pruebas>`: dependencias aprobadas, pruebas, cobertura ≥ 85 %,
ruff, bandit, radon (máximo B) y secretos. La CI (`.github/workflows/calidad.yml`) corre `--todos`.
Pruebas completas: `python -m pytest -q tests --ignore=tests/test_fitness.py`.

## Prohibido
- Agregar importaciones que no estén en `calidad/dependencias_aprobadas.txt`.
- Modificar pruebas existentes para que pasen.
- `subprocess`, `shell=True`, `eval`, `exec`, `pickle` o rutas armadas con datos externos en `src/`.
- Claves, tokens o datos personales reales en código, pruebas o prompts: solo datos ficticios (sensores AQP-NN).
- Agregar en commits o PR líneas de coautoría o firmas de herramientas: la asistencia se registra por tarea en
  `docs/lab12/sesion-ia.md` (ADR-012).
