"""Referencia de la actividad 4. Ejecutar como módulo desde la raíz."""
import csv
import hashlib
import json
import platform
import subprocess
from datetime import datetime
from pathlib import Path

from core.escenarios import aplicar_cambios
from core.genetic_algorithm import ejecutar_ag
from core.model import Instancia, PARAMETROS_BASE
from experiments.run_experiments import fila

RUTA = Path("evidencias/actividad4/linea_base.json")


def casos():
    for e in json.loads(Path("data/scenarios.json").read_text(encoding="utf8"))["escenarios"]:
        if e["id"] == "cambio_entorno":
            yield "cambio_entorno_antes", e["instancia"]
            yield "cambio_entorno_despues", aplicar_cambios(e["instancia"], e["cambios"])
        else:
            yield e["id"], e["instancia"]


def huella(resultado):
    datos = {k: v for k, v in resultado.items() if k != "tiempo_s"}
    return hashlib.sha256(json.dumps(datos, sort_keys=True).encode()).hexdigest()


def generar():
    with open("evidencias/resultados_por_semilla.csv", encoding="utf8") as f:
        referencia = {r["escenario"]: r for r in csv.DictReader(f)
                      if r["algoritmo"] == "ag" and r["semilla"] == "1"}
    assert (PARAMETROS_BASE["poblacion"], PARAMETROS_BASE["generaciones"]) == (50, 100)
    filas = []
    for caso, datos in casos():
        for s in (1, 42):
            r = ejecutar_ag(Instancia.desde_dict(datos), dict(PARAMETROS_BASE, semilla=s))
            registro = fila(caso, "ag", s, r)
            if s == 1:
                esperado = referencia.pop(caso)
                for k, v in registro.items():
                    if k != "tiempo_ms":
                        assert esperado[k] == ("" if v is None else str(v)), (caso, k, v, esperado[k])
            filas.append(dict(registro, sha256=huella(r)))
            print(caso, s, r["estado"], r["J"], r["evaluaciones"])
    assert not referencia
    print("Semilla 1 coincide con el CSV salvo tiempo:", len(filas)//2, "casos")
    datos = dict(sha=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                 fecha=datetime.now().astimezone().isoformat(), python=platform.python_version(),
                 parametros=PARAMETROS_BASE, resultados=filas)
    RUTA.parent.mkdir(exist_ok=True)
    with RUTA.open("x", encoding="utf8") as f:
        json.dump(datos, f, indent=2)


if __name__ == "__main__":
    generar()
