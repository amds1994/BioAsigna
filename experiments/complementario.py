"""Repite el protocolo ya cerrado sobre una instancia adicional, sin recalibrar."""
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path

from experiments.actividad4 import B, MODOS, PARAMETROS_BASE, corrida, csv_nuevo, guardar

CASO = "escala_150x12"
PRINCIPAL = Path("evidencias/actividad4/experimento")


def ejecutar(destino):
    inicio = time.perf_counter()
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    escenarios = json.loads(Path("data/scenarios.json").read_text(encoding="utf8"))["escenarios"]
    d = next(e["instancia"] for e in escenarios if e["id"] == CASO)
    origen = json.loads((PRINCIPAL/"entradas.json").read_text(encoding="utf8"))
    assert d not in origen["calibracion"] and d not in origen["evaluacion"].values()
    memoria = (PRINCIPAL/"memoria.json").read_text(encoding="utf8")
    anterior = json.loads((PRINCIPAL/"metadatos.json").read_text(encoding="utf8"))
    assert anterior["presupuesto"] == B and anterior["parametros"] == PARAMETROS_BASE
    destino.mkdir(parents=True, exist_ok=False)
    guardar(destino/"entradas.json", {"evaluacion": {CASO: d}})
    guardar(destino/"memoria.json", json.loads(memoria))
    tareas = [(s, {CASO: d}, memoria, sha, None) for s in range(1, 31)]
    filas = []
    with ProcessPoolExecutor(anterior["procesos"]) as pool, (destino/"trazas.jsonl").open("x", encoding="utf8") as f:
        for grupo, trazas in pool.map(corrida, tareas):
            filas.extend(grupo)
            for r in trazas:
                print(json.dumps(r, ensure_ascii=False, allow_nan=False), file=f)
            print("Semilla", grupo[0]["semilla"], "acumulado", len(filas), flush=True)
    assert len(filas) == 30*len(MODOS)
    csv_nuevo(destino/"ejecuciones.csv", filas)
    meta = dict(complementario=True, escenario=CASO, sha=sha, sha_principal=anterior["sha"],
                motivo="Añadido después del cierre de la etapa 3, a solicitud del estudiante. Análisis separado.",
                fecha=datetime.now().astimezone().isoformat(), python=platform.python_version(),
                plataforma=platform.platform(), cpu=platform.processor(), logicos=os.cpu_count(),
                procesos=anterior["procesos"], segundos=time.perf_counter()-inicio, semillas=30,
                modos=MODOS, presupuesto=B, parametros=PARAMETROS_BASE,
                memoria_sha256=hashlib.sha256(memoria.encode()).hexdigest())
    guardar(destino/"metadatos.json", meta)
    print(meta)


if __name__ == "__main__":
    ejecutar(Path(sys.argv[1]))
