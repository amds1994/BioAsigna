# Evidencias de ejecución · 12 de diciembre de 2026

Las rutas son relativas a esta carpeta. Los comandos se ejecutan en la raíz de BioAsigna. Usar rutas de salida nuevas para cada repetición.

| Archivo | Tipo y contenido | Cómo verificar o reproducir |
|---|---|---|
| [Línea base](linea_base.json) | 20 respuestas originales con huellas SHA-256, semillas 1 y 42 | `python -m pytest tests/test_presupuesto.py -q` verifica las huellas. La generación original se registró en la bitácora. |
| [01 Arquitectura](01_arquitectura.svg) | Diagrama conceptual editable de los módulos implementados | Abrir el SVG y cotejar con `core/cognitive/`, `core/api.py` y `docs/motor.js`. |
| [02 Interfaz](web/02_interfaz.png) y [03 Datos](web/03_escenario.png) | Capturas reales de inicio y escenario previo | Prueba web, pasos de inicio y selección del caso 30 × 6. |
| [04 Original](web/04_original.png) y [05 Cognitivo](web/05_cognitivo.png) | Mismo caso, semilla 1, tope de 4.850 | Prueba web, dos ejecuciones contrastadas con CPython. |
| [06 Supervisión](web/06_metacognicion.png) | Estancamiento observado y segundo intento | Prueba web, tabla de decisiones del caso 30 × 6. |
| [07 Memoria](web/07_memoria.png) | Historial recuperado tras recargar | Prueba web, semilla 42 y tasa solicitada 0,17. |
| [08 Adaptación](web/08_adaptacion.png) | Ausencia, reducción de capacidad y altas | Prueba web, botón de cambios del escenario. |
| [09 Sobrecarga](web/09_infactibilidad.png) | Diagnóstico sin búsqueda | Prueba web, escenario de saturación. |
| [10 Comparación](web/10_comparacion.png) | Cinco métodos, escenario 20 × 5 | Prueba web, historial borrado y modo comparativo. |
| [11 Pruebas](11_pruebas.log) | Salida real de pytest | `python -X utf8 -m pytest -q` |
| [Manifiesto web](web/capturas.json) y [registro](web_local.log) | Fecha, origen, entradas y comprobaciones en Chrome local | `python build_web.py` y `node tests/web.cjs capturas_nuevas` con Chrome y Playwright disponibles. Sin despliegue. |
| [Entradas](experimento/entradas.json), [calibración](experimento/calibracion.csv), [memoria](experimento/memoria.json) | Tres instancias de entrenamiento y nueve de evaluación | `python -m experiments.actividad4 corrida_nueva` |
| [Mediciones](experimento/ejecuciones.csv), [trazas](experimento/trazas.jsonl), [óptimo](experimento/exacto.json) y [entorno](experimento/metadatos.json) | Ejecuciones CLI y movimientos por ID | Mismo comando. `python -m pytest tests/test_evidencias4.py -q` verifica los datos registrados. |
| [Resumen](experimento/analisis/resumen.csv), [pares](experimento/analisis/pares.csv) y [tabla](experimento/analisis/tabla.md) | Estadísticos y diferencias principal menos referencia | `python -m experiments.analisis4 corrida_nueva` después de la evaluación. |
| [Gráficas](experimento/analisis/) | PNG y SVG de calidad, factibilidad, tiempo, evaluaciones, dispersión, reasignación, activaciones y ablaciones | El mismo comando de análisis lee el CSV. |

E01 operación normal · E02 demanda adicional · E03 dos ausencias · E04 prioridades · E05 sobrecarga · E06 recurrencia · E07 heterogeneidad · E08 historial corrupto · EX enumeración exacta.

Las diferencias se calculan con J redondeado por el motor a seis decimales. La prueba de signos excluye empates. Los valores p son exploratorios. El reintento usa la semilla siguiente y puede compartir aleatoriedad con otra réplica. E04 conserva las cargas de E01. El voraz es determinista. Los tiempos CLI incluyen ejecución concurrente y se separan de las mediciones del navegador.
