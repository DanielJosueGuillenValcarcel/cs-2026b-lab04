"""Convierte el tráfico JSON-RPC que guardó el espía en un diagrama de secuencia (Mermaid) y en métricas.

Uso (desde la raíz):  python agentes/mcp/cliente/traza_mcp.py agentes/mcp/trazas/analista
Escribe secuencia.mmd y metricas.json en la carpeta. Los tokens se estiman con 3,5 caracteres por token,
el mismo criterio del Lab 09.
"""
import collections
import json
import pathlib
import sys

CARACTERES_POR_TOKEN = 3.5


def cargar(carpeta):
    return [json.loads(l) for l in open(pathlib.Path(carpeta) / "mcp_trafico.jsonl", encoding="utf-8")]


def tokens(objeto) -> int:
    return round(len(json.dumps(objeto, ensure_ascii=False)) / CARACTERES_POR_TOKEN)


def emparejar(eventos):
    """Une cada petición con su respuesta por id: (método, petición, respuesta, latencia en ms)."""
    pendientes, pares = {}, []
    for e in eventos:
        m = e["msg"]
        if "method" in m and "id" in m:
            pendientes[m["id"]] = e
        elif "id" in m and m["id"] in pendientes:
            p = pendientes.pop(m["id"])
            pares.append((p["msg"]["method"], p, e, round(e["t_ms"] - p["t_ms"], 2)))
    return pares


def catalogo(eventos) -> list:
    for metodo, _, r, _ in emparejar(eventos):
        if metodo == "tools/list":
            return r["msg"]["result"]["tools"]
    return []


def resumen_respuesta(metodo, r) -> str:
    m = r["msg"]
    if "error" in m:
        return f"error JSON-RPC {m['error'].get('code')}"
    res = m["result"]
    if metodo == "server/discover":
        return "versiones y capacidades"
    if metodo == "tools/list":
        return f"{len(res.get('tools', []))} herramientas"
    if metodo == "resources/read":
        return "contenido del recurso"
    if res.get("isError"):
        texto = res["content"][0]["text"].split(": ", 1)[-1]       # quita "Error executing tool X"
        corte = texto.find("': ")                                      # fin del valor citado, si lo hay
        return "isError: " + (texto[:corte + 1] if corte > 0 else texto.split(":")[0]).strip()[:48]
    return f"resultado ({r['bytes']} bytes)"


def a_mermaid(eventos, host="Agente analista (host)") -> str:
    l = ["sequenceDiagram", "    autonumber", f"    participant H as {host}", "    participant S as Servidor airemisti (stdio)"]
    for metodo, p, r, ms in emparejar(eventos):
        params = p["msg"].get("params", {})
        etiqueta = metodo
        if metodo == "tools/call":
            args = ", ".join(f"{k}={v}" if len(str(v)) < 22 else f"{k}=…" for k, v in params.get("arguments", {}).items())
            etiqueta = f"tools/call {params['name']}({args})"
        elif metodo == "resources/read":
            etiqueta = f"resources/read {params.get('uri')}"
        l.append(f"    H->>S: {etiqueta.replace(';', ',')}")
        flecha = "--x" if "error" in r["msg"] or r["msg"].get("result", {}).get("isError") else "-->>"
        l.append(f"    S{flecha}H: {resumen_respuesta(metodo, r).replace(';', ',')} [{ms} ms]")
    return "\n".join(l)


def metricas(eventos) -> dict:
    por_metodo = collections.defaultdict(list)
    for metodo, _, _, ms in emparejar(eventos):
        por_metodo[metodo].append(ms)
    tools = catalogo(eventos)
    errores_negocio = sum(1 for m, _, r, _ in emparejar(eventos) if r["msg"].get("result", {}).get("isError"))
    return {
        "mensajes": len(eventos),
        "bytes": sum(e["bytes"] for e in eventos),
        "latencia_ms_por_metodo": {m: {"llamadas": len(v), "media": round(sum(v) / len(v), 2), "max": max(v)}
                                   for m, v in por_metodo.items()},
        "tokens_catalogo_total": sum(tokens(t) for t in tools),
        "tokens_por_herramienta": {t["name"]: tokens(t) for t in tools},
        "errores_de_negocio": errores_negocio,
        "errores_json_rpc": sum(1 for e in eventos if "error" in e["msg"]),
    }


if __name__ == "__main__":
    carpeta = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "agentes/mcp/trazas/analista")
    ev = cargar(carpeta)
    (carpeta / "secuencia.mmd").write_text(a_mermaid(ev) + "\n", encoding="utf-8")
    m = metricas(ev)
    (carpeta / "metricas.json").write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(m, ensure_ascii=False, indent=1))
