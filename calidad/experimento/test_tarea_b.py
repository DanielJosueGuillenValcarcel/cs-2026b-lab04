from datetime import date, datetime
from decimal import Decimal

from airemisti.reportes.resumen import Medicion
from calidad.experimento.tarea_b import racha_en_alerta

DIA = date(2026, 12, 3)


def m(sensor, h, pm10, minuto=0, dia=DIA):
    return Medicion(sensor, datetime(dia.year, dia.month, dia.day, h, minuto), Decimal(pm10), None)


def test_racha_mas_larga():
    datos = [m("AQP-03", h, v) for h, v in [(1, "200"), (2, "160"), (4, "180"), (5, "190"), (6, "151")]]
    assert racha_en_alerta(datos, "AQP-03", DIA) == 3


def test_basta_una_medicion_en_alerta_en_la_hora():
    datos = [m("AQP-03", 9, "100"), m("AQP-03", 9, "170", 30), m("AQP-03", 10, "155")]
    assert racha_en_alerta(datos, "AQP-03", DIA) == 2


def test_umbral_exacto_no_es_alerta():
    assert racha_en_alerta([m("AQP-03", 9, "150")], "AQP-03", DIA) == 0


def test_ignora_otros_sensores_y_otros_dias():
    datos = [m("AQP-04", 1, "300"), m("AQP-03", 2, "300", dia=date(2026, 12, 2)), m("AQP-03", 3, "300")]
    assert racha_en_alerta(datos, "AQP-03", DIA) == 1
