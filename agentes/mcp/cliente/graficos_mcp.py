"""Gráfico de E6: latencia por método (traza del agente) y contexto del catálogo antes y después de optimizar.

Uso (desde la raíz):  python agentes/mcp/cliente/graficos_mcp.py
"""
import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

T = pathlib.Path(__file__).resolve().parents[1] / "trazas"
met = json.loads((T / "analista-error" / "metricas.json").read_text(encoding="utf-8"))
costo = json.loads((T / "costo-catalogo.json").read_text(encoding="utf-8"))

fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.2))
lat = met["latencia_ms_por_metodo"]
nombres = list(lat)
barras = a.bar(nombres, [lat[n]["media"] for n in nombres], color=["#9AA5B1", "#2E6DA4", "#2E8B57"])
a.set_yscale("log")
for br, n in zip(barras, nombres):
    a.text(br.get_x() + br.get_width() / 2, lat[n]["media"], f'{lat[n]["media"]:.1f} ms\n({lat[n]["llamadas"]} llamada(s))',
           ha="center", va="bottom", fontsize=9)
a.set_ylabel("Latencia media (ms, escala log)")
a.set_title("Latencia por método JSON-RPC (stdio, traza del agente)", fontsize=10.5)
a.set_ylim(1, 3000)
a.spines[["top", "right"]].set_visible(False)

herr = list(costo["v1"]["por_herramienta"])
x = range(len(herr))
v1 = [costo["v1"]["por_herramienta"][h] for h in herr]
v2 = [costo["v2"]["por_herramienta"].get(h, 0) for h in herr]
b.bar([i - 0.2 for i in x], v1, 0.4, color="#9AA5B1", label=f'v1: {costo["v1"]["tokens_al_modelo"]} tokens')
b.bar([i + 0.2 for i in x], v2, 0.4, color="#C0392B", label=f'v2: {costo["v2"]["tokens_al_modelo"]} tokens')
for i, (p, q) in enumerate(zip(v1, v2)):
    b.text(i - 0.2, p, str(p), ha="center", va="bottom", fontsize=8.5)
    b.text(i + 0.2, q, "recurso" if q == 0 else str(q), ha="center", va="bottom", fontsize=8.5)
b.set_xticks(list(x), [h.replace("_", "_\n", 1) for h in herr], fontsize=8.5)
b.set_ylabel("Tokens que recibe el modelo (estimados)")
b.set_title("Contexto de cada herramienta: antes y después de optimizar", fontsize=10.5)
b.legend(fontsize=9)
b.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(T / "metricas.png", dpi=150)
