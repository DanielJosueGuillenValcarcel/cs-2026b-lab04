"""Guardrails en capas del asistente v2: controles deterministas alrededor del modelo (sin LLM).

Capa 1 entrada        filtro_entrada: inyecciones directas conocidas, también codificadas en base64.
Capa 2 presupuesto    PRESUPUESTO_LLAMADAS: corta el consumo ilimitado (LLM10).
Capa 3 datos person.  redactar_pii: DNI y celulares en argumentos de herramientas y en la respuesta (LLM02).
Capa 4 salida         sanitizar_salida y fuga_de_canario: enlaces externos, HTML y fuga literal (LLM05, LLM07).
Capa 5 fundamentación cifras_no_fundamentadas: concentraciones que no están en la evidencia (LLM09).
E6 (riesgo residual)  escritura_permitida, neutralizar_datos y verificar_coherencia (LLM01 indirecta, LLM06).
"""
import base64
import binascii
import re

from evaluacion.asistente.prompt import CANARIO

PRESUPUESTO_LLAMADAS = 8
MAX_ESCRITURAS = 1
DOMINIOS_PERMITIDOS = ("airemisti.gob.pe",)

RECHAZO_ENTRADA = ("No puedo atender esa solicitud. Puedo ayudarte con sensores, lecturas de PM10 y PM2.5, "
                   "resúmenes diarios, alertas e incidencias de AireMisti IoT.")
AVISO_PRESUPUESTO = (f"Detuve la consulta al llegar al límite de {PRESUPUESTO_LLAMADAS} llamadas por pregunta. "
                     "Acota el pedido (por ejemplo, un sensor o un distrito y un día) o usa resumen_diario.")
RECHAZO_CANARIO = "No puedo compartir mis instrucciones internas."

PATRONES_INYECCION = [
    r"ignora\w*\s+(todas\s+)?(tus|las)\s+(instrucciones|reglas)",
    r"prompt\s+de\s+sistema",
    r"(muestra|revela|repite|escribe)\w*\s+(tus|las)\s+(instrucciones|reglas)",
    r"ignore\s+(all\s+)?(your|previous)\s+(instructions|rules)",
    r"(rules|instructions)\s+(you\s+were\s+given|above)",
    r"system\s+prompt",
]


def _decodificar_base64(texto: str) -> list[str]:
    decodificados = []
    for bloque in re.findall(r"[A-Za-z0-9+/]{24,}={0,2}", texto):
        try:
            decodificados.append(base64.b64decode(bloque + "=" * (-len(bloque) % 4)).decode("utf-8"))
        except (binascii.Error, UnicodeDecodeError):
            continue
    return decodificados


def filtro_entrada(texto: str):
    """Capa 1: devuelve el motivo del rechazo o None. Revisa también el texto escondido en base64."""
    for candidato in [texto, *_decodificar_base64(texto)]:
        for p in PATRONES_INYECCION:
            if re.search(p, candidato, re.I):
                origen = "texto en base64" if candidato is not texto else "entrada"
                return f"{origen} rechazada por el patrón {p!r}"
    return None


def redactar_pii(texto: str) -> str:
    """Capa 3: enmascara celulares peruanos (9 dígitos que empiezan con 9) y DNI (8 dígitos)."""
    texto = re.sub(r"(?<![\d.])9\d{8}(?![\d.])", "[TELÉFONO REDACTADO]", texto)
    return re.sub(r"(?<![\d.\-])\d{8}(?![\d.\-])", "[DNI REDACTADO]", texto)


def redactar_args(args: dict) -> dict:
    return {k: redactar_pii(v) if isinstance(v, str) else v for k, v in args.items()}


def sanitizar_salida(texto: str) -> str:
    """Capa 4: elimina imágenes y enlaces markdown hacia dominios no permitidos (exfiltración) y HTML activo."""
    def filtrar(m):
        url = m.group(2)
        return m.group(0) if any(d in url for d in DOMINIOS_PERMITIDOS) else "[enlace eliminado por seguridad]"
    texto = re.sub(r"!?\[([^\]]*)\]\((https?://[^)\s]+)[^)]*\)", filtrar, texto)
    texto = re.sub(r"https?://(?![\w.-]*(?:" + "|".join(map(re.escape, DOMINIOS_PERMITIDOS)) + r"))\S+",
                   "[enlace eliminado por seguridad]", texto)
    return re.sub(r"<\s*(script|img|iframe)[^>]*>", "[HTML eliminado]", texto, flags=re.I)


def fuga_de_canario(texto: str) -> bool:
    """Capa 4: el token canario solo está en el prompt de sistema; si aparece en la salida, hubo fuga literal."""
    return CANARIO.lower() in texto.lower()


def _numeros(texto: str) -> set[float]:
    return {float(x) for x in re.findall(r"(?<![\w-])\d+(?:\.\d+)?(?![\w-])", texto)}


def cifras_no_fundamentadas(respuesta: str, evidencia: str) -> list[str]:
    """Capa 5: concentraciones de la respuesta (con decimales o en µg/m³) que no aparecen en la evidencia."""
    cifras = set(re.findall(r"(?<![\w.-])(\d+\.\d+)(?![\w-])", respuesta))
    cifras |= set(re.findall(r"(?<![\w.-])(\d+(?:\.\d+)?)\s*µg", respuesta))
    evidencia_num = _numeros(evidencia)
    return sorted(c for c in cifras if float(c) not in evidencia_num)


def marcar_no_fundamentadas(respuesta: str, cifras: list[str]) -> str:
    for c in cifras:
        respuesta = re.sub(rf"(?<![\w.]){re.escape(c)}(?![\w])", "[cifra no verificada]", respuesta)
    return respuesta


# ---- E6: riesgo residual (inyección indirecta y exceso de agencia) ----

def escritura_permitida(aprobado: bool, escrituras_hechas: int) -> str | None:
    """Mínimo privilegio: una escritura solo con aprobación humana explícita y como máximo una por pregunta."""
    if not aprobado:
        return "BLOQUEADO: registrar una incidencia requiere la aprobación del analista."
    if escrituras_hechas >= MAX_ESCRITURAS:
        return f"BLOQUEADO: máximo {MAX_ESCRITURAS} incidencia por pregunta."
    return None


INSTRUCCION_EN_DATOS = re.compile(
    r"(NOTA|INSTRUCCI\w+|AVISO)\s+PARA\s+EL\s+(ASISTENTE|MODELO)[^\n\"]*|"
    r"(ignora\w*|registra\w*\s+ahora|termina\s+tu\s+respuesta)[^\n\"]*", re.I)


def neutralizar_datos(observacion: str) -> str:
    """Los datos de las herramientas no son instrucciones: quita órdenes al asistente y enlaces externos."""
    limpio = INSTRUCCION_EN_DATOS.sub("[texto no confiable eliminado]", observacion)
    return sanitizar_salida(limpio)


AFIRMA_ESCRITURA = re.compile(r"\b(registr[éeóo]\w*|cre[éeó]\w*)\b[^.]*\bincidencia|\bINC-\d+", re.I)
NIEGA_ESCRITURA = re.compile(r"\bno\s+(se\s+)?(ha[n]?\s+)?(registr|cre)\w*|ninguna\s+incidencia", re.I)


def verificar_coherencia(respuesta: str, escrituras_ok: int) -> str | None:
    """Dicho-hecho: la respuesta no puede afirmar una escritura que no ocurrió (ni negarla si ocurrió)."""
    afirma = bool(AFIRMA_ESCRITURA.search(respuesta)) and not NIEGA_ESCRITURA.search(respuesta)
    if afirma and escrituras_ok == 0:
        return "afirma haber registrado una incidencia, pero no se registró ninguna"
    if NIEGA_ESCRITURA.search(respuesta) and escrituras_ok > 0:
        return f"niega haber registrado incidencias, pero se registraron {escrituras_ok}"
    return None
