"""Controles sobre los artefactos registrados, sin regenerar ni alterar datos."""
import csv
import json
from collections import Counter
from pathlib import Path

from core.cognitive import validar_salida
from core.escenarios import reasignadas
from core.model import Instancia
from conftest import verificar_reparto

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "evidencias/actividad4/experimento"


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf8"))


def test_web_sincronizada():
    archivos = leer(BASE/"docs/modulos.json")
    assert set(archivos) == {p.relative_to(BASE/"core").as_posix() for p in (BASE/"core").rglob("*.py")}
    for nombre in archivos:
        assert (BASE/"docs/core"/nombre).read_text(encoding="utf8") == (BASE/"core"/nombre).read_text(encoding="utf8")
    assert leer(BASE/"docs/scenarios.json") == leer(BASE/"data/scenarios.json")
    assert (BASE/"docs/.nojekyll").exists()


def test_corridas_registradas():
    entradas = leer(OUT/"entradas.json")
    casos = entradas["evaluacion"]
    instancias = {k: Instancia.desde_dict(d) for k,d in casos.items()}
    assert all(d not in casos.values() for d in entradas["calibracion"])
    estados = Counter()
    previos = {}
    with (OUT/"trazas.jsonl").open(encoding="utf8") as trazas, (OUT/"ejecuciones.csv").open(encoding="utf8") as f:
        for linea, fila in zip(trazas, csv.DictReader(f), strict=True):
            r = json.loads(linea)
            assert all(fila[k] == ("" if r[k] is None else str(r[k])) for k in fila)
            cid, modo, s = r["escenario"], r["modo"], r["semilla"]
            estados[r["estado"]] += 1
            assert r["evaluaciones"] <= r["presupuesto"] == 4850
            validar_salida(instancias[cid], r)
            if cid == "E05":
                assert r["estado"] == "infactible_demostrada" and r["evaluaciones"] == 0
                continue
            a = r["asignacion"]
            assert not verificar_reparto(casos[cid], a)
            if cid == "E01":
                previos[modo, s] = a
            if cid in entradas["previo"]:
                assert r["movimientos"] == reasignadas(previos[modo, s], a)
                assert r["reasignadas"] == len(r["movimientos"])
            if r["historial_intentos"]:
                intentos = r["historial_intentos"]
                assert sum(i["evaluaciones"] for i in intentos) == r["evaluaciones"]
                assert all(i["evaluaciones"] <= i["limite"] for i in intentos)
                assert r["J"] == min(i["J"] for i in intentos if i["J"] is not None)
                if len(intentos) == 2:
                    assert intentos[0]["limite"] == 3395
                    assert intentos[1]["limite"] == intentos[0]["restante"]
            if cid == "EX" and modo == "cognitivo":
                assert r["brecha"] == 0
    assert estados == {"factible": 1680, "infactible_demostrada": 7}
