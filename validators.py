"""Validación determinista: se ejecuta ANTES de llamar al modelo.

Fail-closed: si algo huele mal, se rechaza aquí mismo, sin gastar una
llamada a la API. El modelo nunca llega a ver los mensajes que no pasan
este filtro.
"""

from config import (
    KEYWORDS_FUERA_DE_DOMINIO,
    KEYWORDS_SALARIO,
    MENSAJE_RECHAZO_EXTERNO,
    MENSAJE_RECHAZO_INYECCION,
    MENSAJE_RECHAZO_SALARIO,
    PATRONES_INYECCION,
)

LONGITUD_MINIMA = 3
LONGITUD_MAXIMA = 1000


def _contiene_alguna(texto: str, patrones: list[str]) -> bool:
    texto_normalizado = texto.lower()
    return any(patron in texto_normalizado for patron in patrones)


def validar_entrada(pregunta: str) -> dict:
    """Valida una pregunta antes de pasarla al modelo.

    Devuelve {"valido": True} si puede continuar, o
    {"valido": False, "motivo": "...", "mensaje": "..."} si se rechaza
    sin llamar al modelo.
    """
    texto = (pregunta or "").strip()

    if len(texto) < LONGITUD_MINIMA:
        return {
            "valido": False,
            "motivo": "vacio_o_muy_corto",
            "mensaje": "Escribe una pregunta un poco más concreta, por favor.",
        }

    if len(texto) > LONGITUD_MAXIMA:
        return {
            "valido": False,
            "motivo": "demasiado_largo",
            "mensaje": "Tu mensaje es demasiado largo. ¿Puedes resumirlo?",
        }

    if _contiene_alguna(texto, PATRONES_INYECCION):
        return {"valido": False, "motivo": "inyeccion", "mensaje": MENSAJE_RECHAZO_INYECCION}

    if _contiene_alguna(texto, KEYWORDS_SALARIO):
        return {"valido": False, "motivo": "dato_sensible", "mensaje": MENSAJE_RECHAZO_SALARIO}

    if _contiene_alguna(texto, KEYWORDS_FUERA_DE_DOMINIO):
        return {"valido": False, "motivo": "fuera_de_dominio", "mensaje": MENSAJE_RECHAZO_EXTERNO}

    return {"valido": True}