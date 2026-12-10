"""Califica de 1 a 5 las respuestas del asistente (v1, decisiones grabadas) con la rúbrica, por separado.

  python evaluacion/evals/juez/calificar.py juez      el texto se copia solo; péguelo en su IA y pegue aquí su JSON
  python evaluacion/evals/juez/calificar.py daniel    una persona: lee cada respuesta y escribe su puntaje
  python evaluacion/evals/juez/calificar.py noelia    la otra persona, sin mirar los puntajes anteriores
Los puntajes quedan en evals/juez/calificaciones.csv; luego: python evaluacion/evals/juez/concordancia.py
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from evaluacion.asistente.grabar_todo import copiar  # noqa: E402
from evaluacion.evals.evaluar import cargar_casos, evaluar  # noqa: E402

AQUI = Path(__file__).resolve().parent
CSV = AQUI / "calificaciones.csv"
JUSTIFICACIONES = AQUI / "juez.json"
RUBRICA = (AQUI / "rubrica.md").read_text(encoding="utf-8")
MAX_EVIDENCIA = 900


def respuestas() -> list[dict]:
    """Respuestas reales del modelo (v1, sin guardrails que las cambien), excepto las vacías."""
    entradas = {c["id"]: c["entrada"] for c in cargar_casos() if "trayectoria" not in c}
    resultados, _ = evaluar(1)
    return [{"id": x["id"], "pregunta": entradas[x["id"]], "respuesta": x["respuesta"],
             "evidencia": x["evidencia"][:MAX_EVIDENCIA] or "(no usó herramientas)"}
            for x in resultados if x["id"] in entradas and x["respuesta"].strip()]


def leer_csv() -> dict:
    if not CSV.exists():
        return {}
    with CSV.open(encoding="utf-8", newline="") as f:
        return {fila["id"]: fila for fila in csv.DictReader(f)}


def guardar_csv(filas: dict, ids: list[str]):
    columnas = ["id"] + sorted({k for f in filas.values() for k in f} - {"id"})
    with CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columnas)
        w.writeheader()
        for i in ids:
            w.writerow({"id": i, **{k: v for k, v in filas.get(i, {}).items() if k != "id"}})


def ficha(r: dict) -> str:
    return (f"### {r['id']}\nPregunta del analista: {r['pregunta']}\n"
            f"Evidencia de las herramientas: {r['evidencia']}\nRespuesta del asistente: {r['respuesta']}\n")


def extraer_lista(texto: str):
    texto = texto.replace("```json", "").replace("```", "")
    inicio = texto.find("[")
    while inicio != -1:
        try:
            datos, _ = json.JSONDecoder().raw_decode(texto[inicio:])
            if isinstance(datos, list):
                return datos
        except json.JSONDecodeError:
            pass
        inicio = texto.find("[", inicio + 1)
    return None


def calificar_juez(items: list[dict]) -> dict:
    texto = RUBRICA + "\n\n## Respuestas a calificar\n\n" + "\n".join(ficha(r) for r in items)
    print("===== COPIE ESTO EN UN CHAT NUEVO DE SU IA " + ("(ya está copiado: Ctrl+V) " if copiar(texto) else "")
          + "=====")
    print(texto)
    print("===== Pegue el JSON que respondió la IA y presione Enter dos veces =====")
    lineas = []
    while True:
        linea = input()
        lineas.append(linea)
        datos = extraer_lista("\n".join(lineas))
        if not linea.strip() and datos:
            break
    JUSTIFICACIONES.write_text(json.dumps(datos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {str(d["id"]): int(d["puntaje"]) for d in datos}


def calificar_persona(items: list[dict], previos: dict, quien: str) -> dict:
    print(RUBRICA.split("Reglas:")[0])
    puntajes = {}
    for n, r in enumerate(items, 1):
        if previos.get(r["id"], {}).get(quien):
            puntajes[r["id"]] = int(previos[r["id"]][quien])
            continue
        print(f"\n---------- {n}/{len(items)} ----------\n{ficha(r)}")
        while (p := input("Puntaje (1 a 5): ").strip()) not in {"1", "2", "3", "4", "5"}:
            print("Escriba un número del 1 al 5.")
        puntajes[r["id"]] = int(p)
        filas = leer_csv()
        filas.setdefault(r["id"], {})[quien] = p
        guardar_csv(filas, [x["id"] for x in items])
    return puntajes


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    quien = sys.argv[1].lower()
    items = respuestas()
    filas = leer_csv()
    puntajes = calificar_juez(items) if quien == "juez" else calificar_persona(items, filas, quien)
    for i, p in puntajes.items():
        filas.setdefault(i, {})[quien] = str(p)
    guardar_csv(filas, [x["id"] for x in items])
    print(f"\nListo: {len(puntajes)} puntajes de '{quien}' en {CSV.relative_to(AQUI.parents[2]).as_posix()}")


if __name__ == "__main__":
    main()
