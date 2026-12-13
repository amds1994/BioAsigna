"""Copia el motor y los escenarios a docs/ (la carpeta que publica GitHub Pages).

La web carga core/*.py por red y los ejecuta con Pyodide, así que el motor debe estar
dentro de la carpeta publicada. Ejecutar tras cambiar core/ o los escenarios:

    python build_web.py
    python -m http.server --directory docs 8000     # y abrir http://localhost:8000
"""
import json
import shutil
from pathlib import Path

raiz = Path(__file__).resolve().parent
docs = raiz / "docs"
archivos = []
for fuente in sorted((raiz / "core").rglob("*.py")):
    destino = docs / fuente.relative_to(raiz)
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(fuente, destino)
    archivos.append(fuente.relative_to(raiz / "core").as_posix())
(docs / "modulos.json").write_text(json.dumps(archivos, indent=2) + "\n", encoding="utf8")
shutil.copyfile(raiz / "data/scenarios.json", docs / "scenarios.json")
(docs / ".nojekyll").touch(exist_ok=True)
print(len(archivos), "módulos sincronizados con escenarios y manifiesto")
