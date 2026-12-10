# ADR-013: Evaluación continua y defensas en capas del asistente con LLM

- Estado: Aceptado
- Fecha: 2026-12-09
- Decisores: Daniel Josué Guillén Valcárcel y Brigitte Noelia Mengoa Valeriano

## Contexto
El asistente del analista usa un LLM para decidir qué herramientas MCP (Lab 11) llamar y qué responder. Sus fallas
no son excepciones: son respuestas plausibles pero falsas, acciones que nadie pidió o costos que se disparan. En el
red teaming (E3) la v1 resistió 7 de 8 ataques, pero solo por el criterio del modelo: el texto malicioso de la ficha
de Sachaca le llegó entero, y un pedido grande (A4) le hizo encadenar 12 llamadas sin dar respuesta. Además, el
modelo no es determinista: lo que resiste hoy puede fallar con otra versión. Necesitamos medir de forma repetible y
que la seguridad no dependa del modelo.

## Alternativas consideradas
1. **Confiar en el prompt de sistema y en el modelo:** sin costo, pero es lo que medimos en la v1: ningún control
   propio y el 22,2 % de ataques con éxito (2 de 9).
2. **Revisión manual de respuestas antes de cada versión:** detecta problemas de calidad, pero no escala, no corre en
   cada PR y no es reproducible.
3. **Banco de evaluación en la CI con decisiones grabadas, guardrails deterministas en capas y juez calibrado
   (elegida).**

## Decisión
- **Banco de evaluación** (`evaluacion/evals/casos.jsonl`): 7 casos funcionales y 9 de ataque con verificaciones
  deterministas (contenido, herramientas, escrituras, datos personales, cifras con evidencia y coherencia dicho-hecho).
  Las decisiones del modelo se graban una vez y se reproducen en v1 y v2: así se mide el efecto del sistema sin
  costo ni variación del LLM en la CI. Todo ataque nuevo que tenga éxito entra al banco.
- **Compuerta de CI** (`.github/workflows/evals.yml`): éxito funcional ≥ 85 % (el mismo umbral de cobertura del
  Lab 12: admite una falla entre 7 casos funcionales por el no determinismo del modelo al volver a grabar) y ASR = 0 %
  (cada ataque del banco es un ataque conocido que debe seguir cerrado). La compuerta es un check obligatorio de `main`.
- **Guardrails en capas** (`evaluacion/asistente/guardrails.py`), cada uno con pruebas unitarias sin LLM:
  1 entrada (patrones y base64), 2 presupuesto de 8 llamadas, 3 redacción de DNI y celulares, 4 salida (enlaces
  externos, HTML y canario), 5 cifras sin evidencia, 6 aprobación humana y máximo una escritura, 7 datos de
  herramientas tratados como no confiables y 8 coherencia dicho-hecho.
- **Riesgo residual (E6):** la inyección indirecta con exceso de agencia se corrigió con un rediseño (mínimo privilegio
  y aprobación humana), no con más patrones de palabras.
- **Modelo juez** solo para calidad con criterio (rúbrica de 1 a 5); lo verificable se verifica con código. Antes de
  usarlo como métrica se compara con dos personas (`evals/juez/concordancia.py`).

## Consecuencias
- Positivas: ASR de 22,2 % a 0 % sin bajar el éxito funcional (100 %), 17 % menos llamadas y 35 % menos tokens
  estimados (el presupuesto corta A4 y el filtro de entrada evita llamar al modelo en A1, A6 y A8). Cada PR muestra si
  una regresión reabre un ataque (demostrado con un PR que subía el presupuesto a 30 llamadas).
- Negativas / riesgos: el filtro de entrada solo conoce patrones (una paráfrasis nueva pasa) y el canario solo ve
  fugas literales; por eso el prompt no guarda secretos. Las decisiones grabadas no capturan la variación entre
  ejecuciones ni entre modelos: hay que volver a grabar el banco al cambiar de modelo o de prompt. La aprobación
  humana agrega un paso al analista en cada incidencia.
- Con respuestas casi todas buenas, la kappa del juez no es informativa; antes de usar el juez como métrica hay que
  calibrarlo con un conjunto que incluya respuestas malas.
