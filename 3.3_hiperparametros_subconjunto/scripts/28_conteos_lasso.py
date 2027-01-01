"""Los conteos de la historia con cortes fijos en el LASSO con tramos (actividad 3.3, script 28).

Responde a la revisión del profesor guía del 30 de diciembre de 2026 (D93). En el LASSO con tramos del script 25 (D87), los
cortes son los deciles del entrenamiento. En los conteos de la historia casi todos los casos tienen 0, así que los deciles se
repiten y quedan 2 o 3 tramos: juntan a quien tuvo 2 hospitalizaciones previas con quien tuvo 5. El profesor guía pidió cortes
fijos (0, 1, 2, 3 y más), quedarse con ellos si mejoran y no probar otra forma después de abrir la prueba. Todo con el conjunto
de desarrollo, en los mismos cinco pliegues por paciente (D52) y con el hospital; el conjunto de prueba no se toca.

  1. Qué cambia. Solo los cuatro conteos (conteos_cortes_fijos): cada valor es un tramo, y el último junta desde conteos_tope
     (3 o más). Las demás numéricas siguen en deciles y el resto de la matriz es la del script 25, columna por columna. Cada
     columna se divide por su desviación típica en el entrenamiento (D60). Si en el entrenamiento de una vuelta un tramo no
     tuviera casos, se junta con el que sigue; con todos los casos de desarrollo no pasa.
  2. Conjuntos. El completo (A), el subconjunto estable (K10), el núcleo (en las de 30 días; en las de 7 es el mismo K10) y las
     cinco variables de la hipótesis, con el sufijo _CONTEOS.
  3. Ajuste. Los mismos valores de C del script 20 y la misma regla de elección (D71). Todos los ajustes de las cuatro
     variables entran en una sola tanda, cada uno en su propio proceso, con la función del script 25.
  4. Métricas, con los mismos 1.000 remuestreos por paciente y la función del script 22.
  5. La decisión, escrita antes de ver resultados (D93). Se compara la AUPRC con cortes fijos y con deciles, cada forma con su
     propio C, en el completo y el K10 de las cuatro variables: 8 comparaciones. Mejora si todo el intervalo del cambio queda
     sobre 0, y empeora si todo queda bajo 0. Se quedan los cortes fijos si mejoran al menos conteos_minimo_mejoras y no empeora
     ninguna; si no, siguen los deciles. Es una sola forma para todo.
  6. Lo demás solo informa y no entra en la decisión: el núcleo y las cinco de la hipótesis, el AUROC, cada subconjunto frente
     al completo con cortes fijos (D79) y cada conjunto frente al LASSO de siempre, sin tramos.
  7. Salida. Las predicciones de cada valor de C y las métricas de las elegidas, fuera de Git; y reportes/28_ajuste.csv,
     28_registro.csv, 28_metricas.csv, 28_comparaciones.csv, 28_decision.csv y 28_conteos_lasso.md, rehechos desde las tablas.

Etapas: ajuste, metricas y reporte (rehace los reportes). Una combinación ya guardada no se repite: si la ejecución se corta, el
mismo comando sigue con lo que falta. Una tabla hecha con otra combinación, otro conjunto, otra semilla, otra versión de las
tablas u otro número de procesadores (H47) detiene la ejecución. Usa hasta procesos_lasso procesos en el ajuste y los
procesadores de la 3.2 en las métricas: no se corre a la vez que los scripts 20 a 27.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65 y dentro de tmux):
    python 3.3_hiperparametros_subconjunto/scripts/28_conteos_lasso.py --etapa ajuste
    python 3.3_hiperparametros_subconjunto/scripts/28_conteos_lasso.py --etapa metricas
"""

import argparse
import hashlib
import importlib.util
import json
import os
import platform
import time
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import scipy
import scipy.sparse as sp
import sklearn
from joblib import Parallel, delayed

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
SCRIPT_25 = ACTIVIDAD / "scripts" / "25_ajuste_conjuntos.py"
PARAMETROS = ACTIVIDAD / "reglas" / "parametros.csv"
REPORTES = ACTIVIDAD / "reportes"
REPORTE = REPORTES / "28_conteos_lasso.md"
CSV_AJUSTE = REPORTES / "28_ajuste.csv"
CSV_REGISTRO = REPORTES / "28_registro.csv"
CSV_METRICAS = REPORTES / "28_metricas.csv"
CSV_COMPARACIONES = REPORTES / "28_comparaciones.csv"
CSV_DECISION = REPORTES / "28_decision.csv"

ETAPAS = ["ajuste", "metricas", "reporte"]
CONTEOS = "_CONTEOS"                   # sufijo de los conjuntos con los conteos en cortes fijos
COMPLETO, SUBCONJUNTOS = "A", ["K10", "NUCLEO", "HIPOTESIS"]
NOMBRE_BASE = {"A": "el completo (la lista A)", "K10": "el subconjunto estable (K10)", "NUCLEO": "el núcleo",
               "HIPOTESIS": "las cinco de la hipótesis"}
MEJORA_PRC, MEJORA_ROC = "mejora relativa de la AUPRC", "mejora del AUROC"
CAIDA_PRC, CAIDA_ROC = "caída relativa de la AUPRC", "caída del AUROC"
SE_QUEDAN, SIGUEN = "Se quedan los cortes fijos", "Siguen los deciles del script 25"
PRINCIPALES = ["prevalencia", "AUPRC", "AUROC", "Brier", "intercepto", "pendiente"]
TEXTOS = {
    "combinaciones": "Cada conjunto prueba los valores de C del script 20, con sus mismos códigos (D71)",
    "listas": "Las listas y los subconjuntos son los del script 25 (D53, D75 y D87)",
    "elegidas_25": "Las elegidas con los deciles son las marcadas en 25_ajuste.csv",
    "subconjunto": "Cada subconjunto entra con exactamente las columnas de sus candidatas, las mismas en las cinco vueltas (D79 y D80)",
    "tramos": "Las numéricas que siguen en deciles entran con los tramos del script 25, con sus mismas verificaciones (D87)",
    "conteos": "En los conteos, cada caso está en el tramo de su valor (el último junta desde el tope), rehecho por otro camino desde la tabla de casos; ningún tramo queda vacío en el entrenamiento, y las demás columnas son las del script 25",
    "valores": "Cada modelo se entrenó con los valores de su combinación y los fijos de la 3.2, sin ponderar (D62 y D61), leídos de vuelta desde el modelo",
    "sklearn": "La AUPRC y el AUROC de las predicciones juntas coinciden con las funciones de scikit-learn",
}
TEXTOS_METRICAS = {
    "informacion": "La información de cada tabla de predicciones es la esperada: la combinación, el conjunto y su firma, con hospital, la semilla, la versión de las tablas y los procesadores (H47)",
    "casos": "Cada tabla de predicciones tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades entre 0 y 1",
    "sklearn": "Sin remuestreo, la AUPRC, el AUROC y el Brier coinciden con las funciones de scikit-learn",
    "calibracion": "La calibración (general y por año) llegó a la solución sin remuestreo y en todos los remuestreos",
    "remuestreos": "Los remuestreos por paciente son los mismos en todas las tablas que se comparan, las de aquí y las del script 25 (la misma huella de la lista de pacientes y del primer remuestreo, D63)",
    "mismos_casos": "Cada comparación junta dos tablas con los mismos casos",
}


# ------------------------------------------------------------------ 1. scripts y parámetros
def cargar_modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cargar_scripts():
    """El 25 trae a los demás (17, 18, 20, 21 y 22): el 28 arma, entrena, elige y mide con las mismas funciones que él, y solo
    cambia las columnas de los conteos."""
    s25 = cargar_modulo("script_25", SCRIPT_25)
    return (s25, *s25.cargar_scripts())


def cargar_parametros(s25, s21, s20, s17, s18) -> dict:
    """Los del script 25 (con los de la 3.2 y los del ajuste), más los del 28."""
    par = s25.cargar_parametros(s21, s20, s17, s18)
    filas = {f["parametro"]: f["valor"].strip() for f in s17.leer_csv(PARAMETROS)}

    def leer(nombre: str) -> str:
        if nombre not in filas:
            raise SystemExit(f"Falta el parámetro '{nombre}' en {PARAMETROS}.")
        return filas[nombre]

    def entero(nombre: str) -> int:
        try:
            return int(leer(nombre))
        except ValueError:
            raise SystemExit(f"{nombre} debe ser un número entero.") from None

    bases, conteos, deciden = (s17.separar(leer(n)) for n in ("conjuntos_28", "conteos_cortes_fijos", "conteos_deciden"))
    if not bases or len(set(bases)) != len(bases) or any(b not in NOMBRE_BASE or b + s25.TRAMOS not in par["conjuntos"] for b in bases):
        raise SystemExit(f"conjuntos_28 debe nombrar, sin repetir, conjuntos de {', '.join(NOMBRE_BASE)} que el script 25 ajustó "
                         "con tramos.")
    if not conteos or len(set(conteos)) != len(conteos) or set(conteos) - set(par["col_log"]):
        raise SystemExit("conteos_cortes_fijos debe nombrar, sin repetir, numéricas de conteo (columnas_logaritmo de la 3.2).")
    if not deciden or len(set(deciden)) != len(deciden) or set(deciden) - set(bases) or "NUCLEO" in deciden:
        raise SystemExit("conteos_deciden debe nombrar, sin repetir, conjuntos de conjuntos_28 que se entrenan en las cuatro "
                         "variables (el núcleo de las de 7 días es el K10).")
    tope, minimo = entero("conteos_tope"), entero("conteos_minimo_mejoras")
    if tope < 1 or not 1 <= minimo <= len(deciden) * len(par["variables"]):
        raise SystemExit("conteos_tope debe ser 1 o más, y conteos_minimo_mejoras, de 1 al número de comparaciones que deciden.")
    par.update(bases=bases, conteos=conteos, tope=tope, deciden=deciden, minimo_mejoras=minimo,
               carpeta_conteos=RAIZ / leer("carpeta_predicciones_conteos"),
               carpeta_metricas_conteos=par["carpeta_metricas"].parent / "conteos")
    if par["carpeta_conteos"] in {par[k] for k in ("carpeta_ajuste", "carpeta_listas", "carpeta_pred_subconjuntos",
                                                   "carpeta_conjuntos")}:
        raise SystemExit("carpeta_predicciones_conteos no puede ser la carpeta de otro script.")
    return par


def definir_conteos(del_25: dict, par: dict, s25, s21) -> dict:
    """(variable, conjunto) → el conjunto con tramos del script 25 del que sale y su propia firma, que agrega los conteos y el
    tope. El núcleo de las de 7 días es el mismo K10 y no se entrena (D87)."""
    salida = {}
    for v in par["variables"]:
        for b in par["bases"]:
            d = del_25[(v, b + s25.TRAMOS)]
            salida[(v, b + CONTEOS)] = {
                **d, "forma": "CONTEOS", "conjunto": b + CONTEOS, "igual_a": "K10" + CONTEOS if d["igual_a"] else None,
                "del_25": d, "firma": s21.firma([d["firma"], "conteos=" + ",".join(par["conteos"]), f"tope={par['tope']}"])}
    return salida


# ------------------------------------------------------------------ 2. los conteos, con cortes fijos
def tramos_del_conteo(entren: np.ndarray, valid: np.ndarray, tope: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """El tramo de cada caso es su valor, y el último junta desde el tope (3 o más). Los tramos son los valores que hay en el
    entrenamiento: uno sin casos se junta con el que sigue (o con el anterior, si era el último)."""
    e, v = np.minimum(entren, tope), np.minimum(valid, tope)
    valores = np.unique(e)
    return valores, np.searchsorted(valores, e), np.minimum(np.searchsorted(valores, v), len(valores) - 1)


def columnas_de(tramo: np.ndarray, escala: np.ndarray) -> sp.csr_matrix:
    """Una columna por tramo: cada caso tiene la escala de su tramo en la suya y 0 en las demás."""
    n = len(tramo)
    return sp.csr_matrix((escala[tramo], tramo, np.arange(n + 1)), shape=(n, len(escala)))


def comprobar_conteo(crudo, antes: sp.csr_matrix, entren, valid, valores, te, tv, de_la_tabla, tope: int) -> bool:
    """El conteo es un entero sin faltantes. Las filas de la matriz son las de la tabla: cada valor cae entero en un solo tramo de
    los deciles y, a más valor, el mismo tramo o uno posterior. Los tramos nuevos salen iguales por otro camino, desde la tabla de
    casos, y ninguno queda vacío en el entrenamiento."""
    if np.isnan(crudo).any() or (crudo < 0).any() or (crudo != np.floor(crudo)).any():
        return False
    if antes.nnz != len(entren) or not (np.diff(antes.indptr) == 1).all():
        return False
    m = antes.shape[1]
    juntos = np.flatnonzero(np.bincount(crudo[entren].astype(np.int64) * m + antes.indices))  # cada par (valor, tramo) que existe
    valor, tramo_antes = juntos // m, juntos % m
    clase = np.digitize(de_la_tabla, np.arange(1, tope + 1))  # 0, 1, 2 o 3 (3 o más)
    esperado_v = np.minimum((clase[valid][:, None] > valores[None, :]).sum(axis=1), len(valores) - 1)
    return (len(np.unique(valor)) == len(valor) and bool((np.diff(tramo_antes) >= 0).all())
            and np.array_equal(valores[te], clase[entren]) and np.array_equal(tv, esperado_v)
            and bool((np.bincount(te, minlength=len(valores)) > 0).all()))


def cambiar_conteos(vt: dict, vd: dict, datos: dict, col: dict, par: dict) -> bool:
    """En la matriz con tramos del script 25, cambia las columnas de cada conteo por las de los cortes fijos, en el mismo lugar;
    las demás columnas no se tocan. Anota en la vuelta los tramos, sus casos y sus reingresos en el entrenamiento."""
    entren, valid = np.flatnonzero(vd["pliegue"] != vt["pliegue"]), vt["valid_idx"]
    X_e, X_v, candidata = vt["X_ent"], vt["X_val"], vt["candidata"]
    lugares = [(int(x[0]), len(x), c) for c in par["conteos"] for x in [np.flatnonzero(candidata == c)] if len(x)]
    partes_e, partes_v, nombres, j, ok = [], [], [], 0, len(entren) == X_e.shape[0]
    vt["conteos"] = {}
    for j0, k_antes, c in sorted(lugares):
        crudo = vd["numeros"][:, col["numericas"].index(c)]
        valores, te, tv = tramos_del_conteo(crudo[entren], crudo[valid], par["tope"])
        ok = (ok and bool((candidata[j0:j0 + k_antes] == c).all())
              and comprobar_conteo(crudo, X_e[:, j0:j0 + k_antes], entren, valid, valores, te, tv,
                                   datos["casos"][c].to_numpy(dtype=np.float64)[vd["idx"]], par["tope"]))
        casos = np.bincount(te, minlength=len(valores))
        p = casos / len(te)
        desv = np.sqrt(p * (1 - p))
        desv[desv == 0] = 1.0
        escala = 1.0 / desv  # D60: cada columna sí/no, dividida por su desviación típica en el entrenamiento
        partes_e += [X_e[:, j:j0], columnas_de(te, escala)]
        partes_v += [X_v[:, j:j0], columnas_de(tv, escala)]
        nombres += [candidata[j:j0], np.array([c] * len(valores), dtype=object)]
        j = j0 + k_antes
        vt["conteos"][c] = {"valores": [int(x) for x in valores], "casos": casos.tolist(),
                            "reingresos": np.bincount(te, weights=vt["y_ent"], minlength=len(valores)).astype(int).tolist(),
                            "tramos_deciles": k_antes}
    if lugares:
        vt["X_ent"] = sp.hstack(partes_e + [X_e[:, j:]], format="csr")
        vt["X_val"] = sp.hstack(partes_v + [X_v[:, j:]], format="csr")
        vt["candidata"] = np.concatenate(nombres + [candidata[j:]])
        vt["columnas"] = int(vt["X_ent"].shape[1])
        vt["tramos"] = {**vt["tramos"], **{c: len(d["valores"]) for c, d in vt["conteos"].items()}}
        nuevas = sum(len(d["valores"]) - d["tramos_deciles"] for d in vt["conteos"].values())
        ok = ok and vt["columnas"] == vt["X_val"].shape[1] == len(vt["candidata"]) == X_e.shape[1] + nuevas
    return bool(ok)


def preparar_conjunto(vd: dict, cjd: dict, ctx: dict) -> tuple[list[dict], dict]:
    """Las matrices de las cinco vueltas del conjunto con tramos del script 25, con sus verificaciones, y en ellas, los conteos
    con cortes fijos."""
    vueltas, verif = ctx["s25"].preparar_conjunto(vd, ctx["datos"], ctx["col"], ctx["par"], ctx["s21"], ctx["s20"], ctx["s17"],
                                                  cjd["del_25"], True)
    verif["conteos"] = True
    for vt in vueltas:
        bien = cambiar_conteos(vt, vd, ctx["datos"], ctx["col"], ctx["par"])
        verif["conteos"] = verif["conteos"] and bien
        # Como en los scripts 21 y 25: fit ordena en su lugar los índices de columna, y en los procesos la matriz es de solo
        # lectura; se ordenan aquí, una vez.
        vt["X_ent"].sum_duplicates()
    return vueltas, verif


# ------------------------------------------------------------------ 3. guardar y leer
def nombre_archivo(variable: str, conjunto: str, codigo: str) -> str:
    return f"{variable}__{conjunto}__{codigo}.parquet"


def estado(ruta: Path, v: str, cjd: dict, c: dict, ctx: dict) -> str:
    if not ruta.exists():
        return "falta"
    meta, par = ctx["s25"].leer_meta(ruta), ctx["par"]
    igual = (meta.get("etapa") == "conteos" and meta.get("variable") == v and meta.get("conjunto") == cjd["conjunto"]
             and meta.get("modelo") == "LR" and meta.get("codigo") == c["codigo"]
             and json.loads(meta.get("valores", "null")) == c["valores"] and meta.get("firma") == cjd["firma"]
             and meta.get("semilla") == str(par["semilla"]) and meta.get("version_tablas") == ctx["version"]["version"]
             and meta.get("procesadores") == str(par["procesadores"]))  # H47
    return "guardada" if igual else "distinta"


def guardar(v: str, cjd: dict, c: dict, vd: dict, prob, filas, medidas, verif, vueltas, ctx: dict) -> None:
    """Escribe con otro nombre y renombra al final: si se corta, no queda una tabla a medias."""
    par, h = ctx["par"], ctx["huellas"]
    par["carpeta_conteos"].mkdir(parents=True, exist_ok=True)
    ruta = par["carpeta_conteos"] / nombre_archivo(v, cjd["conjunto"], c["codigo"])
    detalle = {"base": cjd["base"], "forma": cjd["forma"], "codigos_por_vuelta": [vt["codigos"] for vt in vueltas],
               "columnas_por_vuelta": [vt["columnas"] for vt in vueltas], "tramos": [vt["tramos"] for vt in vueltas],
               "conteos": [vt["conteos"] for vt in vueltas]}
    meta = {"etapa": "conteos", "variable": v, "conjunto": cjd["conjunto"], "base": cjd["base"], "forma": cjd["forma"],
            "modelo": "LR", "codigo": c["codigo"], "valores": json.dumps(c["valores"]), "firma": cjd["firma"],
            "tramos": str(par["tramos"]), "conteos": "|".join(par["conteos"]), "tope": str(par["tope"]),
            "detalle": json.dumps(detalle, ensure_ascii=False), "hospital": "CON", "ponderacion": "NO",
            "semilla": str(par["semilla"]), "procesadores": str(par["procesadores"]), "procesos_lasso": str(par["procesos_lasso"]),
            "version_tablas": ctx["version"]["version"], "commit": ctx["git"][0], "cambios_sin_confirmar": ctx["git"][1],
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"), **{f"script_{n}": h[n] for n in ("28", "25", "21", "20", "17")},
            "numpy": np.__version__, "scikit_learn": sklearn.__version__, "joblib": joblib.__version__,
            "medidas": json.dumps(medidas), "vueltas": json.dumps(filas, ensure_ascii=False), "verificaciones": json.dumps(verif)}
    tabla = pa.table({"ID_EGRESO": vd["id_egreso"], "PLIEGUE": vd["pliegue"].astype(np.int8), "PROBABILIDAD": prob})
    temporal = ruta.with_name(ruta.name + f".{os.getpid()}.tmp")
    pq.write_table(tabla.replace_schema_metadata(meta), temporal)
    os.replace(temporal, ruta)


def leer_guardadas(ctx: dict) -> tuple[list[dict], list[str]]:
    esperado = {(v, cj, c["codigo"]): (d, c) for (v, cj), d in ctx["conjuntos"].items() if d["igual_a"] is None
                for c in ctx["combos"]}
    filas, ajenas, carpeta = [], [], ctx["par"]["carpeta_conteos"]
    for ruta in sorted(carpeta.glob("*.parquet")) if carpeta.exists() else []:
        clave = tuple(ruta.stem.split("__"))
        if clave not in esperado or estado(ruta, clave[0], *esperado[clave], ctx) != "guardada":
            ajenas.append(ruta.name)
            continue
        meta, c = ctx["s25"].leer_meta(ruta), esperado[clave][1]
        filas.append({"variable": clave[0], "conjunto": clave[1], "modelo": "LR", "codigo": c["codigo"], "valores": c["valores"],
                      "detalle": json.loads(meta["detalle"]), **json.loads(meta["medidas"]), "vueltas": json.loads(meta["vueltas"]),
                      "verificaciones": json.loads(meta["verificaciones"]), "fecha": meta["fecha"], "commit": meta["commit"]})
    return filas, ajenas


def elegir(filas: list[dict], conjuntos: dict, ctx: dict) -> dict:
    """(variable, conjunto) → la elección de D71, en los conjuntos que tienen guardados todos los valores de C."""
    codigos = [c["codigo"] for c in ctx["combos"]]
    salida = {}
    for (v, cj), d in conjuntos.items():
        fv = sorted([f for f in filas if (f["variable"], f["conjunto"], f["modelo"]) == (v, cj, "LR")],
                    key=lambda f: codigos.index(f["codigo"]))
        if d["igual_a"] is None and len(fv) == len(codigos):
            salida[(v, cj)] = ctx["s20"].elegir(fv, "LR", ctx["par"]["errores_estandar"])
    return salida


# ------------------------------------------------------------------ 4. entrenamiento
def entrenar(ctx: dict) -> None:
    """Todos los ajustes que faltan de las cuatro variables, en una sola tanda: los más largos primero, hasta procesos_lasso a
    la vez. Cada combinación se mide y se guarda apenas llegan sus cinco vueltas."""
    par, s25, s21, s20, s17, s18 = (ctx[k] for k in ("par", "s25", "s21", "s20", "s17", "s18"))
    por_codigo = {c["codigo"]: c for c in ctx["combos"]}
    pendientes, preparadas, de = [], {}, {}
    for v in par["variables"]:
        faltan = {}
        for (v2, cj), d in ctx["conjuntos"].items():
            for c in ctx["combos"] if v2 == v and d["igual_a"] is None else []:
                ruta = par["carpeta_conteos"] / nombre_archivo(v, cj, c["codigo"])
                e = estado(ruta, v, d, c, ctx)
                if e == "distinta":
                    raise salir(ctx, f"{ruta} se hizo con otra combinación, otro conjunto, otra semilla, otra versión de las "
                                     "tablas u otro número de procesadores (H47): muévala fuera de la carpeta antes de seguir.")
                if e == "falta":
                    faltan.setdefault(cj, []).append(c)
        print(f"{v}: " + ("; ".join(f"{cj} {len(cs)}" for cj, cs in faltan.items()) + " por entrenar." if faltan
                          else "ya está todo guardado."), flush=True)
        if not faltan:
            continue
        vd = s17.preparar_variable(ctx["datos"], v)
        for cj, cs in faltan.items():
            vueltas, vv = preparar_conjunto(vd, ctx["conjuntos"][(v, cj)], ctx)
            if not all(vv.values()):
                anotar(ctx, vv)
                raise salir(ctx, f"Falló una verificación de las matrices de {v} {cj}: no se entrenó.")
            preparadas[f"{v} {cj}"] = (vueltas, vv)
            pendientes += [(f"{v} {cj}", c) for c in cs]
            print(f"    {cj}: matrices listas, {'|'.join(str(vt['columnas']) for vt in vueltas)} columnas "
                  f"({(time.time() - ctx['inicio']) / 60:.1f} min)", flush=True)
        de[v] = {k: vd[k] for k in ("variable", "idx", "y", "pliegue", "id_egreso")}

    def al_terminar(nombre: str, codigo: str, por_vuelta: dict) -> None:
        v, cj = nombre.split(" ")
        c, vd, (vueltas, vv) = por_codigo[codigo], de[v], preparadas[nombre]
        y = vd["y"].astype(np.float64)
        prob, filas, vc = s21.armar_lasso(c, vd, vueltas, {(cj, k): r for k, r in por_vuelta.items()}, cj, par, s20)
        medidas = s20.medir(y, prob, vd["pliegue"], par, s18) if vc["probabilidades"] else {}
        todas = {**vv, **vc, "sklearn": bool(medidas) and s20.coincide_sklearn(y, prob, medidas)}
        anotar(ctx, todas)
        if not all(todas.values()):
            raise salir(ctx, f"Falló una verificación en {nombre} {codigo} ({', '.join(k for k, x in todas.items() if not x)}): "
                             "no se guardó.")
        for r, a, b in zip(filas, medidas["AUPRC_vueltas"], medidas["AUROC_vueltas"]):
            r.update(AUPRC=a, AUROC=b)
        guardar(v, ctx["conjuntos"][(v, cj)], c, vd, prob, filas, medidas, todas, vueltas, ctx)
        print(f"    guardada: {nombre} {codigo}: AUPRC {medidas['AUPRC']:.4f} (error estándar {medidas['EE']:.4f}), AUROC "
              f"{medidas['AUROC']:.3f}", flush=True)

    if pendientes:
        s25.entrenar_lasso(pendientes, preparadas, par, s20, s17, al_terminar)


def anotar(ctx: dict, verificaciones: dict) -> None:
    for k, ok in verificaciones.items():
        ctx["verif"][k] = ctx["verif"].get(k, True) and ok


def salir(ctx: dict, fallo: str) -> SystemExit:
    """Rehace los reportes con lo que falló; quien la llama detiene la ejecución."""
    rehacer_salidas(ctx, fallo)
    return SystemExit(f"{fallo} Revise {REPORTE}.")


# ------------------------------------------------------------------ 5. métricas
def leer_del_25(ctx: dict) -> None:
    """Lo que ya dejó el script 25 en el LASSO: la elegida de cada conjunto en su forma de siempre y con tramos, y sus métricas.
    La elección se rehace aquí y debe ser la de 25_ajuste.csv."""
    par, s25, s20 = ctx["par"], ctx["s25"], ctx["s20"]
    solo_lr = {"LR": ctx["combos"], "XGB": [], "RF": []}
    conj = {(v, cj): d for (v, cj), d in ctx["conjuntos_25"].items()
            if cj in [b + s for b in par["bases"] for s in ("", s25.TRAMOS)] and d["igual_a"] is None}
    filas, _ = s25.leer_guardadas(par, s25.esperadas(conj, solo_lr), ctx["version"])
    eleg = elegir(filas, conj, ctx)
    faltan = sorted(f"{v} {cj}" for v, cj in conj if (v, cj) not in eleg)
    if faltan:
        raise salir(ctx, f"El script 25 no tiene guardados todos los valores de C de {', '.join(faltan[:3])}.")
    marcadas = {(f["variable"], f["conjunto"]): f["codigo"] for f in ctx["s17"].leer_csv(s25.CSV_AJUSTE)
                if f["modelo"] == "LR" and f["ELEGIDA"] == "SI"}
    ctx["verif"]["elegidas_25"] = all(marcadas.get(k) == e["elegida"] for k, e in eleg.items())
    ctx["eleg_25"] = eleg
    ctx["medidas_25"] = {(f["variable"], f["conjunto"], f["codigo"]): f for f in filas}
    tareas = s25.tareas_metricas(par, {(v, "LR"): c for (v, m), c in ctx["elegidas_20"].items() if m == "LR"},
                                 {(v, cj, "LR"): e for (v, cj), e in eleg.items()}, ctx["conjuntos_25"], solo_lr, ctx["version"],
                                 ctx["git"], {**ctx["huellas"], "metricas": ctx["huellas"]["metricas_25"]}, ctx["s17"], s20)
    ctx["res_25"] = {(cj, v): x for (cj, v, _), x in s25.leer_metricas(tareas, par).items()}
    sin = [f"{t['variable']} {t['nombre']}" for t in tareas if (t["nombre"], t["variable"]) not in ctx["res_25"]]
    if sin:
        raise salir(ctx, f"Faltan métricas al día del script 25 ({', '.join(sin[:3])}): corra antes su etapa metricas.")


def tareas_metricas(ctx: dict, eleg: dict) -> list[dict]:
    """Una tarea de la función del script 22 por cada elegida."""
    par, s17, s20 = ctx["par"], ctx["s17"], ctx["s20"]
    por_codigo = {c["codigo"]: c for c in ctx["combos"]}
    tareas = []
    for (v, cj), e in eleg.items():
        c, nombre = por_codigo[e["elegida"]], nombre_archivo(v, cj, e["elegida"])
        tareas.append({
            "casos": str(s17.CASOS), "script_18": str(s20.SCRIPT_18), "script_22": str(ctx["s25"].SCRIPT_22),
            "version": ctx["version"]["version"], "commit": ctx["git"][0], "huella_script": ctx["huellas"]["metricas"],
            "huella_18": ctx["huellas"]["18"], "parametros": {"semilla": par["semilla"], "remuestreos": par["sorteos"],
                                                              "p_min": par["p_min"]},
            "fuente": "conteos", "prediccion": str(par["carpeta_conteos"] / nombre), "variable": v, "modelo": "LR", "nombre": cj,
            "codigo": c["codigo"], "valores": c["valores"], "firma": ctx["conjuntos"][(v, cj)]["firma"],
            "esperado": {"etapa": "conteos", "variable": v, "modelo": "LR", "codigo": c["codigo"], "conjunto": cj, "hospital": "CON",
                         "ponderacion": "NO", "semilla": str(par["semilla"]), "version_tablas": ctx["version"]["version"],
                         "procesadores": str(par["procesadores"])},
            "salida": str(par["carpeta_metricas_conteos"] / nombre),
            "huella": ctx["s25"].huella_archivo(par["carpeta_conteos"] / nombre)})
    return tareas


def calcular_metricas(ctx: dict, eleg: dict) -> list[dict]:
    """Las tablas de métricas que faltan, cada una en su proceso; devuelve las que no se guardaron por fallar algo."""
    par, s25 = ctx["par"], ctx["s25"]
    pendientes = [t for t in tareas_metricas(ctx, eleg) if not s25.vigente(t, par)]
    print(f"{len(eleg)} elegidas; {len(pendientes)} sin métricas al día.", flush=True)
    fallidas = []
    if pendientes:
        n = min(par["procesadores"], len(pendientes))
        for r in Parallel(n_jobs=n, backend="loky", return_as="generator_unordered")(delayed(s25.calcular_tabla_25)(t)
                                                                                    for t in pendientes):
            print(f"    {r['nombre'].removesuffix('.parquet')}: "
                  + (f"guardada ({r['segundos']:.0f} s)" if r["guardada"] else "NO SE GUARDÓ (falló una verificación)"), flush=True)
            fallidas += [] if r["guardada"] else [r]
    return fallidas


def mejora(nueva: tuple, vieja: tuple, ctx: dict) -> dict:
    """Cuánto cambia la AUPRC (proporción de la vieja) y el AUROC (puntos), remuestreo por remuestreo: el valor sin remuestreo,
    el intervalo y el cambio en cada vuelta."""
    n, v, par, s18 = nueva[0], vieja[0], ctx["par"], ctx["s18"]
    if not np.array_equal(n["remuestreo"].to_numpy(), v["remuestreo"].to_numpy()):
        raise SystemExit("Dos tablas que se comparan no tienen los mismos remuestreos.")
    prc = n["AUPRC"].to_numpy() / v["AUPRC"].to_numpy() - 1
    roc = n["AUROC"].to_numpy() - v["AUROC"].to_numpy()
    vn, vv = json.loads(nueva[1]["por_vuelta"]), json.loads(vieja[1]["por_vuelta"])
    ks = sorted(vv, key=int)
    return {"auprc": (float(prc[0]), *s18.intervalo(prc[1:], par["confianza"])),
            "auroc": (float(roc[0]), *s18.intervalo(roc[1:], par["confianza"])),
            "vueltas": {"auprc": [vn[k][0] / vv[k][0] - 1 for k in ks], "auroc": [vn[k][1] - vv[k][1] for k in ks]}}


def comparar(ctx: dict, res: dict) -> tuple[list[dict], list[str]]:
    """Las comparaciones con lo calculado: los cortes fijos frente a los deciles (lo que decide y lo que informa), cada
    subconjunto frente al completo con cortes fijos, y cada conjunto frente al LASSO de siempre."""
    par, s25, s22, s18, del_25 = ctx["par"], ctx["s25"], ctx["s22"], ctx["s18"], ctx["res_25"]
    filas, malos = [], []

    def agregar(tipo, v, nombre, desde, decide, codigos, c, vueltas, veredicto, lectura, medidas, margenes=(None, None), antes=None):
        for medida, clave, unidad, margen in zip(medidas, ("auprc", "auroc"), ("proporción", "puntos"), margenes):
            filas.append({"tipo": tipo, "variable": v, "nombre": nombre, "desde": desde, "decide": "SI" if decide else "NO",
                          "codigo": codigos[0], "codigo_desde": codigos[1], "medida": medida, "unidad": unidad, "valor": c[clave][0],
                          "inferior": c[clave][1], "superior": c[clave][2], "margen": margen, "veredicto": veredicto,
                          "lectura": lectura, "vueltas": vueltas[clave],
                          "antes": (*antes[0][clave], antes[1]) if antes else None})

    def caida(chica, grande):
        c = s22.caidas(chica[0], grande[0], par, s18)
        return c, s18.veredicto_lista(c["auprc"], c["auroc"], par)

    for v in par["variables"]:
        for b in par["bases"]:
            x = res.get((b + CONTEOS, v))
            if x is None:
                continue
            for desde, tipo in ((b + s25.TRAMOS, "CORTES_FIJOS"), (b, "FRENTE_AL_DE_SIEMPRE")):
                y = del_25[(desde, v)]
                malos += [] if x[1]["casos"] == y[1]["casos"] else [f"{v} {b} {desde}"]
                c = mejora(x, y, ctx)
                lectura = s22.leer_intervalo(*c["auprc"][1:], "mejora", "empeora")
                decide = tipo == "CORTES_FIJOS" and b in par["deciden"]
                agregar(tipo, v, b + CONTEOS, desde, decide, (x[2], y[2]), c, c["vueltas"],
                        lectura if decide else "solo informa", lectura, (MEJORA_PRC, MEJORA_ROC))
            a = res.get((COMPLETO + CONTEOS, v))
            if b != COMPLETO and a is not None:  # D79 con cortes fijos, y al lado, con los deciles (script 25)
                malos += [] if x[1]["casos"] == a[1]["casos"] else [f"{v} {b} {COMPLETO + CONTEOS}"]
                c, veredicto = caida(x, a)
                antes = caida(del_25[(b + s25.TRAMOS, v)], del_25[(COMPLETO + s25.TRAMOS, v)])
                agregar("SUBCONJUNTO_CONTEOS", v, b + CONTEOS, COMPLETO + CONTEOS, False, (x[2], a[2]), c,
                        s22.por_vueltas(x[1], a[1]), veredicto,
                        s22.leer_intervalo(*c["auprc"][1:], "el completo es mejor", "el subconjunto es mejor"),
                        (CAIDA_PRC, CAIDA_ROC), (par["margen_auprc"], par["margen_auroc"]), antes)
    return filas, malos


def decidir(comp: list[dict], par: dict) -> dict:
    """El criterio de D93, escrito antes de ver resultados: cuentan las comparaciones de la AUPRC del completo y el K10."""
    f = [x["lectura"] for x in comp if x["decide"] == "SI" and x["medida"] == MEJORA_PRC]
    esperadas = len(par["deciden"]) * len(par["variables"])
    d = {"comparaciones": len(f), "esperadas": esperadas, "mejoran": f.count("mejora"), "empeoran": f.count("empeora"),
         "no_se_distinguen": f.count("no se distinguen"), "minimo_mejoras": par["minimo_mejoras"]}
    d["decision"] = (f"Faltan {esperadas - len(f)} comparaciones" if len(f) < esperadas
                     else SE_QUEDAN if d["mejoran"] >= par["minimo_mejoras"] and d["empeoran"] == 0 else SIGUEN)
    return d


# ------------------------------------------------------------------ 6. reportes
def escribir_csvs(ctx: dict, filas: list[dict], eleg: dict, res: dict, comp: list[dict], decision: dict) -> None:
    par, s20, s18 = ctx["par"], ctx["s20"], ctx["s18"]
    vc, dec = s20.valor_csv, s18.decimal_csv
    orden = [(v, cj) for (v, cj) in ctx["conjuntos"]]
    vueltas = range(1, par["pliegues"] + 1)
    medidas_1 = ["casos", "reingresos", "prevalencia", "AUPRC", "AUPRC_promedio_vueltas", "EE"]
    medidas_2 = ["AUROC", "Brier", "intercepto", "pendiente", "ceros", "reingresos_ceros", "unos"]
    del_registro = ["pliegue", "casos_entrenamiento", "reingresos_entrenamiento", "casos_validacion", "columnas", "codigos",
                    "segundos", "memoria_gb", "iteraciones", "llego_a_la_solucion", "columnas_con_peso", "candidatas_con_peso",
                    "AUPRC", "AUROC"]
    ajuste, registro = [], []
    for f in sorted(filas, key=lambda f: (orden.index((f["variable"], f["conjunto"])), f["codigo"])):
        e, base = eleg.get((f["variable"], f["conjunto"])), {k: f[k] for k in ("variable", "conjunto", "codigo")}
        ajuste.append({**base, "C": s20.valor_perilla("C", f["valores"]["C"]),
                       "columnas": "|".join(str(r["columnas"]) for r in f["vueltas"]), **{x: vc(f[x]) for x in medidas_1 + medidas_2},
                       **{f"AUPRC_vuelta_{k}": vc(x) for k, x in zip(vueltas, f["AUPRC_vueltas"])},
                       "candidatas_con_peso": vc(float(np.mean([r["candidatas_con_peso"] for r in f["vueltas"]]))),
                       "columnas_con_peso": vc(float(np.mean([r["columnas_con_peso"] for r in f["vueltas"]]))),
                       "minutos": vc(sum(r["segundos"] for r in f["vueltas"]) / 60),
                       "MEJOR": "" if e is None else vc(e["mejor"] == f["codigo"]),
                       "DENTRO_DEL_LIMITE": "" if e is None else vc(f["codigo"] in e["dentro"]),
                       "ELEGIDA": "" if e is None else vc(e["elegida"] == f["codigo"])})
        registro += [{**base, **{x: vc(r[x]) for x in del_registro}, "fecha": f["fecha"], "commit": f["commit"],
                      "avisos": r["avisos"]} for r in f["vueltas"]]
    s20.escribir_csv(CSV_AJUSTE, ["variable", "conjunto", "codigo", "C", "columnas"] + medidas_1
                     + [f"AUPRC_vuelta_{k}" for k in vueltas] + medidas_2
                     + ["candidatas_con_peso", "columnas_con_peso", "minutos", "MEJOR", "DENTRO_DEL_LIMITE", "ELEGIDA"], ajuste)
    s20.escribir_csv(CSV_REGISTRO, ["variable", "conjunto", "codigo"] + del_registro + ["fecha", "commit", "avisos"], registro)

    salida = []
    for (v, cj) in orden:
        if (cj, v) not in res:
            continue
        df, meta, codigo = res[(cj, v)]
        base, cero = {"variable": v, "conjunto": cj, "codigo": codigo}, df.iloc[0]

        def fila(grupo, metrica, valor, columna=None):
            lo, hi = s18.intervalo(df[columna].to_numpy()[1:], par["confianza"]) if columna else (None, None)
            salida.append({**base, "grupo": grupo, "metrica": metrica, "valor": dec(valor), "inferior": dec(lo), "superior": dec(hi)})

        for k in PRINCIPALES:
            fila("TODOS", k, cero[k], k)
        fila("TODOS", "casos_con_0", int(meta["ceros"]))
        fila("TODOS", "reingresos_con_0", int(meta["reingresos_ceros"]))
        for t in json.loads(meta["anios"]):
            for k in ["intercepto", "pendiente"]:
                fila(str(t), k, cero[f"{k}_{t}"], f"{k}_{t}")
        for k, (prc, roc) in json.loads(meta["por_vuelta"]).items():
            fila(f"VUELTA_{k}", "AUPRC", prc)
            fila(f"VUELTA_{k}", "AUROC", roc)
    s20.escribir_csv(CSV_METRICAS, ["variable", "conjunto", "codigo", "grupo", "metrica", "valor", "inferior", "superior"], salida)

    campos = ["tipo", "variable", "nombre", "desde", "decide", "codigo", "codigo_desde", "medida", "unidad", "valor", "inferior",
              "superior", "margen", "veredicto", "lectura"]
    campos_v = [f"vuelta_{k}" for k in vueltas]
    con_deciles = ["con_deciles_valor", "con_deciles_inferior", "con_deciles_superior", "con_deciles_veredicto"]
    s20.escribir_csv(CSV_COMPARACIONES, campos + campos_v + con_deciles, [
        {**{k: dec(f[k]) if k in ("valor", "inferior", "superior", "margen") else f[k] for k in campos},
         **{n: dec(x) for n, x in zip(campos_v, f["vueltas"])},
         **dict(zip(con_deciles, [*map(dec, f["antes"][:3]), f["antes"][3]] if f["antes"] else [""] * 4))} for f in comp])
    s20.escribir_csv(CSV_DECISION, list(decision), [{k: str(x) for k, x in decision.items()}])


def escribir_reporte(ctx: dict, filas: list[dict], ajenas: list[str], eleg: dict, res: dict, comp: list[dict], decision: dict,
                     verif_met: list, fallo: str | None) -> None:
    par, s20, s18, s17 = ctx["par"], ctx["s20"], ctx["s18"], ctx["s17"]
    num, tabla, entero, pct = s20.num, s20.tabla_md, s20.entero_txt, s18.pct
    git, version = ctx["git"], ctx["version"]
    deciles = ctx["s25"].TRAMOS
    lista = lambda x: ", ".join(f"`{c}`" for c in x)
    prc = lambda f: f"{pct(f['valor'], 2)} ({pct(f['inferior'], 2)} a {pct(f['superior'], 2)})"
    con_signo = lambda f: " a ".join([f"{num(f['valor'] * 100, 2, True)} % ({num(f['inferior'] * 100, 2, True)}",
                                      f"{num(f['superior'] * 100, 2, True)})"])
    roc = lambda f: f"{num(f['valor'], 4, True)} ({num(f['inferior'], 4, True)} a {num(f['superior'], 4, True)})"
    total = sum(d["igual_a"] is None for d in ctx["conjuntos"].values()) * len(ctx["combos"])
    lin = ["# Los conteos de la historia con cortes fijos en el LASSO con tramos (script 28)", "",
           f"Última ejecución: etapa `{ctx['etapa']}`, el {datetime.now():%Y-%m-%d %H:%M}, en "
           f"{num((time.time() - ctx['inicio']) / 60, 1)} minutos. Commit del código: `{git[0]}` (cambios sin confirmar en los scripts "
           f"o las reglas de la 3.2 o la 3.3: {git[1]}). Tablas para los modelos: versión {version['version']} del "
           f"{version['fecha']}. Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, scipy "
           f"{scipy.__version__}, scikit-learn {sklearn.__version__}. Semilla {par['semilla']}; hasta {par['procesos_lasso']} ajustes "
           "a la vez. Con hospital y sin ponderar, en los cinco pliegues por paciente (D52).", "",
           "Responde a la revisión del profesor guía del 30 de diciembre de 2026 (D93): en el LASSO con tramos, los conteos de la "
           f"historia ({lista(par['conteos'])}) entran con cortes fijos, un tramo por valor y el último desde {par['tope']}, en vez de los "
           "deciles del script 25. Lo demás no cambia. Ninguna cifra sale del conjunto de prueba. LASSO es la regresión logística "
           "con penalización L1.", ""]
    if fallo:
        lin += [f"**Esta ejecución se detuvo:** {fallo}", ""]
    agregadas = dict(ctx["verif"])
    for f in filas:
        for k, ok in f["verificaciones"].items():
            agregadas[k] = agregadas.get(k, True) and ok
    textos = {**s17.TEXTOS_VUELTA, **s17.TEXTOS_COMBINACION, **TEXTOS}
    lin += ["## 1. Verificaciones", ""]
    lin += [f"- {'✓' if ok else '✗ FALLÓ:'} {textos.get(k, k)}" for k, ok in agregadas.items()]
    lin += [f"- {'✓' if ok else '✗ FALLÓ:'} {texto}" for texto, ok in verif_met]
    lin += ["", f"Combinaciones guardadas: {len(filas)} de {total}. Una combinación se guarda solo si pasa todas las verificaciones de "
            "su vuelta y de sus predicciones."]
    if ajenas:
        lin += ["", f"Tablas de la carpeta que no corresponden a lo que se espera ahora (no se usan): {', '.join(ajenas[:20])}"
                + (" …" if len(ajenas) > 20 else "") + "."]

    decisivas = [f for f in comp if f["tipo"] == "CORTES_FIJOS" and f["decide"] == "SI"]
    lin += ["", "## 2. La decisión", "",
            f"El criterio se escribió antes de ver resultados (D93). Se compara la AUPRC con cortes fijos y con deciles, cada forma con "
            f"su propio C, en {' y '.join(NOMBRE_BASE[b] for b in par['deciden'])} de las cuatro variables: {decision['esperadas']} "
            "comparaciones, con los mismos 1.000 remuestreos por paciente. **Mejora** si todo el intervalo del cambio queda sobre 0, "
            "y **empeora** si todo queda bajo 0. Se quedan los cortes fijos si mejoran al menos "
            f"{par['minimo_mejoras']} y no empeora ninguna; si no, siguen los deciles. Es una sola forma para todo, y después de abrir el "
            "conjunto de prueba no se prueba otra.", "",
            f"**{decision['decision']}.** Mejoran {decision['mejoran']} de {decision['esperadas']}, empeoran {decision['empeoran']} y en "
            f"{decision['no_se_distinguen']} no se distinguen.", ""]

    def tabla_mejoras(fs: list[dict], titulo: str) -> str:
        pares = {}
        for f in fs:
            pares.setdefault((f["variable"], f["nombre"]), {})[f["medida"]] = f
        return tabla(["Variable", "Conjunto", "C elegido", titulo, "Cambio de la AUPRC (% relativo)", "Cambio del AUROC (puntos)",
                      "Lectura (AUPRC)"],
                     [[f"`{v}`", n.removesuffix(CONTEOS), d[MEJORA_PRC]["codigo"], d[MEJORA_PRC]["codigo_desde"], con_signo(d[MEJORA_PRC]),
                       roc(d[MEJORA_ROC]), d[MEJORA_PRC]["lectura"]] for (v, n), d in pares.items()])

    lin += [tabla_mejoras(decisivas, "Con deciles") if decisivas else "Todavía no hay métricas: corre la etapa metricas cuando "
            "termine el ajuste.", ""]

    lin += ["## 3. Los tramos de cada conteo", "",
            "Los casos del entrenamiento de la vuelta 1 en el modelo completo y su tasa de reingreso, y con cuántos tramos entraba "
            "cada conteo con los deciles. En las otras vueltas los tramos son los mismos, salvo lo que se diga abajo.", ""]
    filas_t, distintas = [], []
    for v in par["variables"]:
        f = next((x for x in filas if (x["variable"], x["conjunto"]) == (v, COMPLETO + CONTEOS)), None)
        for c, d in f["detalle"]["conteos"][0].items() if f else []:
            nombres = [str(x) if x < par["tope"] else f"{x} o más" for x in d["valores"]]
            filas_t.append([f"`{v}`", f"`{c}`", str(d["tramos_deciles"]), "; ".join(
                f"{n}: {entero(k)} ({pct(r / k, 2)})" for n, k, r in zip(nombres, d["casos"], d["reingresos"]))])
    completos = list(range(par["tope"] + 1))
    for f in filas:
        for k, vuelta in enumerate(f["detalle"]["conteos"], 1):
            distintas += [f"{f['variable']} {f['conjunto']} {c}, vuelta {k}" for c, d in vuelta.items() if d["valores"] != completos]
    lin += [tabla(["Variable", "Conteo", "Tramos con deciles", "Con cortes fijos: casos (tasa de reingreso)"], filas_t) if filas_t
            else "Todavía no hay predicciones.", "",
            f"**Con menos de {par['tope'] + 1} tramos,** porque uno no tenía casos en el entrenamiento y se juntó con el vecino: "
            + "; ".join(sorted(set(distintas))[:10]) + "." if distintas else
            f"Los {par['tope'] + 1} tramos tienen casos en el entrenamiento de las cinco vueltas, en todos los conjuntos." if filas else "", ""]

    lin += ["## 4. El ajuste de cada conjunto", "",
            "La elegida con la regla de D71 (el C más chico entre los que no bajan de la mejor AUPRC menos un error estándar) y, al "
            "lado, la del mismo conjunto con los deciles (script 25). La última columna deja fijo el C de los deciles, para ver cuánto del "
            "cambio es de los cortes y no de otro C (sin intervalo). Con los mismos pliegues con que se elige: algo optimista (D70).", ""]
    filas_a = []
    for (v, cj), d in ctx["conjuntos"].items():
        if d["igual_a"]:
            filas_a.append([f"`{v}`", d["base"], f"igual a {d['igual_a'].removesuffix(CONTEOS)}: no se entrena"] + [""] * 7)
            continue
        e = eleg.get((v, cj))
        if e is None:
            continue
        f = next(x for x in filas if (x["variable"], x["conjunto"], x["codigo"]) == (v, cj, e["elegida"]))
        antes = ctx["eleg_25"].get((v, d["base"] + deciles))
        fa = ctx["medidas_25"][(v, d["base"] + deciles, antes["elegida"])] if antes else None
        mismo = next((x for x in filas if antes and (x["variable"], x["conjunto"], x["codigo"]) == (v, cj, antes["elegida"])), None)
        filas_a.append([f"`{v}`", d["base"], e["elegida"], s20.mostrar_valores(f), num(f["AUPRC"], 4), num(f["EE"], 4),
                        num(f["pendiente"], 2), f"{len(e['dentro'])} de {len(ctx['combos'])}",
                        f"{antes['elegida']}: {num(fa['AUPRC'], 4)}" if fa else "—",
                        f"{num((mismo['AUPRC'] / fa['AUPRC'] - 1) * 100, 2, True)} %" if fa and mismo else "—"])
    lin += [tabla(["Variable", "Conjunto", "Elegida", "Valor", "AUPRC", "Error estándar", "Pendiente", "Dentro del límite",
                   "Con deciles", "Cambio de la AUPRC con ese C"], filas_a) if eleg
            else "Todavía ninguna: falta terminar algún conjunto.", ""]

    informan = [f for f in comp if f["tipo"] == "CORTES_FIJOS" and f["decide"] == "NO"]
    siempre = [f for f in comp if f["tipo"] == "FRENTE_AL_DE_SIEMPRE"]
    d79 = {}
    for f in comp:
        if f["tipo"] == "SUBCONJUNTO_CONTEOS":
            d79.setdefault((f["variable"], f["nombre"]), {})[f["medida"]] = f
    lin += ["## 5. Lo que solo informa", "", "Nada de esta sección entra en la decisión (D93).", "",
            "**Los cortes fijos frente a los deciles, en los otros conjuntos:**", "",
            tabla_mejoras(informan, "Con deciles") if informan else "Todavía no hay métricas.", "",
            "**Cada conjunto con cortes fijos frente al LASSO de siempre,** con las numéricas sin tramos:", "",
            tabla_mejoras(siempre, "Sin tramos") if siempre else "Todavía no hay métricas.", "",
            "**Cada subconjunto frente al completo, los dos con cortes fijos** (D79): cuánto cae. Márgenes: "
            f"{pct(par['margen_auprc'], 0)} de AUPRC y {num(par['margen_auroc'], 2)} de AUROC. **Pierde** si el intervalo de alguna caída "
            "pasa entero su margen; **no pierde** si los dos quedan enteros dentro; si no, **no se puede afirmar** (D64).", "",
            tabla(["Variable", "Subconjunto", "Caída de la AUPRC (% relativo)", "Caída del AUROC (puntos)", "Veredicto", "Con deciles"],
                  [[f"`{v}`", n.removesuffix(CONTEOS), prc(d[CAIDA_PRC]), roc(d[CAIDA_ROC]), d[CAIDA_PRC]["veredicto"],
                    f"{pct(d[CAIDA_PRC]['antes'][0], 2)}; {d[CAIDA_PRC]['antes'][3]}"] for (v, n), d in d79.items()])
            if d79 else "Todavía no hay métricas.", ""]

    filas_m = []
    for (cj, v), (df, meta, codigo) in res.items():
        c, iv = df.iloc[0], {k: s18.intervalo(df[k].to_numpy()[1:], par["confianza"]) for k in PRINCIPALES}
        filas_m.append([f"`{v}`", cj.removesuffix(CONTEOS), codigo, entero(meta["casos"]),
                        s18.con_intervalo(c["AUPRC"], *iv["AUPRC"], decimales=4), num(c["AUPRC"] / c["prevalencia"], 2),
                        s18.con_intervalo(c["AUROC"], *iv["AUROC"]), s18.con_intervalo(c["intercepto"], *iv["intercepto"], signo=True),
                        s18.con_intervalo(c["pendiente"], *iv["pendiente"], decimales=2)])
    lin += ["## 6. Las métricas de cada elegida", "",
            "Entre paréntesis, el intervalo de los remuestreos por paciente. El cociente es la AUPRC dividida por la prevalencia. "
            "Intercepto con el logit como offset (ideal 0) y pendiente (ideal 1) (D43).", "",
            tabla(["Variable", "Conjunto", "Elegida", "Casos", "AUPRC", "Cociente", "AUROC", "Intercepto", "Pendiente"], filas_m)
            if filas_m else "Todavía no hay métricas.", ""]
    faltan = [[f"`{v}`", cj, f"{n} de {len(ctx['combos'])}"] for (v, cj), d in ctx["conjuntos"].items() if d["igual_a"] is None
              for n in [sum((f["variable"], f["conjunto"]) == (v, cj) for f in filas)] if n < len(ctx["combos"])]
    lin += ["## 7. Lo que falta", "", tabla(["Variable", "Conjunto", "Guardadas"], faltan) if faltan
            else f"Nada: están las {len(filas)} combinaciones.", ""]
    s20.escribir_texto(REPORTE, "\n".join(lin) + "\n")


def rehacer_salidas(ctx: dict, fallo: str | None = None, fallidas=()) -> dict:
    """Rehace los seis reportes desde las tablas guardadas. Las comparaciones salen solo si están las métricas del script 25."""
    par, s25 = ctx["par"], ctx["s25"]
    filas, ajenas = leer_guardadas(ctx)
    eleg = elegir(filas, ctx["conjuntos"], ctx)
    res = {(cj, v): x for (cj, v, _), x in s25.leer_metricas(tareas_metricas(ctx, eleg), par).items()}
    comp, malos = comparar(ctx, res) if ctx["res_25"] else ([], [])
    verif_met = []
    if res or fallidas:
        for clave in ["informacion", "casos", "sklearn", "calibracion"]:
            malas = [f"{v} {cj}" for (cj, v), (_, meta, _) in res.items() if not json.loads(meta["verificaciones"]).get(clave, False)]
            malas += [r["nombre"] for r in fallidas if not r["verificaciones"].get(clave, True)]
            verif_met.append((TEXTOS_METRICAS[clave] + (f" (fallan: {', '.join(sorted(set(malas)))})" if malas
                                                        else f" ({len(res)} tablas)"), not malas))
        huellas = {tuple(meta[k] for k in ("huella_pacientes", "huella_remuestreo_1", "semilla", "remuestreos"))
                   for _, meta, _ in [*res.values(), *ctx["res_25"].values()]}
        verif_met.append((TEXTOS_METRICAS["remuestreos"], len(huellas) == 1))
        verif_met.append((TEXTOS_METRICAS["mismos_casos"] + (f" (distintos: {', '.join(malos)})" if malos else ""), not malos))
    decision = decidir(comp, par)
    escribir_csvs(ctx, filas, eleg, res, comp, decision)
    escribir_reporte(ctx, filas, ajenas, eleg, res, comp, decision, verif_met, fallo)
    return {"eleg": eleg, "comp": comp, "decision": decision, "verif_met": verif_met}


# ------------------------------------------------------------------ principal
def main(argv=None) -> None:
    p = argparse.ArgumentParser(description="Prueba los conteos con cortes fijos en el LASSO con tramos (D93).")
    p.add_argument("--etapa", required=True, choices=ETAPAS, help="ajuste, metricas o reporte")
    args = p.parse_args(argv)
    inicio = time.time()
    s25, s22, s21, s20, s17, s18 = cargar_scripts()
    par = cargar_parametros(s25, s21, s20, s17, s18)
    col = s17.cargar_predictoras(par)
    print(f"Etapa {args.etapa}. Comprobando la versión de las tablas y las elegidas del script 20...", flush=True)
    version = s17.comprobar_version()
    combos = s20.todas_las_combinaciones(par)
    elegidas_20, _ = s21.comprobar_elegidas(s20, s17, par, version)
    datos = s17.cargar_datos(par, col)
    print(f"Tablas leídas: {s17.fmt(len(datos['casos']))} casos y {s17.fmt(datos['pares'])} pares caso–código "
          f"({time.time() - inicio:.0f} s).", flush=True)
    del_25, ok_listas = s25.definir_conjuntos(par, datos, col, s21)
    h = {"28": s17.sha256(Path(__file__)), "25": s17.sha256(SCRIPT_25), "22": s17.sha256(s25.SCRIPT_22),
         "21": s17.sha256(s25.SCRIPT_21), "20": s17.sha256(s21.SCRIPT_20), "18": s17.sha256(s20.SCRIPT_18),
         "17": s17.sha256(s20.SCRIPT_17)}
    h.update(metricas=hashlib.sha256(f"{h['28']}|{h['22']}".encode()).hexdigest(),
             metricas_25=hashlib.sha256(f"{h['25']}|{h['22']}".encode()).hexdigest())  # como lo arma el script 25
    ctx = {"par": par, "col": col, "datos": datos, "s25": s25, "s22": s22, "s21": s21, "s20": s20, "s17": s17, "s18": s18,
           "conjuntos_25": del_25, "conjuntos": definir_conteos(del_25, par, s25, s21), "combos": combos["LR"],
           "elegidas_20": elegidas_20, "version": version, "git": s20.estado_git(), "huellas": h, "etapa": args.etapa,
           "inicio": inicio, "verif": {"combinaciones": s20.verificar_combinaciones(combos, par), "listas": ok_listas},
           "eleg_25": {}, "medidas_25": {}, "res_25": {}}
    if not all(ctx["verif"].values()):
        raise salir(ctx, "Las combinaciones o las listas no cumplen sus reglas.")
    leer_del_25(ctx)
    if not ctx["verif"]["elegidas_25"]:
        raise salir(ctx, "Las elegidas con los deciles no son las marcadas en 25_ajuste.csv.")
    fallidas = []
    if args.etapa == "ajuste":
        entrenar(ctx)
    elif args.etapa == "metricas":
        filas, _ = leer_guardadas(ctx)
        fallidas = calcular_metricas(ctx, elegir(filas, ctx["conjuntos"], ctx))
    r = rehacer_salidas(ctx, fallidas=fallidas)
    for (v, cj), e in r["eleg"].items():
        print(f"{v} {cj}: la mejor es {e['mejor']}; se elige {e['elegida']}.", flush=True)
    for f in r["comp"]:  # para ver la decisión en la salida, sin abrir el reporte
        if f["medida"] == MEJORA_PRC and f["decide"] == "SI":
            print(f"  {f['variable']} {f['nombre']}: {f['lectura']} ({f['valor'] * 100:+.2f} %, {f['inferior'] * 100:+.2f} a "
                  f"{f['superior'] * 100:+.2f})", flush=True)
    if r["comp"]:
        print(f"Decisión: {r['decision']['decision']}.", flush=True)
    if fallidas or not all(ok for _, ok in r["verif_met"]):
        raise SystemExit(f"Falló una verificación de las métricas: revise {REPORTE}.")
    print(f"Listo en {(time.time() - inicio) / 60:.1f} minutos. Reporte: {REPORTE}", flush=True)


if __name__ == "__main__":
    main()
