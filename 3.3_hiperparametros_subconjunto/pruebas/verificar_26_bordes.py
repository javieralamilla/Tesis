"""Prueba independiente de la revisión de los bordes de los rangos de búsqueda (actividad 3.3, script 26).

Revisa por otro camino lo que dejó el script 26. La regla de los bordes, las combinaciones nuevas, las medidas, la vara y las
decisiones se rehacen aquí con numpy, pandas, pyarrow, scipy y scikit-learn, sin las funciones del script. Para volver a
entrenar se usan solo las matrices de los scripts 17, 20, 21 y 25, que sus pruebas ya revisaron; los modelos se arman aquí.

  1. Versión y parámetros. Las tablas para los modelos son la versión registrada, y los parámetros del 26 y los fijos de la
     3.2 coinciden con una segunda transcripción escrita en este programa (D61, D62, D90 y D92).
  2. Lo anterior. En reportes/20_ajuste.csv y 25_ajuste.csv, cada conjunto y modelo tiene todas sus combinaciones, una MEJOR
     (la de mayor AUPRC) y una ELEGIDA. La AUPRC y el error estándar de esas dos se calculan otra vez desde sus predicciones.
  3. Combinaciones nuevas. La regla de D90 y D92, escrita aquí con sus valores, da las combinaciones de cada partida: en la
     carpeta están esas tablas y ninguna más.
  4. Tablas de predicciones. Cada una tiene la información que dice su nombre, su partida, el conjunto (la misma firma), el
     número de procesadores de la 3.2 (H47), los scripts de ahora (la misma huella SHA-256) y las versiones de D65, y
     exactamente los casos con dato en su variable, con su pliegue. En XGBoost, cada grupo que solo difiere en el número de
     árboles salió de la combinación de más árboles, y donde la partida es parte del grupo, el control es 0. Cada ajuste se
     hizo con los procesadores que corresponden: uno en XGBoost y en el LASSO, y los de la 3.2 en el Random Forest; en
     XGBoost, además, ninguno tardó más en tiempo de procesador que de reloj (D91).
  5. Medidas. Se calculan otra vez desde las predicciones: deben ser las de reportes/26_bordes.csv y 26_registro.csv, y las
     columnas por pregunta del Random Forest, las de la regla.
  6. Decisiones. La vara, la mejor nueva, sus diferencias, las vueltas en que gana y el resultado de cada caso, con la regla
     escrita aquí, deben ser los de reportes/26_decisiones.csv; y los rangos, los de 26_rangos.csv.
  7. Repetición. La vuelta 1, con un modelo armado aquí y las respuestas de validación desordenadas: en la lista A, el Random
     Forest de una partida debe dar lo que guardó el script 20 y el de una combinación nueva, lo que guardó el 26; y un
     XGBoost entrenado aquí aparte, solo y con sus propios árboles, debe dar lo que el 26 leyó de uno con más árboles que corrió
     a la vez que otros. En los conjuntos, una combinación nueva de cada modelo.

Solo lee. Deja reportes/pruebas_bordes.md, o pruebas_bordes_A.md con --etapa A, que revisa solo la lista A. Con --sin-repetir
no vuelve a entrenar (la parte 7) y lo dice en el nombre del reporte: sirve para una revisión rápida, no reemplaza a la prueba.
Si una parte se corta por un error, sus comprobaciones quedan como no cumplidas y el error se informa.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65), después del script 26:
    python 3.3_hiperparametros_subconjunto/pruebas/verificar_26_bordes.py --etapa A
    python 3.3_hiperparametros_subconjunto/pruebas/verificar_26_bordes.py

Termina con código 0 si todas las comprobaciones se cumplen y con 1 si alguna falla.
"""

import argparse
import csv
import hashlib
import importlib.util
import json
import math
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import xgboost
from scipy.optimize import brentq, minimize
from scipy.special import expit
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
DATOS = RAIZ / "data" / "processed"
CASOS = DATOS / "modelos_casos.parquet"
CODIGOS = DATOS / "modelos_codigos.parquet"
LISTAS = DATOS / "listas_codigos.parquet"
REGISTRO_TABLAS = RAIZ / "docs" / "version_tablas_modelos.csv"
PARAMETROS = ACTIVIDAD / "reglas" / "parametros.csv"
PARAMETROS_32 = RAIZ / "3.2_entrenamiento_modelos" / "reglas" / "parametros.csv"
PARAMETROS_23 = RAIZ / "2.3_validacion_particion" / "reglas" / "parametros.csv"
SCRIPTS = {"script_26": ACTIVIDAD / "scripts" / "26_bordes.py", "script_27": ACTIVIDAD / "scripts" / "27_xgboost_en_procesos.py",
           "script_25": ACTIVIDAD / "scripts" / "25_ajuste_conjuntos.py",
           "script_21": ACTIVIDAD / "scripts" / "21_entrenamiento.py", "script_20": ACTIVIDAD / "scripts" / "20_ajuste.py",
           "script_17": RAIZ / "3.2_entrenamiento_modelos" / "scripts" / "17_entrenar_modelos.py"}
REPORTES = ACTIVIDAD / "reportes"

# Segunda transcripción (no se lee de los archivos del script)
VARIABLES = ["REING_7D", "REING_7D_CDM", "REING_30D", "REING_30D_CDM"]
MODELOS = ["RF", "XGB", "LR"]
SEMILLA = 2026
PLIEGUES = [1, 2, 3, 4, 5]
P_MIN = 0.0001  # D67
PARTIDAS_A = {"REING_7D": ["RF04", "RF13", "RF12"], "REING_7D_CDM": ["RF04", "RF13"], "REING_30D": ["RF04", "RF13", "XGB21"],
              "REING_30D_CDM": ["RF04", "RF13", "XGB21"]}
HIPOTESIS = ["HOSP_PREVIAS", "INDICE_COMORBILIDAD", "ESTADIA", "CDM", "EDAD"]
TRAMOS = 10
VALORES_33 = {"bordes_partidas_A": "|".join(f"{v}:{','.join(c)}" for v, c in PARTIDAS_A.items()), "bordes_tolerancia": "0,05",
              "bordes_rf_multiplicador_raiz": "0,5|4|5", "bordes_rf_max_samples": "0,25", "bordes_xgb_n_estimators": "2000|3000",
              "bordes_xgb_max_depth": "2|12", "bordes_lr_C": "2,15|4,64",
              "carpeta_predicciones_bordes": "data/processed/predicciones_3.3/bordes",
              "carpeta_predicciones_ajuste": "data/processed/predicciones_3.3/ajuste",
              "carpeta_predicciones_conjuntos": "data/processed/predicciones_3.3/conjuntos",
              "carpeta_insumos": "data/processed/insumos_3.3", "carpeta_subconjuntos": "data/processed/subconjuntos_3.3",
              "ajuste_errores_estandar": "1", "lista_comparada": "A", "tramos_numericas": str(TRAMOS),
              "candidatas_hipotesis": "|".join(HIPOTESIS), "ajuste_rf_min_samples_leaf": "1|1000|LOG",
              "ajuste_rf_multiplicador_raiz": "1|2|3", "ajuste_rf_max_samples": "TODOS|0,5",
              "ajuste_xgb_n_estimators": "100|1500|LINEAL", "ajuste_xgb_learning_rate": "0,01|0,3|LOG",
              "ajuste_xgb_max_depth": "3|10|LINEAL", "ajuste_xgb_min_child_weight": "1|100|LOG",
              "ajuste_xgb_subsample": "0,5|1|LINEAL", "ajuste_xgb_colsample_bytree": "0,3|1|LINEAL"}
VALORES_32 = {"lr_l1_ratio": "1", "lr_solver": "liblinear", "lr_intercept_scaling": "100", "lr_max_iter": "1000",
              "lr_tol": "0,0001", "rf_n_estimators": "100", "rf_max_features": "sqrt", "rf_min_samples_split": "10",
              "xgb_tree_method": "hist", "xgb_device": "cpu", "ponderar_LR": "NO", "ponderar_RF": "NO", "ponderar_XGB": "NO",
              "ensayo_resuelto": "SI", "probabilidad_minima_logit": "0,0001"}
VALORES_23 = {"semilla": "2026", "pliegues_validacion_cruzada": "5"}
VERSIONES = {"scikit_learn": "1.9.0", "xgboost": "3.3.0"}  # las de la propuesta y de D65
# Cada perilla: el mínimo, el máximo y la escala de su rango (D71 a D73). Todos los casos por árbol es 1
RANGOS = {"RF": {"min_samples_leaf": (1, 1000, "LOG"), "multiplicador_raiz": (1, 3, "LINEAL"), "max_samples": (0.5, 1, "LINEAL")},
          "XGB": {"n_estimators": (100, 1500, "LINEAL"), "learning_rate": (0.01, 0.3, "LOG"), "max_depth": (3, 10, "LINEAL"),
                  "min_child_weight": (1, 100, "LOG"), "subsample": (0.5, 1, "LINEAL"), "colsample_bytree": (0.3, 1, "LINEAL")},
          "LR": {"C": (None, 1, "LOG")}}  # el C más chico se lee de la grilla: en las pruebas con una muestra es más corta
REPETICION_A = {"RF": ("REING_7D_CDM", "RF13", "RF13_COL4"), "XGB": ("REING_30D_CDM", "XGB21", "XGB21_PROF12")}
TOLERANCIA = 1e-6
TOLERANCIA_CALIBRACION = 1e-4
TOLERANCIA_PREDICCION = 1e-12  # H37: el Random Forest suma los votos en el orden en que terminan los árboles
resultados, errores = [], []


def comprobar(nombre: str, cumple, detalle: str = "") -> None:
    resultados.append((f"{nombre} {detalle}".rstrip(), bool(cumple)))
    print(f"[{'OK' if cumple else 'FALLA'}] {nombre} {detalle}".rstrip(), flush=True)


def leer_csv(ruta: Path) -> list[dict]:
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def sha256(ruta: Path) -> str:
    resumen = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            resumen.update(bloque)
    return resumen.hexdigest()


def numero(texto) -> float:
    return float("nan") if texto in ("", None) else float(str(texto).replace(",", "."))


def leer_meta(ruta: Path) -> dict:
    return {k.decode(): v.decode() for k, v in (pq.read_schema(ruta).metadata or {}).items()}


def iguales(a: float, b: float, tolerancia: float) -> bool:
    if math.isnan(a) or math.isnan(b):
        return math.isnan(a) and math.isnan(b)
    return abs(a - b) <= tolerancia * max(1.0, abs(b))


def algunas(malas) -> str:
    malas = sorted(set(malas))
    return f"({len(malas)}, por ejemplo {', '.join(malas[:3])})" if malas else ""


def firma(textos: list[str]) -> str:
    return hashlib.sha256("\n".join(textos).encode("utf-8")).hexdigest()[:16]


# ------------------------------------------------------------------ medidas, otra vez (como en las pruebas del 20 al 25)
def calibracion(y: np.ndarray, p: np.ndarray) -> tuple[float, float]:
    q = p.copy()
    q[p == 0], q[p == 1] = P_MIN, 1 - P_MIN
    lp = np.log(q) - np.log1p(-q)
    intercepto = brentq(lambda a: float(np.sum(y - expit(a + lp))), -50, 50, xtol=1e-14)
    if np.ptp(lp) == 0:
        return intercepto, float("nan")
    n = len(y)

    def perdida(t):
        z = t[0] + t[1] * lp
        mu = expit(z)
        valor = float(np.sum(np.logaddexp(0, z) - y * z)) / n
        r = mu - y
        gradiente = np.array([r.sum(), (r * lp).sum()]) / n
        w = mu * (1 - mu)
        hessiano = np.array([[w.sum(), (w * lp).sum()], [(w * lp).sum(), (w * lp * lp).sum()]]) / n
        return valor, gradiente, hessiano

    r = minimize(lambda t: perdida(t)[:2], np.array([0.0, 1.0]), jac=True, hess=lambda t: perdida(t)[2],
                 method="trust-exact", options={"gtol": 1e-12})
    return intercepto, float(r.x[1])


def medir(y: np.ndarray, p: np.ndarray, pliegue: np.ndarray, completa: bool) -> dict:
    ap_v = [average_precision_score(y[pliegue == k], p[pliegue == k]) for k in PLIEGUES]
    m = {"AUPRC": average_precision_score(y, p), "AUPRC_vueltas": ap_v, "EE": statistics.stdev(ap_v) / math.sqrt(len(ap_v))}
    if completa:
        intercepto, pendiente = calibracion(y, p)
        m.update(AUROC=roc_auc_score(y, p), AUROC_vueltas=[roc_auc_score(y[pliegue == k], p[pliegue == k]) for k in PLIEGUES],
                 AUPRC_promedio_vueltas=statistics.mean(ap_v), Brier=float(np.mean((p - y) ** 2)), intercepto=intercepto,
                 pendiente=pendiente, ceros=int((p == 0).sum()), reingresos_ceros=int(y[p == 0].sum()))
    return m


CASOS_PROCESO = {}


def revisar_tabla(tarea: dict) -> dict:
    """Una tabla de predicciones, en su proceso: su información (si es del 26), sus casos y sus medidas recalculadas aquí."""
    v = tarea["variable"]
    if "casos" not in CASOS_PROCESO:
        CASOS_PROCESO["casos"] = pd.read_parquet(CASOS, columns=["ID_EGRESO", "PLIEGUE"] + VARIABLES)
    casos = CASOS_PROCESO["casos"]
    ruta = Path(tarea["ruta"])
    salida = {"clave": tarea["clave"], "nombre": ruta.name, "meta": False, "firma": False, "huella": False, "corte": False,
              "procesador": False, "casos": False, "medidas": None, "error": ""}
    try:
        if tarea["nueva"]:
            meta, c = leer_meta(ruta), tarea["nueva"]
            salida["meta"] = (meta.get("etapa") == "bordes" and meta.get("variable") == v and meta.get("conjunto") == tarea["conjunto"]
                              and meta.get("modelo") == c["modelo"] and meta.get("codigo") == c["codigo"]
                              and meta.get("partida") == c["partida"] and json.loads(meta.get("valores", "null")) == c["valores"]
                              and meta.get("hospital") == "CON" and meta.get("ponderacion") == "NO"
                              and meta.get("semilla") == str(SEMILLA) and meta.get("version_tablas") == tarea["version"]
                              and numero(meta.get("procesadores")) == numero(tarea["procesadores"]))  # H47
            salida["firma"] = meta.get("firma") == tarea["firma"]
            salida["huella"] = tuple(meta.get(k) for k in [*SCRIPTS, *VERSIONES]) == tuple(tarea["huella"])
            control = meta.get("control", "")
            salida["corte"] = (meta.get("entrenada_con") == c["entrenada_con"] and bool(control) == c["con_control"]
                               and (not control or abs(float(control)) <= TOLERANCIA_PREDICCION))
            por_ajuste, vueltas = numero(meta.get("procesadores_por_ajuste")), json.loads(meta.get("vueltas", "[]"))
            salida["procesador"] = (por_ajuste == (numero(tarea["procesadores"]) if c["modelo"] == "RF" else 1)
                                    and [f["pliegue"] for f in vueltas] == PLIEGUES
                                    and (c["modelo"] != "XGB" or all(  # los tiempos están redondeados a una décima
                                        f["segundos_procesador"] <= 1.05 * f["segundos"] + 0.6 for f in vueltas)
                                        and (c["entrenada_con"] != c["codigo"] or min(f["segundos_procesador"] for f in vueltas) > 0)))
        pred = pd.read_parquet(ruta)
        con = casos[casos[v].notna()]
        unidos = con.merge(pred, on="ID_EGRESO", how="inner", suffixes=("", "_pred"))
        p = unidos["PROBABILIDAD"].to_numpy(np.float64)
        salida["casos"] = (len(pred) == len(con) == len(unidos) and not pred["ID_EGRESO"].duplicated().any()
                           and bool((unidos["PLIEGUE"].astype(int) == unidos["PLIEGUE_pred"].astype(int)).all())
                           and bool(np.isfinite(p).all() and (p >= 0).all() and (p <= 1).all()))
        if salida["casos"]:
            salida["medidas"] = medir(unidos[v].to_numpy(np.float64), p, unidos["PLIEGUE"].to_numpy(), bool(tarea["nueva"]))
    except Exception as e:
        salida["error"] = f"{ruta.name}: {type(e).__name__}: {e}"
    return salida


def predicciones(ruta: Path) -> pd.Series:
    return pd.read_parquet(ruta).set_index("ID_EGRESO")["PROBABILIDAD"]


# ------------------------------------------------------------------ la regla de los bordes, escrita aquí (D90 y D92)
def valores_del_20() -> dict[str, tuple]:
    enteros = {"min_samples_leaf", "multiplicador_raiz", "n_estimators", "max_depth"}
    salida = {}
    for f in leer_csv(REPORTES / "20_combinaciones.csv"):
        salida[f["codigo"]] = (f["modelo"], {p: None if f[p] == "TODOS" else int(f[p]) if p in enteros else numero(f[p])
                                             for p in RANGOS[f["modelo"]]})
    return salida


def nuevas_de(codigo: str, modelo: str, v: dict) -> list[dict]:
    """Las combinaciones nuevas de una partida: con el triple de la raíz, 4 y 5; con una vez, la mitad; con la mitad de los
    casos, un cuarto; con 1.430 árboles o más (el 5 % final de 100 a 1.500), 2.000 y 3.000; con profundidad 10, 12; con 3, 2;
    con C = 1, 2,15 y 4,64. Todas las mezclas, sin la partida."""
    if modelo == "RF":
        columnas = {1: [(0.5, "_COL05")], 2: [], 3: [(4, "_COL4"), (5, "_COL5")]}[v["multiplicador_raiz"]]
        casos = [(0.25, "_CASOS25")] if v["max_samples"] == 0.5 else []
        mezclas = [{"multiplicador_raiz": a, "max_samples": b} | {"_": x + y}
                   for a, x in [(v["multiplicador_raiz"], "")] + columnas for b, y in [(v["max_samples"], "")] + casos]
    elif modelo == "XGB":
        arboles = [(2000, "_ARB2000"), (3000, "_ARB3000")] if v["n_estimators"] >= 1430 else []
        hondas = {10: [(12, "_PROF12")], 3: [(2, "_PROF2")]}.get(v["max_depth"], [])
        mezclas = [{"n_estimators": a, "max_depth": b} | {"_": x + y}
                   for a, x in [(v["n_estimators"], "")] + arboles for b, y in [(v["max_depth"], "")] + hondas]
    else:
        mezclas = [{"C": a} | {"_": x} for a, x in [(v["C"], "")] + ([(2.15, "_C2_15"), (4.64, "_C4_64")] if v["C"] == 1 else [])]
    salida = []
    for z in mezclas:
        nombre = z.pop("_")
        if nombre:
            salida.append({"codigo": codigo + nombre, "modelo": modelo, "partida": codigo, "valores": {**v, **z},
                           "lejano": any(x in nombre for x in ("COL05", "COL5", "CASOS25", "ARB3000", "PROF", "C4_64"))})
    for c in salida:  # en XGBoost, las de la misma profundidad salen de la de más árboles; la partida es control de las suyas
        hermanas = [d for d in salida if modelo == "XGB" and d["valores"]["max_depth"] == c["valores"]["max_depth"]]
        c["entrenada_con"] = max(hermanas, key=lambda d: d["valores"]["n_estimators"])["codigo"] if hermanas else c["codigo"]
        c["con_control"] = modelo == "XGB" and c["valores"]["max_depth"] == v["max_depth"]
    return salida


def posicion(modelo: str, perilla: str, x, c_min: float) -> float:
    a, b, escala = RANGOS[modelo][perilla]
    a = c_min if a is None else a
    x = 1.0 if x is None else float(x)
    return (math.log(x) - math.log(a)) / (math.log(b) - math.log(a)) if escala == "LOG" else (x - a) / (b - a)


def firmas_de_los_conjuntos(conjuntos: list[str]) -> tuple[dict, set]:
    """La firma de cada conjunto, armada desde las tablas de los scripts 14, 19 y 24, y los que son iguales al K10."""
    l14 = pd.read_parquet(LISTAS)
    l14["T"] = l14["BLOQUE"] + "|" + l14["NIVEL"] + "|" + l14["CODIGO"]
    l19 = pd.read_parquet(RAIZ / VALORES_33["carpeta_insumos"] / "listas_referencia.parquet")
    l19["T"] = l19["BLOQUE"] + "|" + l19["NIVEL"] + "|" + l19["CODIGO"]
    t24 = pd.read_parquet(RAIZ / VALORES_33["carpeta_subconjuntos"] / "subconjuntos.parquet")
    firmas, iguales_k10 = {}, set()
    for v in VARIABLES:
        def lista(t: pd.DataFrame, nombre: str, pliegues: list[int]) -> str:
            g = t[(t["VARIABLE"] == v) & (t["LISTA"] == nombre)]
            return firma([f"{k}:" + ",".join(sorted(g[g["PLIEGUE"] == p]["T"])) for k, p in zip(PLIEGUES, pliegues)])

        nombres = {s: sorted(set(t24[(t24["VARIABLE"] == v) & (t24["SUBCONJUNTO"] == s)]["CANDIDATA"].astype(str))) for s in ("K10", "NUCLEO")}
        bases = {"A": lista(l14, "A", PLIEGUES), "SIN_FILTRO": lista(l14, "SIN_FILTRO", [0] * 5),
                 "FRECUENTES": lista(l19, "FRECUENTES", PLIEGUES), "HIPOTESIS": firma(sorted(HIPOTESIS)),
                 "K10": firma(nombres["K10"]), "NUCLEO": firma(nombres["NUCLEO"])}
        firmas[(v, "A")] = bases["A"]
        for cj in conjuntos:
            base = cj.removesuffix("_TRAMOS")
            firmas[(v, cj)] = firma([bases[base], f"tramos={TRAMOS}"]) if cj != base else bases[base]
            if base == "NUCLEO" and nombres["NUCLEO"] == nombres["K10"]:
                iguales_k10.add((v, cj))
    return firmas, iguales_k10


# ------------------------------------------------------------------ repetición
def modelo_propio(modelo: str, valores: dict, columnas: int, procesadores: int):
    """Los valores fijos de la 3.2 (D62 y H36, sin ponderar), escritos aquí, más los de la combinación."""
    if modelo == "LR":
        return LogisticRegression(C=valores["C"], l1_ratio=1.0, solver="liblinear", intercept_scaling=100.0,
                                  max_iter=1000, tol=0.0001, random_state=SEMILLA)
    if modelo == "RF":
        return RandomForestClassifier(n_estimators=100, min_samples_split=10, random_state=SEMILLA, n_jobs=procesadores,
                                      min_samples_leaf=valores["min_samples_leaf"], max_samples=valores["max_samples"],
                                      max_features=columnas_por_pregunta(valores["multiplicador_raiz"], columnas))
    return xgboost.XGBClassifier(tree_method="hist", device="cpu", objective="binary:logistic", random_state=SEMILLA,
                                 n_jobs=1, **valores)  # como el 26 (D91)


def columnas_por_pregunta(veces: float, columnas: int) -> int:
    return min(columnas, max(1, math.floor(veces * math.isqrt(columnas))))


def cargar_modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cargar_matrices() -> dict:
    m25 = cargar_modulo("script_25", SCRIPTS["script_25"])
    _, m21, s20, s17, s18 = m25.cargar_scripts()
    par = m25.cargar_parametros(m21, s20, s17, s18)
    col = s17.cargar_predictoras(par)
    datos = s17.cargar_datos(par, col)
    conjuntos, _ = m25.definir_conjuntos(par, datos, col, m21)
    return {"m25": m25, "m21": m21, "s20": s20, "s17": s17, "par": par, "col": col, "datos": datos, "conjuntos": conjuntos}


def vuelta_1(ctx: dict, v: str, cj: str, modelo: str) -> tuple:
    """Las matrices de la vuelta 1, con las respuestas del pliegue de validación desordenadas."""
    s20, s17, par, col, datos = ctx["s20"], ctx["s17"], ctx["par"], ctx["col"], ctx["datos"]
    vd = s17.preparar_variable(datos, v)
    y = vd["y"].copy()
    filas = np.flatnonzero(vd["pliegue"] == 1)
    nuevas = np.random.default_rng(SEMILLA).permutation(y[filas])
    cambiadas = int((nuevas != y[filas]).sum())
    y[filas] = nuevas
    vd = {**vd, "y": y}
    if cj == "A":
        vt = s20.preparar_vueltas(vd, datos, col, par, s17, modelo == "LR", [1])[0][0]
    else:
        vt = ctx["m25"].preparar_conjunto(vd, datos, col, par, ctx["m21"], s20, s17, ctx["conjuntos"][(v, cj)], modelo == "LR")[0][0]
    vt["X_ent"].sum_duplicates()
    return vt, vd["id_egreso"][vt["valid_idx"]], cambiadas


def repetir(ctx: dict, nombre: str, v: str, cj: str, modelo: str, combos: list[tuple]) -> None:
    """combos: (código, valores, ruta de lo guardado, qué se comprueba). Todas con las mismas matrices."""
    try:
        print(f"Entrenando otra vez la vuelta 1 de {v} {cj}: {', '.join(c[0] for c in combos)}...", flush=True)
        vt, ids, cambiadas = vuelta_1(ctx, v, cj, modelo)
    except Exception as e:
        errores.append(f"{nombre}: {type(e).__name__}: {e}")
        for _, _, _, texto in combos:
            comprobar(f"{nombre}: {texto}", False)
        return
    for codigo, valores, ruta, texto in combos:
        ok, detalle = False, ""
        try:
            m = modelo_propio(modelo, valores, vt["X_ent"].shape[1], ctx["par"]["procesadores"])
            m.fit(vt["X_ent"], vt["y_ent"])
            p = m.predict_proba(vt["X_val"])[:, 1].astype(np.float64)
            dif = float(np.max(np.abs(p - predicciones(ruta).reindex(ids).to_numpy())))
            ok = cambiadas > 0 and dif <= TOLERANCIA_PREDICCION
            detalle = f"({v} {cj} {codigo}: cambiaron {cambiadas} respuestas; diferencia máxima {dif:.1e})"
        except Exception as e:
            errores.append(f"{nombre}, {codigo}: {type(e).__name__}: {e}")
        comprobar(f"{nombre}: {texto}", ok, detalle)


# ------------------------------------------------------------------ las comprobaciones
def principal(solo_a: bool, sin_repetir: bool) -> None:
    version = leer_csv(REGISTRO_TABLAS)[-1]
    comprobar("Las tablas para los modelos son la versión registrada",
              sha256(CASOS) == version["sha256_casos"] and sha256(CODIGOS) == version["sha256_codigos"]
              and sha256(LISTAS) == version["sha256_listas_codigos"], f"(versión {version['version']})")
    distintos, leidos = {}, {}
    for ruta, valores in [(PARAMETROS, VALORES_33), (PARAMETROS_32, VALORES_32), (PARAMETROS_23, VALORES_23)]:
        leidos[ruta] = {f["parametro"]: f["valor"].strip() for f in leer_csv(ruta)}
        distintos.update({k: leidos[ruta].get(k) for k, x in valores.items() if leidos[ruta].get(k) != x})
    procesadores = leidos[PARAMETROS_32].get("procesadores")  # H47: no se transcribe; cada tabla debe tener el de ahora
    comprobar("Los parámetros del script 26 y los fijos de la 3.2 coinciden con la segunda transcripción", not distintos,
              f"(distintos: {distintos})" if distintos else "")

    # 2. lo anterior
    del_20 = valores_del_20()
    codigos_de = {m: sorted(k for k, (m_, _) in del_20.items() if m_ == m) for m in MODELOS}
    c_min = min(x["C"] for m, x in del_20.values() if m == "LR")
    conjuntos = [] if solo_a else [x.strip() for x in leidos[PARAMETROS]["conjuntos_25"].split("|")]
    firmas, iguales_k10 = firmas_de_los_conjuntos(conjuntos)
    grupos = {}
    for f in leer_csv(REPORTES / "20_ajuste.csv"):
        grupos.setdefault((f["variable"], "A", f["modelo"]), []).append(f)
    if not solo_a:
        for f in leer_csv(REPORTES / "25_ajuste.csv"):
            grupos.setdefault((f["variable"], f["conjunto"], f["modelo"]), []).append(f)
    esperados = {(v, "A", m) for v in VARIABLES for m in MODELOS}
    esperados |= {(v, cj, m) for v in VARIABLES for cj in conjuntos if (v, cj) not in iguales_k10
                  for m in (["LR"] if cj.endswith("_TRAMOS") else MODELOS)}
    antes, malos = {}, []
    for k in sorted(esperados):
        g = grupos.get(k, [])
        elegida, mejor = [f for f in g if f["ELEGIDA"] == "SI"], [f for f in g if f["MEJOR"] == "SI"]
        if (sorted(f["codigo"] for f in g) != codigos_de[k[2]] or len(elegida) != 1 or len(mejor) != 1
                or numero(mejor[0]["AUPRC"]) < max(numero(f["AUPRC"]) for f in g)):
            malos.append(" ".join(k))
            continue
        antes[k] = {"elegida": elegida[0]["codigo"], "mejor": mejor[0]["codigo"]}
    comprobar("Cada conjunto y modelo de los scripts 20 y 25 tiene todas sus combinaciones, una mejor y una elegida",
              not malos and set(antes) == esperados, algunas(malos) or f"({len(antes)} conjuntos y modelos)")

    # 3. combinaciones nuevas
    casos = {}
    for v, codigos in PARTIDAS_A.items():
        for codigo in codigos:
            casos.setdefault((v, "A", del_20[codigo][0]), []).append(codigo)
    for (v, cj, m), d in antes.items():
        if cj != "A":
            casos[(v, cj, m)] = [d["elegida"]] + ([d["mejor"]] if d["mejor"] != d["elegida"] else [])
    nuevas = {k: [c for p in partidas for c in nuevas_de(p, k[2], del_20[p][1])] for k, partidas in casos.items()}
    esperado = {f"{k[0]}__{k[1]}__{c['codigo']}.parquet": (k, c) for k, cs in nuevas.items() for c in cs}
    carpeta = RAIZ / VALORES_33["carpeta_predicciones_bordes"]
    archivos = {r.name: r for r in sorted(carpeta.glob("*.parquet"))} if carpeta.exists() else {}
    if solo_a:
        archivos = {n: r for n, r in archivos.items() if r.stem.split("__")[1:2] == ["A"]}
    de_a = sum(k[1] == "A" for k, _ in esperado.values())
    comprobar("En la carpeta están las combinaciones que da la regla de D90 y D92, escrita aquí, y ninguna otra",
              set(archivos) == set(esperado) and esperado,
              f"(faltan {sorted(set(esperado) - set(archivos))[:3]}; sobran {sorted(set(archivos) - set(esperado))[:3]})"
              if set(archivos) != set(esperado) else f"({de_a} de la lista A y {len(esperado) - de_a} de los conjuntos)")

    # 4. tablas, y las medidas de lo anterior
    huella = tuple(sha256(r) for r in SCRIPTS.values()) + tuple(VERSIONES.values())
    comunes = {"version": version["version"], "procesadores": procesadores, "huella": huella}
    tareas = [{**comunes, "clave": (*k, c["codigo"]), "ruta": str(archivos[n]), "variable": k[0], "conjunto": k[1], "nueva": c,
               "firma": firmas[k[:2]]} for n, (k, c) in sorted(esperado.items()) if n in archivos]
    carpetas = {True: RAIZ / VALORES_33["carpeta_predicciones_ajuste"], False: RAIZ / VALORES_33["carpeta_predicciones_conjuntos"]}

    def ruta_anterior(k: tuple, codigo: str) -> Path:
        return carpetas[k[1] == "A"] / (f"{k[0]}__{codigo}.parquet" if k[1] == "A" else f"{k[0]}__{k[1]}__{codigo}.parquet")

    for k in casos:
        for codigo in sorted({antes[k]["elegida"], antes[k]["mejor"]}) if k in antes else []:
            tareas.append({"clave": (*k, codigo), "ruta": str(ruta_anterior(k, codigo)), "variable": k[0], "nueva": None})
    malas = {x: [] for x in ("meta", "firma", "huella", "corte", "procesador", "casos")}
    medidas, viejas = {}, {}
    n_proc = max(1, min(int(numero(procesadores)), len(tareas) or 1))
    print(f"    Revisando {len(tareas)} tablas, {n_proc} a la vez...", flush=True)
    with ProcessPoolExecutor(max_workers=n_proc) as procesos:
        for r, t in zip(procesos.map(revisar_tabla, tareas), tareas):
            if r["error"]:
                errores.append(r["error"])
            if not t["nueva"]:
                if r["medidas"] is not None:
                    viejas[r["clave"]] = r["medidas"]
                continue
            for x in malas:
                malas[x] += [] if r[x] else [r["nombre"]]
            if r["medidas"] is not None:
                medidas[r["clave"]] = r["medidas"]
    hay = bool(archivos)
    comprobar("La información de cada tabla coincide con su nombre: variable, conjunto, modelo, partida, la combinación y sus "
              "valores, con hospital, sin ponderar, semilla, versión de las tablas y número de procesadores (H47)",
              hay and not malas["meta"], algunas(malas["meta"]))
    comprobar("El conjunto de cada tabla es el armado otra vez en esta prueba (la misma firma)", hay and not malas["firma"],
              algunas(malas["firma"]))
    comprobar("Todas las tablas se hicieron con los scripts 26, 27, 25, 21, 20 y 17 de ahora (la misma huella SHA-256) y con "
              f"scikit-learn {VERSIONES['scikit_learn']} y XGBoost {VERSIONES['xgboost']} (D65)", hay and not malas["huella"],
              algunas(malas["huella"]))
    comprobar("En XGBoost, las que solo difieren en el número de árboles salieron de la de más árboles, y donde la partida es "
              "parte del grupo, su corte dio lo que ya estaba guardado", hay and not malas["corte"], algunas(malas["corte"]))
    comprobar("Cada ajuste se hizo con los procesadores que corresponden: uno en XGBoost, sin más tiempo de procesador que de "
              "reloj (D91), uno en el LASSO y los de la 3.2 en el Random Forest", hay and not malas["procesador"],
              algunas(malas["procesador"]))
    comprobar("Cada tabla tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades entre "
              "0 y 1", hay and not malas["casos"], algunas(malas["casos"]))

    # 5. medidas, frente a los CSV
    solo = (lambda f: f["conjunto"] == "A") if solo_a else (lambda f: True)
    try:
        bordes = {(f["variable"], f["conjunto"], f["modelo"], f["codigo"]): f for f in leer_csv(REPORTES / "26_bordes.csv") if solo(f)}
        registro = {(f["variable"], f["conjunto"], f["modelo"], f["codigo"], int(f["pliegue"])): f
                    for f in leer_csv(REPORTES / "26_registro.csv") if solo(f)}
    except Exception as e:
        errores.append(f"al leer los CSV del script: {type(e).__name__}: {e}")
        bordes, registro = {}, {}
    distintas, malas_col = [], []
    for clave, m in medidas.items():
        f, nombre = bordes.get(clave), " ".join(clave)
        if f is None:
            distintas.append(f"{nombre} (no está en 26_bordes.csv)")
            continue
        ok = all(iguales(m[x], numero(f[x]), TOLERANCIA) for x in ["AUPRC", "AUROC", "Brier", "EE", "AUPRC_promedio_vueltas"])
        ok = ok and all(iguales(m[x], numero(f[x]), TOLERANCIA_CALIBRACION) for x in ["intercepto", "pendiente"])
        ok = ok and m["ceros"] == int(f["ceros"]) and m["reingresos_ceros"] == int(f["reingresos_ceros"])
        for i, k in enumerate(PLIEGUES):
            r = registro.get((*clave, k), {})
            ok = (ok and iguales(m["AUPRC_vueltas"][i], numero(f[f"AUPRC_vuelta_{k}"]), TOLERANCIA)
                  and iguales(m["AUPRC_vueltas"][i], numero(r.get("AUPRC")), TOLERANCIA)
                  and iguales(m["AUROC_vueltas"][i], numero(r.get("AUROC")), TOLERANCIA))
            c = esperado[f"{clave[0]}__{clave[1]}__{clave[3]}.parquet"][1]
            if clave[2] == "RF" and (not r or int(r["columnas_por_pregunta"]) != columnas_por_pregunta(
                    c["valores"]["multiplicador_raiz"], int(r["columnas"]))):
                malas_col.append(nombre)
        if not ok:
            distintas.append(nombre)
    comprobar("Las medidas de reportes/26_bordes.csv y 26_registro.csv son las calculadas otra vez desde las predicciones (AUPRC y "
              "AUROC con scikit-learn, juntas y por vuelta; error estándar; Brier; calibración con scipy; casos en 0)",
              medidas and not distintas and set(bordes) == set(medidas), algunas(distintas) or f"({len(medidas)} tablas)")
    con_rf = [k for k in medidas if k[2] == "RF"]
    comprobar("En el Random Forest, las columnas por pregunta son las de la regla: la parte entera de la raíz por el multiplicador",
              con_rf and not malas_col, algunas(malas_col) or f"({len(con_rf)} combinaciones)")

    # 6. decisiones y rangos
    try:
        decisiones = {(f["variable"], f["conjunto"], f["modelo"]): f for f in leer_csv(REPORTES / "26_decisiones.csv") if solo(f)}
        rangos = {(f["variable"], f["conjunto"], f["modelo"], f["perilla"]): f for f in leer_csv(REPORTES / "26_rangos.csv") if solo(f)}
    except Exception as e:
        errores.append(f"al leer las decisiones: {type(e).__name__}: {e}")
        decisiones, rangos = {}, {}
    comprobar("26_decisiones.csv tiene un caso por cada conjunto y modelo que se revisa, con sus partidas",
              casos and set(decisiones) == set(casos) and all(decisiones[k]["partidas"] == "|".join(p) for k, p in casos.items()),
              f"({len(casos)} casos)" if set(decisiones) == set(casos) else
              f"(faltan {sorted(set(casos) - set(decisiones))[:2]}; sobran {sorted(set(decisiones) - set(casos))[:2]})")
    mal_num, mal_dec, pasan = [], [], []
    for k in casos:
        f, d = decisiones.get(k), antes.get(k)
        if f is None or d is None:
            continue
        nombre = " ".join(k)
        try:
            el, me = viejas[(*k, d["elegida"])], viejas[(*k, d["mejor"])]
            vara = el["AUPRC"] + 1.0 * me["EE"]
            ok = (f["elegida"] == d["elegida"] and f["mejor_anterior"] == d["mejor"] and iguales(vara, numero(f["vara"]), TOLERANCIA)
                  and iguales(el["AUPRC"], numero(f["AUPRC_elegida"]), TOLERANCIA)
                  and iguales(me["AUPRC"], numero(f["AUPRC_mejor_anterior"]), TOLERANCIA)
                  and iguales(me["EE"], numero(f["EE_mejor_anterior"]), TOLERANCIA)
                  and int(f["nuevas"]) == int(f["guardadas"]) == len(nuevas[k]))
            if not nuevas[k]:
                texto, pasa = "Ninguna perilla que ampliar", ""
                ok = ok and f["mejor_nueva"] == ""
            else:
                orden = sorted(nuevas[k], key=lambda c: -medidas[(*k, c["codigo"])]["AUPRC"])
                n = medidas[(*k, orden[0]["codigo"])]
                pasa = "SI" if n["AUPRC"] > vara else "NO"
                texto = ("Pasa la vara: al profesor guía antes de cambiar nada" if pasa == "SI"
                         else "No pasa la vara: el rango queda como está")
                gana = sum(a > b for a, b in zip(n["AUPRC_vueltas"], el["AUPRC_vueltas"]))
                ok = (ok and f["mejor_nueva"] == orden[0]["codigo"] and iguales(n["AUPRC"], numero(f["AUPRC_mejor_nueva"]), TOLERANCIA)
                      and iguales(n["AUPRC"] / el["AUPRC"] - 1, numero(f["cambio_frente_a_la_elegida"]), TOLERANCIA)
                      and iguales((n["AUPRC"] - el["AUPRC"]) / me["EE"], numero(f["en_errores_estandar"]), 1e-4)
                      and iguales(n["AUPRC"] / me["AUPRC"] - 1, numero(f["cambio_frente_a_la_mejor"]), TOLERANCIA)
                      and int(f["vueltas_en_que_gana"]) == gana and iguales(n["pendiente"], numero(f["pendiente_mejor_nueva"]), 1e-4)
                      and int(f["ceros_mejor_nueva"]) == n["ceros"]
                      and f["SIGUE_EN_EL_BORDE"] == ("SI" if orden[0]["lejano"] else "NO"))
                pasan += [f"{nombre} ({orden[0]['codigo']})"] if pasa == "SI" else []
            if not ok:
                mal_num.append(nombre)
            if f["decision"] != texto or f["PASA_LA_VARA"] != pasa:
                mal_dec.append(nombre)
        except Exception as e:
            errores.append(f"decisión de {nombre}: {type(e).__name__}: {e}")
            mal_num.append(nombre)
    comprobar("La vara (la AUPRC de la elegida más un error estándar de la mejor anterior), la mejor nueva y sus diferencias "
              "coinciden con las recalculadas aquí desde las predicciones", decisiones and not mal_num, algunas(mal_num))
    comprobar("El resultado de cada caso es el de la regla de D90, escrita aquí", decisiones and not mal_dec,
              algunas(mal_dec) or f"({len(pasan)} pasan la vara: {', '.join(pasan) or 'ninguno'})")
    mal_ran, esperados_r = [], set()
    for k, d in antes.items():
        for p, x in del_20[d["elegida"]][1].items():
            esperados_r.add((*k, p))
            f = rangos.get((*k, p))
            q = posicion(k[2], p, x, c_min)
            lado = "abajo" if q <= 0.05 + 1e-9 else "arriba" if q >= 0.95 - 1e-9 else ""
            if f is None or f["elegida"] != d["elegida"] or f["extremo"] != lado or abs(q - numero(f["posicion"])) > 6e-5:
                mal_ran.append(" ".join((*k, p)))
    comprobar("26_rangos.csv dice dónde cae cada elegida en el rango de cada perilla y si quedó en un extremo",
              rangos and not mal_ran and set(rangos) == esperados_r, algunas(mal_ran) or f"({len(esperados_r)} filas)")

    # 7. repetición, con los modelos de esta prueba
    if sin_repetir:
        return
    try:
        ctx = cargar_matrices()
    except Exception as e:
        errores.append(f"al cargar las matrices: {type(e).__name__}: {e}")
        ctx = {}
    v, partida, nueva = REPETICION_A["RF"]
    valores = {c["codigo"]: c["valores"] for cs in nuevas.values() for c in cs}
    repetir(ctx, "RF, lista A", v, "A", "RF", [
        (partida, del_20[partida][1], ruta_anterior((v, "A", "RF"), partida),
         "la partida, entrenada otra vez aquí en la vuelta 1 con las respuestas de validación desordenadas, da lo que guardó el script 20"),
        (nueva, valores[nueva], carpeta / f"{v}__A__{nueva}.parquet",
         "la combinación nueva, entrenada otra vez aquí de la misma manera, da lo que guardó el script 26")])
    v, partida, nueva = REPETICION_A["XGB"]
    repetir(ctx, "XGB, lista A", v, "A", "XGB", [
        (nueva, valores[nueva], carpeta / f"{v}__A__{nueva}.parquet",
         "la combinación nueva, entrenada aquí aparte, sola y con sus propios árboles, da lo que el script 26 leyó de una con más "
         "árboles")])
    if solo_a:
        return
    for m in MODELOS:
        # de los conjuntos, la variable más chica; en XGBoost, si se puede, una que el 26 leyó de otra con más árboles
        opciones = [(k, c) for k, cs in nuevas.items() if k[1] != "A" and k[2] == m for c in cs]
        if not opciones:
            print(f"    {m}: ningún conjunto tiene combinaciones nuevas de este modelo.", flush=True)
            continue
        k, c = min(opciones, key=lambda z: (z[1]["entrenada_con"] == z[1]["codigo"], z[0][0] != "REING_7D_CDM", z[0], z[1]["codigo"]))
        repetir(ctx, f"{m}, un conjunto", k[0], k[1], m, [
            (c["codigo"], c["valores"], carpeta / f"{k[0]}__{k[1]}__{c['codigo']}.parquet",
             "una combinación nueva, entrenada otra vez aquí en la vuelta 1 con las respuestas de validación desordenadas, da lo que "
             "guardó el script 26")])


def main() -> None:
    p = argparse.ArgumentParser(description="Prueba independiente del script 26 (D90 y D92).")
    p.add_argument("--etapa", choices=["A"], help="A: revisa solo la lista A (antes de la etapa conjuntos)")
    p.add_argument("--sin-repetir", action="store_true", help="no vuelve a entrenar: una revisión rápida, sin la parte 7")
    args = p.parse_args()
    solo_a, sin_repetir = args.etapa == "A", args.sin_repetir
    salida = REPORTES / f"pruebas_bordes{'_A' if solo_a else ''}{'_sin_repetir' if sin_repetir else ''}.md"
    inicio = time.time()
    try:
        principal(solo_a, sin_repetir)
    except Exception as e:
        errores.append(f"{type(e).__name__}: {e}")
    comprobar("La prueba corrió entera, sin errores", not errores, f"({'; '.join(errores)})" if errores else "")
    todo_bien = all(ok for _, ok in resultados)
    print(f"\nRESULTADO: {'todas las comprobaciones se cumplen' if todo_bien else 'HAY FALLAS'} ({time.time() - inicio:.0f} s)")
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text("\n\n".join([
        "# Prueba independiente de la revisión de los bordes (script 26)",
        f"Generado por `{ACTIVIDAD.name}/pruebas/verificar_26_bordes.py` el {date.today():%d-%m-%Y}, para "
        f"{'la lista A' if solo_a else 'la lista A y los conjuntos del script 25'}. Revisa por otro camino lo que dejó el script 26: "
        "rehace la regla de los bordes, las combinaciones nuevas, las medidas, la vara y las decisiones sin las funciones del "
        "script" + (". **Revisión rápida: sin volver a entrenar (falta la parte 7).**" if sin_repetir else
                    ", y vuelve a entrenar una vuelta con modelos armados aquí y las respuestas de validación desordenadas."),
        f"**Resultado: {'todas las comprobaciones se cumplen' if todo_bien else 'HAY FALLAS'}** ({len(resultados)} "
        f"comprobaciones, {sum(not ok for _, ok in resultados)} fallas, {time.time() - inicio:.0f} s).",
        "\n".join(f"- {texto}: **{'sí' if ok else 'NO'}**." for texto, ok in resultados),
    ]) + "\n", encoding="utf-8", newline="\n")
    print(f"Reporte guardado en {salida}")
    sys.exit(0 if todo_bien else 1)


if __name__ == "__main__":
    main()
