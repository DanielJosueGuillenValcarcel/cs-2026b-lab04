"""Boletín diario de calidad del aire de Arequipa (HU-12, RF-05).

Funciones puras: quien llama decide dónde publicar el texto generado.
"""
from __future__ import annotations

import re
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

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
        raise ValueError(                       # no repite la entrada: podría mostrarse en la web (revisión del PR)
            "Hay una medición del día con un código de sensor no válido. Use el formato AQP-NN "
            "(AQP, guion y dos dígitos, por ejemplo AQP-01) y vuelva a generar el boletín."
        )
    return sensor


def en_rango_fisico(m: Medicion) -> bool:
    """0 ≤ PM2.5 ≤ PM10 ≤ máximo físico; sin canal de PM2.5 se valida solo el PM10. NaN o infinito: fuera."""
    if not all(v.is_finite() for v in (m.pm10, m.pm25) if v is not None):
        return False
    if m.pm25 is None:
        return Decimal(0) <= m.pm10 <= PM_MAXIMO_FISICO
    return Decimal(0) <= m.pm25 <= m.pm10 <= PM_MAXIMO_FISICO


def separar_lecturas(mediciones: list[Medicion], dia: date) -> tuple[list[Medicion], dict[str, int]]:
    """Valida los códigos de sensor del día y separa las lecturas válidas de las fuera de rango físico.

    Devuelve las lecturas válidas del día y, por sensor, cuántas se descartaron.
    """
    del_dia = [m for m in mediciones if m.medido_en.date() == dia]
    for m in del_dia:
        validar_codigo(m.sensor)
    validas: list[Medicion] = []
    descartadas: dict[str, int] = {}
    for m in sin_duplicados(del_dia):             # un reenvío fuera de rango se descarta una sola vez (RF-02)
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


def redondear(valor: Decimal | None) -> Decimal | None:
    """Se redondea una sola vez: se clasifica el mismo valor que se publica (revisión del PR)."""
    return None if valor is None else valor.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def horas_con_dato(validas: list[Medicion], canal: str) -> dict[str, int]:
    """Horas distintas del día con un valor del canal (pm10 o pm25) por sensor."""
    horas: dict[str, set[int]] = {}
    for m in validas:
        if getattr(m, canal) is not None:
            horas.setdefault(m.sensor, set()).add(m.medido_en.hour)
    return {sensor: len(h) for sensor, h in horas.items()}


def resumir(validas: list[Medicion], dia: date) -> dict[str, dict]:
    """Por sensor: el resumen diario más las horas con datos y la clasificación frente al ECA de 24 h."""
    horas_pm10, horas_pm25 = horas_con_dato(validas, "pm10"), horas_con_dato(validas, "pm25")
    resumen = resumen_diario(validas, dia)
    for sensor, datos in resumen.items():
        datos["pm10_promedio"] = redondear(datos["pm10_promedio"])
        datos["pm25_promedio"] = redondear(datos["pm25_promedio"])
        datos["horas_con_datos"] = horas_pm10[sensor]
        datos["eca_pm10"] = clasificar_eca(datos["pm10_promedio"], ECA_PM10, horas_pm10[sensor])
        datos["eca_pm25"] = clasificar_eca(datos["pm25_promedio"], ECA_PM25, horas_pm25.get(sensor, 0))
    return resumen


SIN_LECTURAS_VALIDAS = {"lecturas": 0, "pm10_promedio": None, "pm25_promedio": None, "lecturas_en_alerta": 0,
                        "horas_con_datos": 0, "eca_pm10": "sin dato", "eca_pm25": "sin dato"}


ENCABEZADO = (
    "| Sensor | Horas con datos | PM10 24 h (µg/m³) | ECA PM10 | PM2.5 24 h (µg/m³) | ECA PM2.5 "
    "| Lecturas en alerta | Descartadas |\n"
    "|---|---|---|---|---|---|---|---|"
)


def formatear_valor(valor: Decimal | None) -> str:
    """Promedio con 2 decimales; si falta (sin canal de PM2.5), "sin dato" y nunca 0."""
    return "sin dato" if valor is None else f"{valor:.2f}"


def fila_sensor(sensor: str, datos: dict, descartadas: int) -> str:
    celdas = [
        sensor,
        f"{datos['horas_con_datos']}/24",
        formatear_valor(datos["pm10_promedio"]),
        datos["eca_pm10"],
        formatear_valor(datos["pm25_promedio"]),
        datos["eca_pm25"],
        str(datos["lecturas_en_alerta"]),
        str(descartadas),
    ]
    return "| " + " | ".join(celdas) + " |"


def generar_boletin(mediciones: list[Medicion], dia: date) -> str:
    """Boletín diario en Markdown, listo para que quien llama lo publique."""
    validas, descartadas = separar_lecturas(mediciones, dia)
    resumen = resumir(validas, dia)
    for sensor in descartadas.keys() - resumen.keys():  # todas sus lecturas fuera de rango: igual se informa
        resumen[sensor] = dict(SIN_LECTURAS_VALIDAS)
    resumen = dict(sorted(resumen.items()))
    titulo = f"# Boletín de calidad del aire — Arequipa, {dia.isoformat()}"
    if not resumen:
        return f"{titulo}\n\nNo hay mediciones para el {dia.isoformat()}."
    filas = [fila_sensor(s, d, descartadas.get(s, 0)) for s, d in resumen.items()]
    return "\n".join([titulo, "", ENCABEZADO, *filas, "", *lineas_finales(resumen)])


def lineas_finales(resumen: dict[str, dict]) -> list[str]:
    """Sensores con datos insuficientes (si hay) y sensores que exceden el ECA de PM10."""
    insuficientes = [s for s, d in resumen.items() if d["eca_pm10"] == "datos insuficientes"]
    exceden = [s for s, d in resumen.items() if d["eca_pm10"] == "EXCEDE"]
    lineas = [f"Sensores con datos insuficientes: {', '.join(insuficientes)}."] if insuficientes else []
    return lineas + [f"Sensores que exceden el ECA de PM10: {', '.join(exceden) or 'ninguno'}."]
