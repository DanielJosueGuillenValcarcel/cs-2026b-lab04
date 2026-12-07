# Mini experimento de productividad (E6)

Datos: [experimento.csv](experimento.csv), registrados con `calidad/cronometro.py` por cada integrante. Diseño cruzado:
cada integrante hizo una tarea con IA y la otra sin IA (T-A `hora_pico`, T-B `racha_en_alerta`, mismas pruebas y
compuertas). El código de cada intento está en [experimento/](experimento/).

| Integrante | Tarea | Modo | Minutos | Iteraciones con IA | Pruebas (1.er intento) | Compuertas (1.er intento) | Defectos en revisión | Comprende todo |
|---|---|---|---|---|---|---|---|---|
| daniel | T-A | sin-ia | 0.7 | 0 | 0/4 | 3/4 | 0 | sí |
| daniel | T-B | con-ia | 0.3 | 4 | 0/4 | 3/4 | 0 | sí |

## Resultados

| Modo | Tiempo medio (min) | Compuertas en el 1.er intento (media de 4) | Defectos encontrados en revisión |
|---|---|---|---|
| Con IA | 0.3 | 3.0 | 0 |
| Sin IA | 0.7 | 3.0 | 0 |

## Análisis

Con IA el equipo fue un 57 % más rápido en promedio. METR (Becker et al., 2025) midió que
desarrolladores con experiencia tardaron un 19 % más con IA en repositorios que conocían, aunque creían ir un 20 % más
rápido; DORA 2025 reporta que más del 80 % percibe más productividad, pero un 30 % confía poco en el código generado.
Nuestro resultado va en la dirección de la percepción de DORA:
en tareas pequeñas, aisladas y con pruebas ya escritas, el asistente ahorra el tiempo de escribir.
En comprensión, 1 de 1 tareas con IA se pudieron explicar línea por línea, y las
compuertas en el primer intento fueron 3.0/4 con IA frente a 3.0/4 sin IA.

**Limitaciones:** muestra de 2 tareas y 1 personas; las tareas no son idénticas; hay efecto de aprendizaje
(la segunda tarea se beneficia de la primera); el tiempo incluye leer el enunciado; no hay grupo de control ni
repeticiones. El resultado sirve para que el equipo decida su política (ADR-012), no para generalizar.
