"""Ejecución local reproducible. Usa un directorio nuevo por corrida."""
import argparse
import csv
import json
import os
import platform
import random
import statistics
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from datetime import datetime
from pathlib import Path

from core.baselines import busqueda_local, optimo_exacto, voraz
from core.cognitive import ejecutar, por_tamano, validar_salida
from core.cognitive.memoria import experiencia
from core.cognitive.percepcion import cambios
from core.escenarios import reasignadas
from core.genetic_algorithm import ejecutar_ag
from core.model import Instancia, PARAMETROS_BASE, PRIORIDADES

B = 4850
MODOS = ("original", "cognitivo", "voraz", "local", "tamano", "sin_memoria", "sin_meta")
PREVIO = {"E02": "E01", "E03": "E01", "E04": "E01"}
CONFIGS = (.01, .02, .05)
CALIBRACION = (101, 102, 103)


def sintetica(semilla, n, ausentes=0):
    rng = random.Random(semilla)
    fs = [dict(id=f"F{j+1}", competencias=list("ABC" if j % 3 == 0 else "AB" if j % 3 == 1 else "BC"),
               pendiente=rng.randint(1, 4), capacidad=0 if j < ausentes else rng.randint(37, 43))
          for j in range(10)]
    ss = [dict(id=f"S{i+1:03}", tematica=rng.choice("ABC"), esfuerzo=rng.choice([1, 2, 2, 3]),
               prioridad=rng.choice(PRIORIDADES)) for i in range(n)]
    return dict(funcionarios=fs, solicitudes=ss)


def instancias():
    existentes = {e["id"]: e["instancia"] for e in
                  json.loads(Path("data/scenarios.json").read_text(encoding="utf8"))["escenarios"]}
    normal = sintetica(4, 100)
    prioridades = deepcopy(normal)
    for s in prioridades["solicitudes"][:75]:
        s["prioridad"] = "Alta"
    casos = dict(E01=normal, E02=sintetica(4, 150), E03=sintetica(4, 100, 2),
                 E04=prioridades, E05=sintetica(4, 250, 2), E06=sintetica(31, 105),
                 E07=existentes["heterogeneidad_30x6"], E08=existentes["carga_moderada_20x5"],
                 EX=existentes["base_6x3"])
    entrenamiento = [sintetica(501, 98), sintetica(502, 148), sintetica(503, 102, 2)]
    assert all(i not in casos.values() for i in entrenamiento)
    return casos, entrenamiento


def calibrar(entrenamiento):
    memoria, registros = [], []
    for idx, datos in enumerate(entrenamiento):
        inst = Instancia.desde_dict(datos)
        opciones = []
        for pm in CONFIGS:
            validos = []
            for s in CALIBRACION:
                r = ejecutar_ag(inst, dict(semilla=s, p_mutacion=pm), tope=B)
                j = validar_salida(inst, r)
                registros.append(dict(instancia=idx, semilla=s, p_mutacion=pm, J=r["J"],
                                      estado=r["estado"], evaluaciones=r["evaluaciones"],
                                      tiempo_s=r["tiempo_s"]))
                if j is not None:
                    validos.append(r)
            if validos:
                validos.sort(key=lambda r: r["J"])
                opciones.append((-len(validos), statistics.median(r["J"] for r in validos),
                                 pm, validos[len(validos)//2]))
        if opciones:
            _, _, pm, r = min(opciones)
            memoria.append(experiencia(inst, B, pm, r))
    return json.dumps(memoria), registros


def resolver(inst, modo, s, memoria, anterior):
    p = dict(semilla=s)
    if modo == "voraz":
        return voraz(inst)
    if modo == "local":
        return busqueda_local(inst, s, B)
    if modo in ("original", "tamano"):
        if modo == "tamano":
            p["p_mutacion"] = por_tamano(inst.n)
        return ejecutar_ag(inst, p, tope=B)
    return ejecutar(inst, p, presupuesto=B, memoria=memoria, anterior=anterior,
                    usar_memoria=modo != "sin_memoria", metacognicion=modo != "sin_meta")


def corrida(args):
    s, casos, memoria, sha, optimo = args
    filas, detalle, previas = [], [], {}
    for cid, d in casos.items():
        if cid == "E05" and s != 1:
            continue
        anterior = casos.get(PREVIO.get(cid))
        inst = Instancia.desde_dict(d)
        eventos = cambios(inst, anterior)
        orden = list(MODOS)
        random.Random(s).shuffle(orden)
        for modo in orden:
            t = time.perf_counter()
            r = resolver(inst, modo, s, "{" if cid == "E08" else memoria, anterior)
            ms = (time.perf_counter()-t)*1000
            j = validar_salida(inst, r)
            a = r["asignacion"]
            if cid == "E01":
                previas[modo] = a
            mov = None
            if anterior and a and previas[modo]:
                mov = reasignadas(previas[modo], a)
            if a:
                prioridad = {x["id"]: PRIORIDADES.index(x["prioridad"]) for x in inst.solicitudes}
                for fid, cola in r["colas"].items():
                    assert cola == sorted((x for x in a if a[x] == fid), key=lambda x: (prioridad[x], x))
            assert 0 <= r["evaluaciones"] <= B
            if cid == "E05":
                assert r["estado"] == "infactible_demostrada" and not r["evaluaciones"]
            intentos = r.get("intentos", [])
            pm = por_tamano(inst.n) if modo == "tamano" else .05 if modo == "original" else None
            if intentos:
                pm = intentos[0]["parametros"]["p_mutacion"]
            fila = dict(escenario=cid, modo=modo, semilla=s, sha=sha, presupuesto=B,
                        evaluaciones=r["evaluaciones"], estado=r["estado"], J=r["J"],
                        max_u=r["max_u"], sigma_u=r["sigma_u"], exceso=r["exceso"],
                        total=inst.n, asignadas=len(a) if a is not None else None,
                        violaciones=0 if j is not None else None, tiempo_ms=round(ms, 5),
                        intentos=len(intentos) or int(r["evaluaciones"] > 0),
                        pm_inicial=pm, pm_reintento=intentos[1]["parametros"]["p_mutacion"]
                        if len(intentos) > 1 else None, acierto=r.get("acierto"),
                        memoria=r.get("estado_memoria"), eventos=len(eventos),
                        reasignadas=len(mov) if mov is not None else None,
                        brecha=round(j-optimo, 8) if cid == "EX" and j is not None else None)
            filas.append(fila)
            detalle.append(dict(fila, traza=r.get("traza"), cambios=eventos, movimientos=mov,
                                historial_intentos=intentos, ganador=r.get("ganador"),
                                asignacion=a, razones=r["razones"]))
    return filas, detalle


def csv_nuevo(path, filas):
    with path.open("x", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(filas)


def guardar(path, datos):
    with path.open("x", encoding="utf8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2, allow_nan=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("destino", type=Path)
    parser.add_argument("--semillas", type=int, default=30)
    parser.add_argument("--procesos", type=int, default=3)
    args = parser.parse_args()
    out = args.destino
    out.mkdir(parents=True, exist_ok=False)
    inicio = time.perf_counter()
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    casos, entrenamiento = instancias()
    guardar(out/"entradas.json", dict(evaluacion=casos, calibracion=entrenamiento, previo=PREVIO))
    ex = optimo_exacto(Instancia.desde_dict(casos["EX"]))
    assert ex["estado"] == "factible"
    guardar(out/"exacto.json", ex)
    memoria, registros = calibrar(entrenamiento)
    csv_nuevo(out/"calibracion.csv", registros)
    guardar(out/"memoria.json", json.loads(memoria))
    print("Calibración", len(registros), "corridas", memoria, flush=True)
    filas = []
    tareas = [(s, casos, memoria, sha, ex["J"]) for s in range(1, args.semillas+1)]
    with ProcessPoolExecutor(args.procesos) as pool, (out/"trazas.jsonl").open("x", encoding="utf8") as f:
        for grupo, detalles in pool.map(corrida, tareas):
            filas.extend(grupo)
            for detalle in detalles:
                print(json.dumps(detalle, ensure_ascii=False, allow_nan=False), file=f)
            f.flush()
            print("Semilla", grupo[0]["semilla"], "acumulado", len(filas), flush=True)
    csv_nuevo(out/"ejecuciones.csv", filas)
    meta = dict(sha=sha, fecha=datetime.now().astimezone().isoformat(), python=platform.python_version(),
                plataforma=platform.platform(), cpu=platform.processor(), logicos=os.cpu_count(),
                procesos=args.procesos, segundos=time.perf_counter()-inicio, semillas=args.semillas,
                presupuesto=B, parametros=PARAMETROS_BASE, calibracion=CALIBRACION, opciones=CONFIGS,
                historial_E08="{", exacto_EX=ex["J"])
    guardar(out/"metadatos.json", meta)
    print(meta)


if __name__ == "__main__":
    main()
