"""Contrastes descriptivos del informe. Cada conjunto se mantiene separado."""
import csv
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

from experiments.actividad4 import csv_nuevo, guardar
from experiments.run_experiments import prueba_signos

BASE = Path("evidencias/actividad4")
CONTRASTES = [("tamano", "original")] + [
    ("cognitivo", otro) for otro in ("original", "tamano", "local", "voraz", "sin_memoria", "sin_meta")
]


def contrastes(origen, filas):
    costos = {(r["escenario"], r["semilla"], r["modo"]): float(r["J"])
              for r in filas if r["estado"] == "factible"}
    for a, b in CONTRASTES:
        dif = [j-costos[c,s,b] for (c,s,m),j in costos.items() if m == a and (c,s,b) in costos]
        gana, empate, pierde, _ = prueba_signos(dif)
        yield dict(conjunto=origen, principal=a, referencia=b, pares=len(dif), gana=gana,
                   empata=empate, pierde=pierde, media_delta=round(statistics.mean(dif), 9),
                   mediana_delta=round(statistics.median(dif), 9))


def generar(out):
    out.mkdir(parents=True, exist_ok=False)
    resumen, movimientos = [], {}
    for origen in ("experimento", "complementario_150x12", "control_ausencias"):
        with (BASE/origen/"ejecuciones.csv").open(encoding="utf8") as archivo:
            filas = list(csv.DictReader(archivo))
        if origen == "control_ausencias":
            for f in filas:
                f["escenario"] = "E03_aislado"
        resumen.extend(contrastes(origen, filas))
        if origen == "experimento":
            reducidas = [r for r in filas if r["escenario"] not in ("E04", "EX")]
            resumen.extend(contrastes("sensibilidad_sin_E04_EX", reducidas))
        with (BASE/origen/"trazas.jsonl").open(encoding="utf8") as archivo:
            for linea in archivo:
                r = json.loads(linea)
                if r["modo"] == "cognitivo" and r["semilla"] == 1 and r["cambios"]:
                    eventos = r["cambios"]
                    movimientos[r["escenario"]] = dict(
                        total=len(eventos), por_tipo=dict(Counter(c["tipo"] for c in eventos)),
                        solicitudes_distintas=len({c["id"] for c in eventos if c["grupo"]=="solicitudes"}))
    csv_nuevo(out/"contrastes.csv", resumen)
    guardar(out/"eventos.json", movimientos)


if __name__ == "__main__":
    generar(Path(sys.argv[1]))
