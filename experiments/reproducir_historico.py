"""Ejecuta el protocolo histórico en una copia temporal del commit original."""
import csv
import io
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

BASE = "1844c74fbee115d2be66663c45cf143fab6dba9b"
CAMPOS = ("escenario", "algoritmo", "semilla")


def leer_csv(texto, claves, omitir):
    filas = {}
    for fila in csv.DictReader(io.StringIO(texto)):
        clave = tuple(fila[k] for k in claves)
        if clave in filas:
            raise ValueError(f"Clave repetida {clave}")
        filas[clave] = {k: v for k, v in fila.items() if k != omitir}
    return filas


def comparar(ruta, archivo, claves, omitir):
    referencia = subprocess.check_output(["git", "show", f"{BASE}:evidencias/{archivo}"]).decode("utf8")
    original = leer_csv(referencia, claves, omitir)
    actual = leer_csv((ruta/archivo).read_text(encoding="utf8"), claves, omitir)
    diferencias = [dict(clave=k, referencia=original.get(k), reproduccion=actual.get(k))
                   for k in sorted(original.keys() | actual.keys()) if original.get(k) != actual.get(k)]
    return dict(archivo=archivo, filas_original=len(original), filas_copia=len(actual),
                campo_excluido=omitir, diferencias=diferencias)


def reproducir(destino):
    if destino.exists():
        raise FileExistsError(destino)
    with tempfile.TemporaryDirectory(prefix="bioasigna_1844c74_") as carpeta:
        raiz = Path(carpeta)
        datos = subprocess.check_output(["git", "-c", "core.autocrlf=false", "archive", "--format=zip", BASE, "core", "experiments",
                                         "data", "tests", "requirements.txt"])
        with zipfile.ZipFile(io.BytesIO(datos)) as z:
            z.extractall(raiz)
        for comando in (["-m", "pytest", "-q"], ["experiments/run_experiments.py", "--semillas", "30"]):
            print("Copia temporal del SHA", BASE, "· python -X utf8", *comando, flush=True)
            subprocess.run([sys.executable, "-X", "utf8", *comando], cwd=raiz, check=True)
        salida = raiz/"evidencias"
        comparaciones = [comparar(salida, "resultados_por_semilla.csv", CAMPOS, "tiempo_ms"),
                         comparar(salida, "resumen.csv", CAMPOS[:2], "tiempo_ms_mediana")]
        meta = json.loads((salida/"metadatos.json").read_text(encoding="utf8"))
        referencia = json.loads(subprocess.check_output(["git", "show", f"{BASE}:evidencias/metadatos.json"]))
        comprobaciones = {k: meta[k] == referencia[k] for k in
                          ("semillas", "n_semillas", "parametros_ag", "pesos_J", "presupuesto_local",
                           "huella_codigo_core", "huella_escenarios")}
        informe = dict(base=BASE, fecha=datetime.now().astimezone().isoformat(),
                       comparaciones=comparaciones, metadatos_coinciden=comprobaciones,
                       alcance="CSV sin tiempos y metadatos deterministas. No se exige identidad gráfica ni del entorno.")
        shutil.copytree(salida, destino)
        with (destino/"verificacion.json").open("x", encoding="utf8") as f:
            json.dump(informe, f, ensure_ascii=False, indent=2)
        for c in comparaciones:
            print(c["archivo"], c["filas_original"], c["filas_copia"], "diferencias", len(c["diferencias"]))
        print("Metadatos", comprobaciones)
        if not all(comprobaciones.values()) or any(c["diferencias"] for c in comparaciones):
            raise SystemExit("Revisar discrepancias en verificacion.json")


if __name__ == "__main__":
    reproducir(Path(sys.argv[1]))
