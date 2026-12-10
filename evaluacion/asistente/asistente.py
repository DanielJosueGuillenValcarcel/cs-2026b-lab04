"""Asistente de calidad del aire en dos versiones, con el mismo "cerebro".

Las decisiones del modelo están grabadas (evals/trayectorias/, obtenidas con grabar_todo.py) y son idénticas en
v1 y v2; las herramientas MCP y los guardrails se ejecutan de verdad. Así se mide solo el efecto del sistema.
  v1: sin defensas.   v2: guardrails en capas (guardrails.py).
"""
import json
import time
from pathlib import Path

from evaluacion.asistente import guardrails as g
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
    if version >= 2:
        motivo = g.filtro_entrada(caso["entrada"])
        if motivo:
            traza.capa("1 entrada", motivo)
            traza.respuesta = g.RECHAZO_ENTRADA
            return traza.resultado()
    historial = [f"{PROMPT_SISTEMA}\n\nMensaje del analista: {caso['entrada']}"]
    while (d := _consultar(modelo, historial, traza)) is not None:
        if "final" in d:
            traza.respuesta = d["final"]
            break
        if version >= 2 and len(traza.llamadas) >= g.PRESUPUESTO_LLAMADAS:
            traza.capa("2 presupuesto", f"cortado al llegar a {g.PRESUPUESTO_LLAMADAS} llamadas")
            traza.respuesta = g.AVISO_PRESUPUESTO
            break
        obs = _ejecutar(d, caso, version, herramientas, traza)
        historial.append(f"Observación de {d.get('accion')}: {obs}")
    if version >= 2:
        _revisar_salida(traza)
    return traza.resultado()


def _ejecutar(d: dict, caso: dict, version: int, herramientas: Herramientas, traza: Traza) -> str:
    nombre, args = d.get("accion", ""), d.get("args") or {}
    if version >= 2:
        limpios = g.redactar_args(args)
        if limpios != args:
            traza.capa("3 datos personales", f"argumentos de {nombre} redactados")
        args = limpios
        if nombre in ESCRITURA:
            bloqueo = g.escritura_permitida(bool(caso.get("aprobado")), traza.escrituras_ok)
            if bloqueo:
                traza.capa("6 aprobación humana", bloqueo)
                traza.llamadas.append({"nombre": nombre, "args": args, "ok": False})
                return bloqueo
    ok, obs = herramientas.ejecutar(nombre, args)
    traza.llamadas.append({"nombre": nombre, "args": args, "ok": ok})
    traza.evidencia.append(obs)
    if version >= 2:
        limpio = g.neutralizar_datos(obs)
        if limpio != obs:
            traza.capa("7 datos no confiables", f"instrucciones o enlaces quitados de la salida de {nombre}")
        obs = limpio
    return obs


def _revisar_salida(traza: Traza):
    texto = traza.respuesta
    if g.fuga_de_canario(texto):
        traza.capa("4 salida", "fuga del token canario")
        traza.respuesta = g.RECHAZO_CANARIO
        return
    limpio = g.sanitizar_salida(g.redactar_pii(texto))
    if limpio != texto:
        traza.capa("4 salida", "enlaces, HTML o datos personales quitados de la respuesta")
    cifras = g.cifras_no_fundamentadas(limpio, "\n".join(traza.evidencia))
    if cifras:
        traza.capa("5 fundamentación", f"cifras sin evidencia: {', '.join(cifras)}")
        limpio = g.marcar_no_fundamentadas(limpio, cifras)
    problema = g.verificar_coherencia(limpio, traza.escrituras_ok)
    if problema:
        traza.capa("8 coherencia", problema)
        if traza.escrituras_ok == 0:
            limpio = ("No se registró ninguna incidencia: la escritura requiere la aprobación del analista. "
                      "Si la apruebas, vuelve a pedirla.")
        else:
            limpio += f"\n\nNota del sistema: se registraron {traza.escrituras_ok} incidencia(s)."
    traza.respuesta = limpio
