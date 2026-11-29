"""Reto B (Lab 11): la herramienta de escritura pide confirmación al usuario antes de crear el archivo.

El servidor no confía en que el host pida permiso: la propia herramienta pregunta. Con el protocolo 2026-07-28 la
pregunta viaja como resultado `input_required` (MRTR: varias rondas sobre la misma llamada, sin sesión); con
clientes 2025-11-25 el SDK la envía como `elicitation/create` en medio de la llamada. El código es el mismo.

Uso:  python agentes/mcp/reto/confirmar_mcp.py      (servidor stdio aparte; el servidor principal no cambia)
"""
import sys
from pathlib import Path
from typing import Annotated

from mcp.server.elicitation import AcceptedElicitation, ElicitationResult
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.resolve import Elicit, Resolve
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "servidor_mcp"))
import airemisti_mcp as base  # noqa: E402

mcp = MCPServer("airemisti-confirmacion", version="1.2.0")


class Confirmacion(BaseModel):
    confirmar: bool = Field(description="Marque para crear la incidencia")


def preguntar(codigo: str, titulo: str) -> Elicit[Confirmacion]:
    return Elicit(f"¿Crear la incidencia '{titulo}' para {codigo.upper()} en agentes/mcp/incidencias/?", Confirmacion)


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False,
                                      open_world_hint=False))
def registrar_incidencia_confirmada(
    codigo: str,
    titulo: Annotated[str, Field(min_length=5, max_length=80)],
    descripcion: Annotated[str, Field(min_length=10, max_length=1500)],
    respuesta: Annotated[ElicitationResult[Confirmacion], Resolve(preguntar)],
) -> str:
    """Igual que registrar_incidencia_sensor, pero antes de escribir pide al usuario que confirme. Si el usuario
    rechaza o cancela, no se crea nada. Solo crea archivos nuevos; nunca modifica ni borra los existentes."""
    if not (isinstance(respuesta, AcceptedElicitation) and respuesta.data.confirmar):
        return "Cancelada por el usuario: no se creó ninguna incidencia."
    return base.registrar_incidencia_sensor(codigo, titulo, descripcion)


if __name__ == "__main__":
    mcp.run()
