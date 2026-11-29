"""Espía de stdio: se coloca entre el host y el servidor MCP, reenvía cada línea sin cambiarla y la guarda
con su hora y dirección en un archivo JSONL.

Uso:  python espia.py trazas/mcp_trafico.jsonl -- python ../servidor_mcp/airemisti_mcp.py
En un host basta con poner este comando en lugar del comando del servidor.
"""
import json
import subprocess
import sys
import threading
import time


def main():
    sep = sys.argv.index("--")
    archivo, comando = sys.argv[1], sys.argv[sep + 1:]
    servidor = subprocess.Popen(comando, stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0)
    candado, t0 = threading.Lock(), time.perf_counter()
    salida = open(archivo, "w", encoding="utf-8")

    def registrar(direccion, linea):
        try:
            mensaje = json.loads(linea)
        except ValueError:
            mensaje = {"texto_no_json": linea.decode("utf-8", "replace")}
        with candado:
            salida.write(json.dumps({"t_ms": round((time.perf_counter() - t0) * 1000, 2), "dir": direccion,
                                     "bytes": len(linea), "msg": mensaje}, ensure_ascii=False) + "\n")
            salida.flush()

    def host_a_servidor():
        for linea in sys.stdin.buffer:
            registrar("host→servidor", linea.rstrip(b"\n"))
            servidor.stdin.write(linea)
            servidor.stdin.flush()
        servidor.stdin.close()

    threading.Thread(target=host_a_servidor, daemon=True).start()
    for linea in servidor.stdout:
        registrar("servidor→host", linea.rstrip(b"\n"))
        sys.stdout.buffer.write(linea)
        sys.stdout.buffer.flush()
    servidor.wait()
    salida.close()


if __name__ == "__main__":
    main()
