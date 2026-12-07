"""Tarea T-B del experimento (E6). Implemente racha_en_alerta.

racha_en_alerta(mediciones, sensor, dia) -> int
  Devuelve la mayor cantidad de horas consecutivas del día en que el sensor tuvo al menos una medición con
  PM10 por encima del umbral de alerta (airemisti.compartido.parametros.UMBRAL_PM10, 150 µg/m³).
  Una hora sin mediciones o sin alerta corta la racha. Si nunca hubo alerta, devuelve 0.
  Las mediciones son airemisti.reportes.resumen.Medicion (sensor, medido_en, pm10, pm25).
"""
from datetime import date


def racha_en_alerta(mediciones, sensor: str, dia: date) -> int:
    raise NotImplementedError
