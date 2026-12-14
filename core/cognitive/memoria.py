"""Historial de configuraciones, sin identificadores ni asignaciones."""
import json
import math

VERSION = 1
MAXIMO = 40
UMBRAL = 0.20


def perfil(inst):
    capacidad = sum(inst.r)
    # Fracción de pares solicitud-activo que cumplen competencia.
    cobertura = sum(map(len, inst.dominio)) / max(1, inst.n * len(inst.activos))
    return [inst.n, len(inst.activos), sum(inst.e) / capacidad if capacidad else 0, cobertura]


def experiencia(inst, presupuesto, pm, resultado):
    return dict(version=VERSION, perfil=perfil(inst), presupuesto=presupuesto,
                p_mutacion=pm, estado=resultado["estado"], J=resultado["J"],
                evaluaciones=resultado["evaluaciones"])


def _valida(e):
    if type(e) is not dict or set(e) != {"version", "perfil", "presupuesto", "p_mutacion",
                                        "estado", "J", "evaluaciones"}:
        return False

    def numero(x, limite):
        return type(x) in (float, int) and 0 <= x <= limite and math.isfinite(x)

    def entero(x, limite):
        return type(x) is int and numero(x, limite)

    p = e["perfil"]
    return (entero(e["version"], VERSION) and e["version"] == VERSION
            and type(p) is list and len(p) == 4 and entero(p[0], 10**6)
            and entero(p[1], 10**6) and numero(p[2], 10**6) and numero(p[3], 1)
            and entero(e["presupuesto"], 10**9)
            and entero(e["evaluaciones"], e["presupuesto"])
            and numero(e["p_mutacion"], 1)
            and e["estado"] == "factible" and numero(e["J"], 10**6)
            and e["evaluaciones"] > 0)


def cargar(datos):
    if datos is None:
        return [], "vacía"
    try:
        if isinstance(datos, str):
            if len(datos) > 32768:
                return [], "excesiva"
            datos = json.loads(datos)
        if type(datos) is list and len(datos) <= MAXIMO and all(map(_valida, datos)):
            return list(datos), "compatible" if datos else "vacía"
    except (ValueError, RecursionError, OverflowError):
        pass
    return [], "inválida"


def recuperar(historial, actual, presupuesto):
    # Distancia relativa máxima por rasgo. A igual distancia gana la más reciente.
    candidatos = []
    for pos, e in enumerate(historial):
        if e["presupuesto"] != presupuesto:
            continue
        distancia = max(abs(a-b) / max(1, a, b) for a, b in zip(actual, e["perfil"]))
        if distancia <= UMBRAL:
            candidatos.append((distancia, -pos, e))
    if not candidatos:
        return None, None
    distancia, _, elegida = min(candidatos)
    return elegida, distancia


def guardar(historial, nueva):
    if not _valida(nueva):
        return historial
    return (historial + [nueva])[-MAXIMO:]
