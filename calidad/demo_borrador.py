"""Muestra qué publicaría el borrador v1 con tres casos de la spec (E5). Uso: python calidad/demo_borrador.py"""
import sys
import tempfile
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ / "src"), str(RAIZ)]
from airemisti.reportes.boletin import generar_boletin as final  # noqa: E402
from airemisti.reportes.resumen import Medicion  # noqa: E402
from borrador_ia.boletin_v1 import generar_boletin as borrador  # noqa: E402

D = date(2026, 12, 3)
MEDICIONES = ([Medicion("AQP-04", datetime(2026, 12, 3, h), Decimal("60"), Decimal("30")) for h in range(24)]
              + [Medicion("AQP-04", datetime(2026, 12, 3, 5, 30), Decimal("1500"), Decimal("40"))]
              + [Medicion("AQP-05", datetime(2026, 12, 3, h), Decimal("300"), Decimal("30")) for h in range(12)])
INTRUSA = Medicion("<script>alert(1)</script>", datetime(2026, 12, 3, 8), Decimal("40"), Decimal("20"))

with tempfile.TemporaryDirectory() as tmp:
    print("== Borrador v1 (AQP-04 con una lectura de 1500, AQP-05 con 12 horas y un código con <script>) ==")
    print(borrador(MEDICIONES + [INTRUSA], D, carpeta_salida=tmp)[0])
print("== Versión final con las mismas mediciones, sin el código intruso ==")
print(final(MEDICIONES, D))
print("\n== Versión final con el código intruso ==")
try:
    final(MEDICIONES + [INTRUSA], D)
except ValueError as e:
    print("ValueError:", e)
