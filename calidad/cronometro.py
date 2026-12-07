"""Mini experimento de productividad (E6): mide cada tarea y registra la fila en docs/lab12/experimento.csv.

Uso (desde la raíz; cada integrante en su PC y en su rama):
  python calidad/cronometro.py iniciar T-A daniel sin-ia      deja el archivo de la tarea en blanco y arranca el reloj
  python calidad/cronometro.py terminar T-A                   corre pruebas y compuertas (primer intento) y pregunta 3 datos
  python calidad/cronometro.py informe                        escribe docs/lab12/experimento.md con la tabla y el análisis

Cada medición queda en docs/lab12/experimento/<integrante>-<tarea>-<modo>.json, con el código del intento al lado.
"informe" junta todas en experimento.csv: nadie edita el CSV a mano.
"""
import argparse
import csv
import json
import shutil
import subprocess  # nosec B404 - ejecuta pytest y herramientas de calidad con listas fijas
import sys
import tempfile
import xml.etree.ElementTree as ET  # nosec B405
from datetime import datetime
from pathlib import Path
from statistics import mean

RAIZ = Path(__file__).resolve().parents[1]
EXP = RAIZ / "calidad" / "experimento"
ESTADO = EXP / ".en_curso.json"
CSV = RAIZ / "docs" / "lab12" / "experimento.csv"
EVIDENCIA = RAIZ / "docs" / "lab12" / "experimento"
COLUMNAS = ["integrante", "tarea", "modo", "minutos", "iteraciones_ia", "pruebas_primer_intento",
            "compuertas_primer_intento", "defectos_en_revision", "comprende_todo"]
sys.path.insert(0, str(RAIZ))
from calidad.experimento.plantillas import TAREAS  # noqa: E402
from calidad.verificar import herramienta  # noqa: E402


def correr(*cmd):
    return subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace")  # nosec B603


def iniciar(tarea, integrante, modo):
    archivo, _, plantilla = TAREAS[tarea]
    (EXP / archivo).write_text(plantilla, encoding="utf-8")
    ESTADO.write_text(json.dumps({"tarea": tarea, "integrante": integrante.lower(), "modo": modo,
                                  "inicio": datetime.now().isoformat()}), encoding="utf-8")
    print(f"{integrante}: {tarea} {modo}. Reloj en marcha desde {datetime.now():%H:%M:%S}.")
    print(f"Implemente la función en calidad/experimento/{archivo} (el enunciado está arriba del archivo).")
    print("Puede correr sus pruebas con:  python -m pytest -q calidad/experimento/" + TAREAS[tarea][1])
    print(f"Cuando termine:  python calidad/cronometro.py terminar {tarea}")


def pruebas(tarea):
    with tempfile.TemporaryDirectory() as tmp:
        correr(sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={tmp}/j.xml",
               f"calidad/experimento/{TAREAS[tarea][1]}")
        suite = ET.parse(f"{tmp}/j.xml").getroot()  # nosec B314 - archivo propio
    suite = suite if suite.tag == "testsuite" else suite.find("testsuite")
    total = int(suite.get("tests", 0))
    return total - int(suite.get("failures", 0)) - int(suite.get("errors", 0)), total


def compuertas(tarea, pruebas_ok):
    archivo = f"calidad/experimento/{TAREAS[tarea][0]}"
    ruff = correr(*herramienta("ruff", "ruff"), "check", "--quiet", archivo).returncode == 0
    bandit = '"results": []' in correr(*herramienta("bandit", "bandit"), "-q", "-f", "json", archivo).stdout
    radon = not correr(*herramienta("radon", "radon"), "cc", "--min", "C", archivo).stdout.strip()
    return sum([pruebas_ok, ruff, bandit, radon])


def preguntar(texto, entrada=input, si_no=False):
    while True:
        valor = entrada(texto).strip().lower()
        if (si_no and valor in ("s", "n")) or (not si_no and valor.isdigit()):
            return valor
        print("  Responda s o n." if si_no else "  Responda con un número (0 si ninguno).")


def numero(valor) -> int:
    """Mediciones guardadas antes de validar bien: "n" (no) en una pregunta de cantidad se lee como 0."""
    valor = str(valor).strip().lower()
    return int(valor) if valor.isdigit() else 0


def terminar(tarea, entrada=input):
    estado = json.loads(ESTADO.read_text(encoding="utf-8"))
    if estado["tarea"] != tarea:
        raise SystemExit(f"La tarea en curso es {estado['tarea']}, no {tarea}.")
    minutos = round((datetime.now() - datetime.fromisoformat(estado["inicio"])).total_seconds() / 60, 1)
    pasan, total = pruebas(tarea)
    aprobadas = compuertas(tarea, total > 0 and pasan == total)
    print(f"Tiempo: {minutos} min | pruebas: {pasan}/{total} | compuertas: {aprobadas}/4 (pruebas, ruff, bandit, radon)")
    iteraciones = "0" if estado["modo"] == "sin-ia" else preguntar("¿Cuántas veces le pidió algo a la IA? ", entrada)
    defectos = preguntar("¿Cuántos defectos encontró al revisar su código (o el de la IA)? ", entrada)
    comprende = preguntar("¿Puede explicar cada línea del código? (s/n) ", entrada, si_no=True)
    fila = dict(zip(COLUMNAS, [estado["integrante"], tarea, estado["modo"], minutos, iteraciones, f"{pasan}/{total}",
                              f"{aprobadas}/4", defectos, "sí" if comprende == "s" else "no"], strict=True))
    EVIDENCIA.mkdir(parents=True, exist_ok=True)
    nombre = f"{estado['integrante']}-{tarea}-{estado['modo']}"
    (EVIDENCIA / f"{nombre}.json").write_text(json.dumps(fila, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy(EXP / TAREAS[tarea][0], EVIDENCIA / f"{nombre}.py")
    (EXP / TAREAS[tarea][0]).write_text(TAREAS[tarea][2], encoding="utf-8")   # deja el archivo como al inicio
    ESTADO.unlink()
    print(f"Medición guardada en docs/lab12/experimento/{nombre}.json (y el código en {nombre}.py).")


def leer():
    """Junta las mediciones de todos los integrantes y reescribe experimento.csv (nadie lo edita a mano)."""
    filas = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(EVIDENCIA.glob("*.json"))]
    for f in filas:
        f["iteraciones_ia"], f["defectos_en_revision"] = numero(f["iteraciones_ia"]), numero(f["defectos_en_revision"])
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=COLUMNAS)
        escritor.writeheader()
        escritor.writerows(filas)
    return [{k: str(v) for k, v in f.items()} for f in filas]


def informe():
    filas = leer()
    por_modo = {m: [f for f in filas if f["modo"] == m] for m in ("con-ia", "sin-ia")}
    if not all(por_modo.values()):
        raise SystemExit("Faltan filas: se necesita al menos una tarea con IA y una sin IA.")
    t = {m: mean(float(f["minutos"]) for f in fs) for m, fs in por_modo.items()}
    c = {m: mean(int(f["compuertas_primer_intento"].split("/")[0]) for f in fs) for m, fs in por_modo.items()}
    d = {m: sum(numero(f["defectos_en_revision"]) for f in fs) for m, fs in por_modo.items()}
    cambio = (t["con-ia"] - t["sin-ia"]) / max(t["sin-ia"], 0.1) * 100
    comprende = sum(f["comprende_todo"] == "sí" for f in por_modo["con-ia"])
    tabla = ["| Integrante | Tarea | Modo | Minutos | Iteraciones con IA | Pruebas (1.er intento) | Compuertas (1.er intento) "
             "| Defectos en revisión | Comprende todo |", "|---|---|---|---|---|---|---|---|---|"]
    tabla += ["| " + " | ".join(f[k] for k in COLUMNAS) + " |" for f in filas]
    sentido = "más rápido" if cambio < 0 else "más lento"
    texto = f"""# Mini experimento de productividad (E6)

Datos: [experimento.csv](experimento.csv), registrados con `calidad/cronometro.py` por cada integrante. Diseño cruzado:
cada integrante hizo una tarea con IA y la otra sin IA (T-A `hora_pico`, T-B `racha_en_alerta`, mismas pruebas y
compuertas). El código de cada intento está en [experimento/](experimento/).

{chr(10).join(tabla)}

## Resultados

| Modo | Tiempo medio (min) | Compuertas en el 1.er intento (media de 4) | Defectos encontrados en revisión |
|---|---|---|---|
| Con IA | {t['con-ia']:.1f} | {c['con-ia']:.1f} | {d['con-ia']} |
| Sin IA | {t['sin-ia']:.1f} | {c['sin-ia']:.1f} | {d['sin-ia']} |

## Análisis

Con IA el equipo fue un {abs(cambio):.0f} % {sentido} en promedio. METR (Becker et al., 2025) midió que
desarrolladores con experiencia tardaron un 19 % más con IA en repositorios que conocían, aunque creían ir un 20 % más
rápido; DORA 2025 reporta que más del 80 % percibe más productividad, pero un 30 % confía poco en el código generado.
{"Nuestro resultado va en la dirección de la percepción de DORA" if cambio < 0 else "Nuestro resultado coincide con METR"}:
en tareas pequeñas, aisladas y con pruebas ya escritas, {"el asistente ahorra el tiempo de escribir" if cambio < 0 else "el tiempo se fue en formular el pedido y revisar la respuesta"}.
En comprensión, {comprende} de {len(por_modo['con-ia'])} tareas con IA se pudieron explicar línea por línea, y las
compuertas en el primer intento fueron {c['con-ia']:.1f}/4 con IA frente a {c['sin-ia']:.1f}/4 sin IA.

**Limitaciones:** muestra de {len(filas)} tareas y {len({f["integrante"] for f in filas})} personas; las tareas no son idénticas; hay efecto de aprendizaje
(la segunda tarea se beneficia de la primera); el tiempo incluye leer el enunciado; no hay grupo de control ni
repeticiones. El resultado sirve para que el equipo decida su política (ADR-012), no para generalizar.
"""
    (RAIZ / "docs" / "lab12" / "experimento.md").write_text(texto, encoding="utf-8")
    print(texto)
    resumen = (f"Con IA, {abs(cambio):.0f} % {sentido} en promedio ({t['con-ia']:.1f} frente a {t['sin-ia']:.1f} min); "
               f"compuertas en el primer intento {c['con-ia']:.1f}/4 con IA y {c['sin-ia']:.1f}/4 sin IA "
               f"({len(filas)} tareas, diseño cruzado). Análisis y limitaciones: "
               "[docs/lab12/experimento.md](docs/lab12/experimento.md).")
    actualizar_readme(resumen)


def actualizar_readme(resumen: str):
    """Escribe el resultado entre las marcas del README (sección del Lab 12), si existen."""
    readme = RAIZ / "README.md"
    texto = readme.read_text(encoding="utf-8")
    inicio, fin = "<!-- experimento:inicio -->", "<!-- experimento:fin -->"
    if inicio in texto and fin in texto:
        antes, resto = texto.split(inicio, 1)
        readme.write_text(f"{antes}{inicio}\n{resumen}\n{fin}{resto.split(fin, 1)[1]}", encoding="utf-8")
        print("README.md actualizado con el resultado del experimento.")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="accion", required=True)
    i = sub.add_parser("iniciar")
    i.add_argument("tarea", choices=sorted(TAREAS))
    i.add_argument("integrante")
    i.add_argument("modo", choices=["con-ia", "sin-ia"])
    sub.add_parser("terminar").add_argument("tarea", choices=sorted(TAREAS))
    sub.add_parser("informe")
    a = ap.parse_args(argv)
    if a.accion == "iniciar":
        iniciar(a.tarea, a.integrante, a.modo)
    elif a.accion == "terminar":
        terminar(a.tarea)
    else:
        informe()


if __name__ == "__main__":
    main()
