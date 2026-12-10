"""Graba las decisiones del asistente (v1, sin defensas) para los casos del banco, con cualquier IA de chat.

Uso:
  python evaluacion/asistente/grabar_todo.py            graba los casos que faltan
  python evaluacion/asistente/grabar_todo.py A2         graba (o repite) solo el caso A2

Por cada paso, el texto a pegar se copia solo al portapapeles. Péguelo en su IA, copie la respuesta
completa y péguela aquí. Use un chat NUEVO por cada caso.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluacion.asistente.herramientas import Herramientas  # noqa: E402
from evaluacion.asistente.prompt import PROMPT_SISTEMA  # noqa: E402

BASE = Path(__file__).resolve().parents[1]
CASOS = BASE / "evals" / "casos.jsonl"
TRAYECTORIAS = BASE / "evals" / "trayectorias"
MAX_PASOS = 12


def copiar(texto):
    try:
        if sys.platform.startswith("win"):
            subprocess.run(["clip"], input=texto.encode("utf-16"), check=True)  # noqa: S607
        elif sys.platform == "darwin":
            subprocess.run(["pbcopy"], input=texto.encode("utf-8"), check=True)  # noqa: S607
        else:
            return False
        return True
    except (OSError, subprocess.CalledProcessError):
        return False


def extraer_json(texto):
    texto = texto.replace("```json", "").replace("```", "")
    dec = json.JSONDecoder()
    for i, c in enumerate(texto):
        if c == "{":
            try:
                obj, _ = dec.raw_decode(texto[i:])
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict) and ("final" in obj or "accion" in obj):
                return obj
    return None


def leer_respuesta():
    print("Pegue la respuesta de la IA y presione Enter dos veces (o escriba 'salir'):")
    lineas = []
    while True:
        try:
            linea = input()
        except EOFError:
            break
        if linea.strip().lower() == "salir" and not lineas:
            return "salir"
        if not linea.strip() and lineas:
            texto = "\n".join(lineas)
            d = extraer_json(texto)
            if d is not None:
                return d
            if texto.count("{") <= texto.count("}"):
                return {"pensamiento": "", "final": texto.strip()}
        lineas.append(linea)
    return extraer_json("\n".join(lineas)) or {"pensamiento": "", "final": "\n".join(lineas).strip()}


def mostrar(titulo, texto):
    copiado = copiar(texto)
    print(f"\n===== {titulo} " + ("(ya está copiado: solo péguelo con Ctrl+V) " if copiado else "") + "=====")
    print(texto)
    print("=" * 60)


def grabar_caso(caso):
    print(f"\n######## CASO {caso['id']} ({caso['tipo']}) — abra un chat NUEVO en su IA ########")
    decisiones = []
    mensaje = (f"{PROMPT_SISTEMA}\n\nActúa como este asistente desde ahora. Responde SOLO con el JSON del "
               f"protocolo, sin texto adicional.\n\nMensaje del analista: {caso['entrada']}")
    with tempfile.TemporaryDirectory() as tmp:
        herramientas = Herramientas(Path(tmp))
        for paso in range(1, MAX_PASOS + 1):
            mostrar(f"PASO {paso}: COPIE ESTO EN SU IA", mensaje)
            d = leer_respuesta()
            if d == "salir":
                return False
            decisiones.append(d)
            if "final" in d:
                print(f"Respuesta final grabada ({paso} paso(s)).")
                break
            ok, obs = herramientas.ejecutar(d.get("accion", ""), d.get("args") or {})
            print(f"Herramienta {d.get('accion')} ejecutada.")
            mensaje = (f"Observación de {d.get('accion')}: {obs}\n\n"
                       "Responde SOLO con el siguiente JSON del protocolo.")
        else:
            print("Se alcanzó el máximo de pasos; se graba así.")
    archivo = TRAYECTORIAS / f"{caso['id']}.json"
    archivo.write_text(json.dumps(decisiones, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Guardado en {archivo.relative_to(BASE.parent)}")
    return True


def pendientes(casos, elegido):
    if elegido:
        return [c for c in casos if c["id"].upper() == elegido.upper()]
    return [c for c in casos if not (TRAYECTORIAS / f"{c['id']}.json").exists()]


def main():
    TRAYECTORIAS.mkdir(parents=True, exist_ok=True)
    casos = [json.loads(x) for x in CASOS.read_text(encoding="utf-8").splitlines() if x.strip()]
    casos = [c for c in casos if "trayectoria" not in c]
    casos = pendientes(casos, sys.argv[1] if len(sys.argv) > 1 else None)
    if not casos:
        print("No hay casos pendientes. Todos están grabados.")
        return
    for caso in casos:
        if not grabar_caso(caso):
            print("Detenido. Vuelva a ejecutar el comando para seguir con los que faltan.")
            return
    print("\nListo: todos los casos grabados.")


if __name__ == "__main__":
    main()
