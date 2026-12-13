# BioAsigna Cognitive

BioAsigna recomienda cómo repartir solicitudes sintéticas entre funcionarios activos con las competencias y el tiempo necesarios. Muestra cargas, colas por prioridad y los motivos de cada ajuste de búsqueda. La decisión final queda en manos de una persona.

[Informe técnico](evidencias/actividad4/INFORME_TECNICO.md) · [Índice de evidencias](evidencias/actividad4/evidencias.md) · [Contrastes](evidencias/actividad4/sintesis/contrastes.csv) · [Capturas actuales](evidencias/actividad4/web_4_0_1/)

## Ejecución local

Desde la raíz, con Python 3.13 y Git disponibles, ejecutar lo siguiente.

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python build_web.py
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Abrir [BioAsigna en el equipo local](http://127.0.0.1:8000/). El navegador descarga Pyodide 0.26.4 de jsDelivr. El servidor solo entrega archivos estáticos. El motor corre en un trabajador web. Seleccionar escenario, estrategia y parámetros, y pulsar **Ejecutar optimización**. Para probar una ausencia, ejecutar primero el escenario de cambio de entorno y aplicar sus cambios.

| Opción | Comportamiento |
|---|---|
| AG original sin tope | Llamada histórica con población y generaciones configuradas. La API conserva esta ruta al omitir `modo`. |
| AG original con tope | Mantiene los operadores originales y limita las evaluaciones, incluidas las posteriores a reparación. |
| Cognitivo | Detecta eventos, recupera una tasa si procede y supervisa la búsqueda. Los controles permiten desactivar memoria y supervisión. |
| Comparar estrategias | Contrasta el cognitivo, el AG acotado, el AG con mutación según tamaño, la búsqueda local y el voraz. El voraz es determinista. |

La web parte del historial local de ese origen. Para empezar sin experiencias, pulsar **Borrar historial**. La clave `bioasigna.memoria.v1` conserva hasta 40 registros con perfil agregado, tasa de mutación, tope y métricas. Cambiar de puerto cambia el origen. El navegador avisa cuando no puede guardar. La exportación JSON del resultado no permite importar memoria. La evaluación de consola utiliza su propio historial calibrado y congelado.

## Qué optimiza

Para cada activo, la ocupación es `u = (pendiente + nueva) / capacidad`. El motor minimiza `J = 0,6 × max(u) + 0,4 × σ(u)`, con desviación poblacional. Cada solicitud requiere una persona competente. La carga nueva no supera `max(0, capacidad − pendiente)`. La prioridad ordena la cola de cada responsable. El costo no penaliza reasignaciones.

- `factible` indica una asignación completa que cumple las restricciones.
- `infactible_demostrada` identifica una condición necesaria incumplida.
- `sin_solucion_encontrada` indica que la búsqueda terminó sin un reparto válido. La posibilidad de una solución sigue abierta.

Solo se comparan costos de repartos válidos de la misma instancia.

## Reproducir las mediciones

Cada comando de generación requiere un destino nuevo. En el segundo comando, el análisis crea la subcarpeta `analisis` dentro de la ejecución del primero. Usar nombres distintos si ya existen. Los ensayos completos duran varios minutos.

```bash
python -m experiments.actividad4 corrida_principal
python -m experiments.analisis4 corrida_principal
python -m experiments.complementario corrida_150x12
python -m experiments.analisis4 corrida_150x12
python -m experiments.control_ausencias corrida_ausencias
python -m experiments.sintesis4 contrastes_nuevos
python -m experiments.reproducir_historico copia_historica
```

Los dos controles posteriores leen la memoria archivada en [experimento](evidencias/actividad4/experimento/). El control de ausencias también comprueba los repartos originales de E01. La síntesis lee los tres conjuntos **archivados**. La reproducción histórica necesita el objeto Git `1844c74` y ejecuta el código original en una copia temporal. Ejecutar directamente `experiments/run_experiments.py` en la raíz escribiría sobre las evidencias antiguas.

Para probar la web con Node.js, Playwright y Chrome instalados, usar `node tests/web.cjs capturas_nuevas`. El paquete `playwright` debe estar disponible para Node. La prueba crea un servidor de bucle local y contrasta con CPython los resultados sin tiempos. El [registro web](evidencias/actividad4/web_4_0_1.log) y el [registro de pytest](evidencias/actividad4/pruebas_finales.log) corresponden a la verificación local. Esta versión no se publicó.

## Código y antecedentes

El modelo de cargas y las colas proceden de las primeras fases. El ejemplo 6 × 3 es una reconstrucción. El AG, las referencias y los escenarios anteriores siguen disponibles. La actividad 4 añade reglas operativas, memoria de parámetros y control del progreso. No se incorporaron reglas de asociación aprendidas.

| Ruta | Responsabilidad |
|---|---|
| [core/model.py](core/model.py) y [core/escenarios.py](core/escenarios.py) | Entradas, restricciones, costo, cambios y reasignaciones. |
| [AG](core/genetic_algorithm.py), [constructor](core/constructivo.py) y [referencias](core/baselines.py) | Búsqueda, reparación y enumeración exacta para casos pequeños. |
| [core/cognitive](core/cognitive/) y [core/api.py](core/api.py) | Percepción, atención, perfiles, decisiones y API JSON. |
| [data/scenarios.json](data/scenarios.json) | Nueve escenarios de la interfaz. Las entradas experimentales adicionales se generan por separado. |
| [build_web.py](build_web.py) y [docs](docs/) | Sincronización recursiva, manifiesto, interfaz y trabajador de Pyodide. Editar el motor en `core/` y reconstruir. |
| [experiments](experiments/) y [tests](tests/) | Protocolos, análisis, regresión, integración y comprobación de las evidencias. |

## Lectura de los resultados

La reducción media de J frente al AG original acotado fue 0,004529 en el modo cognitivo y 0,004541 cambiando solo la mutación según el tamaño. Los controles apuntan a la tasa de mutación como explicación principal. La memoria y la supervisión funcionaron, pero sus ventajas adicionales en calidad fueron poco claras.

El control posterior de dos ausencias produjo una mediana de 86 cambios de responsable sobre 100 solicitudes. Conviene revisar la continuidad del servicio antes de aceptar un reparto. Los resultados describen datos sintéticos y semillas relacionadas. El [caso adicional 150 × 12](evidencias/actividad4/complementario_150x12/analisis/tabla.md) y el [control de ausencias](evidencias/actividad4/control_ausencias/resumen.csv) se analizan por separado.
