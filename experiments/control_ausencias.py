"""Control posterior de E03. Solo se cambia la capacidad de F1 y F2."""
import json
import platform
import statistics as st
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path

from core.cognitive.percepcion import cambios
from core.escenarios import aplicar_cambios
from core.model import Instancia
from experiments.actividad4 import B, MODOS, corrida, csv_nuevo, guardar
from experiments.complementario import PRINCIPAL


def ejecutar(out):
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    antes = json.loads((PRINCIPAL/"entradas.json").read_text(encoding="utf8"))["evaluacion"]["E01"]
    ausentes = ("F1", "F2")
    despues = aplicar_cambios(antes, [dict(tipo="deshabilitar_funcionario", funcionario=f) for f in ausentes])
    eventos = cambios(Instancia.desde_dict(despues), antes)
    assert [(x["tipo"], x["id"]) for x in eventos] == [("ausencia", f) for f in ausentes]
    casos = {"E01": antes, "E03": despues}
    memoria = (PRINCIPAL/"memoria.json").read_text(encoding="utf8")
    referencia = {}
    with (PRINCIPAL/"trazas.jsonl").open(encoding="utf8") as archivo:
        for linea in archivo:
            r = json.loads(linea)
            if r["escenario"] == "E01":
                referencia[r["modo"], r["semilla"]] = r["asignacion"]
    out.mkdir(parents=True, exist_ok=False)
    guardar(out/"entradas.json", dict(evaluacion=casos, eventos=eventos))
    tareas = [(s, casos, memoria, sha, None) for s in range(1, 31)]
    filas = []
    with ProcessPoolExecutor(3) as pool, (out/"trazas.jsonl").open("x", encoding="utf8") as f:
        for _, trazas in pool.map(corrida, tareas):
            for r in trazas:
                a = referencia[r["modo"], r["semilla"]]
                if r["escenario"] == "E01":
                    assert r["asignacion"] == a
                else:
                    assert r["cambios"] == eventos
                    r["escenario"] = "E03_aislado"
                    forzadas = [s for s, fid in a.items() if fid in ausentes]
                    if r["movimientos"] is not None:
                        assert set(forzadas) <= set(r["movimientos"])
                    filas.append({k: r[k] for k in ("modo", "semilla", "estado", "J", "evaluaciones",
                                                    "tiempo_ms", "reasignadas", "acierto", "sha")} |
                                 dict(por_ausencia=len(forzadas)))
                print(json.dumps(r, ensure_ascii=False), file=f)
    csv_nuevo(out/"ejecuciones.csv", filas)
    resumen = []
    for modo in MODOS:
        fs = [f for f in filas if f["modo"] == modo and f["J"] is not None]
        mov = [f["reasignadas"] for f in fs]
        resumen.append(dict(modo=modo, validas=len(fs), mediana_J=st.median(f["J"] for f in fs),
                            mediana_reasignadas=st.median(mov), minimo=min(mov), maximo=max(mov),
                            mediana_por_ausencia=st.median(f["por_ausencia"] for f in fs),
                            mediana_otras=st.median(f["reasignadas"]-f["por_ausencia"] for f in fs)))
        print(resumen[-1])
    csv_nuevo(out/"resumen.csv", resumen)
    guardar(out/"metadatos.json", dict(sha=sha, fecha=datetime.now().astimezone().isoformat(),
            motivo="Control posterior al detectar cambios simultáneos en E03. Fuera del análisis principal.",
            python=platform.python_version(), semillas=30, procesos=3, presupuesto=B, memoria="experimento/memoria.json",
            verificaciones_E01=len(referencia), corridas_ausencias=len(filas)))


if __name__ == "__main__":
    ejecutar(Path(sys.argv[1]))
