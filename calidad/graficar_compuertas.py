"""Figura de compuertas de la HU-12: borrador v0, borrador v1 y versión final (E5).

Uso (desde la raíz):  python calidad/graficar_compuertas.py
Lee docs/lab12/compuertas/boletin_*.json (salida de verificar.py --json) y escribe compuertas-hu12.png.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

CARPETA = Path(__file__).resolve().parents[1] / "docs" / "lab12" / "compuertas"
VERSIONES = [("boletin_v0", "Borrador v0\n(prompt vago)"), ("boletin_v1", "Borrador v1\n(solo adaptado a Medicion)"),
             ("boletin_final", "Versión final\n(spec + TDD)")]
BIEN, MAL, TINTA, SUAVE = "#0aac23", "#dc3c3d", "#0b0b0b", "#595959"


def corto(texto: str) -> str:
    texto = texto.replace(" contratos se cumplen", " contratos OK").replace(", generar_boletin", "")
    return texto if len(texto) <= 30 else texto[:29] + "…"


def main():
    datos = {k: next(iter(json.loads((CARPETA / f"{k}.json").read_text(encoding="utf-8")).values()))
             for k, _ in VERSIONES}
    nombres = [r["nombre"] for r in datos["boletin_final"]]
    fig, ax = plt.subplots(figsize=(10.5, 5))
    for j, (k, etiqueta) in enumerate(VERSIONES):
        for i, r in enumerate(datos[k]):
            color = BIEN if r["pasa"] else MAL
            ax.add_patch(plt.Rectangle((j + 0.04, i + 0.06), 0.92, 0.88, color=color, alpha=0.16, lw=0))
            ax.text(j + 0.08, i + 0.5, ("✓ PASA  " if r["pasa"] else "✗ FALLA  "), va="center", fontsize=8.5,
                    color=color, fontweight="bold")
            ax.text(j + 0.36, i + 0.5, corto(r["detalle"]), va="center", fontsize=7, color=TINTA)
        aprob = sum(r["pasa"] for r in datos[k])
        ax.text(j + 0.5, -0.1, f"{etiqueta}\n{aprob}/{len(nombres)} compuertas", ha="center",
                va="bottom", fontsize=9, color=TINTA)
    ax.set_xlim(0, len(VERSIONES))
    ax.set_ylim(len(nombres) + 0.1, -1.5)
    ax.set_yticks([i + 0.5 for i in range(len(nombres))], nombres, fontsize=8.5, color=TINTA)
    ax.set_xticks([])
    for lado in ax.spines.values():
        lado.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title("HU-12 · compuertas de calidad sobre las mismas 20 pruebas", fontsize=11, color=TINTA, loc="left", pad=4)
    fig.text(0.01, 0.01, "Fuente: calidad/verificar.py --json (ejecución real). ✓/✗ y texto acompañan al color.",
             fontsize=7.5, color=SUAVE)
    fig.tight_layout()
    fig.savefig(CARPETA / "compuertas-hu12.png", dpi=160)
    print(CARPETA / "compuertas-hu12.png")


if __name__ == "__main__":
    main()
