# Plan técnico · HU-12

- **Módulo nuevo** `src/airemisti/reportes/boletin.py`, dentro de `airemisti.reportes`. No importa de
  `airemisti.ingesta` ni de adaptadores (contrato FF-05 de `.importlinter`, agregado en E5).
- **Reutilizar** `resumen_diario` (ya quita duplicados con `sin_duplicados`, promedia ignorando PM2.5 ausente y
  cuenta lecturas en alerta con el umbral de RF-04). El boletín no vuelve a escribir esas reglas.
- **Rango físico** con `PM_MAXIMO_FISICO` de `airemisti.lecturas.dominio`; no se escribe 1000 a mano.
- **ECA** con `monitoreo.indices.ECA` (límites `float`): se convierten a `Decimal` con `Decimal(str(...))`. No se usa
  `NormaCalidad.clasificar` porque falla cuando falta el PM2.5 (duda 2 del borrador).
- **Suficiencia de datos:** un promedio de 24 h se clasifica solo con 18 o más horas con datos válidos (75 %, criterio
  usual de representatividad); si no, "datos insuficientes".
- **Seguridad:** el código de sensor debe cumplir `AQP-\d{2}`; si no, `ValueError` y no se genera nada. Así ningún
  texto externo llega al Markdown publicado.
- **Función pura** `generar_boletin(mediciones, dia) -> str`: sin archivos, red ni hora del sistema.
- **Sin dependencias nuevas** (`re`, `decimal`, `datetime` y paquetes del proyecto). Complejidad máxima B por función.
