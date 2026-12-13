"""Tablas y figuras a partir de los registros de evaluación, sin imputación."""
import csv
import json
import statistics as st
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from experiments.actividad4 import MODOS, csv_nuevo
from experiments.run_experiments import prueba_signos

NOMBRES = ("Original", "Cognitivo", "Voraz", "Local", "AG tamaño", "Sin memoria", "Sin supervisión")
COLORES = ("#24456b", "#008374", "#c2541b", "#7869a0", "#ad7c0d", "#5591b8", "#993c64")


def valores(filas, campo):
    return [float(f[campo]) for f in filas if f[campo] != ""]


def mediana(xs):
    return st.median(xs) if xs else None


def analizar(ruta):
    meta = json.loads((ruta/"metadatos.json").read_text())
    with (ruta/"ejecuciones.csv").open(encoding="utf8") as f:
        filas = list(csv.DictReader(f))
    n = meta["semillas"]
    casos = sorted({f["escenario"] for f in filas})
    if meta.get("complementario"):
        assert casos == ["escala_150x12"] and n == 30 and len(filas) == n * len(MODOS)
    else:
        assert len(casos) == 9 and len(filas) == (8*n+1)*len(MODOS)
    grupos = {(c, m): {int(f["semilla"]): f for f in filas if f["escenario"] == c and f["modo"] == m}
              for c in casos for m in MODOS}
    resumen, pares = [], []
    for (c, m), grupo in grupos.items():
        assert set(grupo) == set(range(1, 2 if c == "E05" else n+1))
        fs = list(grupo.values())
        assert all(f["sha"] == meta["sha"] and int(f["evaluaciones"]) <= meta["presupuesto"]
                   and (f["J"] != "") == (f["estado"] == "factible") for f in fs)
        js = valores(fs, "J")
        resumen.append(dict(escenario=c, modo=m, n=len(fs), factibles=len(js),
                            tasa=len(js)/len(fs), J_mediana=mediana(js),
                            J_media=st.mean(js) if js else None, J_de=st.stdev(js) if len(js)>1 else None,
                            max_u_mediana=mediana(valores(fs, "max_u")),
                            sigma_mediana=mediana(valores(fs, "sigma_u")),
                            ms_mediana=mediana(valores(fs, "tiempo_ms")),
                            evaluaciones_mediana=mediana(valores(fs, "evaluaciones")),
                            reasignadas_mediana=mediana(valores(fs, "reasignadas")),
                            aciertos=sum(f["acierto"]=="True" for f in fs),
                            ajustes=sum(bool(f["pm_reintento"]) for f in fs),
                            brecha_mediana=mediana(valores(fs, "brecha"))))
        if m == "cognitivo":
            continue
        for principal in ("cognitivo", "original"):
            if m == principal:
                continue
            dif, solo_a, solo_b, ninguno = [], 0, 0, 0
            for s, b in grupo.items():
                a = grupos[c, principal][s]
                if a["J"] and b["J"]:
                    dif.append(float(a["J"])-float(b["J"]))
                elif a["J"]:
                    solo_a += 1
                elif b["J"]:
                    solo_b += 1
                else:
                    ninguno += 1
            gana, empata, pierde, p = prueba_signos(dif)
            pares.append(dict(escenario=c, principal=principal, referencia=m, validos=len(dif),
                              solo_principal=solo_a, solo_referencia=solo_b, ninguno=ninguno,
                              mediana_delta_J=mediana(dif), media_delta_J=st.mean(dif) if dif else None,
                              gana=gana, empata=empata, pierde=pierde, n_signos=gana+pierde,
                              p_bilateral=p if gana+pierde and m!="voraz" else None))
    out = ruta/"analisis"
    out.mkdir()
    csv_nuevo(out/"resumen.csv", resumen)
    csv_nuevo(out/"pares.csv", pares)
    for f in pares:
        if f["principal"]=="cognitivo" and f["referencia"]=="original":
            print(f["escenario"], "válidos, gana, empata, pierde, mediana delta J",
                  *(f[k] for k in ("validos","gana","empata","pierde","mediana_delta_J")))
    with (out/"tabla.md").open("x", encoding="utf8") as f:
        campos = ["escenario","modo","n","factibles","J_mediana","J_media","J_de","ms_mediana",
                  "evaluaciones_mediana","reasignadas_mediana","aciertos","ajustes"]
        print("|"+"|".join(campos)+"|", "|"+ "---|"*len(campos), sep="\n", file=f)
        for r in resumen:
            print("|"+"|".join("—" if r[k] is None else r[k] if isinstance(r[k], str) else f"{r[k]:.6g}" for k in campos)+"|", file=f)
    if meta.get("complementario"):
        graficar_escala(out, casos[0], grupos)
    else:
        graficar(out, casos, grupos, resumen, n)


def graficar_escala(out, caso, grupos):
    fig, ax = plt.subplots(figsize=(11, 5.6))
    etiquetas = []
    for i, modo in enumerate(MODOS):
        js = valores(grupos[caso, modo].values(), "J")
        etiquetas.append(f"{NOMBRES[i]}  ({len(js)}/30)")
        if js:
            cajas = ax.boxplot(js, vert=False, positions=[i], patch_artist=True, widths=.5,
                               medianprops={"linewidth": 2, "color": "#132e46"})
            cajas["boxes"][0].set_facecolor(COLORES[i])
            cajas["boxes"][0].set_alpha(.6)
    ax.set_yticks(range(len(MODOS)), etiquetas)
    ax.invert_yaxis()
    ax.grid(axis="x", alpha=.2)
    ax.set_xlabel("Costo J en asignaciones factibles · menor es mejor")
    ax.set_title("Escala 150 × 12   |   Experimento complementario posterior", loc="left",
                 fontsize=15, pad=18, weight="bold", color="#173958")
    fig.text(.04, .035, "Semillas 1–30 · Válidas/total entre paréntesis · Tope de 4.850 evaluaciones · Voraz determinista")
    fig.tight_layout(rect=(.02,.08,.99,.98))
    for ext in ("png", "svg"):
        fig.savefig(out/f"escala_150x12.{ext}", dpi=220)
    plt.close(fig)


def graficar(out, casos, grupos, resumen, n):
    plt.rcParams.update({"font.size":10, "axes.spines.top":False, "axes.spines.right":False,
                         "axes.spines.left":False, "svg.fonttype":"none"})
    nota = f"Semillas 1–{n} por modo · E05 solo semilla 1 (diagnóstico) · EX caso exacto"
    def guardar(fig, nombre, titulo, pie):
        fig.suptitle(titulo, x=.06, ha="left", weight="bold", color="#173958", fontsize=16)
        fig.text(.06, .025, nota+"\n"+pie, color="#3b5061")
        fig.tight_layout(rect=(.025,.105,.99,.97))
        for ext in ("png", "svg"):
            fig.savefig(out/f"{nombre}.{ext}", dpi=220)
        plt.close(fig)

    fig, axes = plt.subplots(3,3,figsize=(14,10))
    for ax,c in zip(axes.flat,casos):
        pares = [(a["J"],grupos[c,"cognitivo"][s]["J"]) for s,a in grupos[c,"original"].items()
                 if a["J"] and grupos[c,"cognitivo"][s]["J"]]
        if pares:
            cajas = ax.boxplot([[float(x[i]) for x in pares] for i in range(2)], patch_artist=True,
                               widths=.45, medianprops={"color":"#102636","linewidth":2})
            for caja,color in zip(cajas["boxes"],COLORES):
                caja.set_facecolor(color)
                caja.set_alpha(.65)
            ax.set_xticks([1,2],NOMBRES[:2])
            ax.ticklabel_format(useOffset=False, axis="y")
            ax.grid(axis="y", alpha=.2)
        else:
            ax.text(.5,.5,"Infactibilidad demostrada",ha="center")
            ax.set_axis_off()
        ax.set_title(f"{c}   ·   {len(pares)} pares")
    guardar(fig,"calidad","Distribución del costo J en pares factibles",
            "Menor J es mejor. Se excluyen los pares sin dos asignaciones válidas. Cada panel tiene su propia escala.")

    fig, (ax1, ax2) = plt.subplots(2,1,figsize=(13,8))
    ids = [c for c in casos if c != "E05"]
    for ax,modo,nombre in [(ax1,"sin_memoria","memoria"),(ax2,"sin_meta","supervisión")]:
        for k,c in enumerate(ids):
            dif = [float(a["J"])-float(grupos[c,modo][s]["J"])
                   for s,a in grupos[c,"cognitivo"].items() if a["J"] and grupos[c,modo][s]["J"]]
            inicio = 0
            for i,valor in enumerate(prueba_signos(dif)[:3]):
                ax.barh(k,valor,left=inicio,color=["#008374","#d1dbe3","#d07237"][i],
                        label=["Mejora","Empate","Empeora"][i] if k==0 else None)
                if valor:
                    ax.text(inicio+valor/2,k,str(valor),va="center",ha="center",
                            color="white" if i==0 else "#16293d",fontsize=9)
                inicio += valor
        ax.set_yticks(range(len(ids)),ids)
        ax.invert_yaxis()
        ax.set_title("Completo frente a la variante sin "+nombre,loc="left")
        ax.legend(ncols=3,frameon=False,loc="lower right",bbox_to_anchor=(1,1))
    guardar(fig,"ablaciones","Cambio de J al activar cada componente",
            "Conteo de pares factibles por escenario. Menor J favorece al modelo completo. E05 sin pares válidos.")

    for campo,titulo,unidad in [
            ("tasa","Repartos factibles","% de ejecuciones"),
            ("ms_mediana","Tiempo de cómputo en CPython","Mediana (ms)"),
            ("evaluaciones_mediana","Evaluaciones de candidatos","Mediana (evaluaciones)"),
            ("sigma_mediana","Dispersión de la ocupación entre activos","Mediana de σ(u)"),
            ("reasignadas_mediana","Solicitudes previas que cambiaron de responsable","Mediana sobre 100 solicitudes"),
            ("activaciones","Memoria y supervisión del modo cognitivo","Número de ejecuciones")]:
        fig,ax = plt.subplots(figsize=(13,6.5))
        ids = ["E02","E03","E04"] if campo.startswith("reasignadas") else casos
        activos = campo=="activaciones"
        etiquetas = ["Recuperó memoria","Ajustó mutación"] if activos else NOMBRES
        for i,nombre in enumerate(etiquetas):
            modo = "cognitivo" if activos else MODOS[i]
            clave = ["aciertos","ajustes"][i] if activos else campo
            for k,c in enumerate(ids):
                r = next(x for x in resumen if x["modo"]==modo and x["escenario"]==c)
                y = r[clave]
                if y is None:
                    continue
                pos = k+(i-(len(etiquetas)-1)/2)*.8/len(etiquetas)
                ax.bar(pos, y*100 if campo=="tasa" else y, width=.73/len(etiquetas),
                       color=COLORES[i],label=nombre if k==0 else None)
        ax.set_xticks(range(len(ids)),ids)
        ax.set_ylabel(unidad)
        ax.set_axisbelow(True)
        ax.grid(axis="y",alpha=.22)
        ax.legend(ncols=len(etiquetas),frameon=False,loc="lower center",bbox_to_anchor=(.5,1))
        pie = "Incluye todos los estados. El voraz es determinista."
        if campo=="sigma_mediana":
            pie = "Solo repartos factibles. E05 carece de asignación y se omite su valor."
        if campo.startswith("reasignadas"):
            pie = "Solo pares válidos con E01. Se excluyen las altas de E02."
        if activos:
            pie = "Una activación cuenta una vez por ejecución. E08 usa memoria corrupta."
        guardar(fig,campo,titulo,pie)


if __name__ == "__main__":
    analizar(Path(sys.argv[1]))
