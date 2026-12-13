# BioAsigna Cognitive

## Informe técnico de implementación y evaluación

Computación Bioinspirada · Actividad 4 · Semana 8

Responsable individual de las cinco fases · Andrés Mauricio Domínguez Sánchez

Corte de las evidencias locales · 12 de diciembre de 2026 · hora de Colombia

### Hallazgo principal

**La mejora frente al algoritmo genético original se explica principalmente por el ajuste de la mutación.** En 240 pares válidos, cambiar únicamente la probabilidad de mutación según el número de solicitudes redujo el costo J en 0,004541 de media. La arquitectura completa lo redujo en 0,004529. No se observó una ventaja clara y general de la memoria ni del control metacognitivo sobre la calidad final. Ambos componentes dejaron decisiones observables en las trazas.

La adaptación recuperó repartos válidos, pero reasignó la mayoría de las solicitudes ante cambios de demanda o disponibilidad. Cuando únicamente se ausentaron dos funcionarios, la mediana fue de **86 cambios de responsable entre 100 solicitudes**. Equilibrar la carga y preservar la continuidad del servicio son objetivos diferentes.

[Contrastes calculados](sintesis/contrastes.csv) · [Evidencias](evidencias.md) · [Reproducción y ejecución local](../../README.md)

## 1. Introducción

Una entidad recibe solicitudes con temas, esfuerzos y prioridades distintas. Cada funcionario dispone de competencias específicas y parte de su jornada ya está comprometida. Distribuir el mismo número de solicitudes a todos puede sobrecargar a quien dispone de menos horas. Cuando cambia el equipo también importa saber qué casos perderán a su responsable.

El objetivo general fue implementar y validar una arquitectura inspirada en la atención humana, la memoria de trabajo y el monitoreo y control metacognitivo para recomendar repartos completos ante cambios del entorno. Los objetivos específicos fueron identificar qué información condiciona el reparto, representar esas restricciones en un motor verificable y medir qué aporta cada mecanismo a la calidad, la estabilidad y la adaptación.

El caso permite contrastar dos preguntas. ¿Puede el programa reconocer una restricción, recuperar un parámetro y modificar su búsqueda? ¿Mejoran esos mecanismos el resultado frente a controles más sencillos? Las trazas responden la primera. Para la segunda se requieren comparaciones bajo el mismo presupuesto. El alcance se limita a datos sintéticos y la decisión final corresponde a una persona.

## 2. Planeación y responsabilidad

El plan aprobado estableció una línea base, diseño previo, implementación con experimentos y cierre documental. La sección 13 autorizó extensiones opcionales del AG y exigió controles adicionales. El siguiente cronograma distingue hitos registrados y tareas pendientes. Las horas corresponden a eventos de Git o a la finalización indicada por los registros, no a horas de dedicación.

| Fase | Actividad y evidencia | Situación al corte |
|---|---|---|
| Análisis cognitivo | Selección del referente humano, revisión del modelo de reparto y diagnóstico del código original | Aprobación previa del estudiante. Línea base registrada a las 20:32, commit `b01479e`. |
| Diseño | Separación entre restricciones, memoria, decisión y supervisor | Aprobación previa sin hora verificable. El [diagrama](01_arquitectura.svg) representa el sistema construido. |
| Codificación | Instrumentación, API y reglas cognitivas | 20:34–20:37, `c0af664` y `a49bc98`. Integración web a las 20:47, `5c27470`. |
| Validación | Calibración, comparación, navegador y revisión de artefactos | Protocolo principal a las 20:38 y cierre de etapa a las 20:50. Tras la aprobación se añadieron escala, reproducción y control de ausencias. |
| Documentación | Interpretación, referencias, reproducción y matriz de rúbrica | Informe técnico y README del 12 de diciembre. Quedan la maquetación académica en LaTeX, la revisión final del estudiante y la entrega, sin fecha supuesta. |

El estudiante definió el alcance individual, aprobó las fases, pidió comparar la mutación según tamaño, separar la calibración, medir reasignaciones e incorporar el caso de escala. Codex asistió en la programación, ejecución, comprobación de resultados y preparación del texto. La autoría académica exige que el responsable revise los resultados y explicite el uso de herramientas según las reglas de su curso.

Python permitió compartir el motor entre consola y navegador. Pyodide evitó un servicio de cálculo remoto. Git preservó la referencia y separó las modificaciones. Pytest comprobó contratos y regresiones. Playwright verificó la aplicación real en Chrome. Matplotlib generó las gráficas desde los CSV.

## 3. Referente biológico y arquitectura

Baddeley (2012) describe la memoria de trabajo como un sistema que mantiene información disponible para actuar. Oberauer (2019) analiza la selección atencional y Lee y Engle (2026) destacan el papel del control de la atención para sostener objetivos frente a interferencias. La flexibilidad cognitiva permite revisar una estrategia cuando cambia la tarea (Diamond, 2013). En BioAsigna, el equivalente funcional consiste en mantener las restricciones y el mejor reparto mientras cambia la estrategia de búsqueda.

La separación entre estado, conocimiento y decisión toma como antecedentes la arquitectura Soar de Laird (2012) y la propuesta de un modelo común de cognición de Laird et al. (2017). Stocco et al. (2021) estudiaron esa propuesta con datos de conectividad humana. BioAsigna implementa un ciclo propio para un solo problema. Su validación computacional no establece correspondencias entre módulos del programa y regiones cerebrales.

La investigación sobre metacognición distingue el desempeño de la evaluación que una persona hace de él (Fleming, 2024). Shekhar y Rahnev (2024) compararon modelos de los juicios de confianza. Fitousi (2025) los abordó en términos de reducción de incertidumbre. Incluso pedir una valoración de confianza puede tener costos en tareas perceptivas concretas (Litwin et al., 2025). Aquí se mide progreso objetivo y se contrasta el efecto de intervenir. El programa carece de confianza subjetiva y de conciencia.

![Flujo implementado desde la entrada hasta la validación y el registro de una experiencia](01_arquitectura.svg)

### Correspondencia funcional y límites

| Proceso humano | Componente implementado | Evidencia observable | Límite |
|---|---|---|---|
| Percepción de cambios | [Percepción](../../core/cognitive/percepcion.py) compara campos por identificador | [Eventos por tipo](sintesis/eventos.json) | Recibe datos estructurados. No interpreta señales sensoriales ambiguas. |
| Atención selectiva | Dominios de funcionarios activos, restricciones y selección de prioridades altas | [Competencias por tema](web_4_0_1/06_metacognicion.png) y colas de E04 | La prioridad ordena la salida. No garantiza el momento real de atención. |
| Memoria de trabajo | Variables locales del [ciclo](../../core/cognitive/__init__.py) con presupuesto, progreso y mejor solución | [Intentos y ganador](experimento/trazas.jsonl) | Se reinicia en cada ejecución. Su capacidad no modela límites psicológicos. |
| Recuperación de experiencias | [Memoria](../../core/cognitive/memoria.py) almacena perfiles y tasas | [Recuperación tras recarga](web_4_0_1/07_memoria.png) | Usa distancia numérica y una lista JSON. No reconstruye episodios humanos. |
| Conocimiento y decisión | [Modelo](../../core/model.py), reglas de condición y acción, selección del mejor reparto válido | [Sobrecarga](web_4_0_1/09_infactibilidad.png) y [comparación](web_4_0_1/10_comparacion.png) | Las reglas se programaron explícitamente. No se infirieron asociaciones. |
| Monitoreo y control | El supervisor observa costo, exceso, cota y estancamiento. Puede reiniciar con otra tasa. | [Dos intentos reales](web_4_0_1/06_metacognicion.png) | Los criterios son heurísticos. Una intervención puede empeorar el segundo intento. |

### Problema y decisión

La instancia contiene funcionarios con identificador, competencias, capacidad y pendiente, y solicitudes con identificador, temática, esfuerzo y prioridad. Un cromosoma guarda un índice de funcionario por solicitud. El dominio de cada gen se limita a personas activas competentes. Para cada funcionario j se exige que la suma de esfuerzos nuevos no supere su capacidad residual.

```text
residualⱼ = max(0, capacidadⱼ − pendienteⱼ)
uⱼ = (pendienteⱼ + nuevaⱼ) / capacidadⱼ
J = 0,6 × max(u) + 0,4 × σ(u)
```

El cálculo usa todos los activos con capacidad positiva, incluso los que no reciben trabajo nuevo. σ es la desviación estándar poblacional. Una capacidad cero excluye al funcionario de la asignación y de J. La sobrecarga previa se informa por separado. La prioridad ordena cada cola por alta, media, baja e identificador.

Primero se verifican condiciones necesarias de competencia y capacidad individual, temática y total. Un incumplimiento genera `infactible_demostrada` y evita la búsqueda. Si las condiciones se cumplen, todavía puede fallar el empaquetado. En ese caso el agotamiento de la búsqueda produce `sin_solucion_encontrada`. Ambos estados dejan J y la asignación en nulo. Solo un reparto completo y válido recibe el estado `factible`.

El [AG](../../core/genetic_algorithm.py) mezcla candidatos aleatorios y constructivos, aplica torneo de tres, cruce de un punto con probabilidad 0,8, mutación por gen, reparación y elitismo de dos. Compara primero factibilidad, luego J entre soluciones válidas o exceso entre intentos inválidos. El ciclo acotado conserva el mejor intento de cada búsqueda y revalida la cobertura, los dominios y el costo antes de elegir entre intentos.

### Memoria y control efectivo

El perfil contiene número de solicitudes, activos, esfuerzo total dividido por capacidad residual y fracción de pares solicitud–activo compatibles. Para comparar dos perfiles se toma la mayor diferencia por componente, calculada como `|a − b| / max(1, a, b)`. El presupuesto debe coincidir y la distancia debe ser como máximo 0,20. Gana el perfil más cercano y, en empate, el más reciente. Se eligió una distancia máxima para evitar que una diferencia grande en una dimensión quedara diluida por las otras.

La versión 1 guarda hasta 40 experiencias factibles con perfil, tasa, presupuesto, evaluaciones, estado y J. Se validan claves, tipos, rangos y longitud. Un texto de más de 32.768 caracteres, una versión incompatible o un historial corrupto conducen a la tasa configurada. El navegador utiliza almacenamiento local por origen. La consola utiliza archivos JSON. Las experiencias no contienen asignaciones ni nombres.

El valor base de mutación es 0,05. El control por tamaño usa `min(0,25, max(0,005, 1/max(1,n)))`, donde n es el número de solicitudes. La intención es modificar aproximadamente un gen por individuo cuando hay alternativas. En un problema de 150 solicitudes con todos los genes mutables, 0,05 implica 7,5 cambios esperados y 1/150 implica uno. Los dominios de una sola persona reducen ambas cantidades.

El supervisor observa el mejor J o el exceso a seis decimales. El primer intento tiene hasta 3.395 de 4.850 evaluaciones. Se reservan al menos 1.455 para un segundo intento. Doce generaciones sin mejora permiten terminar el primero antes. Si queda saldo y no se alcanzó la cota, el segundo intento empieza con otra población y semilla s + 1. Se aplica la tasa por tamaño. Si esta coincide con la anterior, se multiplica por 0,5 desde 20 solicitudes o por 1,5 para tamaños menores. El ajuste puede subir o bajar. Los límites 0,005 y 0,25 corresponden a la fórmula previa a ese desempate.

La cota inferior es 0,6 veces la carga total que corresponde a los activos dividida por su capacidad total. La ocupación máxima es al menos la media ponderada por capacidad y σ nunca es negativa. El supervisor acepta la cota con tolerancia de medio millonésimo sobre el J redondeado. Esta parada numérica no sustituye una certificación exacta.

### Diferencias entre el diseño aprobado y la implementación

El contraste se refiere al plan técnico y a sus ajustes de supervisión. No se encontró otra especificación de diseño versionada en el repositorio.

| Previsión | Realización y consecuencia |
|---|---|
| Módulos cognitivos diferenciados | Percepción y atención comparten archivo. Conocimiento, memoria de trabajo, decisión y supervisor se distribuyen entre el ciclo y los validadores existentes. La traza expone reglas y acciones. |
| Ajustar la estrategia ante falta de progreso | Solo se modifican la tasa y la semilla al reiniciar. Población y generaciones se mantienen. También puede haber reintento al alcanzar la reserva, aunque exista progreso. El soporte de población inicial quedó disponible y no se utilizó para transferir repartos. |
| Memoria de experiencias y configuraciones | Se guarda la tasa del intento ganador. La tasa es el único parámetro recuperado. No se reutilizan asignaciones ni se evaluó aprendizaje longitudinal. Se omitieron los controles opcionales de importación y exportación de historial. |
| Integrar fases anteriores | Se preservaron modelo, AG, constructores, referencias y validación. El material de foro revisado trata un caso de diagnóstico. No se identificó un módulo de minería de asociaciones de BioAsigna que pudiera integrarse. |
| Comparación justa y continuidad histórica | Existe una ruta histórica sin tope y otra acotada para comparar. La lista fija de módulos web se sustituyó por un manifiesto generado recursivamente. Se utilizó un trabajador para mantener la interfaz disponible. |
| Aislar ausencias y reutilizar escenarios | E03 original alteró varios factores. Se realizó un control posterior aislado. La escala 150 × 12 también se añadió después. Ambos se informan por separado. |

## 4. Método experimental

La [línea base](linea_base.json) se fijó antes de instrumentar el AG. Se ejecutaron diez entradas del protocolo anterior con población 50, 100 generaciones y semillas 1 y 42. Los campos deterministas de la semilla 1 coincidieron con el CSV histórico. Las pruebas posteriores verificaron las 20 huellas de las respuestas sin el tiempo.

La [reproducción histórica completa](reproduccion_historica/verificacion.json) extrajo con Git el código del commit `1844c74` en una carpeta temporal sin evidencias. Allí pasaron las 43 pruebas originales y se ejecutó el programa anterior con 30 semillas. Coincidieron las 912 filas por ejecución y las 42 filas de resumen al excluir sus columnas de tiempo. También coincidieron las huellas del motor y de las entradas. El entorno anterior era Linux con Python 3.13.18 y la copia se ejecutó en Windows con Python 3.13.7. La verificación cubre los valores registrados, no la identidad visual de las figuras.

### Presupuesto y controles

El protocolo principal se fijó en `640ceb7`. El tope común de 4.850 procede de 50 candidatos iniciales más 100 generaciones de 48 descendientes. Se cuenta cada candidato evaluado en la búsqueda y cada reevaluación tras una reparación efectiva. Los controles de entrada, los movimientos sin nueva evaluación y la validación final quedan fuera. El límite puede interrumpir una generación. La ejecución histórica sin tope puede consumir más y se mantiene fuera de los pares acotados.

Se probaron el AG original acotado, el cognitivo completo, el voraz determinista, la búsqueda local, el AG con mutación por tamaño, el cognitivo sin memoria y el cognitivo sin supervisión. La búsqueda local acepta cambios que no empeoran la solución. El voraz usa una evaluación por reparto. El tope iguala el máximo disponible, no obliga a gastarlo. La variante sin supervisión mantiene la posibilidad de recuperar una tasa. La variante sin memoria mantiene el reinicio.

La [calibración](experimento/calibracion.csv) usó tres instancias diferentes de la evaluación, con 98, 148 y 102 solicitudes, generadas con semillas 501, 502 y 503. Se compararon tasas 0,01, 0,02 y 0,05 con semillas de búsqueda 101–103, para 27 corridas. Se priorizó el número de éxitos, después la menor mediana de J y finalmente la menor tasa. Las tres eligieron 0,01. Este resultado limita la diversidad de la [memoria congelada](experimento/memoria.json). Cada evaluación independiente empezó con el mismo historial, salvo el fallo deliberado de E08 y los modos que lo omiten.

Las semillas de búsqueda fueron 1–30, emparejadas por entrada y modo. El orden de los modos se barajó con cada semilla. Se emplearon tres procesos en Windows 10, cuatro procesadores lógicos y CPython 3.13.7. El [registro del entorno](experimento/metadatos.json) informa 326,8 segundos para el protocolo principal, incluida la calibración. Los tiempos de consola incluyen competencia por CPU y se presentan separados de Chrome 159 y Pyodide 0.26.4.

### Escenarios y calidad de solución

La tabla muestra medianas de J por estrategia. Cada fila factible contiene 30 ejecuciones por modo. E05 usa una verificación por modo porque el diagnóstico es determinista. La columna de horas compara esfuerzo solicitado y capacidad residual. Los archivos de [entradas](experimento/entradas.json), [ejecuciones](experimento/ejecuciones.csv) y [resumen de los siete modos](experimento/analisis/tabla.md) permiten reconstruir los valores.

| Caso | Solicitudes / activos | Horas | Original | Cognitivo | AG por tamaño | Local | Voraz |
|---|---:|---:|---:|---:|---:|---:|---:|
| E01 normal | 100 / 10 | 194 / 376 | 0,344147 | 0,337841 | 0,337841 | 0,337841 | 0,337841 |
| E02 demanda | 150 / 10 | 286 / 376 | 0,480256 | 0,474573 | 0,474573 | 0,474573 | 0,474573 |
| E03 cambio combinado | 100 / 8 | 192 / 298 | 0,415109 | 0,408900 | 0,408900 | 0,408900 | 0,409056 |
| E04 prioridades | 100 / 10 | 194 / 376 | 0,344147 | 0,337841 | 0,337841 | 0,337841 | 0,337841 |
| E05 sobrecarga | 250 / 8 | 481 / 298 | — | — | — | — | — |
| E06 recurrencia | 105 / 10 | 216 / 385 | 0,368383 | 0,353077 | 0,353077 | 0,353077 | 0,353077 |
| E07 heterogeneidad | 30 / 6 | 82,5 / 152 | 0,460340 | 0,460340 | 0,460334 | 0,461203 | 0,471164 |
| E08 historial corrupto | 20 / 5 | 61,5 / 150 | 0,329391 | 0,329305 | 0,329391 | 0,339945 | 0,333429 |
| EX exacto | 6 / 3 | 15 / 30 | 0,300000 | 0,300000 | 0,300000 | 0,392660 | 0,300000 |

## 5. Resultados e interpretación

### Validez, precisión y estabilidad

Se registraron 1.687 ejecuciones principales. Las 1.680 correspondientes a las ocho entradas resolubles produjeron repartos válidos. Una verificación independiente comprobó cobertura, competencias y capacidad. E05 excedió en 183 horas la capacidad residual. Los siete métodos demostraron infactibilidad con cero evaluaciones y J ausente. El caso histórico de empaquetado difícil ilustra el otro estado posible, en el que la búsqueda falla sin demostrar imposibilidad.

En EX se [enumeraron 64 combinaciones](experimento/exacto.json) y se certificó J = 0,3. El cognitivo alcanzó ese valor en las 30 semillas, con brecha cero y mediana de 51 evaluaciones, frente a 4.850 del AG acotado. El voraz también alcanzó el óptimo con una evaluación. Para las demás entradas no se conoce el óptimo. Se informa calidad de solución, sin convertir J en porcentaje de precisión.

En E03 la desviación estándar muestral de J entre semillas bajó de 0,005351 en el original a 0,000031 en el cognitivo. En E07 la mediana fue idéntica y la dispersión pasó de 0,000442 a 0,000190. Esta variabilidad entre ejecuciones es distinta de la σ poblacional de las ocupaciones dentro de un reparto. En E01 la mediana de tiempo fue 773,7 ms en el cognitivo, 741,7 ms en el original, 271,2 ms en búsqueda local y 2,1 ms en el voraz. Un costo final similar puede requerir esfuerzos de cálculo muy diferentes.

![Distribución de J por escenario para los pares válidos](experimento/analisis/calidad.png)

[Estabilidad y ocupación](experimento/analisis/resumen.csv) · [Factibilidad](experimento/analisis/tasa.png) · [Tiempo](experimento/analisis/ms_mediana.png) · [Evaluaciones](experimento/analisis/evaluaciones_mediana.png) · [Dispersión de la ocupación](experimento/analisis/sigma_mediana.png)

### Qué explica la mejora

Se restó el J de la referencia al de la primera estrategia en cada semilla e instancia. Un valor negativo favorece a la primera. Cada fila reúne 240 pares válidos, con E05 excluido. Se usan los valores registrados a seis decimales. La media de diferencias describe esta muestra y puede estar influida por un caso con diferencias grandes.

| Primera estrategia frente a referencia | Menor J | Empate | Mayor J | Diferencia media |
|---|---:|---:|---:|---:|
| AG por tamaño frente a original | 151 | 81 | 8 | −0,004541 |
| Cognitivo frente a original | 153 | 67 | 20 | −0,004529 |
| Cognitivo frente a AG por tamaño | 28 | 174 | 38 | +0,000012 |
| Cognitivo frente a voraz | 86 | 138 | 16 | −0,001588 |
| Cognitivo frente a búsqueda local | 85 | 138 | 17 | −0,008804 |
| Cognitivo frente a variante sin memoria | 6 | 225 | 9 | −0,000033 |
| Cognitivo frente a variante sin supervisión | 34 | 174 | 32 | −0,000079 |

El AG por tamaño conserva los demás operadores y reproduce prácticamente toda la reducción media frente al original. El cognitivo empata con él en 174 pares y pierde más veces de las que gana en los restantes. La interpretación mejor respaldada es que **la mutación explica principalmente la mejora**. No se aisló un porcentaje causal de contribución de cada mecanismo. En una comprobación posterior que excluye E04, por repetir la carga de E01, y EX, por su tamaño, las reducciones medias siguen próximas, 0,005109 y 0,005098 respectivamente sobre 180 pares.

**Memoria.** El modo completo recuperó una experiencia en las 150 corridas de E01, E02, E03, E04 y E06. En E06, el caso de recurrencia, logró tres victorias, 24 empates y tres derrotas frente a la variante sin memoria. Con E08 se rechazó el historial corrupto y se conservó el funcionamiento. La [prueba de recarga](web_4_0_1.log) muestra que una tasa recuperada reemplazó la configurada. El cambio de parámetro es verificable, pero no se observó una ventaja clara en calidad.

**Metacognición.** En E07 el primer intento se estancó en las 30 semillas. Con semilla 1 consumió 699 evaluaciones, pasó de 0,05 a 0,03333 y utilizó las 4.151 restantes. J mejoró dentro de la ejecución de 0,460923 a 0,460340, aunque el AG original de esa semilla obtuvo 0,460148. Mejorar el primer intento no implica superar al control. En el conjunto principal la diferencia mediana frente a la variante sin supervisión fue cero. La parada temprana en EX sí produjo un ahorro identificable.

![Comparación por escenario con cada mecanismo desactivado](experimento/analisis/ablaciones.png)

Las [comparaciones por escenario](experimento/analisis/pares.csv) separan pares válidos, éxitos unilaterales y casos sin solución. La prueba bilateral de signos excluye empates y registra el tamaño efectivo. Los valores p son exploratorios. El reinicio s + 1 puede compartir aleatoriedad con la siguiente réplica, el voraz repite una misma respuesta y las semillas reutilizan la misma instancia. Los 240 pares no equivalen a 240 problemas independientes.

### Adaptación y continuidad

Se contaron únicamente identificadores existentes en ambos repartos cuyo responsable cambió. Las cifras son medianas de 30 semillas del modo completo.

| Evento respecto a E01 | Reasignadas de 100 | Intervalo observado | Interpretación |
|---|---:|---:|---|
| E02, 50 solicitudes nuevas | 85,5 | 76–91 | Se excluyen las 50 incorporaciones del conteo. |
| E03, cambio combinado | 89 | 85–95 | Los mismos ID no garantizan que sea el mismo trabajo. |
| E04, solo prioridades | 0 | 0–0 | Las prioridades altas pasaron de 27 a 79. Se verificó el orden de las colas. |
| Control posterior, solo dos ausencias | 86 | 78–90 | Se preservaron solicitudes, pendientes y capacidades de los otros ocho funcionarios. |

**Corrección de la interpretación de E03.** En el generador original, omitir el sorteo de capacidad de los ausentes alteró la secuencia pseudoaleatoria. La [auditoría de eventos](sintesis/eventos.json) encontró dos ausencias, otros siete cambios de capacidad, nueve de carga pendiente y modificaciones de esfuerzo, prioridad o tema en 95 solicitudes. La cifra de 89 describe el escenario combinado y no permite atribuir el resultado exclusivamente a las ausencias.

Para aislarlas se copió E01 y se fijó en cero únicamente la capacidad de F1 y F2. Se comprobaron los 210 repartos de partida y se calcularon 210 repartos posteriores independientes del análisis principal. El [control de ausencias](control_ausencias/resumen.csv) muestra medianas de 21 cambios desde los dos ausentes y 65 entre funcionarios que continuaban activos. Estos últimos no necesariamente eran evitables. El costo no incluye una penalización por traslado ni se minimizó el número de cambios.

El cognitivo obtuvo una mediana de J de 0,412545 y el original de 0,424081 aproximadamente. Ambos movieron una mediana de 86 solicitudes. El voraz obtuvo 0,412545 y movió 84. La adaptación conserva la factibilidad, pero **reasigna la mayoría de las solicitudes cuando cambian la demanda o la disponibilidad**. Un cambio exclusivamente de prioridad produjo un comportamiento distinto.

### Experimento complementario de escala 150 × 12

**Se añadió después de cerrar y aprobar la etapa 3**, a petición del estudiante. No forma parte de los 240 pares anteriores. Se reutilizó la instancia histórica de 150 solicitudes, 12 activos y 435,5 horas de demanda sobre 535 disponibles. E02 tiene 10 activos y una demanda diferente. Los siete modos usaron las semillas 1–30, la misma memoria inicial y el tope de 4.850. Los 210 repartos fueron válidos.

| Modo | Mediana de J | DE de J | Mediana en ms |
|---|---:|---:|---:|
| Original acotado | 0,530983 | 0,008788 | 882,7 |
| Cognitivo | 0,518539 | 0,002799 | 884,7 |
| Voraz | 0,518680 | 0 | 2,4 |
| Búsqueda local | 0,517838 | 0,002293 | 324,8 |
| AG por tamaño | 0,518376 | 0,002621 | 787,2 |
| Sin memoria | 0,518539 | 0,002799 | 883,7 |
| Sin supervisión | 0,530983 | 0,008788 | 894,3 |

El cognitivo mejoró frente al original y frente a la variante sin supervisión en 29 pares y empató en uno. No hubo aciertos de memoria. Sin supervisión se mantuvo la tasa 0,05. Con supervisión, el reinicio introdujo 1/150. El AG por tamaño consiguió también 29 mejoras y un empate frente al original sin necesitar ese reinicio. Esta es una ventaja concreta del ajuste activado por el supervisor frente a dejar la tasa fija, sin evidencia de una ventaja adicional consistente sobre fijar la tasa por tamaño desde el principio.

El cognitivo ganó 15 pares frente al AG por tamaño, empató uno y perdió 14. La búsqueda local tuvo la menor mediana y superó al cognitivo en 18 de 30 pares. El voraz, mucho más rápido, obtuvo una mediana cercana. Estas alternativas deben permanecer en la comparación.

![Distribución de J en el complemento posterior](complementario_150x12/analisis/escala_150x12.png)

[Datos del complemento](complementario_150x12/ejecuciones.csv) · [Comparaciones pareadas](complementario_150x12/analisis/pares.csv) · [Parámetros y procedencia](complementario_150x12/metadatos.json)

## 6. Verificación del sistema y límites

Las [79 pruebas de cierre](pruebas_finales.log) incluyen las 43 originales. Se comprobaron el tope en mitad de una generación, la reevaluación de reparaciones, la conservación del mejor candidato, los estados sin solución, la recuperación de historial y la integridad de los archivos experimentales. E08 evalúa el rechazo de JSON truncado. Las pruebas unitarias cubren además historial vacío, incompatible, excesivo o sin similitud.

La [interfaz local](web_4_0_1/02_interfaz.png) permite ejecutar el AG histórico, el acotado, el cognitivo y la comparación. El [registro de Chrome](web_4_0_1.log) confirma coincidencia con CPython salvo tiempos en los casos probados, persistencia después de recargar, validación de entradas, borrado, cuota agotada, almacenamiento bloqueado y ancho móvil. La interfaz muestra el número de personas activas por tema. Esas personas todavía deben tener capacidad para la solicitud concreta. El [ejemplo de adaptación web](web_4_0_1/08_adaptacion.png) corresponde al escenario anterior de 20 solicitudes y no debe confundirse con E03.

El repositorio conserva las capturas originales y [las actualizadas](web_4_0_1/capturas.json). No se publicó el sitio. Los resultados web proceden de HTTP local. La prueba de coincidencia en casos concretos no garantiza resultados idénticos para todas las versiones y navegadores.

Entre las incidencias técnicas se corrigieron un formato numérico aplicado a texto al crear la tabla y un conflicto de permisos en el directorio temporal compartido de pytest. La corrección de E03 se hizo mediante un control independiente. Se preservaron los datos iniciales y los umbrales. Los comandos, las salidas, las incidencias y los SHA completos se registraron en la bitácora externa de la actividad.

## 7. Conclusiones y recomendaciones

1. La arquitectura integra validación, atención a restricciones, memoria de trabajo, recuperación y supervisión de forma observable. La correspondencia con el referente humano es funcional y limitada. La evidencia mide comportamiento computacional.
2. En esta muestra, la mutación según tamaño explica principalmente la mejora frente al AG original. La memoria y la metacognición intervienen en decisiones reales, aunque sus aportes adicionales a J no fueron claros en el conjunto principal. Para uso práctico conviene comparar siempre con el AG por tamaño, el voraz y la búsqueda local.
3. La adaptación consigue asignaciones válidas ante cambios de demanda y disponibilidad a costa de mover numerosos casos. En una aplicación de atención ciudadana sería razonable bloquear trabajos ya iniciados y comparar el costo de carga con el número de traslados. Cualquier objetivo nuevo requiere una evaluación separada.
4. Para estudiar la generalización se necesitan más instancias independientes por tipo de evento, perfiles de entrenamiento diversos, subsemillas sin solapamiento y una secuencia longitudinal definida antes de medir. Conviene variar por separado la tasa y el reinicio. Estas propuestas no se utilizaron para seleccionar los resultados presentados.

## 8. Matriz de cumplimiento de la rúbrica

Los puntajes son los máximos de la guía. La evaluación corresponde al docente.

| Criterio | Máximo | Evidencia disponible | Pendiente para la entrega académica |
|---|---:|---|---|
| Presentación y organización | 1,0 | [Diagrama editable](01_arquitectura.svg), [índice de evidencias](evidencias.md), capturas y tablas | Portada con docente y fecha verificados, índice, paginación, referencias cruzadas, legibilidad y revisión ortográfica del PDF. |
| Introducción y planeación | 1,2 | Secciones 1 y 2 con problema, objetivos, decisiones, herramientas y cronograma | Confirmar datos de portada y completar fechas previas únicamente si existe respaldo. |
| Desarrollo | 1,6 | Secciones 3 y 4, código, matriz biológica, fuentes, entradas, controles y [pruebas](pruebas_finales.log) | Seleccionar vistas legibles y revisar las lecturas específicas de la guía. |
| Resultados y conclusiones | 1,2 | Secciones 5 a 7, [contrastes](sintesis/contrastes.csv), [control aislado](control_ausencias/resumen.csv) y [escala](complementario_150x12/analisis/resumen.csv) | Integrar figuras con pies y procedencia, explicitar aportes del estudiante y revisar los límites de interpretación. |

El archivo académico previsto se denomina `dominguez_andres_proyecto.pdf`. Este documento técnico reúne sus insumos. La maquetación final y la entrega en el aula quedan para la fase académica posterior.

## 9. Referencias y alcance de la consulta

Se verificaron los datos bibliográficos y se consultaron resúmenes científicos, extractos del artículo de arquitectura y la ficha editorial de Soar. Las referencias fundamentan el marco conceptual. Las decisiones numéricas y los resultados proceden del código y de las ejecuciones locales.

Baddeley, A. (2012). Working memory: Theories, models, and controversies. *Annual Review of Psychology, 63*, 1–29. [https://doi.org/10.1146/annurev-psych-120710-100422](https://doi.org/10.1146/annurev-psych-120710-100422)

Diamond, A. (2013). Executive functions. *Annual Review of Psychology, 64*, 135–168. [https://doi.org/10.1146/annurev-psych-113011-143750](https://doi.org/10.1146/annurev-psych-113011-143750)

Fitousi, D. (2025). Bits of confidence: Metacognition as uncertainty reduction. *Psychonomic Bulletin & Review, 32*(6), 2734–2762. [https://doi.org/10.3758/s13423-025-02752-z](https://doi.org/10.3758/s13423-025-02752-z)

Fleming, S. M. (2024). Metacognition and confidence: A review and synthesis. *Annual Review of Psychology, 75*, 241–268. [https://doi.org/10.1146/annurev-psych-022423-032425](https://doi.org/10.1146/annurev-psych-022423-032425)

Laird, J. E. (2012). *The Soar cognitive architecture*. MIT Press. [Ficha editorial](https://mitpress.mit.edu/9780262122962/the-soar-cognitive-architecture/)

Laird, J. E., Lebiere, C., & Rosenbloom, P. S. (2017). A standard model of the mind: Toward a common computational framework across artificial intelligence, cognitive science, neuroscience, and robotics. *AI Magazine, 38*(4), 13–26. [https://doi.org/10.1609/aimag.v38i4.2744](https://doi.org/10.1609/aimag.v38i4.2744)

Lee, Y., & Engle, R. (2026). Beyond working memory capacity: Attention control as the underlying mechanism of cognitive abilities. *Journal of Intelligence, 14*(2), Article 22. [https://doi.org/10.3390/jintelligence14020022](https://doi.org/10.3390/jintelligence14020022)

Litwin, P., Paulewicz, B., & Siedlecka, M. (2025). Reporting confidence decreases response and change-of-mind accuracy in a perceptual decision task. *Journal of Experimental Psychology: Human Perception and Performance, 51*(5), 612–628. [https://doi.org/10.1037/xhp0001297](https://doi.org/10.1037/xhp0001297)

Oberauer, K. (2019). Working memory and attention – A conceptual analysis and review. *Journal of Cognition, 2*(1), Article 36. [https://doi.org/10.5334/joc.58](https://doi.org/10.5334/joc.58)

Shekhar, M., & Rahnev, D. (2024). How do humans give confidence? A comprehensive comparison of process models of perceptual metacognition. *Journal of Experimental Psychology: General, 153*(3), 656–688. [https://doi.org/10.1037/xge0001524](https://doi.org/10.1037/xge0001524)

Stocco, A., Sibert, C., Steine-Hanson, Z., Koh, N., Laird, J. E., Lebiere, C. J., & Rosenbloom, P. (2021). Analysis of the human connectome data supports the notion of a “Common Model of Cognition” for human and human-like intelligence across domains. *NeuroImage, 235*, Article 118035. [https://doi.org/10.1016/j.neuroimage.2021.118035](https://doi.org/10.1016/j.neuroimage.2021.118035)

### Recursos indicados en la guía

Se identificaron la [obra de Mejía Trejo sobre ingeniería de prompts](https://amidibiblioteca.amidi.mx/index.php/AB/catalog/download/48/44/316?inline=1), la [ficha de Ingeniería de datos de Ortega Candel](https://edicionesdelau.com/producto/ingenieria-de-datos-diseno-implementacion-y-optimizacion-de-flujos-de-datos-en-python-3/) y la [ficha oficial de la estrategia de salud digital de la OMS](https://www.who.int/es/publications/i/item/9789240020924). Queda pendiente cotejar las páginas 101–125 de Mejía Trejo (2024) y 78–98 de Ortega Candel (2025) con las ediciones del curso. La consulta de fichas no acredita la lectura de los capítulos. El recurso de la OMS es complementario. Ninguno se empleó para atribuir propiedades al algoritmo.
