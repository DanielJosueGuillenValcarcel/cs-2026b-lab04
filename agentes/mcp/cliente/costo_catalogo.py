"""Mide cuánto contexto ocupa el catálogo de herramientas de uno o más servidores MCP (E6).

Uso (desde la raíz):  python agentes/mcp/cliente/costo_catalogo.py SERVIDOR.py [OTRO_SERVIDOR.py ...]
- "listado": todo lo que devuelve tools/list (lo que el host recibe y guarda en caché).
- "al modelo": nombre, descripción y esquema de entrada, lo que un host envía al modelo en cada llamada.
Tokens estimados con 3,5 caracteres por token (criterio del Lab 09).
"""
import asyncio
import json
import sys

from mcp import Client
from mcp.client.stdio import StdioServerParameters

CARACTERES_POR_TOKEN = 3.5


def tokens(objeto) -> int:
    return round(len(json.dumps(objeto, ensure_ascii=False)) / CARACTERES_POR_TOKEN)


async def medir(ruta):
    async with Client(StdioServerParameters(command=sys.executable, args=[ruta])) as c:
        tools = [t.model_dump(by_alias=True, exclude_none=True) for t in (await c.list_tools()).tools]
        al_modelo = [{k: t[k] for k in ("name", "description", "inputSchema")} for t in tools]
        return {"servidor": ruta, "herramientas": len(tools), "tokens_listado": tokens(tools),
                "tokens_al_modelo": tokens(al_modelo),
                "por_herramienta": {t["name"]: tokens(m) for t, m in zip(tools, al_modelo)}}


if __name__ == "__main__":
    for ruta in sys.argv[1:]:
        print(json.dumps(asyncio.run(medir(ruta)), ensure_ascii=False))
