from datetime import date, datetime
from decimal import Decimal

import pytest

from airemisti.reportes.resumen import Medicion
from calidad.experimento.tarea_a import hora_pico

DIA = date(2026, 12, 3)


def m(sensor, h, pm10, minuto=0, dia=DIA):
    return Medicion(sensor, datetime(dia.year, dia.month, dia.day, h, minuto), Decimal(pm10), None)


def test_hora_con_mayor_promedio():
    datos = [m("AQP-01", 8, "50"), m("AQP-01", 9, "120"), m("AQP-01", 9, "80", 30), m("AQP-01", 10, "90")]
    assert hora_pico(datos, "AQP-01", DIA) == (9, Decimal("100"))


def test_empate_gana_la_hora_mas_temprana():
    assert hora_pico([m("AQP-01", 14, "70"), m("AQP-01", 7, "70")], "AQP-01", DIA)[0] == 7


def test_ignora_otros_sensores_y_otros_dias():
    datos = [m("AQP-02", 5, "900"), m("AQP-01", 6, "999", dia=date(2026, 12, 2)), m("AQP-01", 20, "40")]
    assert hora_pico(datos, "AQP-01", DIA) == (20, Decimal("40"))


def test_sin_mediciones_lanza_error():
    with pytest.raises(ValueError):
        hora_pico([m("AQP-02", 5, "40")], "AQP-01", DIA)
