import csv
import json
import tempfile
from pathlib import Path

from conftest import verificar_reparto
from core.cognitive import validar_salida
from core.cognitive.percepcion import cambios
from core.escenarios import reasignadas
from core.model import Instancia
from experiments.actividad4 import B, MODOS
from experiments.sintesis4 import generar

BASE = Path(__file__).resolve().parents[1] / "evidencias/actividad4"


def leer(path):
    return json.loads(path.read_text(encoding="utf8"))


def trazas(path):
    with (path/"trazas.jsonl").open(encoding="utf8") as f:
        for linea in f:
            yield json.loads(linea)


def test_complementario():
    raiz = BASE/"complementario_150x12"
    assert leer(raiz/"memoria.json") == leer(BASE/"experimento/memoria.json")
    meta = leer(raiz/"metadatos.json")
    assert meta["complementario"] and meta["presupuesto"] == B
    caso = leer(raiz/"entradas.json")["evaluacion"]["escala_150x12"]
    original = leer(BASE.parents[1]/"data/scenarios.json")["escenarios"]
    assert caso == next(e["instancia"] for e in original if e["id"] == "escala_150x12")
    i = Instancia.desde_dict(caso)
    claves = set()
    with (raiz/"ejecuciones.csv").open(encoding="utf8") as f:
        for r, fila in zip(trazas(raiz), csv.DictReader(f), strict=True):
            assert all(v == ("" if r[k] is None else str(r[k])) for k,v in fila.items())
            assert r["sha"] == meta["sha"] and r["evaluaciones"] <= B
            assert not verificar_reparto(caso, r["asignacion"])
            validar_salida(i, r)
            assert (r["modo"],r["semilla"]) not in claves
            claves.add((r["modo"],r["semilla"]))
    assert claves == {(m,s) for m in MODOS for s in range(1,31)}


def test_ausencias():
    raiz = BASE/"control_ausencias"
    casos = leer(raiz/"entradas.json")["evaluacion"]
    assert casos["E01"] == leer(BASE/"experimento/entradas.json")["evaluacion"]["E01"]
    antes = {(r["modo"],r["semilla"]):r["asignacion"] for r in trazas(BASE/"experimento")
             if r["escenario"] == "E01"}
    inst = Instancia.desde_dict(casos["E03"])
    eventos = cambios(inst, casos["E01"])
    assert [(e["tipo"],e["id"]) for e in eventos] == [("ausencia","F1"),("ausencia","F2")]
    nuevos = (r for r in trazas(raiz) if r["escenario"] == "E03_aislado")
    with (raiz/"ejecuciones.csv").open(encoding="utf8") as f:
        for r, fila in zip(nuevos, csv.DictReader(f), strict=True):
            a = antes.pop((fila["modo"], int(fila["semilla"])))
            assert r["cambios"] == eventos and r["evaluaciones"] <= B
            assert not verificar_reparto(casos["E03"], r["asignacion"])
            validar_salida(inst, r)
            assert r["movimientos"] == reasignadas(a,r["asignacion"])
            assert len(r["movimientos"]) == int(fila["reasignadas"])
            assert int(fila["por_ausencia"]) == sum(v in ("F1","F2") for v in a.values())
    assert not antes


def test_reproduccion():
    carpeta = BASE/"reproduccion_historica"
    informe = leer(carpeta/"verificacion.json")
    assert all(informe["metadatos_coinciden"].values())
    for c in informe["comparaciones"]:
        def leer_filas(path):
            with (path/c["archivo"]).open(encoding="utf8") as f:
                return [{k:v for k,v in x.items() if k!=c["campo_excluido"]} for x in csv.DictReader(f)]
        assert leer_filas(carpeta) == leer_filas(BASE.parent)
        assert not c["diferencias"]


def test_sintesis():
    with tempfile.TemporaryDirectory(prefix="bioasigna_sintesis_") as carpeta:
        out = Path(carpeta)/"sintesis"
        generar(out)
        for archivo in out.iterdir():
            assert archivo.read_text(encoding="utf8") == (BASE/"sintesis"/archivo.name).read_text(encoding="utf8")
