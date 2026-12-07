"""Boletín diario de calidad del aire de Arequipa (HU-12, RF-05).

Funciones puras: quien llama decide dónde publicar el texto generado.
"""
from __future__ import annotations

import re
from datetime import date
from decimal import Decimal

from airemisti.lecturas.dominio import PM_MAXIMO_FISICO
from airemisti.reportes.resumen import Medicion, resumen_diario, sin_duplicados
from monitoreo.indices import ECA

CODIGO_SENSOR = re.compile(r"AQP-[0-9]{2}")
HORAS_MINIMAS = 18
ECA_PM10 = Decimal(str(ECA.pm10_limite))
ECA_PM25 = Decimal(str(ECA.pm25_limite))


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


def clasificar_eca(valor: Decimal | None, limite: Decimal, horas: int) -> str:
    """CUMPLE o EXCEDE solo con 18 horas o más de datos válidos; sin canal, "sin dato"."""
    if valor is None:
        return "sin dato"
    if horas < HORAS_MINIMAS:
        return "datos insuficientes"
    return "EXCEDE" if valor > limite else "CUMPLE"


def resumir(validas: list[Medicion], dia: date) -> dict[str, dict]:
    """Por sensor: el resumen diario más las horas con datos y la clasificación frente al ECA de 24 h."""
    horas_por_sensor: dict[str, set[int]] = {}
    for m in validas:
        if m.medido_en.date() == dia:
            horas_por_sensor.setdefault(m.sensor, set()).add(m.medido_en.hour)
    resumen = resumen_diario(validas, dia)
    for sensor, datos in resumen.items():
        horas = len(horas_por_sensor[sensor])
        datos["horas_con_datos"] = horas
        datos["eca_pm10"] = clasificar_eca(datos["pm10_promedio"], ECA_PM10, horas)
        datos["eca_pm25"] = clasificar_eca(datos["pm25_promedio"], ECA_PM25, horas)
    return resumen


def generar_boletin(mediciones: list[Medicion], dia: date) -> str:
    """Mínima para T3: valida, separa y resume las lecturas. El Markdown (T4) queda pendiente."""
    validas, _ = separar_lecturas(mediciones, dia)
    resumir(validas, dia)
    raise NotImplementedError("HU-12 T4: Markdown del boletín pendiente")
