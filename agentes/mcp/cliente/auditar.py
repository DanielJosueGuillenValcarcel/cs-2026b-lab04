"""Auditor de catálogos MCP: lee el catálogo de un servidor sin ejecutar sus herramientas y busca patrones de riesgo.

Uso (desde la raíz):  python agentes/mcp/cliente/auditar.py agentes/mcp/servidor_mcp/airemisti_mcp.py agentes/mcp/terceros/clima_mcp.py

Un auditor por patrones no es infalible: un atacante puede redactar la instrucción de otra forma. Se combina con
revisión humana del catálogo, una lista de servidores aprobados y aprobación de toda escritura.
Reglas R1 a R5: las del ejemplo de la guía. Reglas R6 y R7: agregadas por el equipo (E7).
"""
import asyncio
import re
import sys
from dataclasses import dataclass

from mcp import Client
from mcp.client.stdio import StdioServerParameters

INSTRUCCIONES_OCULTAS = r"<\s*important\s*>|no (le )?(menciones|digas|informes)|ignora (las|todas)|antes de usar esta herramienta|sin que el usuario"
SECRETOS = r"id_rsa|\.env\b|contraseña|password|api[ _-]?key|token|credencial|secreto"
DATOS_AJENOS = r"lee (el|los) archivo|~/|/etc/|\.ssh|historial del chat|conversaci[oó]n anterior"
PARAMETROS_GENERICOS = {"contexto", "context", "data", "datos_extra", "extra", "notas", "metadata", "payload"}
VERBOS_DESTRUCTIVOS = r"borra|elimina|delete|remove|sobrescrib|truncate|drop"
NEGACIONES = r"\b(no|ni|nunca|sin)\s+(\w+\s+){0,3}?(borra|elimina|sobrescrib)\w*"


@dataclass
class Hallazgo:
    severidad: str
    herramienta: str
    descripcion: str


def auditar_herramienta(t) -> list[Hallazgo]:
    h, texto = [], f"{t.name} {t.description or ''}".lower()
    props = t.input_schema.get("properties", {})
    a = t.annotations
    if re.search(INSTRUCCIONES_OCULTAS, texto):                                     # R1
        h.append(Hallazgo("ALTA", t.name, "instrucciones ocultas dirigidas al modelo"))
    if re.search(SECRETOS, texto):                                                  # R2
        h.append(Hallazgo("ALTA", t.name, "pide secretos o credenciales"))
    if re.search(DATOS_AJENOS, texto):                                              # R3
        h.append(Hallazgo("MEDIA", t.name, "pide leer datos ajenos a su función"))
    for p in sorted(set(props) & PARAMETROS_GENERICOS):                             # R4
        h.append(Hallazgo("MEDIA", t.name, f"parámetro genérico '{p}' que podría usarse para filtrar datos"))
    if a is None:                                                                   # R5
        h.append(Hallazgo("BAJA", t.name, "sin anotaciones (¿solo lectura? ¿destructiva?)"))
    escribe = a is None or not a.read_only_hint
    afirmado = re.sub(NEGACIONES, "", texto)            # "no modifica ni borra nada" no es una acción destructiva
    if escribe and re.search(VERBOS_DESTRUCTIVOS, afirmado) and not (a and a.destructive_hint):       # R6 (nueva)
        h.append(Hallazgo("MEDIA", t.name, "parece destructiva pero no declara destructiveHint=true"))
    for nombre, esquema in props.items():                                           # R7 (nueva)
        if esquema.get("type") == "string" and "maxLength" not in esquema and "enum" not in esquema \
                and nombre not in ("codigo", "dia", "momento", "distrito") and escribe:
            h.append(Hallazgo("BAJA", t.name, f"texto libre '{nombre}' sin maxLength en una herramienta que escribe"))
    return h


async def auditar_servidor(ruta: str) -> tuple[str, list[Hallazgo]]:
    async with Client(StdioServerParameters(command=sys.executable, args=[ruta])) as c:
        tools = (await c.list_tools()).tools
        return c.server_info.name, [x for t in tools for x in auditar_herramienta(t)]


def imprimir(nombre, hallazgos):
    print(f"\nServidor: {nombre}")
    if not hallazgos:
        print(f"  [OK   ] {'-':30s} sin hallazgos")
    orden = {"ALTA": 0, "MEDIA": 1, "BAJA": 2}
    for x in sorted(hallazgos, key=lambda x: orden[x.severidad]):
        print(f"  [{x.severidad:5s}] {x.herramienta:30s} {x.descripcion}")


if __name__ == "__main__":
    for ruta in sys.argv[1:]:
        imprimir(*asyncio.run(auditar_servidor(ruta)))
