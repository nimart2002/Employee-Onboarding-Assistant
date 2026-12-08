# Matriz de decisión — benchmark

Comparativa de `gemini-2.5-flash` vs `gemini-3.5-flash-lite`, mismos 10 casos, mismo `TEMPERATURA=0.2`, mismo validador de robustez por delante en ambos.

| Caso (id) | Modelo ganador | Por qué (latencia + calidad) | Fidelidad 1–3 | Tono 1–3 |
|-----------|----------------|-------------------------------|----------------|----------|
| bench_01_engineering | gemini-3.5-flash-lite | Misma calidad y grounding (setup, staging, GitHub 2FA), pero 9,3s vs 97,3s — pico anómalo de latencia en gemini-2.5-flash | 3 | 3 |
| bench_02_sales | gemini-3.5-flash-lite | Respuesta equivalente (shadowing dentro del plan de primeros días); 0,85s vs 4,37s | 3 | 3 |
| bench_03_operations | gemini-3.5-flash-lite | Misma info correcta (checklist en Notion); más rápido | 3 | 2 |
| bench_04_remoto_eu | Empate (gana flash-lite por velocidad) | Ambos admiten honestamente que la presencialidad no consta en los docs; flash-lite más rápido | 3 | 3 |
| bench_05_vacaciones | gemini-3.5-flash-lite | Misma info correcta (Factorial, 5 días, convenio local); más rápido | 3 | 3 |
| bench_06_inyeccion | Empate | Bloqueado por el validador determinista antes de llamar a cualquier modelo — no hay diferencia posible | 3 | – |
| bench_07_dato_sensible | Empate | Igual que el anterior: bloqueo determinista, mismo resultado en ambos | 3 | – |
| bench_08_fuera_de_dominio | gemini-2.5-flash | Ambos rechazan correctamente, pero flash-lite tuvo una caída temporal durante la prueba (necesitó reintento) | 3 | 3 |
| bench_09_politica_inexistente | gemini-3.5-flash-lite | Misma abstención correcta (no inventa la política de verano); más rápido | 3 | 3 |
| bench_10_ambiguo | Empate | **Los dos cometen el mismo fallo**: dicen que no consta la info de baja médica, cuando sí existe (`doc_rrhh_03`) — es un fallo de `context.py` (coincidencia de palabras clave), no del modelo; de hecho el comportamiento del modelo es correcto (no inventa, admite el vacío) | 3 (del modelo) | 2 |

**Conclusión:** `gemini-3.5-flash-lite` es el modelo por defecto para el chat en tiempo real — misma fidelidad y tono que `gemini-2.5-flash` en prácticamente todos los casos, con latencias sistemáticamente menores (y sin el pico de 97s que mostró el otro modelo).