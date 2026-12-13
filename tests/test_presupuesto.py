import json

import pytest

from core import genetic_algorithm as ag
from core.model import Instancia
from experiments.referencia import casos, huella, RUTA


def test_regresion_completa():
    datos = dict(casos())
    for fila in json.loads(RUTA.read_text())["resultados"]:
        inst = Instancia.desde_dict(datos[fila["escenario"]])
        p = {"semilla": fila["semilla"]}
        for limite in (None, fila["evaluaciones"]):
            assert huella(ag.ejecutar_ag(inst, p, tope=limite)) == fila["sha256"]


@pytest.mark.parametrize("limite", [0, 1, 2, 49, 50, 51, 115, 234])
def test_cuenta_real(monkeypatch, instancias, limite):
    llamadas = []
    evaluar = ag.evaluar

    def contar(inst, x):
        resultado = evaluar(inst, x)
        llamadas.append(resultado[0])
        return resultado

    monkeypatch.setattr(ag, "evaluar", contar)
    r = ag.ejecutar_ag(instancias["escala_150x12"], {"elitismo": 0}, tope=limite)
    assert r["evaluaciones"] == len(llamadas) == limite
    if not limite:
        assert r["J"] is None and r["estado"] == "sin_solucion_encontrada"
    elif min(llamadas)[0] == 0:
        assert r["J"] == round(min(llamadas)[1], 6)


def test_poblacion_y_supervisor(instancias):
    i = instancias["base_6x3"]
    with pytest.raises(ValueError):
        ag.ejecutar_ag(i, inicial=[[-1] * i.n])
    r = ag.ejecutar_ag(i, inicial=[[d[0] for d in i.dominio]], supervisor=lambda h: h["gen"] == 2)
    assert len(r["historial"]) == 3
