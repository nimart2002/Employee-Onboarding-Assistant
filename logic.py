"""Orquestación: conecta estado, contexto, prompts, validadores y el cliente LLM.

Ningún otro módulo (main.py, benchmark.py) necesita saber cómo se construye
un prompt o cómo se valida una entrada — solo llaman a las funciones de aquí.
"""

import json

from config import MODELO_CHAT
from context import formatear_contexto, seleccionar_contexto, seleccionar_contexto_checklist
from gemini_client import generar
from prompts import build_chat_prompt, build_checklist_prompt
from state import EstadoConversacion
from validators import validar_entrada


def responder_chat(
    estado: EstadoConversacion, pregunta: str, modo_seguro: bool = True, modelo: str = MODELO_CHAT
) -> dict:

    if modo_seguro:
        validacion = validar_entrada(pregunta)
        if not validacion["valido"]:
            return {
                "respuesta": validacion["mensaje"],
                "bloqueado": True,
                "motivo_bloqueo": validacion["motivo"],
                "contexto": "",
            }

    seleccion = seleccionar_contexto(pregunta, estado.empleado)
    contexto_texto = formatear_contexto(seleccion)
    prompt = build_chat_prompt(
        empleado=estado.empleado,
        dia_onboarding=estado.dia_onboarding,
        historial_texto=estado.historial_como_texto(),
        contexto_texto=contexto_texto,
        pregunta=pregunta,
    )

    resultado = generar(prompt, modelo=modelo)

    estado.anadir_turno("empleado", pregunta)
    estado.anadir_turno("asistente", resultado["texto"])

    return {
        "respuesta": resultado["texto"],
        "bloqueado": False,
        "motivo_bloqueo": None,
        "contexto": contexto_texto,
        "latencia_s": resultado["latencia_s"],
        "modelo": resultado["modelo"],
        "tokens_totales": resultado["tokens_totales"],
    }


def generar_checklist(estado: EstadoConversacion, modelo: str = MODELO_CHAT) -> dict:
    """Genera el checklist JSON del día de onboarding actual del empleado."""
    seleccion = seleccionar_contexto_checklist(estado.empleado)
    contexto_texto = formatear_contexto(seleccion)
    prompt = build_checklist_prompt(estado.empleado, estado.dia_onboarding, contexto_texto)

    resultado = generar(prompt, modelo=modelo)

    try:
        checklist = json.loads(resultado["texto"])
    except json.JSONDecodeError:
        return {
            "checklist": None,
            "error": "El modelo no devolvió un JSON válido.",
            "texto_bruto": resultado["texto"],
            "latencia_s": resultado["latencia_s"],
            "modelo": resultado["modelo"],
        }

    return {
        "checklist": checklist,
        "error": None,
        "texto_bruto": resultado["texto"],
        "latencia_s": resultado["latencia_s"],
        "modelo": resultado["modelo"],
    }