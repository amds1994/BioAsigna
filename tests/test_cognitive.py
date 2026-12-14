import json

import pytest

from core import api
from core.cognitive import ejecutar, por_tamano, validar_salida
from core.cognitive.memoria import cargar, experiencia, perfil, recuperar
from core.escenarios import aplicar_cambios
from core.model import Instancia
from conftest import verificar_reparto


@pytest.mark.parametrize("limite", [0, 1, 2, 10, 100, 501])
def test_reserva_y_mejor(instancias, limite):
    inst = instancias["escala_150x12"]
    r = ejecutar(inst, presupuesto=limite)
    intentos = r["intentos"]
    assert sum(i["evaluaciones"] for i in intentos) == limite - r["restante"] <= limite
    if limite >= 2:
        assert len(intentos) == 2
        assert intentos[0]["limite"] <= max(1, int(limite * .7))
        assert intentos[1]["parametros"]["p_mutacion"] < .05
    if r["asignacion"]:
        assert not verificar_reparto(inst.a_dict(), r["asignacion"])
        assert r["J"] == min(i["J"] for i in intentos if i["J"] is not None)


def test_supervision(instancias):
    assert por_tamano(6) > .05 > por_tamano(100)
    r = ejecutar(instancias["base_6x3"])
    assert len(r["intentos"]) == 1 and "cota" in r["intentos"][0]["motivo"]
    r = ejecutar(instancias["empaquetado_dificil"], paciencia=1)
    assert len(r["intentos"]) == 2 and "sin progreso" in r["intentos"][0]["motivo"]
    assert r["estado"] == "sin_solucion_encontrada" and r["J"] is None
    assert r["intentos"][1]["parametros"]["p_mutacion"] > .05


@pytest.mark.parametrize("caso", ["sin_competente", "saturacion"])
def test_restriccion(instancias, caso):
    r = ejecutar(instancias[caso])
    assert r["estado"] == "infactible_demostrada" and not r["intentos"] and r["J"] is None


@pytest.mark.parametrize("datos", ["{", "x"*32769, [None], [1]*41, {}, [{"version": 2}]],
                         ids=["json", "largo", "nulo", "muchas", "objeto", "version"])
def test_historial_corrupto(instancias, datos):
    r = ejecutar(instancias["base_6x3"], presupuesto=50, memoria=datos)
    assert not r["acierto"] and r["intentos"][0]["parametros"]["p_mutacion"] == .05


def test_memoria(instancias):
    i = instancias["base_6x3"]
    a = ejecutar(i, {"p_mutacion": .16})
    b = ejecutar(i, memoria=json.dumps(a["memoria"]))
    assert b["acierto"] and b["intentos"][0]["parametros"]["p_mutacion"] == .16
    assert not ejecutar(i, usar_memoria=False, memoria=a["memoria"])["acierto"]
    assert not ejecutar(i, presupuesto=5, memoria=a["memoria"])["acierto"]
    assert not ejecutar(i)["acierto"]
    e = experiencia(i, 4850, .02, a)
    assert recuperar(a["memoria"]+[e], perfil(i), 4850)[0] == e
    assert recuperar([e], perfil(instancias["escala_150x12"]), 4850)[0] is None
    for campo, valor in [("J", float("nan")), ("version", 2), ("p_mutacion", -1),
                         ("perfil", [0, 2, 1, 2]), ("datos", "extra")]:
        assert not cargar([dict(e, **{campo: valor})])[0]


def test_eventos(escenarios):
    e = escenarios["cambio_entorno"]
    d = aplicar_cambios(e["instancia"], e["cambios"])
    d["solicitudes"][0]["prioridad"] = "Alta" if d["solicitudes"][0]["prioridad"] != "Alta" else "Baja"
    i = Instancia.desde_dict(d)
    r = ejecutar(i, anterior=e["instancia"], presupuesto=500)
    assert {c["tipo"] for c in r["eventos"]} == {"alta", "ausencia", "capacidad", "prioridad"}
    assert any(t["regla"] == "Atención" for t in r["traza"])
    assert not verificar_reparto(d, r["asignacion"])
    with pytest.raises(ValueError):
        validar_salida(i, dict(r, asignacion={}))


def test_api(instancias):
    def llamar(**kw):
        return json.loads(api.ejecutar(json.dumps(dict(modo="comparar", presupuesto=100, **kw))))
    assert "error" in llamar(instancia={"funcionarios": [], "solicitudes": []})
    d = instancias["carga_moderada_20x5"].a_dict()
    r = llamar(instancia=d)
    assert set(r) == {"ag", "voraz", "local", "tamano", "original"}
    assert all(v["evaluaciones"] <= 100 for v in r.values())
    assert r["ag"]["asignacion"] == llamar(instancia=d)["ag"]["asignacion"]
