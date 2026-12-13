'use strict';
let api;
async function cargar({version, archivos, cdn}) {
  importScripts(cdn + 'pyodide.js');
  const py = await loadPyodide({indexURL: cdn});
  const raiz = '/home/pyodide/core/';
  await Promise.all(archivos.map(async nombre => {
    const respuesta = await fetch('core/' + nombre + '?v=' + version);
    if (!respuesta.ok) throw new Error('No se pudo cargar ' + nombre);
    const ruta = raiz + nombre;
    py.FS.mkdirTree(ruta.slice(0, ruta.lastIndexOf('/')));
    py.FS.writeFile(ruta, await respuesta.text());
  }));
  py.runPython("import sys\nsys.path.insert(0, '/home/pyodide')");
  api = py.pyimport('core.api');
}

self.onmessage = async ({data}) => {
  try {
    if (data.nombre === 'iniciar') {
      await cargar(data.args[0]);
      self.postMessage({valor: true});
    } else {
      self.postMessage({valor: JSON.parse(api[data.nombre](...data.args))});
    }
  } catch (e) {
    self.postMessage({fallo: e.message});
  }
};
