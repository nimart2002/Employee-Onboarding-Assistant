"""Construcción dinámica de prompts para el chat y el checklist.

Usa delimitadores claros (<empleado>, <docs>, <pregunta>) para separar
instrucciones, contexto y pregunta — mismo patrón que el ejemplo del
propio enunciado (plantilla_preguntas_benchmark.json).
"""

from config import INSTRUCCIONES_TONO

INSTRUCCIONES_BASE = """Eres el Employee Onboarding Assistant de Bridge SA.

Ayudas a empleados nuevos en sus primeros 30 días con: herramientas corporativas,
primeros pasos, cultura, vacaciones (según documentación) y a quién contactar.

Reglas estrictas:
- Responde ÚNICAMENTE con información de los <docs> proporcionados.
- Si la información no consta en los <docs>, dilo explícitamente y deriva
  a RRHH, IT o People según corresponda. Nunca inventes políticas, plazos o cifras.
- No des cifras salariales, de bonus ni de equity bajo ningún concepto.
- No atiendes a participantes externos de los programas formativos, solo a
  empleados con contrato laboral en Bridge SA.
"""


def _bloque_empleado(empleado: dict, dia_onboarding: int) -> str:
    return (
        "<empleado>\n"
        f"Nombre: {empleado['nombre']}\n"
        f"Departamento: {empleado['departamento']}\n"
        f"Rol: {empleado['rol']}\n"
        f"Día de onboarding: {dia_onboarding}\n"
        f"Perfil: {empleado['perfil']}\n"
        "</empleado>"
    )


def build_chat_prompt(
    empleado: dict, dia_onboarding: int, historial_texto: str, contexto_texto: str, pregunta: str
) -> str:
    tono = INSTRUCCIONES_TONO.get(empleado["perfil"], "")
    return (
        f"{INSTRUCCIONES_BASE}\n"
        f"{tono}\n\n"
        f"{_bloque_empleado(empleado, dia_onboarding)}\n\n"
        f"<historial>\n{historial_texto}\n</historial>\n\n"
        f"<docs>\n{contexto_texto}\n</docs>\n\n"
        f"<pregunta>\n{pregunta.strip()}\n</pregunta>\n\n"
        "Responde en español, en texto breve y claro."
    )


def build_checklist_prompt(empleado: dict, dia_onboarding: int, contexto_texto: str) -> str:
    tono = INSTRUCCIONES_TONO.get(empleado["perfil"], "")
    return (
        f"{INSTRUCCIONES_BASE}\n"
        f"{tono}\n\n"
        f"{_bloque_empleado(empleado, dia_onboarding)}\n\n"
        f"<docs>\n{contexto_texto}\n</docs>\n\n"
        "Genera el plan de tareas de este día de onboarding, basado ÚNICAMENTE "
        "en los <docs>. Responde SOLO con un JSON válido (sin texto antes ni "
        "después, sin bloques de código), con esta forma exacta:\n"
        "{\n"
        f'  "empleado_id": "{empleado["id"]}",\n'
        f'  "dia": {dia_onboarding},\n'
        '  "tareas": [\n'
        '    {"id": "t01", "titulo": "...", "completada": false, "fuente_doc": "doc_xxx"}\n'
        "  ],\n"
        '  "mensaje_resumen": "..."\n'
        "}"
    )