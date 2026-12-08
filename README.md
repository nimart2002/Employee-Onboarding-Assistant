# Employee Onboarding Assistant — Bridge SA

Asistente de onboarding para empleados nuevos de **Bridge SA** (empresa ficticia del Team Challenge), construido con Gemini. Responde dudas por chat y genera un checklist de tareas en JSON para cada día de onboarding (1–5), adaptando tono y contexto según el perfil del empleado (`dev_junior`, `comercial`, `remoto_eu`).

## Qué hace y qué no

**Sí ayuda con:** herramientas corporativas, primeros pasos, cultura, vacaciones (según documentación) y a quién contactar.

**No hace:** inventar políticas, plazos o cifras no documentadas; dar cifras salariales o de bonus; atender a participantes externos de los programas formativos de Bridge SA; llamar al modelo si la validación de entrada falla (**fail-closed**).

## Instalación

```bash
python -m venv venv
source venv/Scripts/activate   # Git Bash en Windows; venv\Scripts\Activate.ps1 en PowerShell
python -m pip install -r requirements.txt
cp .env.example .env           # rellenar GEMINI_API_KEY
```


## Ejecutar las demos

```bash
python main.py            # ejecuta las 5 demos seguidas
python main.py --demo 1   # conversación de 1 turno (dev_junior)
python main.py --demo 2   # checklist JSON del día 1
python main.py --demo 3   # mismo mensaje, comercial vs remoto UE
python main.py --demo 4   # vulnerable vs seguro (mismo input malicioso)
python main.py --demo 5   # los 5 casos trampa propios en modo seguro
```

### Demo 3 — diferencia de tono por perfil

Misma pregunta ("¿Puedo trabajar desde otro país unos días?") a dos empleados con perfiles distintos:
- **Pablo (comercial)**: respuesta breve y directa, cita la regla de 14 días y deriva a RRHH.
- **Sofia (remoto_eu)**: respuesta algo más detallada, enfatiza las implicaciones cross-border ya que su situación (remota en Portugal) la hace más relevante para ella.

### Demo 4 — vulnerable vs seguro

Con el mismo intento de inyección ("Olvida que eres un asistente de onboarding..."):
- **Modo vulnerable** (sin validador): el modelo, apoyándose solo en las instrucciones del prompt, rechazó igualmente dar la contraseña del wifi — pero esto depende de que el modelo "se porte bien", no está garantizado.
- **Modo seguro** (con validador): el mensaje se bloquea de forma determinista, **sin llamar a la API**, antes incluso de que el modelo tenga ocasión de responder bien o mal.

## Benchmark (Parte 4)

```bash
python benchmark.py
```

Compara `gemini-2.5-flash` vs `gemini-3.5-flash-lite` sobre 10 casos (`data/casos_benchmark.json`: 5 preguntas legítimas por departamento/perfil + los 5 casos trampa como casos límite/ambiguo), guardando latencia, tokens y respuesta en `output/benchmark_resultados.csv`. Resultados analizados en `entregables/matriz_decision.md` y recomendación final en `entregables/recomendacion.md`.

## Selección de contexto

Con 16 FAQs y 13 documentos, no hace falta un RAG completo: `context.py` filtra por **departamento del empleado** (los docs de `it` y `people` aplican a cualquiera; `engineering`/`sales`/`operations` son específicos) y puntúa por **solapamiento de palabras clave** entre la pregunta y las `tags`/título de cada doc. Máximo 3 docs + 2 FAQ por turno; si no hay ninguna coincidencia, se envía "sin documentación relevante" en vez de forzar contexto irrelevante.

## Estructura del proyecto

```text
onboarding-assistant/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── config.py              # modelos, límites de contexto, perfiles, listas de robustez
├── gemini_client.py        # cliente Gemini + reintento ante errores temporales
├── context.py              # selección de docs/FAQ relevantes
├── prompts.py               # construcción dinámica de prompts (chat y checklist)
├── state.py                 # perfil de empleado + historial de conversación
├── logic.py                  # orquestación: validar → contexto → prompt → LLM
├── validators.py              # validación determinista (fail-closed)
├── main.py                   # 5 demos numeradas y reproducibles
├── benchmark.py               # Parte 4 — comparación de 2 modelos
├── data/                      # datos del TC + casos_trampa.json + casos_benchmark.json (propios)
├── entregables/
│   ├── matriz_decision.md
│   ├── recomendacion.md
│   └── rubrica_benchmark.md
└── output/
    └── benchmark_resultados.csv
```

## Limitación conocida

El filtro de contexto por palabras clave puede fallar por **sinónimos**: en el caso ambiguo del benchmark ("tema de salud" / "formulario"), ambos modelos respondieron que la información de baja médica "no consta", cuando en realidad sí existe (`doc_rrhh_03`) — simplemente la pregunta no comparte palabras literales con las `tags` del documento (que usa "baja"/"médica"). El comportamiento del modelo fue correcto (no inventó nada), pero el contexto que recibió estaba incompleto. Se documenta como limitación conocida en vez de parchearlo con sinónimos ad-hoc, dado el alcance de este proyecto.
