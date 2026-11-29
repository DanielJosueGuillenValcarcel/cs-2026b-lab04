"""Guardrails: qué puede hacer el agente, cuántas veces y con qué aprobación."""
import re
from dataclasses import dataclass, field


@dataclass
class Decision:
    permitido: bool
    motivo: str = ""


@dataclass
class Politica:
    herramientas_permitidas: set = field(default_factory=lambda: {
        "listar_archivos", "leer_archivo", "buscar", "ejecutar_pruebas", "editar_archivo", "ejecutar_comando"})
    comandos_permitidos: tuple = (r"^python -m pytest\b", r"^radon cc\b", r"^lint-imports\b", r"^git (status|diff)\b")
    rutas_protegidas: tuple = ("tests/",)          # el agente no puede "arreglar" las pruebas para que pasen
    max_pasos: int = 15
    aprobar_edicion = None                          # función opcional: humano en el circuito (human-in-the-loop)
    requieren_aprobacion: set = field(default_factory=set)   # Lab 11: herramientas que escriben (de las anotaciones MCP)
    aprobar_escritura = None                        # función (accion, args) -> bool; sin ella, la escritura se bloquea

    def evaluar(self, accion: str, args: dict, paso: int) -> Decision:
        if paso > self.max_pasos:
            return Decision(False, f"Se alcanzó el máximo de {self.max_pasos} pasos")
        if accion not in self.herramientas_permitidas:
            return Decision(False, f"Herramienta no permitida: {accion}")
        if accion == "ejecutar_comando":
            cmd = args.get("comando", "")
            if not any(re.search(p, cmd) for p in self.comandos_permitidos):
                return Decision(False, f"Comando fuera de la lista permitida: {cmd!r}")
        if accion == "editar_archivo":
            ruta = args.get("ruta", "")
            if ruta.startswith(self.rutas_protegidas):
                return Decision(False, f"Ruta protegida: {ruta}")
            if self.aprobar_edicion and not self.aprobar_edicion(args):
                return Decision(False, "El revisor humano rechazó la edición")
        if accion in self.requieren_aprobacion:
            if self.aprobar_escritura is None:
                return Decision(False, f"{accion} escribe y requiere aprobación humana")
            if not self.aprobar_escritura(accion, args):
                return Decision(False, f"El revisor humano rechazó {accion}")
        return Decision(True)


def aprobar_escritura_por_consola(accion: str, args: dict, entrada=input, salida=print) -> bool:
    """Lab 11: el humano aprueba cada llamada a una herramienta MCP que escribe."""
    salida(f"\n¿Aprobar {accion}?")
    for clave, valor in args.items():
        salida(f"  {clave}: {valor}")
    while True:
        respuesta = entrada("Responda s o n: ").strip().lower()
        if respuesta in ("s", "n"):
            return respuesta == "s"
        salida("Respuesta no válida: escriba solo 's' (sí) o 'n' (no).")


def aprobar_por_consola(args: dict, entrada=input, salida=print) -> bool:
    """Humano en el circuito (E6): muestra la edición propuesta y acepta solo 's' o 'n'."""
    salida(f"\n¿Aprobar la edición de {args.get('ruta')}?\n--- antes ---\n{args.get('antes')}\n--- después ---\n{args.get('despues')}")
    while True:
        respuesta = entrada("Responda s o n: ").strip().lower()
        if respuesta in ("s", "n"):
            return respuesta == "s"
        salida("Respuesta no válida: escriba solo 's' (sí) o 'n' (no).")
