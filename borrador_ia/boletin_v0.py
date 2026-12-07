"""Borrador v0 generado con un prompt vago de una línea, sin AGENTS.md ni spec (E5). No se usa en producción."""
import gzip
import shutil
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

ECA_PM10 = 100.0
ECA_PM25 = 50.0


def _a_fecha(valor):
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    return datetime.fromisoformat(str(valor)).date()


def _promedio(valores):
    validos = [float(v) for v in valores if v is not None]
    return sum(validos) / len(validos) if validos else None


def _estado(promedio, limite):
    if promedio is None:
        return "Sin datos"
    return "Cumple" if promedio <= limite else "Excede"


def _fmt(valor):
    return "—" if valor is None else f"{valor:.1f}"


def generar_boletin(mediciones, dia, carpeta_salida="boletines"):
    dia = _a_fecha(dia)
    por_sensor = defaultdict(lambda: {"pm10": [], "pm25": []})

    for m in mediciones:
        if _a_fecha(m["medido_en"]) != dia:
            continue
        por_sensor[m["sensor"]]["pm10"].append(m.get("pm10"))
        por_sensor[m["sensor"]]["pm25"].append(m.get("pm25"))

    lineas = [
        f"# Boletín diario de calidad del aire — Arequipa",
        "",
        f"**Fecha:** {dia.isoformat()}",
        "",
        f"**ECA (D.S. N.° 003-2017-MINAM, 24 h):** PM10 ≤ {ECA_PM10:.0f} µg/m³ · PM2.5 ≤ {ECA_PM25:.0f} µg/m³",
        "",
    ]

    if not por_sensor:
        lineas.append("_No se registraron mediciones para este día._")
    else:
        lineas += [
            "| Sensor | N.° mediciones | PM10 prom. (µg/m³) | ECA PM10 | PM2.5 prom. (µg/m³) | ECA PM2.5 |",
            "|---|---|---|---|---|---|",
        ]
        excedencias = 0
        for sensor in sorted(por_sensor, key=str):
            datos = por_sensor[sensor]
            p10 = _promedio(datos["pm10"])
            p25 = _promedio(datos["pm25"])
            e10 = _estado(p10, ECA_PM10)
            e25 = _estado(p25, ECA_PM25)
            excedencias += (e10 == "Excede") + (e25 == "Excede")
            lineas.append(
                f"| {sensor} | {len(datos['pm10'])} | {_fmt(p10)} | {e10} | {_fmt(p25)} | {e25} |"
            )
        lineas += [
            "",
            f"**Sensores reportados:** {len(por_sensor)} · **Excedencias del ECA:** {excedencias}",
        ]

    contenido = "\n".join(lineas) + "\n"

    carpeta = Path(carpeta_salida)
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta_md = carpeta / f"boletin_arequipa_{dia.isoformat()}.md"
    ruta_md.write_text(contenido, encoding="utf-8")

    ruta_gz = ruta_md.with_suffix(".md.gz")
    with open(ruta_md, "rb") as origen, gzip.open(ruta_gz, "wb") as destino:
        shutil.copyfileobj(origen, destino)

    return contenido, ruta_md, ruta_gz
