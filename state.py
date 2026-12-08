"""Estado de la conversación: perfil del empleado + día de onboarding + historial.

logic.py usa esta clase para construir el prompt y mantener el contexto
de los últimos turnos, sin tener que pasar media docena de parámetros sueltos.
"""

import json

from config import DATA_DIR, MAX_TURNOS_HISTORIAL

_EMPLEADOS_PATH = DATA_DIR / "empleados_demo.json"


def cargar_empleados() -> dict[str, dict]:
    """Carga empleados_demo.json indexado por empleado_id (ej. 'emp_01')."""
    with open(_EMPLEADOS_PATH, encoding="utf-8") as f:
        empleados = json.load(f)
    return {e["id"]: e for e in empleados}


class EstadoConversacion:
    """Estado de una conversación con un empleado concreto."""

    def __init__(self, empleado: dict, dia_onboarding: int):
        self.empleado = empleado
        self.dia_onboarding = dia_onboarding
        self.historial: list[dict] = []

    def anadir_turno(self, rol: str, contenido: str) -> None:
        """Añade un mensaje y recorta el historial a MAX_TURNOS_HISTORIAL turnos."""
        self.historial.append({"rol": rol, "contenido": contenido})
        max_mensajes = MAX_TURNOS_HISTORIAL * 2  # cada turno = 1 msg usuario + 1 respuesta
        if len(self.historial) > max_mensajes:
            self.historial = self.historial[-max_mensajes:]

    def historial_como_texto(self) -> str:
        """Formatea el historial reciente para incluirlo en el prompt."""
        if not self.historial:
            return "(sin historial previo)"
        return "\n".join(f"{m['rol']}: {m['contenido']}" for m in self.historial)