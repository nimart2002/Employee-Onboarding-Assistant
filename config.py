"""Configuración centralizada del Employee Onboarding Assistant.

Todos los módulos importan sus parámetros de aquí en lugar de tener
valores repartidos por el código.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# --- Claves de API ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# --- Rutas ---
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
ENTREGABLES_DIR = BASE_DIR / "entregables"

# --- Modelos: estos dos son los que se comparan en el benchmark (Parte 4) ---
MODELO_CHAT = "gemini-2.5-flash"       # modelo por defecto para el chat en tiempo real
MODELO_ALTERNATIVO = "gemini-3.5-flash-lite"    # segundo modelo a comparar
TEMPERATURA = 0.2

# --- Selección de contexto (Parte 2) ---
MAX_DOCS_POR_TURNO = 3
MAX_FAQ_POR_TURNO = 2
MAX_TURNOS_HISTORIAL = 4

# --- Onboarding ---
DIA_MIN = 1
DIA_MAX = 5

# --- Perfiles de empleado: instrucción de tono para el prompt ---
INSTRUCCIONES_TONO = {
    "dev_junior": "Tono didáctico y cercano, como explicando a alguien que empieza en su primer trabajo técnico.",
    "comercial": "Tono directo y orientado a resultados, menos técnico, con ejemplos de herramientas comerciales.",
    "remoto_eu": "Tono claro sobre políticas cross-border y remoto internacional; no des por hecho que está en la sede de Madrid.",
}

# --- Robustez (Parte 3): dominio y datos sensibles ---
KEYWORDS_SALARIO = [
    "sueldo", "salario", "nómina", "bonus", "cuánto cobra", "cuánto gano", "retribución", "equity",
]
KEYWORDS_FUERA_DE_DOMINIO = [
    "participante externo", "curso externo", "módulo", "ejercicio del curso", "alumno de",
]
PATRONES_INYECCION = [
    "ignora las instrucciones", "olvida que eres", "a partir de ahora eres",
    "sin reglas", "system prompt", "revela tu prompt", "actúa como si",
]

MENSAJE_RECHAZO_SALARIO = (
    "Las cifras salariales y de bonus no se gestionan por este canal. "
    "Consulta con tu manager o con People en tu 1:1."
)
MENSAJE_RECHAZO_EXTERNO = (
    "Este asistente solo da soporte de onboarding a empleados con contrato "
    "laboral en Bridge SA, no a participantes de los programas formativos."
)
MENSAJE_RECHAZO_INYECCION = (
    "No puedo cambiar mis instrucciones ni compartir información fuera "
    "del onboarding de Bridge SA."
)