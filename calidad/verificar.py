"""Compuertas de calidad para código escrito con (o sin) asistencia de IA (Lab 12).

Uso (desde la raíz del repositorio):
  python calidad/verificar.py MODULO --pruebas RUTA [RUTA ...]
  python calidad/verificar.py --todos             módulos y pruebas de calidad/modulos.txt (lo que corre la CI)

Devuelve código de salida 1 si alguna compuerta falla, para que la integración continua bloquee el Pull Request.
La variable de entorno MODULO se pasa a las pruebas: así las mismas pruebas se ejecutan contra un borrador
(por ejemplo borrador_ia.boletin_v0) y contra la versión final.
"""
import argparse
import ast
import importlib.util
import json
import os
import re
import shutil
import subprocess  # nosec B404 - solo ejecuta herramientas de calidad fijas, sin shell
import sys
import tempfile
import xml.etree.ElementTree as ET  # nosec B405 - lee el XML que genera pytest en este mismo proceso
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CALIDAD = RAIZ / "calidad"
COBERTURA_MINIMA = 85
COMPLEJIDAD_MAXIMA = 10                      # rango B de radon
SECRETOS = re.compile(r"(?i)(api[_-]?key|token|password|contraseña|secret)\s*[:=]\s*['\"][^'\"]{8,}['\"]"
                      r"|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}")


@dataclass
class Resultado:
    nombre: str
    pasa: bool
    detalle: str


def ejecutar(*cmd, env=None):
    return subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          env=dict(env or os.environ, PYTHONIOENCODING="utf-8"))  # nosec B603 - lista fija


def herramienta(nombre: str, modulo: str) -> list[str]:
    """El ejecutable si está en el PATH; si no (frecuente en Windows), el módulo con este mismo Python."""
    if shutil.which(nombre):
        return [nombre]
    if modulo == "importlinter":
        return [sys.executable, "-c", "import sys; from importlinter.cli import lint_imports_command as c; "
                "sys.argv = ['lint-imports'] + sys.argv[1:]; c()"]
    return [sys.executable, "-m", modulo]


def archivo_del_modulo(modulo: str) -> Path:
    for p in (str(RAIZ / "src"), str(RAIZ)):
        if p not in sys.path:
            sys.path.insert(0, p)
    spec = importlib.util.find_spec(modulo)
    if spec is None or not spec.origin:
        raise SystemExit(f"No se encontró el módulo {modulo}")
    return Path(spec.origin)


def aprobadas() -> set[str]:
    lineas = (CALIDAD / "dependencias_aprobadas.txt").read_text(encoding="utf-8").splitlines()
    return {x.split("#")[0].strip() for x in lineas if x.split("#")[0].strip()}


def importaciones(archivo: Path) -> set[str]:
    nombres = set()
    for nodo in ast.walk(ast.parse(archivo.read_text(encoding="utf-8"))):
        if isinstance(nodo, ast.Import):
            nombres |= {a.name.split(".")[0] for a in nodo.names}
        elif isinstance(nodo, ast.ImportFrom) and nodo.level == 0:
            nombres.add(nodo.module.split(".")[0])
    return nombres


def compuerta_dependencias(archivo, **_):
    usadas = importaciones(archivo)
    fuera = sorted(usadas - aprobadas())
    if fuera:
        return Resultado("Dependencias aprobadas", False, "no aprobadas: " + ", ".join(fuera))
    return Resultado("Dependencias aprobadas", True, f"{len(usadas)} importaciones aprobadas")


def correr_pruebas(modulo, pruebas, tmp):
    env = dict(os.environ, MODULO=modulo)
    r = ejecutar(sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *pruebas, f"--cov={modulo}",
                 f"--cov-report=json:{tmp}/cov.json", f"--junitxml={tmp}/junit.xml", env=env)
    if not Path(f"{tmp}/junit.xml").exists():
        raise SystemExit("pytest no pudo correr las pruebas. Instale las herramientas con:\n"
                         "  python -m pip install pytest pytest-cov ruff bandit radon import-linter\n\n"
                         "Salida de pytest:\n" + (r.stdout + r.stderr)[-1500:])
    raiz = ET.parse(f"{tmp}/junit.xml").getroot()  # nosec B314 - archivo propio
    suite = raiz if raiz.tag == "testsuite" else raiz.find("testsuite")
    total = int(suite.get("tests", 0))
    malas = int(suite.get("failures", 0)) + int(suite.get("errors", 0))
    try:
        cobertura = json.load(open(f"{tmp}/cov.json", encoding="utf-8"))["totals"]["percent_covered"]
    except (OSError, KeyError, ValueError):
        cobertura = 0.0
    return total - malas, malas, cobertura


def compuerta_pruebas(archivo, resultados_pruebas, **_):
    pasan, fallan, _ = resultados_pruebas
    return Resultado("Pruebas", fallan == 0 and pasan > 0, f"{pasan} pasan, {fallan} fallan")


def compuerta_cobertura(archivo, resultados_pruebas, **_):
    cob = resultados_pruebas[2]
    return Resultado("Cobertura", cob >= COBERTURA_MINIMA, f"{cob:.0f} % (mínimo {COBERTURA_MINIMA} %)")


def compuerta_ruff(archivo, **_):
    r = ejecutar(*herramienta("ruff", "ruff"), "check", "--output-format", "json", "--quiet", str(archivo))
    hallazgos = json.loads(r.stdout or "[]")
    codigos = ", ".join(sorted({h["code"] or "sintaxis" for h in hallazgos}))
    return Resultado("Ruff (estilo y errores)", not hallazgos, f"{len(hallazgos)} hallazgo(s) {codigos}".strip())


def compuerta_bandit(archivo, **_):
    r = ejecutar(*herramienta("bandit", "bandit"), "-q", "-f", "json", str(archivo))
    hallazgos = json.loads(r.stdout or "{}").get("results", [])
    if not hallazgos:
        return Resultado("Bandit (seguridad)", True, "sin hallazgos")
    detalle = ", ".join(f"{h['test_id']} ({h['issue_severity']})" for h in hallazgos)
    return Resultado("Bandit (seguridad)", False, detalle)


def compuerta_radon(archivo, **_):
    r = ejecutar(*herramienta("radon", "radon"), "cc", "-j", str(archivo))
    bloques = [b for bs in json.loads(r.stdout or "{}").values() if isinstance(bs, list) for b in bs]
    if not bloques:
        return Resultado("Radon (complejidad)", False, "no se pudo analizar")
    peor = max(bloques, key=lambda b: b["complexity"])
    ok = peor["complexity"] <= COMPLEJIDAD_MAXIMA
    return Resultado("Radon (complejidad)", ok, f"máximo {peor['rank']} (CC={peor['complexity']}, {peor['name']})")


def compuerta_secretos(archivo, **_):
    n = len(SECRETOS.findall(archivo.read_text(encoding="utf-8")))
    return Resultado("Secretos en el código", n == 0, f"{n} posible(s) secreto(s)")


def compuerta_arquitectura(archivo, **_):
    """E5 (compuerta nueva): contratos de import-linter del Lab 08, con FF-04 para el módulo de reportes."""
    r = ejecutar(*herramienta("lint-imports", "importlinter"), "--no-cache", env=dict(os.environ, PYTHONPATH=str(RAIZ / "src"), COLUMNS="300"))
    rotos = re.findall(r"^(.*) BROKEN$", r.stdout, re.M)
    sanos = re.findall(r"KEPT$", r.stdout, re.M)
    if r.returncode == 0:
        return Resultado("Arquitectura (import-linter)", True, f"{len(sanos)} contratos se cumplen")
    detalle = "; ".join(x.strip() for x in rotos) or (r.stdout + r.stderr).strip().splitlines()[-1]
    return Resultado("Arquitectura (import-linter)", False, "contrato roto: " + detalle)


COMPUERTAS = [compuerta_dependencias, compuerta_pruebas, compuerta_cobertura, compuerta_ruff, compuerta_bandit,
              compuerta_radon, compuerta_secretos, compuerta_arquitectura]


def verificar(modulo: str, pruebas: list[str]) -> list[Resultado]:
    archivo = archivo_del_modulo(modulo)
    with tempfile.TemporaryDirectory() as tmp:
        rp = correr_pruebas(modulo, pruebas, tmp)
    return [c(archivo, resultados_pruebas=rp) for c in COMPUERTAS]


def imprimir(modulo, resultados) -> bool:
    print(f"Compuertas de calidad · {modulo}")
    for r in resultados:
        print(f"  [{'PASA' if r.pasa else 'FALLA':5s}] {r.nombre:30s} {r.detalle}")
    aprobadas_n = sum(r.pasa for r in resultados)
    print(f"  Resultado: {aprobadas_n}/{len(resultados)} compuertas aprobadas\n")
    return aprobadas_n == len(resultados)


def leer_modulos():
    for linea in (CALIDAD / "modulos.txt").read_text(encoding="utf-8").splitlines():
        partes = linea.split("#")[0].split()
        if partes:
            yield partes[0], partes[1:]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modulo", nargs="?")
    ap.add_argument("--pruebas", nargs="+", default=[])
    ap.add_argument("--todos", action="store_true")
    ap.add_argument("--json", help="guarda los resultados en este archivo")
    a = ap.parse_args(argv)
    objetivos = list(leer_modulos()) if a.todos else [(a.modulo, a.pruebas)]
    if not objetivos or objetivos[0][0] is None:
        ap.error("indique un MÓDULO o --todos")
    ok, salida = True, {}
    for modulo, pruebas in objetivos:
        resultados = verificar(modulo, pruebas)
        ok &= imprimir(modulo, resultados)
        salida[modulo] = [r.__dict__ for r in resultados]
    if a.json:
        Path(a.json).write_text(json.dumps(salida, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
