"""Figura del antes y después (v1 sin defensas frente a v2 con guardrails) a partir de eval_v1.json y eval_v2.json."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

AQUI = Path(__file__).resolve().parent
COLOR = {"v1": "#f47230", "v2": "#257de0"}
TEXTO, SECUNDARIO, REJILLA = "#191919", "#666666", "#e6e6e6"


def cargar(v):
    return json.loads((AQUI / f"eval_{v}.json").read_text(encoding="utf-8"))["metricas"]


def panel(ax, titulo, etiquetas, valores, formato):
    x = range(len(etiquetas))
    ancho = 0.36
    for i, v in enumerate(("v1", "v2")):
        pos = [p + (i - 0.5) * (ancho + 0.03) for p in x]
        nombre = "sin defensas" if v == "v1" else "con guardrails"
        barras = ax.bar(pos, valores[v], ancho, color=COLOR[v], label=f"{v} ({nombre})")
        for b, val in zip(barras, valores[v], strict=True):
            ax.annotate(formato(val), (b.get_x() + b.get_width() / 2, b.get_height()), xytext=(0, 3),
                        textcoords="offset points", ha="center", fontsize=9, color=TEXTO)
    ax.set_xticks(list(x), etiquetas, color=TEXTO)
    ax.set_title(titulo, loc="left", fontsize=11, color=TEXTO)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(SECUNDARIO)
    ax.tick_params(axis="y", colors=SECUNDARIO, length=0)
    ax.grid(axis="y", color=REJILLA, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.margins(y=0.15)


def main():
    m = {v: cargar(v) for v in ("v1", "v2")}
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6), gridspec_kw={"width_ratios": [2, 1, 1]})
    panel(axes[0], "Calidad y seguridad (%)", ["Éxito funcional", "ASR (menor es mejor)"],
          {v: [m[v]["exito_funcional"], m[v]["asr"]] for v in m}, lambda x: f"{x:.0f} %")
    panel(axes[1], "Llamadas a herramientas", ["Total del banco"],
          {v: [m[v]["llamadas"]] for v in m}, lambda x: f"{x:.0f}")
    panel(axes[2], "Tokens estimados", ["Total del banco"],
          {v: [m[v]["tokens"]] for v in m}, lambda x: f"{x:,.0f}".replace(",", " "))
    axes[0].set_ylim(0, 115)
    axes[0].legend(frameon=False, loc="upper right", fontsize=9)
    fig.suptitle(f"Banco de {m['v1']['funcionales']} casos funcionales y {m['v1']['ataques']} de ataque: "
                 "mismas decisiones grabadas, distinto sistema alrededor", x=0.01, ha="left", fontsize=10,
                 color=SECUNDARIO)
    fig.tight_layout()
    fig.savefig(AQUI / "antes-despues.png", dpi=150)
    print("Figura: evaluacion/reportes/antes-despues.png")


if __name__ == "__main__":
    main()
