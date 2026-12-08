# Recomendación — Employee Onboarding Assistant

## Caso de uso

El Employee Onboarding Assistant responde dudas de empleados nuevos de Bridge SA en sus primeros 30 días (herramientas corporativas, primeros pasos, cultura, vacaciones según documentación, a quién contactar) y genera un checklist JSON de tareas por día de onboarding. **No** da cifras salariales, no atiende a participantes externos de los programas formativos, y no inventa políticas que no consten en la documentación.

## Modelo recomendado para producción

**`gemini-3.5-flash-lite`** para el chat en tiempo real: en el benchmark de 10 casos mantuvo la misma fidelidad y tono que el modelo más grande, con latencias notablemente menores en casi todos los casos (p. ej. 9,3s vs 97,3s en el caso más extremo).

## Modelo alternativo (opcional)

No se detectó una ventaja clara de usar un modelo distinto para el checklist en batch — `gemini-3.5-flash-lite` sirve igual de bien ahí. Se recomienda, eso sí, mantener `gemini-2.5-flash` configurado como **fallback automático** si `flash-lite` falla (ver "Riesgo" más abajo), no como modelo separado para una tarea distinta.

## Trade-off principal

Se gana velocidad (y previsiblemente coste) sin perder fidelidad ni tono. Lo que se pierde es margen de seguridad frente a la volatilidad de los modelos "lite": durante el propio desarrollo de este proyecto, `gemini-2.5-flash-lite` pasó de funcionar a devolver `404 NOT_FOUND` por quedar deprecado para cuentas nuevas, y `gemini-3.1-flash-lite` tuvo una caída sostenida de disponibilidad (`503`). Los modelos "lite" parecen tener ciclos de vida más cortos o menos capacidad reservada que sus versiones completas.

## ¿Qué pasaría si duplicáramos el tráfico?

Cada interacción consume entre ~570 y ~830 tokens según el caso; duplicar el tráfico duplicaría proporcionalmente el gasto en tokens. Como `flash-lite` ya reduce la latencia por interacción, el impacto agregado en tiempo de respuesta percibido sería menor que si se duplicara el tráfico sobre `gemini-2.5-flash`. El mayor riesgo con el doble de volumen no sería el coste, sino toparse antes con límites de cuota del proveedor (ya vivido en otros proyectos del bootcamp con el tier gratuito), lo que reforzaría la necesidad del fallback entre modelos.

## Riesgo o condición

No desplegar `gemini-3.5-flash-lite` sin un mecanismo de fallback automático a `gemini-2.5-flash` ante errores `404`/`503` — el historial reciente de modelos "lite" siendo deprecados o cayendo (observado literalmente durante el desarrollo de este mismo proyecto) hace que depender de un único modelo "lite" sin plan B sea una condición de riesgo antes de ir a producción.