"""Tarea T-A del experimento (E6). Implemente hora_pico.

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
