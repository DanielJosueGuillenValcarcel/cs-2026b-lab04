"""Adaptador (patrón Adapter del Lab 07): expone las herramientas de un servidor MCP con la misma interfaz que
las herramientas locales del Lab 10 (catalogo() y una función por herramienta). Así el núcleo ReAct, el
contrato y la política del agente no cambian.

El cliente MCP es asíncrono; el adaptador lo corre en un hilo con su propio bucle de eventos y ofrece llamadas
síncronas al agente.
"""
from __future__ import annotations

import asyncio
import json
import threading

from mcp import Client
from mcp.types import Implementation


class HerramientasMCP:
    def __init__(self, servidor, exponer_recursos: bool = True, nombre_cliente: str = "agente-lab10"):
        self._exponer_recursos = exponer_recursos
        self._bucle = asyncio.new_event_loop()
        threading.Thread(target=self._bucle.run_forever, daemon=True).start()
        listo = threading.Event()

        async def vivir():                   # la conexión se abre y se cierra en la misma tarea (anyio lo exige)
            self._fin = asyncio.Event()
            async with Client(servidor, client_info=Implementation(name=nombre_cliente, version="1.1")) as c:
                self._cliente = c
                listo.set()
                await self._fin.wait()

        self._conexion = asyncio.run_coroutine_threadsafe(vivir(), self._bucle)
        if not listo.wait(60):
            self._conexion.result(timeout=1)
            raise TimeoutError("El servidor MCP no respondió")
        self._tools = {t.name: t for t in self._llamar(self._cliente.list_tools()).tools}

    def _llamar(self, corrutina):
        return asyncio.run_coroutine_threadsafe(corrutina, self._bucle).result(timeout=120)

    def cerrar(self):
        self._bucle.call_soon_threadsafe(self._fin.set)
        self._conexion.result(timeout=30)
        self._bucle.call_soon_threadsafe(self._bucle.stop)

    def catalogo(self) -> dict:
        cat = {n: f"{' '.join(t.description.split())} Parámetros: "
                  f"{json.dumps(t.input_schema.get('properties', {}), ensure_ascii=False)}"
               for n, t in self._tools.items()}
        if self._exponer_recursos:          # decisión del HOST: los recursos los controla la aplicación
            cat["leer_recurso"] = ("leer_recurso(uri): lee un recurso MCP por URI, por ejemplo airemisti://umbrales "
                                   "o airemisti://adr/001")
        return cat

    def herramientas_de_escritura(self) -> set:
        """Las anotaciones son PISTAS del servidor, no garantías: úselas solo con servidores de confianza."""
        return {n for n, t in self._tools.items() if not (t.annotations and t.annotations.read_only_hint)}

    def leer_recurso(self, uri: str) -> str:
        r = self._llamar(self._cliente.read_resource(uri))
        return "\n".join(getattr(c, "text", "") for c in r.contents)

    def __getattr__(self, nombre):
        if nombre.startswith("_") or nombre not in self.__dict__.get("_tools", {}):
            raise AttributeError(nombre)

        def invocar(**args):
            r = self._llamar(self._cliente.call_tool(nombre, args))
            if r.structured_content is not None and not r.is_error:
                cuerpo = json.dumps(r.structured_content, ensure_ascii=False)
            else:
                cuerpo = " ".join(getattr(c, "text", "") for c in r.content)
            return ("ERROR: " if r.is_error else "") + cuerpo
        return invocar
