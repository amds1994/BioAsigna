import json

from core.model import Instancia, diagnosticar_infactibilidad
from experiments.actividad4 import instancias, resolver


def test_diseno():
    casos, entrenamiento = instancias()
    assert not any(d in casos.values() for d in entrenamiento)
    assert casos["E01"]["solicitudes"] == casos["E02"]["solicitudes"][:100]
    assert len(Instancia.desde_dict(casos["E03"]).activos) == 8
    assert diagnosticar_infactibilidad(Instancia.desde_dict(casos["E05"]))
    assert casos["E01"]["solicitudes"] != casos["E04"]["solicitudes"]


def test_fallback_e08():
    i = Instancia.desde_dict(instancias()[0]["E08"])
    a = resolver(i, "cognitivo", 1, "{", None)
    b = resolver(i, "cognitivo", 1, json.dumps([]), None)
    assert a["estado_memoria"] == "inválida" and a["asignacion"] == b["asignacion"]
