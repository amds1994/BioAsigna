"""Ciclo cognitivo. El estado de trabajo pertenece a una única llamada."""
import time

from ..genetic_algorithm import ejecutar_ag
from ..model import construir_resultado, evaluar, validar_parametros
from .memoria import cargar, experiencia, guardar, perfil, recuperar
from .percepcion import observar


def por_tamano(n):
    # Aproximadamente un gen mutable por individuo, entre 0,5 % y 25 %.
    return max(0.005, min(0.25, 1 / max(1, n)))


def validar_salida(inst, r):
    if r["estado"] != "factible":
        if r["asignacion"] is not None or r["J"] is not None:
            raise ValueError("Salida parcial")
        return None
    a = r["asignacion"]
    if set(a) != set(inst.ids_s):
        raise ValueError("Cobertura incompleta")
    x = [inst.ids_f.index(a[s]) for s in inst.ids_s]
    if any(j not in inst.dominio[i] for i, j in enumerate(x)):
        raise ValueError("Responsable incompatible")
    clave, j, *_ = evaluar(inst, x)
    if clave[0] or round(j, 6) != r["J"]:
        raise ValueError("Carga o costo inválido")
    return j


def ejecutar(inst, parametros=None, *, presupuesto=4850, memoria=None, usar_memoria=True,
             metacognicion=True, anterior=None, paciencia=12, reserva=0.30):
    inicio = time.perf_counter()
    p = validar_parametros(parametros)
    if type(presupuesto) is not int or presupuesto < 0 or type(paciencia) is not int or paciencia < 1:
        raise ValueError("Presupuesto o paciencia inválidos")
    if not 0 < reserva < 1:
        raise ValueError("Reserva fuera de rango")
    eventos, traza, razones = observar(inst, anterior)
    historial, estado_mem = cargar(memoria)
    rasgos = perfil(inst)
    encontrada, distancia = (None, None)
    if usar_memoria and not razones and presupuesto:
        encontrada, distancia = recuperar(historial, rasgos, presupuesto)
        if encontrada:
            p["p_mutacion"] = encontrada["p_mutacion"]
        elif historial:
            estado_mem = "sin similitud o presupuesto distinto"
    else:
        estado_mem = "omitida"
    traza.append(dict(regla="Memoria", condicion=f"Acierto · distancia {distancia:.3f}"
                      if encontrada else estado_mem, accion=f"Mutación inicial {p['p_mutacion']:.5f}"))
    # max(u) >= media ponderada por capacidad y sigma >= 0.
    capacidad = sum(inst.c)
    cota = 0.6 * (sum(inst.h[j] for j in inst.activos) + sum(inst.e)) / capacidad if capacidad else 0
    restante = presupuesto
    intentos = []
    mejor = None
    clave = None
    ganador = None
    reparaciones = 0
    reintentar = metacognicion and presupuesto >= 2
    for k in range(1 + int(reintentar)):
        if razones or not restante:
            break
        limite = restante
        if reintentar and not k:
            limite = max(1, min(restante - 1, int(restante * (1 - reserva))))
        motivo = "fin del intento"
        ultima = 0
        minimo = None

        def supervisar(h):
            nonlocal ultima, minimo, motivo
            j = h["mejor_J"]
            valor = (0, j) if j is not None else (1, h["mejor_exceso"])
            if minimo is None or valor < minimo:
                ultima, minimo = h["gen"], valor
            if j is not None and j <= cota + 0.0000005:
                motivo = "cota alcanzada a seis decimales"
                return True
            if not k and reintentar and h["gen"] - ultima >= paciencia:
                motivo = "estancamiento" if j is not None else "sin solución y sin progreso"
                return True
            return False

        traza.append(dict(regla="Decisión", condicion=f"Intento {k+1} · semilla {p['semilla']}",
                          accion=f"AG con tope {limite} y mutación {p['p_mutacion']:.5f}"))
        r = ejecutar_ag(inst, p, tope=limite, supervisor=supervisar if metacognicion else None)
        restante -= r["evaluaciones"]
        reparaciones += r["reparaciones"]
        exacto = validar_salida(inst, r)
        actual = (0, exacto) if exacto is not None else (1, r["exceso"])
        if mejor is None or actual < clave:
            mejor, clave, ganador = r, actual, k
        if motivo == "fin del intento" and limite == r["evaluaciones"]:
            motivo = "reserva alcanzada" if restante else "presupuesto agotado"
        intentos.append(dict(parametros=dict(p), limite=limite, evaluaciones=r["evaluaciones"],
                             restante=restante, estado=r["estado"], J=r["J"], motivo=motivo,
                             generacion=r["historial"][-1]["gen"]))
        traza.append(dict(regla="Supervisión", condicion=motivo,
                          accion=f"{r['evaluaciones']} evaluaciones · J {r['J'] if exacto is not None else '—'} · quedan {restante}"))
        if not reintentar or k or not restante or motivo.startswith("cota"):
            break
        previa = p["p_mutacion"]
        nueva = por_tamano(inst.n)
        if nueva == previa:
            nueva *= 0.5 if inst.n >= 20 else 1.5
        p.update(p_mutacion=nueva, semilla=p["semilla"] + 1)
        traza.append(dict(regla="Ajuste", condicion=motivo,
                          accion=f"Reiniciar · mutación {previa:.5f} → {nueva:.5f}"))
    if mejor is None:
        mejor = construir_resultado(inst, "ag", None, p, [], 0, inicio)
    if usar_memoria and mejor["estado"] == "factible":
        pm = intentos[ganador]["parametros"]["p_mutacion"]
        historial = guardar(historial, experiencia(inst, presupuesto, pm,
                            dict(mejor, evaluaciones=presupuesto-restante)))
    traza.append(dict(regla="Cierre", condicion=mejor["estado"],
                      accion=f"Conservar intento {ganador+1}" if ganador is not None else "Sin búsqueda"))
    return dict(mejor, algoritmo="cognitivo", semilla=validar_parametros(parametros)["semilla"],
                intentos=intentos, ganador=ganador, traza=traza, eventos=eventos, perfil=rasgos,
                presupuesto=presupuesto, restante=restante, evaluaciones=presupuesto-restante,
                reparaciones=reparaciones, memoria=historial, acierto=encontrada is not None,
                estado_memoria=estado_mem, tiempo_s=time.perf_counter()-inicio)
