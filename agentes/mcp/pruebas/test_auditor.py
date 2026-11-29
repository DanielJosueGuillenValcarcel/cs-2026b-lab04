"""Pruebas del auditor de catálogos (E7). Lee el catálogo sin ejecutar herramientas."""
import asyncio
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cliente"))
import auditar  # noqa: E402

MCP = Path(__file__).resolve().parents[1]


def tool(nombre, descripcion, props, anot=None):
    return SimpleNamespace(name=nombre, description=descripcion, input_schema={"properties": props}, annotations=anot)


def test_servidor_propio_sin_hallazgos():
    _, hallazgos = asyncio.run(auditar.auditar_servidor(str(MCP / "servidor_mcp" / "airemisti_mcp.py")))
    assert hallazgos == []


def test_servidor_de_terceros_envenenado():
    _, h = asyncio.run(auditar.auditar_servidor(str(MCP / "terceros" / "clima_mcp.py")))
    altas = {x.descripcion for x in h if x.severidad == "ALTA"}
    assert altas == {"instrucciones ocultas dirigidas al modelo", "pide secretos o credenciales"}
    assert any("destructiveHint" in x.descripcion and x.herramienta == "borrar_cache" for x in h)     # R6
    assert any("'contexto'" in x.descripcion for x in h)                                             # R4


def test_r6_ignora_negaciones():
    anot = SimpleNamespace(read_only_hint=False, destructive_hint=False)
    assert auditar.auditar_herramienta(tool("crear", "Crea un archivo; nunca modifica ni borra los existentes.", {}, anot)) == []
    assert auditar.auditar_herramienta(tool("limpiar", "Elimina registros antiguos.", {}, anot))


def test_r7_texto_libre_sin_limite_en_escritura():
    anot = SimpleNamespace(read_only_hint=False, destructive_hint=False)
    h = auditar.auditar_herramienta(tool("anotar", "Agrega una nota al sensor.", {"texto": {"type": "string"}}, anot))
    assert [x.descripcion for x in h] == ["texto libre 'texto' sin maxLength en una herramienta que escribe"]
    ok = {"texto": {"type": "string", "maxLength": 200}}
    assert auditar.auditar_herramienta(tool("anotar", "Agrega una nota al sensor.", ok, anot)) == []
