"""Percepción de cambios por ID y reglas operativas de atención."""
from collections import Counter

from ..model import Instancia, diagnosticar_infactibilidad


def cambios(inst, anterior):
    if anterior is None:
        return []
    antes = Instancia.desde_dict(anterior)
    eventos = []
    for grupo in ("funcionarios", "solicitudes"):
        prev = {x["id"]: x for x in getattr(antes, grupo)}
        act = {x["id"]: x for x in getattr(inst, grupo)}
        for id_ in sorted(prev.keys() | act.keys()):
            if id_ not in prev or id_ not in act:
                eventos.append(dict(grupo=grupo, id=id_, tipo="alta" if id_ in act else "baja"))
                continue
            for campo, nuevo in act[id_].items():
                viejo = prev[id_][campo]
                if viejo != nuevo:
                    tipo = "ausencia" if campo == "capacidad" and nuevo == 0 else campo
                    eventos.append(dict(grupo=grupo, id=id_, tipo=tipo, antes=viejo, despues=nuevo))
    return eventos


def observar(inst, anterior):
    eventos = cambios(inst, anterior)
    traza = []

    def regla(nombre, condicion, accion):
        traza.append(dict(regla=nombre, condicion=condicion, accion=accion))

    regla("Percepción", f"{inst.n} solicitudes · {len(inst.activos)}/{inst.m} activos",
          f"{len(eventos)} cambios detectados")
    for tipo, n in Counter(e["tipo"] for e in eventos).items():
        regla("Adaptación", f"{tipo} × {n}", "Recalcular dominios y cargas")
    for j, fid in enumerate(inst.ids_f):
        if inst.c[j] == 0:
            regla("Disponibilidad", fid + " ausente", "Excluir del reparto y de J")
        elif inst.r[j] == 0:
            regla("Capacidad", fid + " sin saldo", "Impedir esfuerzo adicional")
    temas = {s["tematica"]: len(d) for s, d in zip(inst.solicitudes, inst.dominio)}
    cobertura = " · ".join(
        f"{tema} ({n} {'persona activa' if n == 1 else 'personas activas'})"
        for tema, n in sorted(temas.items())
    )
    regla("Competencias", cobertura or "Sin temas solicitados",
          "Considerar solo responsables con la competencia requerida")
    razones = diagnosticar_infactibilidad(inst)
    if razones:
        regla("Restricción dura", razones[0], "Detener sin buscar")
    else:
        altas = [s["id"] for s in inst.solicitudes if s["prioridad"] == "Alta"]
        regla("Atención", f"{len(altas)} de prioridad alta", "Ordenar cada cola por prioridad e ID")
        traza[-1]["seleccion"] = altas
    return eventos, traza, razones
