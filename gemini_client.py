"""Cliente Gemini compartido para el Employee Onboarding Assistant.

Centraliza la creación del cliente (un único Client para todo el proceso)
y mide latencia/tokens en cada llamada — necesario para el benchmark.
"""

import time

from google import genai

from config import GEMINI_API_KEY, TEMPERATURA

_client: genai.Client | None = None

MAX_REINTENTOS = 3


def get_client() -> genai.Client:
    global _client
    if _client is None:
        if not GEMINI_API_KEY:
            raise RuntimeError("Falta GEMINI_API_KEY. Copia .env.example a .env y rellénala.")
        _client = genai.Client()
    return _client


def generar(prompt: str, modelo: str, temperatura: float = TEMPERATURA) -> dict:
    """Llama al modelo y devuelve texto + métricas (latencia, tokens).

    Reintenta con espera si el modelo responde con un error temporal
    (503 UNAVAILABLE, 429 RESOURCE_EXHAUSTED).
    """
    client = get_client()
    for intento in range(MAX_REINTENTOS):
        try:
            inicio = time.perf_counter()
            respuesta = client.models.generate_content(
                model=modelo,
                contents=prompt,
                config={"temperature": temperatura},
            )
            latencia_s = time.perf_counter() - inicio
            break
        except Exception as e:
            es_temporal = any(s in str(e) for s in ("UNAVAILABLE", "RESOURCE_EXHAUSTED", "503", "429"))
            if es_temporal and intento < MAX_REINTENTOS - 1:
                espera = 5 * (intento + 1)
                print(f"  Modelo no disponible temporalmente. Esperando {espera}s (intento {intento + 1}/{MAX_REINTENTOS})...")
                time.sleep(espera)
                continue
            raise

    uso = respuesta.usage_metadata
    return {
        "texto": (respuesta.text or "").strip(),
        "modelo": modelo,
        "latencia_s": round(latencia_s, 3),
        "tokens_entrada": uso.prompt_token_count if uso else None,
        "tokens_salida": uso.candidates_token_count if uso else None,
        "tokens_totales": uso.total_token_count if uso else None,
    }