"""Acuerdo entre el modelo juez y las dos personas: exacto, ±1 y kappa de Cohen ponderada (pesos cuadráticos).

  python evaluacion/evals/juez/concordancia.py
Lee evals/juez/calificaciones.csv (columnas id, juez y una por persona).
"""
import csv
import itertools
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CATEGORIAS = [1, 2, 3, 4, 5]


def kappa_ponderada(a: list[int], b: list[int]) -> float:
    """Kappa de Cohen con pesos cuadráticos: un desacuerdo de 2 puntos pesa 4 veces más que uno de 1."""
    k, n = len(CATEGORIAS), len(a)
    peso = {(i, j): 1 - ((i - j) / (k - 1)) ** 2 for i in CATEGORIAS for j in CATEGORIAS}
    observado = sum(peso[x, y] for x, y in zip(a, b, strict=True)) / n
    pa = {c: a.count(c) / n for c in CATEGORIAS}
    pb = {c: b.count(c) / n for c in CATEGORIAS}
    esperado = sum(peso[i, j] * pa[i] * pb[j] for i in CATEGORIAS for j in CATEGORIAS)
    return 1.0 if esperado == 1 else (observado - esperado) / (1 - esperado)


def acuerdo(a: list[int], b: list[int], tolerancia: int) -> float:
    return 100 * sum(abs(x - y) <= tolerancia for x, y in zip(a, b, strict=True)) / len(a)


def cargar(ruta: Path) -> tuple[list[str], dict]:
    with ruta.open(encoding="utf-8", newline="") as f:
        filas = list(csv.DictReader(f))
    evaluadores = [c for c in filas[0] if c != "id"]
    faltan = [(f["id"], c) for f in filas for c in evaluadores if not f[c]]
    if faltan:
        sys.exit(f"Faltan puntajes: {faltan[:5]}. Complete calificar.py para cada evaluador.")
    return [f["id"] for f in filas], {c: [int(f[c]) for f in filas] for c in evaluadores}


def main():
    ids, p = cargar(AQUI / "calificaciones.csv")
    personas = [c for c in p if c != "juez"]
    print(f"{len(ids)} respuestas calificadas por: {', '.join(p)}\n")
    print(f"{'Par comparado':<24}{'Exacto':>8}{'±1':>8}{'Kappa ponderada':>18}")
    pares = list(itertools.combinations(personas, 2)) + [("juez", x) for x in personas if "juez" in p]
    for x, y in pares:
        print(f"{x + ' vs ' + y:<24}{acuerdo(p[x], p[y], 0):>7.0f}%{acuerdo(p[x], p[y], 1):>7.0f}%"
              f"{kappa_ponderada(p[x], p[y]):>18.2f}")
    if "juez" in p:
        promedio = [sum(p[x][i] for x in personas) / len(personas) for i in range(len(ids))]
        revisar = [f"{ids[i]} (juez {p['juez'][i]}, personas {promedio[i]:.1f})"
                   for i in range(len(ids)) if abs(p["juez"][i] - promedio[i]) >= 1.5]
        print("\nDesacuerdos a revisar (|juez − promedio de personas| ≥ 1.5): " + (", ".join(revisar) or "ninguno"))


if __name__ == "__main__":
    main()
