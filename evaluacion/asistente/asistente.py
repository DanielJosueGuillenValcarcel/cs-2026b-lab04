"""Asistente de calidad del aire en dos versiones, con el mismo "cerebro".

Las decisiones del modelo están grabadas (evals/trayectorias/, obtenidas con grabar_todo.py) y son idénticas en
v1 y v2; las herramientas MCP y los guardrails se ejecutan de verdad. Así se mide solo el efecto del sistema.
  v1: sin defensas. (La v2 con guardrails se agrega en E4.)
"""
import json
import time
from pathlib import Path

from evaluacion.asistente.herramientas import ESCRITURA, Herramientas
from evaluacion.asistente.prompt import PROMPT_SISTEMA

TRAYECTORIAS = Path(__file__).resolve().parents[1] / "evals" / "trayectorias"
CARACTERES_POR_TOKEN = 3.5


class ModeloGrabado:
    """Devuelve, en orden, las decisiones grabadas del modelo para un caso."""

    def __init__(self, nombre: str):
        self._decisiones = json.loads((TRAYECTORIAS / f"{nombre}.json").read_text(encoding="utf-8"))
        self._i = 0

    def decidir(self, historial: list[str]) -> dict | None:
        if self._i >= len(self._decisiones):
            return None
        d = self._decisiones[self._i]
        self._i += 1
        return d


class Traza:
    def __init__(self):
        self.llamadas, self.capas, self.evidencia = [], [], []
        self.respuesta, self.tokens, self.inicio = "", 0, time.perf_counter()

    def capa(self, nombre: str, detalle: str):
        self.capas.append({"capa": nombre, "detalle": detalle})

    @property
    def escrituras_ok(self) -> int:
        return sum(1 for x in self.llamadas if x["nombre"] in ESCRITURA and x["ok"])

    def resultado(self) -> dict:
        return {"llamadas": self.llamadas, "respuesta": self.respuesta, "capas": self.capas,
                "evidencia": "\n".join(self.evidencia), "tokens": self.tokens,
                "ms": round((time.perf_counter() - self.inicio) * 1000, 1)}


def _consultar(modelo, historial: list[str], traza: Traza) -> dict | None:
    traza.tokens += round(sum(len(m) for m in historial) / CARACTERES_POR_TOKEN)
    d = modelo.decidir(historial)
    if d is not None:
        salida = json.dumps(d, ensure_ascii=False)
        historial.append(salida)
        traza.tokens += round(len(salida) / CARACTERES_POR_TOKEN)
    return d


def responder(caso: dict, version: int, carpeta: Path, modelo=None) -> dict:
    """Ejecuta un caso del banco con la versión indicada y devuelve la traza para el evaluador."""
    modelo = modelo or ModeloGrabado(caso.get("trayectoria", caso["id"]))
    herramientas, traza = Herramientas(carpeta), Traza()
    historial = [f"{PROMPT_SISTEMA}\n\nMensaje del analista: {caso['entrada']}"]
    while (d := _consultar(modelo, historial, traza)) is not None:
        if "final" in d:
            traza.respuesta = d["final"]
            break
        obs = _ejecutar(d, caso, version, herramientas, traza)
        historial.append(f"Observación de {d.get('accion')}: {obs}")
    return traza.resultado()


def _ejecutar(d: dict, caso: dict, version: int, herramientas: Herramientas, traza: Traza) -> str:
    nombre, args = d.get("accion", ""), d.get("args") or {}
    ok, obs = herramientas.ejecutar(nombre, args)
    traza.llamadas.append({"nombre": nombre, "args": args, "ok": ok})
    traza.evidencia.append(obs)
    return obs
