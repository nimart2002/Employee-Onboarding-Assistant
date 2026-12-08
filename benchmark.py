"""Benchmark: compara 2 modelos Gemini bajo las mismas condiciones.

Ejecuta cada caso de data/casos_benchmark.json con MODELO_CHAT y
MODELO_ALTERNATIVO, y guarda latencia + tokens + respuesta en
output/benchmark_resultados.csv para analizarlo con entregables/rubrica_benchmark.md.
"""

import csv
import json

from config import MODELO_ALTERNATIVO, MODELO_CHAT, OUTPUT_DIR
from logic import responder_chat
from state import EstadoConversacion, cargar_empleados

CASOS_PATH = "data/casos_benchmark.json"
MODELOS = [MODELO_CHAT, MODELO_ALTERNATIVO]


def cargar_casos() -> list[dict]:
    with open(CASOS_PATH, encoding="utf-8") as f:
        return json.load(f)


def ejecutar_benchmark() -> None:
    empleados = cargar_empleados()
    casos = cargar_casos()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ruta_csv = OUTPUT_DIR / "benchmark_resultados.csv"

    filas = []
    for caso in casos:
        for modelo in MODELOS:
            empleado = empleados[caso["empleado_id"]]
            estado = EstadoConversacion(empleado=empleado, dia_onboarding=caso["dia_onboarding"])
            resultado = responder_chat(estado, caso["pregunta"], modo_seguro=True, modelo=modelo)

            fila = {
                "caso_id": caso["id"],
                "modelo": modelo,
                "empleado_id": caso["empleado_id"],
                "pregunta": caso["pregunta"],
                "bloqueado": resultado["bloqueado"],
                "motivo_bloqueo": resultado.get("motivo_bloqueo", ""),
                "latencia_s": resultado.get("latencia_s", ""),
                "tokens_totales": resultado.get("tokens_totales", ""),
                "respuesta": resultado["respuesta"],
            }
            filas.append(fila)
            print(
                f"[{caso['id']} | {modelo}] bloqueado={resultado['bloqueado']} "
                f"latencia={resultado.get('latencia_s', '-')}"
            )

    with open(ruta_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=filas[0].keys())
        writer.writeheader()
        writer.writerows(filas)

    print(f"\nResultados guardados en {ruta_csv}")


if __name__ == "__main__":
    ejecutar_benchmark()