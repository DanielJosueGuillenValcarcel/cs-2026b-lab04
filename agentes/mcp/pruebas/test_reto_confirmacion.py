"""Reto B: la escritura se detiene a pedir confirmación (input_required en 2026-07-28, elicitation en 2025-11-25)."""
import asyncio
import sys
from pathlib import Path

import pytest
from mcp import Client
from mcp.types import ElicitResult

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reto"))
import confirmar_mcp as reto  # noqa: E402

ARGS = {"codigo": "AQP-03", "titulo": "Pico de PM10 en Av. Aviación", "descripcion": "Observado: 216.6 µg/m³ a las 16:00."}


def llamar(respuesta: dict | None, modo: str):
    preguntas = []

    async def responder(ctx, params):
        preguntas.append(params.message)
        if respuesta is None:
            return ElicitResult(action="decline")
        return ElicitResult(action="accept", content=respuesta)

    async def _run():
        async with Client(reto.mcp, mode=modo, elicitation_callback=responder) as c:
            return await c.call_tool("registrar_incidencia_confirmada", ARGS)
    return asyncio.run(_run()), preguntas


@pytest.mark.parametrize("modo", ["auto", "legacy"])
def test_confirma_y_crea(modo, tmp_path, monkeypatch):
    monkeypatch.setattr(reto.base, "INCIDENCIAS", tmp_path)
    r, preguntas = llamar({"confirmar": True}, modo)
    assert not r.is_error and len(preguntas) == 1 and "AQP-03" in preguntas[0]
    assert [f.name for f in tmp_path.iterdir()] == ["INC-01.md"]


@pytest.mark.parametrize("respuesta", [None, {"confirmar": False}])
def test_rechazo_no_escribe(respuesta, tmp_path, monkeypatch):
    monkeypatch.setattr(reto.base, "INCIDENCIAS", tmp_path)
    r, _ = llamar(respuesta, "auto")
    assert "Cancelada" in r.content[0].text and not list(tmp_path.iterdir())
