"""Enunciados y archivos iniciales de las dos tareas del mini experimento (E6)."""

TAREA_A = '''"""Tarea T-A del experimento (E6). Implemente hora_pico.

hora_pico(mediciones, sensor, dia) -> tuple[int, Decimal]
  Entre las mediciones del sensor en ese día, devuelve la hora (0 a 23) cuyo PM10 promedio es el más alto,
  junto con ese promedio. Si hay empate, gana la hora más temprana.
  Si el sensor no tiene mediciones ese día, lanza ValueError con un mensaje en español.
  Las mediciones son airemisti.reportes.resumen.Medicion (sensor, medido_en, pm10, pm25).
"""
from datetime import date
from decimal import Decimal


def hora_pico(mediciones, sensor: str, dia: date) -> tuple[int, Decimal]:
    raise NotImplementedError
'''

TAREA_B = '''"""Tarea T-B del experimento (E6). Implemente racha_en_alerta.

racha_en_alerta(mediciones, sensor, dia) -> int
  Devuelve la mayor cantidad de horas consecutivas del día en que el sensor tuvo al menos una medición con
  PM10 por encima del umbral de alerta (airemisti.compartido.parametros.UMBRAL_PM10, 150 µg/m³).
  Una hora sin mediciones o sin alerta corta la racha. Si nunca hubo alerta, devuelve 0.
  Las mediciones son airemisti.reportes.resumen.Medicion (sensor, medido_en, pm10, pm25).
"""
from datetime import date


def racha_en_alerta(mediciones, sensor: str, dia: date) -> int:
    raise NotImplementedError
'''

TAREAS = {"T-A": ("tarea_a.py", "test_tarea_a.py", TAREA_A), "T-B": ("tarea_b.py", "test_tarea_b.py", TAREA_B)}
