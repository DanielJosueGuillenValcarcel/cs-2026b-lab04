"""Boletín diario de calidad del aire de Arequipa (HU-12, RF-05).

Funciones puras: quien llama decide dónde publicar el texto generado.
"""
from __future__ import annotations

import re
from datetime import date
from decimal import Decimal

from airemisti.lecturas.dominio import PM_MAXIMO_FISICO
from airemisti.reportes.resumen import Medicion, sin_duplicados

CODIGO_SENSOR = re.compile(r"AQP-[0-9]{2}")


def validar_codigo(sensor: object) -> str:
    """Seguridad: solo códigos AQP-NN llegan al boletín publicado en la web."""
    if not isinstance(sensor, str) or not CODIGO_SENSOR.fullmatch(sensor):
        raise ValueError(
            f"Código de sensor no válido: {str(sensor)[:20]!r}. Use el formato AQP-NN "
            "(AQP, guion y dos dígitos, por ejemplo AQP-01) y vuelva a generar el boletín."
        )
    return sensor


def en_rango_fisico(m: Medicion) -> bool:
    """0 ≤ PM2.5 ≤ PM10 ≤ máximo físico; sin canal de PM2.5 se valida solo el PM10."""
    if m.pm25 is None:
        return Decimal(0) <= m.pm10 <= PM_MAXIMO_FISICO
    return Decimal(0) <= m.pm25 <= m.pm10 <= PM_MAXIMO_FISICO


def separar_lecturas(mediciones: list[Medicion], dia: date) -> tuple[list[Medicion], dict[str, int]]:
    """Valida todos los códigos de sensor y separa las lecturas del día válidas de las fuera de rango físico.

    Devuelve las lecturas válidas del día y, por sensor, cuántas se descartaron.
    """
    for m in mediciones:
        validar_codigo(m.sensor)
    validas: list[Medicion] = []
    descartadas: dict[str, int] = {}
    for m in sin_duplicados(mediciones):          # un reenvío fuera de rango se descarta una sola vez (RF-02)
        if m.medido_en.date() != dia:
            continue
        if en_rango_fisico(m):
            validas.append(m)
        else:
            descartadas[m.sensor] = descartadas.get(m.sensor, 0) + 1
    return validas, descartadas


def generar_boletin(mediciones: list[Medicion], dia: date) -> str:
    """Mínima para T2: valida y separa las lecturas. El resumen (T3) y el Markdown (T4) quedan pendientes."""
    separar_lecturas(mediciones, dia)
    raise NotImplementedError("HU-12 T3 y T4: resumen y Markdown del boletín pendientes")
