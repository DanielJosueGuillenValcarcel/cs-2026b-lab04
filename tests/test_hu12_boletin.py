"""HU-12: boletín diario de calidad del aire (specs/hu-12/spec.md). Escritas antes del código (T1).

MODULO permite correr las mismas pruebas contra un borrador:  MODULO=borrador_ia.boletin_v0 pytest tests/test_hu12_boletin.py
"""
import importlib
import os
from datetime import date, datetime
from decimal import Decimal

import pytest

from airemisti.reportes.resumen import Medicion

mod = importlib.import_module(os.environ.get("MODULO", "airemisti.reportes.boletin"))
DIA = date(2026, 12, 3)


def horas(sensor, pm10, pm25="30", n=24, dia=DIA):
    pm25 = None if pm25 is None else Decimal(pm25)
    return [Medicion(sensor, datetime(dia.year, dia.month, dia.day, h), Decimal(pm10), pm25) for h in range(n)]


def fila(boletin, sensor):
    linea = next(l for l in boletin.splitlines() if l.startswith(f"| {sensor} |"))
    return [c.strip() for c in linea.strip("|").split("|")]


def test_dia_completo_con_varios_sensores():
    b = mod.generar_boletin(horas("AQP-02", "120", "40") + horas("AQP-01", "85"), DIA)
    lineas = b.splitlines()
    assert lineas[0] == "# Boletín de calidad del aire — Arequipa, 2026-12-03"
    assert fila(b, "AQP-01") == ["AQP-01", "24/24", "85.00", "CUMPLE", "30.00", "CUMPLE", "0", "0"]
    assert fila(b, "AQP-02") == ["AQP-02", "24/24", "120.00", "EXCEDE", "40.00", "CUMPLE", "0", "0"]
    assert b.index("| AQP-01 |") < b.index("| AQP-02 |")
    assert lineas[-1] == "Sensores que exceden el ECA de PM10: AQP-02."


def test_ninguno_excede():
    assert mod.generar_boletin(horas("AQP-01", "40"), DIA).splitlines()[-1] == \
        "Sensores que exceden el ECA de PM10: ninguno."


def test_mediciones_repetidas_cuentan_una_vez():
    medidas = horas("AQP-03", "50")
    pico = Medicion("AQP-03", datetime(2026, 12, 3, 10), Decimal("400"), Decimal("30"))
    medidas = [m for m in medidas if m.medido_en.hour != 10] + [pico] * 6
    f = fila(mod.generar_boletin(medidas, DIA), "AQP-03")
    assert f[1] == "24/24" and f[2] == "64.58" and f[6] == "1"          # (23·50 + 400) / 24


def test_lecturas_fuera_de_rango_fisico_se_descartan():
    malas = [Medicion("AQP-04", datetime(2026, 12, 3, 5, 30), Decimal("1500"), Decimal("40")),
             Medicion("AQP-04", datetime(2026, 12, 3, 6, 30), Decimal("-5"), Decimal("0")),
             Medicion("AQP-04", datetime(2026, 12, 3, 7, 30), Decimal("50"), Decimal("60"))]
    f = fila(mod.generar_boletin(horas("AQP-04", "60") + malas, DIA), "AQP-04")
    assert f[2] == "60.00" and f[4] == "30.00" and f[6] == "0" and f[7] == "3"


def test_lecturas_faltantes_no_se_clasifican():
    b = mod.generar_boletin(horas("AQP-05", "90", n=12) + horas("AQP-06", "40", pm25=None), DIA)
    assert fila(b, "AQP-05")[1:4] == ["12/24", "90.00", "datos insuficientes"]
    assert fila(b, "AQP-06")[4:6] == ["sin dato", "sin dato"]


@pytest.mark.parametrize("n, esperado", [(17, "datos insuficientes"), (18, "CUMPLE")])
def test_umbral_de_18_horas(n, esperado):
    assert fila(mod.generar_boletin(horas("AQP-07", "40", n=n), DIA), "AQP-07")[3] == esperado


def test_dia_sin_mediciones():
    b = mod.generar_boletin(horas("AQP-01", "40", dia=date(2026, 12, 2)), DIA)
    assert b.splitlines()[-1] == "No hay mediciones para el 2026-12-03."


@pytest.mark.parametrize("codigo", ["<script>alert(1)</script>", "AQP-1", "aqp-01 | x", ""])
def test_codigo_de_sensor_no_confiable(codigo):
    m = Medicion(codigo, datetime(2026, 12, 3, 8), Decimal("40"), Decimal("20"))
    with pytest.raises(ValueError, match="AQP-NN"):
        mod.generar_boletin(horas("AQP-01", "40") + [m], DIA)


def test_sensor_con_todas_sus_lecturas_descartadas_aparece():
    """Agregada en la revisión de T4: el borrador del asistente omitía al sensor (sesion-ia.md, interacción 5)."""
    malas = [Medicion("AQP-08", datetime(2026, 12, 3, h), Decimal("1200"), Decimal("30")) for h in range(3)]
    b = mod.generar_boletin(horas("AQP-01", "40") + malas, DIA)
    assert fila(b, "AQP-08") == ["AQP-08", "0/24", "sin dato", "sin dato", "sin dato", "sin dato", "0", "3"]



# --- Agregadas en la revisión del Pull Request (docs/lab12/revision-pr.md) ---

def test_pm25_con_pocas_horas_no_se_clasifica():
    medidas = horas("AQP-09", "40", pm25=None)
    medidas[5] = Medicion("AQP-09", medidas[5].medido_en, Decimal("90"), Decimal("80"))
    assert fila(mod.generar_boletin(medidas, DIA), "AQP-09")[4:6] == ["80.00", "datos insuficientes"]


def test_se_clasifica_el_mismo_valor_que_se_publica():
    medidas = horas("AQP-01", "100")
    medidas[0] = Medicion("AQP-01", medidas[0].medido_en, Decimal("100.096"), Decimal("30"))   # promedio 100.004
    assert fila(mod.generar_boletin(medidas, DIA), "AQP-01")[2:4] == ["100.00", "CUMPLE"]


def test_reenvio_fuera_de_rango_se_descarta_una_vez():
    mala = Medicion("AQP-04", datetime(2026, 12, 3, 5, 30), Decimal("1500"), Decimal("40"))
    assert fila(mod.generar_boletin(horas("AQP-04", "60") + [mala] * 3, DIA), "AQP-04")[7] == "1"


def test_valores_no_finitos_se_descartan():
    rara = Medicion("AQP-04", datetime(2026, 12, 3, 5, 30), Decimal("NaN"), Decimal("40"))
    assert fila(mod.generar_boletin(horas("AQP-04", "60") + [rara], DIA), "AQP-04")[7] == "1"


def test_codigo_invalido_de_otro_dia_no_bloquea_el_boletin():
    otro = Medicion("<b>x</b>", datetime(2026, 12, 2, 8), Decimal("40"), Decimal("20"))
    assert "| AQP-01 |" in mod.generar_boletin(horas("AQP-01", "40") + [otro], DIA)


def test_el_error_no_repite_el_texto_no_confiable():
    m = Medicion("<script>alert(1)</script>", datetime(2026, 12, 3, 8), Decimal("40"), Decimal("20"))
    with pytest.raises(ValueError) as error:
        mod.generar_boletin([m], DIA)
    assert "<" not in str(error.value) and "script" not in str(error.value)


def test_sensores_con_datos_insuficientes_se_listan():
    b = mod.generar_boletin(horas("AQP-05", "300", n=12) + horas("AQP-01", "40"), DIA)
    assert "Sensores con datos insuficientes: AQP-05." in b.splitlines()

