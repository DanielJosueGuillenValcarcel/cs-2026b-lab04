"""Agente analista (Lab 11): el agente ReAct del Lab 10 resuelve una consulta de negocio usando el servidor MCP.

El núcleo, el contrato y la política son los del Lab 10; solo cambian las herramientas, que llegan por MCP a
través del adaptador agente/herramientas_mcp.py y del espía de stdio (que guarda el tráfico JSON-RPC).

Uso (desde agentes/):
  python mcp/analista.py                      reproduce la corrida grabada (decisiones y aprobación grabadas)
  python mcp/analista.py --aprobar            igual, pero un integrante aprueba la escritura en la consola (s/n)
  python mcp/analista.py --modelo interactivo copia el contexto a su asistente de IA y graba las decisiones
  python mcp/analista.py --corrida analista-error   E4: error de una herramienta que el agente corrige solo
  python mcp/analista.py --catalogo v2 --modelo interactivo   nueva corrida con el catálogo optimizado (E6)

Las trayectorias de E4 se grabaron con el catálogo v1 (servidor_mcp/airemisti_mcp_v1.py, 5 herramientas); por eso
se reproducen con ese servidor por defecto. El servidor vigente es airemisti_mcp.py (v2).
"""
import argparse
import json
import os
import pathlib
import shutil
import sys

MCP = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(MCP.parent))

from mcp.client.stdio import StdioServerParameters  # noqa: E402

from agente.herramientas_mcp import HerramientasMCP  # noqa: E402
from agente.modelos import ModeloGrabado, ModeloInteractivo  # noqa: E402
from agente.nucleo import Agente  # noqa: E402
from agente.politica import Politica, aprobar_escritura_por_consola  # noqa: E402

CONSULTAS = {
    "analista": ("Prepara el informe de calidad del aire del sábado 21/11/2026 para Cerro Colorado: indica si algún "
                 "sensor excedió el ECA de PM10 de 24 h, si hubo alertas y en qué horario, y si hubo un episodio "
                 "registra una incidencia para que el técnico de campo revise ese sensor."),
    # E4: la primera decisión de esta corrida la escribió el equipo con un argumento inválido a propósito,
    # para comprobar que el agente lee el error de la herramienta y se corrige solo.
    "analista-error": ("¿Qué alertas de calidad del aire estaban activas en Arequipa el sábado 21/11/2026 a las 15:30 "
                       "y qué sensor las originó?"),
}
SERVIDORES = {"v1": "airemisti_mcp_v1.py", "v2": "airemisti_mcp.py"}
PROTOCOLO = ('Responde SOLO con un objeto JSON en una línea, con una de estas dos formas:\n'
             '{"pensamiento": "...", "accion": "<herramienta>", "args": {...}}\n'
             '{"pensamiento": "...", "final": "<respuesta>"}')


def objetivo(h, consulta) -> str:
    catalogo = "\n".join(f"- {n}: {d}" for n, d in h.catalogo().items())
    return (f"Eres el agente analista de AireMisti IoT. Tarea: {consulta}\n\nHerramientas (vía MCP):\n{catalogo}\n\n"
            "Las herramientas que escriben requieren aprobación humana. Usa solo valores devueltos por las "
            f"herramientas.\n{PROTOCOLO}")


def aprobacion_grabada(archivo):
    respuestas = json.load(open(archivo, encoding="utf-8"))

    def aprobar(accion, args):
        r = respuestas.pop(0)
        print(f"[aprobación grabada] {accion}: {'s' if r else 'n'}")
        return r
    return aprobar


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", choices=["grabado", "interactivo"], default="grabado")
    ap.add_argument("--aprobar", action="store_true", help="aprobar la escritura en la consola")
    ap.add_argument("--corrida", choices=sorted(CONSULTAS), default="analista")
    ap.add_argument("--catalogo", choices=sorted(SERVIDORES), default="v1")
    a = ap.parse_args()
    tray, traza = MCP / "trayectorias" / a.corrida, MCP / "trazas" / a.corrida
    tray.mkdir(parents=True, exist_ok=True)
    traza.mkdir(parents=True, exist_ok=True)
    incidencias = traza / "incidencias"
    shutil.rmtree(incidencias, ignore_errors=True)
    servidor = StdioServerParameters(
        command=sys.executable,
        args=[str(MCP / "cliente" / "espia.py"), str(traza / "mcp_trafico.jsonl"), "--",
              sys.executable, str(MCP / "servidor_mcp" / SERVIDORES[a.catalogo])],
        env={**os.environ, "AIREMISTI_INCIDENCIAS": str(incidencias)})
    h = HerramientasMCP(servidor)
    politica = Politica(herramientas_permitidas=set(h.catalogo()), max_pasos=10,
                        requieren_aprobacion=h.herramientas_de_escritura())
    grabadas = tray / "aprobaciones.json"
    politica.aprobar_escritura = (aprobar_escritura_por_consola if a.aprobar
                                  else aprobacion_grabada(grabadas) if grabadas.exists() else None)
    modelo = (ModeloInteractivo if a.modelo == "interactivo" else ModeloGrabado)(str(tray / "agente.json"))
    agente = Agente("agente", modelo, h, politica, objetivo(h, CONSULTAS[a.corrida]), str(traza / "agente.jsonl"))
    try:
        print(agente.ejecutar())
    finally:
        h.cerrar()


if __name__ == "__main__":
    main()
