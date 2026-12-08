"""Selección de documentos y FAQ relevantes para una pregunta.

Sin vectores ni embeddings: con 16 FAQs y 13 docs, un filtro por
departamento + solapamiento de palabras clave es suficiente, y mucho
más simple de depurar que montar un RAG completo para esto.
"""

import json

from config import DATA_DIR, MAX_DOCS_POR_TURNO, MAX_FAQ_POR_TURNO

_DOCS_PATH = DATA_DIR / "onboarding_docs.json"
_FAQS_PATH = DATA_DIR / "faq_onboarding.json"

# Departamentos "universales": sus docs aplican a cualquier empleado,
# no solo a quien trabaje en ese departamento (IT y People dan soporte
# a toda la empresa; Engineering/Sales/Operations son específicos).
DEPARTAMENTOS_UNIVERSALES = {"it", "people"}

_docs_cache: list[dict] | None = None
_faqs_cache: list[dict] | None = None


def cargar_docs() -> list[dict]:
    global _docs_cache
    if _docs_cache is None:
        with open(_DOCS_PATH, encoding="utf-8") as f:
            _docs_cache = json.load(f)
    return _docs_cache


def cargar_faqs() -> list[dict]:
    global _faqs_cache
    if _faqs_cache is None:
        with open(_FAQS_PATH, encoding="utf-8") as f:
            _faqs_cache = json.load(f)
    return _faqs_cache


def _normalizar(texto: str) -> set[str]:
    return set(texto.lower().replace("¿", "").replace("?", "").replace(",", "").split())


def _puntuar(tags: list[str], titulo: str, palabras_pregunta: set[str]) -> int:
    palabras_item = _normalizar(" ".join(tags) + " " + titulo)
    return len(palabras_pregunta & palabras_item)


def _es_relevante_departamento(doc_departamento: str, empleado_departamento: str) -> bool:
    return doc_departamento in DEPARTAMENTOS_UNIVERSALES or doc_departamento == empleado_departamento


def seleccionar_contexto(pregunta: str, empleado: dict) -> dict:
    """Devuelve los docs/FAQ más relevantes para esta pregunta y este empleado.
    """
    depto = empleado["departamento"]
    palabras_pregunta = _normalizar(pregunta)

    candidatos_docs = [d for d in cargar_docs() if _es_relevante_departamento(d["departamento"], depto)]
    docs_puntuados = [(d, _puntuar(d.get("tags", []), d["titulo"], palabras_pregunta)) for d in candidatos_docs]
    docs_puntuados = sorted((par for par in docs_puntuados if par[1] > 0), key=lambda par: par[1], reverse=True)
    docs_seleccionados = [d for d, _ in docs_puntuados[:MAX_DOCS_POR_TURNO]]

    faqs_puntuadas = [(f, _puntuar(f.get("tags", []), f["pregunta"], palabras_pregunta)) for f in cargar_faqs()]
    faqs_puntuadas = sorted((par for par in faqs_puntuadas if par[1] > 0), key=lambda par: par[1], reverse=True)
    faqs_seleccionadas = [f for f, _ in faqs_puntuadas[:MAX_FAQ_POR_TURNO]]

    return {"docs": docs_seleccionados, "faqs": faqs_seleccionadas}


def formatear_contexto(seleccion: dict) -> str:
    """Convierte los docs/FAQ seleccionados en texto plano para el prompt."""
    partes = [f"[{d['id']}] {d['titulo']}: {d['cuerpo']}" for d in seleccion["docs"]]
    partes += [f"[{f['doc_id']}] P: {f['pregunta']} R: {f['respuesta_corta']}" for f in seleccion["faqs"]]
    if not partes:
        return "(sin documentación relevante encontrada)"
    return "\n".join(partes)

def seleccionar_contexto_checklist(empleado: dict) -> dict:
    """Para el checklist no hay una pregunta que filtrar por palabras clave:
    se usan todos los docs relevantes para el departamento del empleado
    (bienvenida, IT y el plan de 'primeros 5 días' de su departamento)."""
    depto = empleado["departamento"]
    docs = [d for d in cargar_docs() if _es_relevante_departamento(d["departamento"], depto)]
    return {"docs": docs, "faqs": []}