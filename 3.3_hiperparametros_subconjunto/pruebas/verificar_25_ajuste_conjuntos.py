"""Prueba independiente del ajuste de cada conjunto de la actividad 3.3 (script 25).

Revisa por otro camino lo que dejó el script 25. Los conjuntos, las medidas, las elecciones, los tramos y los veredictos se
rehacen aquí con numpy, pandas, pyarrow, scipy y scikit-learn, sin las funciones del script. Para volver a entrenar, del
script se usan solo las matrices sin tramos (las funciones de los scripts 17, 20 y 21, que sus pruebas ya revisaron); los
tramos y los modelos se arman aquí.

  1. Versión y parámetros. Las tablas para los modelos son la versión registrada, y los parámetros del 25 y los fijos de
     la 3.2 coinciden con una segunda transcripción escrita en este programa (D61, D62, D64, D71 y D87).
  2. Combinaciones. Las elegidas del script 20 son las que marcó ELEGIDA, y cada tabla del 25 usa una combinación de
     reportes/20_combinaciones.csv, con su código y sus valores.
  3. Conjuntos. El K10 y el núcleo, desde la tabla del script 24; las cinco de la hipótesis, de la transcripción; la sin
     filtro y las más frecuentes, desde las tablas de los scripts 14 y 19. Sus firmas, calculadas aquí, deben ser las de
     cada tabla; el núcleo igual al K10 no se entrena.
  4. Tablas de predicciones. Están todas las de los conjuntos y modelos revisados, y ninguna más. Cada una tiene la
     información que dice su nombre, el número de procesadores de la 3.2 (H47), los scripts 25, 21, 20 y 17 de ahora (la
     misma huella SHA-256) y las versiones de D65, y exactamente los casos con dato en su variable, con su pliegue.
  5. Medidas. Se calculan otra vez desde las predicciones: deben ser las de reportes/25_ajuste.csv y 25_registro.csv. Con las
     penalizaciones más fuertes el LASSO usa ninguna o casi ninguna variable y el script puede dejar la pendiente en blanco (su
     método no llega a la solución). Como en la prueba del script 20, eso se acepta solo en el LASSO y solo si la combinación
     queda fuera del límite de D71, calculado aquí: ahí no puede ser la elegida.
  6. Elección. La regla de D71 a D73, escrita aquí, elige en cada conjunto y modelo la misma combinación que el script.
  7. Reproducción. Con la combinación elegida por el script 20, el K10, el núcleo, la sin filtro y las más frecuentes dan las
     predicciones del script 21: el 25 arma y entrena igual que el 21.
  8. Repetición. La vuelta 1 de un conjunto con tramos (con los tramos rehechos aquí desde la tabla de casos) en el LASSO, y
     de las cinco de la hipótesis en XGBoost y el Random Forest, entrenada otra vez con un modelo armado aquí y las
     respuestas de validación desordenadas, uno tras otro, da las probabilidades guardadas.
  9. Métricas y veredictos. Hay una tabla de métricas por cada modelo completo y cada elegida; las del completo son las del
     script 22; cada comparación de reportes/25_comparaciones.csv se rehace aquí desde las tablas de métricas, con las reglas
     de D64, D75 y D79 escritas aquí.

Solo lee. Deja reportes/pruebas_ajuste_conjuntos.md, o con los conjuntos y modelos revisados en el nombre si se piden solo
algunos. Si una parte se corta por un error, sus comprobaciones quedan como no cumplidas y el error se informa.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65), después del script 25:
    python 3.3_hiperparametros_subconjunto/pruebas/verificar_25_ajuste_conjuntos.py
    python 3.3_hiperparametros_subconjunto/pruebas/verificar_25_ajuste_conjuntos.py --conjuntos K10,NUCLEO,HIPOTESIS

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
import scipy.sparse as sp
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
SCRIPT_25 = ACTIVIDAD / "scripts" / "25_ajuste_conjuntos.py"
SCRIPT_21 = ACTIVIDAD / "scripts" / "21_entrenamiento.py"
SCRIPT_20 = ACTIVIDAD / "scripts" / "20_ajuste.py"
SCRIPT_17 = RAIZ / "3.2_entrenamiento_modelos" / "scripts" / "17_entrenar_modelos.py"
CSV_COMBINACIONES = ACTIVIDAD / "reportes" / "20_combinaciones.csv"
CSV_AJUSTE_20 = ACTIVIDAD / "reportes" / "20_ajuste.csv"
CSV_AJUSTE = ACTIVIDAD / "reportes" / "25_ajuste.csv"
CSV_REGISTRO = ACTIVIDAD / "reportes" / "25_registro.csv"
CSV_COMPARACIONES = ACTIVIDAD / "reportes" / "25_comparaciones.csv"

# Segunda transcripción (no se lee de los archivos del script)
VARIABLES = ["REING_7D", "REING_7D_CDM", "REING_30D", "REING_30D_CDM"]
MODELOS = ["LR", "XGB", "RF"]
SEMILLA = 2026
PLIEGUES = [1, 2, 3, 4, 5]
P_MIN = 0.0001  # D67
CONJUNTOS = ["K10", "NUCLEO", "HIPOTESIS", "A_TRAMOS", "K10_TRAMOS", "NUCLEO_TRAMOS", "HIPOTESIS_TRAMOS", "SIN_FILTRO",
             "FRECUENTES"]
HIPOTESIS = ["HOSP_PREVIAS", "INDICE_COMORBILIDAD", "ESTADIA", "CDM", "EDAD"]
TRAMOS = 10
NUMERICAS = ["ESTADIA", "PESO_GRD", "HOSP_PREVIAS", "HOSP_PREVIAS_NO_PLANIF", "CMA_PREVIAS", "SESIONES_PREVIAS", "EDAD",
             "INDICE_COMORBILIDAD", "DIAS_ULTIMA_HOSP", "N_DIAGNOSTICOS", "N_PROCEDIMIENTOS", "SEVERIDAD", "RIESGO_MORTALIDAD"]
VALORES_33 = {"lista_comparada": "A", "lista_elegida": "A", "carpeta_insumos": "data/processed/insumos_3.3",
              "carpeta_predicciones_ajuste": "data/processed/predicciones_3.3/ajuste",
              "carpeta_predicciones_listas": "data/processed/predicciones_3.3/listas",
              "carpeta_predicciones_subconjuntos": "data/processed/predicciones_3.3/subconjuntos",
              "carpeta_subconjuntos": "data/processed/subconjuntos_3.3", "carpeta_metricas_33": "data/processed/metricas_3.3",
              "ajuste_errores_estandar": "1", "conjuntos_25": "|".join(CONJUNTOS), "candidatas_hipotesis": "|".join(HIPOTESIS),
              "tramos_numericas": str(TRAMOS), "carpeta_predicciones_conjuntos": "data/processed/predicciones_3.3/conjuntos"}
VALORES_32 = {"lr_l1_ratio": "1", "lr_solver": "liblinear", "lr_intercept_scaling": "100", "lr_max_iter": "1000",
              "lr_tol": "0,0001", "rf_n_estimators": "100", "rf_max_features": "sqrt", "rf_min_samples_split": "10",
              "xgb_tree_method": "hist", "xgb_device": "cpu", "ponderar_LR": "NO", "ponderar_RF": "NO", "ponderar_XGB": "NO",
              "ensayo_resuelto": "SI", "probabilidad_minima_logit": "0,0001", "sorteos": "1000", "confianza": "95",
              "margen_auroc": "0,02", "margen_auprc": "0,1",
              "columnas_logaritmo": "ESTADIA|PESO_GRD|HOSP_PREVIAS|HOSP_PREVIAS_NO_PLANIF|CMA_PREVIAS|SESIONES_PREVIAS",
              "columnas_numericas": "EDAD|INDICE_COMORBILIDAD|DIAS_ULTIMA_HOSP|N_DIAGNOSTICOS|N_PROCEDIMIENTOS|SEVERIDAD|RIESGO_MORTALIDAD"}
VALORES_23 = {"semilla": "2026", "pliegues_validacion_cruzada": "5"}
MARGEN_AUROC, MARGEN_AUPRC = 0.02, 0.10
VERSIONES = {"scikit_learn": "1.9.0", "xgboost": "3.3.0"}  # las de la propuesta y de D65
VARIABLE_REPETICION = "REING_7D_CDM"  # la más chica
TOLERANCIA = 1e-6
TOLERANCIA_CALIBRACION = 1e-4
TOLERANCIA_PREDICCION = 1e-12  # H37: el Random Forest suma los votos en el orden en que terminan los árboles
TOL_CSV = 6e-7                 # los CSV de comparaciones traen 6 decimales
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
    """La firma, como la guarda el script, calculada aquí: SHA-256 de los textos unidos por saltos de línea."""
    return hashlib.sha256("\n".join(textos).encode("utf-8")).hexdigest()[:16]


def modelos_de(conjunto: str) -> list[str]:
    return ["LR"] if conjunto.endswith("_TRAMOS") else MODELOS


# ------------------------------------------------------------------ 5. medidas, otra vez (como en las pruebas del 20 y el 21)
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


def medir(y: np.ndarray, p: np.ndarray, pliegue: np.ndarray) -> dict:
    ap_v = [average_precision_score(y[pliegue == k], p[pliegue == k]) for k in PLIEGUES]
    auc_v = [roc_auc_score(y[pliegue == k], p[pliegue == k]) for k in PLIEGUES]
    intercepto, pendiente = calibracion(y, p)
    return {"AUPRC": average_precision_score(y, p), "AUROC": roc_auc_score(y, p), "AUPRC_vueltas": ap_v,
            "AUROC_vueltas": auc_v, "AUPRC_promedio_vueltas": statistics.mean(ap_v),
            "EE": statistics.stdev(ap_v) / math.sqrt(len(ap_v)), "Brier": float(np.mean((p - y) ** 2)),
            "intercepto": intercepto, "pendiente": pendiente, "ceros": int((p == 0).sum()),
            "reingresos_ceros": int(y[p == 0].sum())}


def limite_aqui(filas: list[dict]) -> float:
    """D71, escrita aquí: el límite es la mejor AUPRC menos un error estándar de la mejor."""
    mejor = max(filas, key=lambda f: f["AUPRC"])
    return mejor["AUPRC"] - 1.0 * mejor["EE"]


def elegir_aqui(filas: list[dict], modelo: str, c_de: dict) -> str:
    """D71 a D73, escritas aquí: entre las que quedan dentro del límite, el LASSO elige el C más chico; los árboles, la de
    pendiente más cercana a 1 (y entre esas, la de mayor AUPRC)."""
    mejor = max(filas, key=lambda f: f["AUPRC"])
    limite = limite_aqui(filas)
    dentro = [f for f in filas if f["AUPRC"] >= limite]
    if modelo == "LR":
        return min(dentro, key=lambda f: c_de[f["codigo"]])["codigo"]
    con = [f for f in dentro if not math.isnan(f["pendiente"])]
    return min(con, key=lambda f: (abs(f["pendiente"] - 1), -f["AUPRC"]))["codigo"] if con else mejor["codigo"]


# ------------------------------------------------------------------ 4 y 5, una tabla en su proceso
CASOS_PROCESO = {}


def revisar_tabla(tarea: dict) -> dict:
    """Una tabla de predicciones, en su proceso: su información, sus casos y sus medidas recalculadas aquí."""
    v = tarea["variable"]
    if "casos" not in CASOS_PROCESO:
        CASOS_PROCESO["casos"] = pd.read_parquet(CASOS, columns=["ID_EGRESO", "PLIEGUE"] + VARIABLES)
    casos = CASOS_PROCESO["casos"]
    ruta = Path(tarea["ruta"])
    salida = {"nombre": ruta.name, "meta": False, "firma": False, "huella": False, "casos": False, "medidas": None, "error": ""}
    try:
        meta = leer_meta(ruta)
        salida["meta"] = (meta.get("etapa") == "conjuntos" and meta.get("variable") == v and meta.get("conjunto") == tarea["conjunto"]
                          and meta.get("modelo") == tarea["modelo"] and meta.get("codigo") == tarea["codigo"]
                          and json.loads(meta.get("valores", "null")) == tarea["valores"] and meta.get("hospital") == "CON"
                          and meta.get("ponderacion") == "NO" and meta.get("semilla") == str(SEMILLA)
                          and meta.get("version_tablas") == tarea["version"]
                          and meta.get("forma") == ("TRAMOS" if tarea["conjunto"].endswith("_TRAMOS") else "LINEAL")
                          and numero(meta.get("procesadores")) == numero(tarea["procesadores"]))  # H47
        salida["firma"] = meta.get("firma") == tarea["firma"]
        salida["huella"] = (meta.get("script_25"), meta.get("script_21"), meta.get("script_20"), meta.get("script_17"),
                            *(meta.get(k) for k in VERSIONES)) == tuple(tarea["huella"])
        pred = pd.read_parquet(ruta)
        con = casos[casos[v].notna()]
        unidos = con.merge(pred, on="ID_EGRESO", how="inner", suffixes=("", "_pred"))
        p = unidos["PROBABILIDAD"].to_numpy(np.float64)
        salida["casos"] = (len(pred) == len(con) == len(unidos) and not pred["ID_EGRESO"].duplicated().any()
                           and bool((unidos["PLIEGUE"].astype(int) == unidos["PLIEGUE_pred"].astype(int)).all())
                           and bool(np.isfinite(p).all() and (p >= 0).all() and (p <= 1).all()))
        if salida["casos"]:
            salida["medidas"] = medir(unidos[v].to_numpy(np.float64), p, unidos["PLIEGUE"].to_numpy())
    except Exception as e:
        salida["error"] = f"{ruta.name}: {type(e).__name__}: {e}"
    return salida


def predicciones(ruta: Path) -> pd.Series:
    return pd.read_parquet(ruta).set_index("ID_EGRESO")["PROBABILIDAD"]


# ------------------------------------------------------------------ 3. conjuntos, otra vez
def valores_del_20() -> dict[str, dict]:
    enteros = {"min_samples_leaf", "multiplicador_raiz", "n_estimators", "max_depth"}
    perillas = {"LR": ["C"], "RF": ["min_samples_leaf", "multiplicador_raiz", "max_samples"],
                "XGB": ["n_estimators", "learning_rate", "max_depth", "min_child_weight", "subsample", "colsample_bytree"]}
    salida = {}
    for f in leer_csv(CSV_COMBINACIONES):
        salida[f["codigo"]] = (f["modelo"], {p: None if f[p] == "TODOS" else int(f[p]) if p in enteros else numero(f[p])
                                             for p in perillas[f["modelo"]]})
    return salida


def conjuntos_otra_vez(insumos: Path, tabla_24: Path) -> dict:
    """(variable, conjunto) → {"firma", "candidatas", "igual_a"}, armado desde las tablas."""
    l14 = pd.read_parquet(LISTAS)
    l14["T"] = l14["BLOQUE"] + "|" + l14["NIVEL"] + "|" + l14["CODIGO"]
    l19 = pd.read_parquet(insumos / "listas_referencia.parquet")
    l19["T"] = l19["BLOQUE"] + "|" + l19["NIVEL"] + "|" + l19["CODIGO"]
    t24 = pd.read_parquet(tabla_24)
    salida = {}
    for v in VARIABLES:
        a = [sorted(l14[(l14["VARIABLE"] == v) & (l14["LISTA"] == "A") & (l14["PLIEGUE"] == k)]["T"]) for k in PLIEGUES]
        sf = sorted(l14[(l14["VARIABLE"] == v) & (l14["LISTA"] == "SIN_FILTRO") & (l14["PLIEGUE"] == 0)]["T"])
        fr = [sorted(l19[(l19["VARIABLE"] == v) & (l19["LISTA"] == "FRECUENTES") & (l19["PLIEGUE"] == k)]["T"]) for k in PLIEGUES]
        bases = {"A": (firma([f"{k}:" + ",".join(x) for k, x in zip(PLIEGUES, a)]), None),
                 "SIN_FILTRO": (firma([f"{k}:" + ",".join(sf) for k in PLIEGUES]), None),
                 "FRECUENTES": (firma([f"{k}:" + ",".join(x) for k, x in zip(PLIEGUES, fr)]), None),
                 "HIPOTESIS": (firma(sorted(HIPOTESIS)), sorted(HIPOTESIS))}
        for s in ("K10", "NUCLEO"):
            g = t24[(t24["VARIABLE"] == v) & (t24["SUBCONJUNTO"] == s)]
            if len(g):
                nombres = sorted(dict.fromkeys(g["CANDIDATA"].astype(str)))
                bases[s] = (firma(nombres), nombres)
        for cj in CONJUNTOS:
            base = cj.removesuffix("_TRAMOS")
            if base not in bases:
                continue
            f, cand = bases[base]
            igual = base == "NUCLEO" and "K10" in bases and bases["K10"][1] == cand
            salida[(v, cj)] = {"firma": firma([f, f"tramos={TRAMOS}"]) if cj.endswith("_TRAMOS") else f, "candidatas": cand,
                               "igual_a": ("K10" + cj[len("NUCLEO"):]) if igual else None}
    return salida


# ------------------------------------------------------------------ 8. tramos y modelos, armados aquí
def cortes_aqui(x: np.ndarray, n: int) -> np.ndarray:
    """D87, escrita aquí: los valores en las posiciones ceil(N·q) − 1 de los valores ordenados (q = 1/n … (n − 1)/n, la
    inversa de la distribución empírica), sin repetir y sin el máximo."""
    orden = np.sort(x)
    pos = [min(len(orden) - 1, max(0, math.ceil(len(orden) * q) - 1)) for q in [i / n for i in range(1, n)]]
    c = sorted(set(float(orden[p]) for p in pos))
    return np.array([v for v in c if v < orden[-1]])


def tramos_aqui(crudos_ent: np.ndarray, crudos_val: np.ndarray) -> tuple[sp.csr_matrix, sp.csr_matrix, int]:
    """Los tramos de una numérica con pandas: (−∞, c0], (c0, c1], …, (c_último, ∞), una columna por tramo, divididas por su
    desviación típica en el entrenamiento (D60)."""
    c = cortes_aqui(crudos_ent, TRAMOS)
    bordes = [-np.inf, *c, np.inf]
    te = pd.cut(crudos_ent, bins=bordes, right=True, labels=False).astype(int)
    tv = pd.cut(crudos_val, bins=bordes, right=True, labels=False).astype(int)
    k = len(c) + 1
    p = np.bincount(te, minlength=k) / len(te)
    escala = 1.0 / np.where(np.sqrt(p * (1 - p)) == 0, 1.0, np.sqrt(p * (1 - p)))
    Be = sp.csr_matrix((escala[te], (np.arange(len(te)), te)), shape=(len(te), k))
    Bv = sp.csr_matrix((escala[tv], (np.arange(len(tv)), tv)), shape=(len(tv), k))
    return Be, Bv, k


def modelo_propio(modelo: str, valores: dict, columnas: int, procesadores: int):
    """Los valores fijos de la 3.2 (D62 y H36, sin ponderar), escritos aquí, más los de la combinación."""
    if modelo == "LR":
        return LogisticRegression(C=valores["C"], l1_ratio=1.0, solver="liblinear", intercept_scaling=100.0,
                                  max_iter=1000, tol=0.0001, random_state=SEMILLA)
    if modelo == "RF":
        return RandomForestClassifier(n_estimators=100, min_samples_split=10, random_state=SEMILLA, n_jobs=procesadores,
                                      min_samples_leaf=valores["min_samples_leaf"], max_samples=valores["max_samples"],
                                      max_features=min(columnas, valores["multiplicador_raiz"] * math.isqrt(columnas)))
    return xgboost.XGBClassifier(tree_method="hist", device="cpu", objective="binary:logistic", random_state=SEMILLA,
                                 n_jobs=procesadores, **valores)


def cargar_script():
    spec = importlib.util.spec_from_file_location("script_21", SCRIPT_21)
    m21 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m21)
    s20, s17, s18 = m21.cargar_scripts()
    par = m21.cargar_parametros(s20, s17, s18)
    col = s17.cargar_predictoras(par)
    datos = s17.cargar_datos(par, col)
    m21.agregar_listas_referencia(par, datos)
    subs = m21.cargar_subconjuntos(par, datos) if (RAIZ / VALORES_33["carpeta_subconjuntos"] / "subconjuntos.parquet").exists() else {}
    for v in VARIABLES:  # las cinco de la hipótesis: un subconjunto sin códigos, como lo arma el 25
        datos["lista_de"][(v, "SUB_HIPOTESIS", 0)] = np.array([], dtype=np.int64)
    return m21, s20, s17, par, col, datos, subs


def vuelta_1(ctx, variable, conjunto, modelo, valores, desordenar):
    """La vuelta 1: la matriz sin tramos, del script; los tramos y el modelo, de esta prueba (uno tras otro)."""
    m21, s20, s17, par, col, datos, subs = ctx
    vd = s17.preparar_variable(datos, variable)
    cambiadas = 0
    if desordenar:
        y = vd["y"].copy()
        filas = np.flatnonzero(vd["pliegue"] == 1)
        nuevas = np.random.default_rng(SEMILLA).permutation(y[filas])
        cambiadas = int((nuevas != y[filas]).sum())
        y[filas] = nuevas
        vd = {**vd, "y": y}
    base = conjunto.removesuffix("_TRAMOS")
    lista = {"A": "A", "SIN_FILTRO": "SIN_FILTRO", "FRECUENTES": "FRECUENTES"}.get(base, "SUB_" + base)
    vueltas, _ = s20.preparar_vueltas(vd, datos, col, {**par, "lista_ajuste": lista}, s17, modelo == "LR", [1])
    vt = vueltas[0]
    if base in ("K10", "NUCLEO", "HIPOTESIS"):
        quedan = set(HIPOTESIS) if base == "HIPOTESIS" else set(subs[(variable, base)]["variables"])
        usar = np.array([c in quedan or str(c).startswith("codigo ") for c in vt["candidata"]], dtype=bool)
        vt = {**vt, "X_ent": vt["X_ent"][:, usar], "X_val": vt["X_val"][:, usar], "candidata": vt["candidata"][usar]}
    X_ent, X_val = vt["X_ent"], vt["X_val"]
    if conjunto.endswith("_TRAMOS"):
        casos = pd.read_parquet(CASOS, columns=["ID_EGRESO"] + NUMERICAS).set_index("ID_EGRESO")
        crudos = casos.loc[vd["id_egreso"]]
        entren = np.flatnonzero(vd["pliegue"] != 1)
        numericas = [c for c in NUMERICAS if c in set(vt["candidata"])]
        be, bv = [], []
        for c in numericas:
            x = crudos[c].to_numpy(dtype=np.float64)
            x = np.where(np.isnan(x), np.nanmedian(x[entren]), x)
            e, w, _ = tramos_aqui(x[entren], x[vt["valid_idx"]])
            be.append(e)
            bv.append(w)
        resto = np.array([c not in numericas for c in vt["candidata"]], dtype=bool)
        X_ent = sp.hstack(be + [X_ent[:, resto]], format="csr")
        X_val = sp.hstack(bv + [X_val[:, resto]], format="csr")
    X_ent.sum_duplicates()
    m = modelo_propio(modelo, valores, X_ent.shape[1], par["procesadores"])
    m.fit(X_ent, vt["y_ent"])
    pr = m.predict_proba(X_val)[:, 1].astype(np.float64)
    return pd.Series(pr, index=vd["id_egreso"][vt["valid_idx"]]), cambiadas


# ------------------------------------------------------------------ 9. reglas de las comparaciones, escritas aquí
def cuantiles(x) -> tuple[float, float]:
    q = pd.Series(x).quantile([0.025, 0.975])
    return float(q.iloc[0]), float(q.iloc[1])


def regla_d64(prc: tuple, roc: tuple) -> str:
    if prc[1] > MARGEN_AUPRC or roc[1] > MARGEN_AUROC:
        return "Pierde"
    return "No pierde" if prc[2] <= MARGEN_AUPRC and roc[2] <= MARGEN_AUROC else "No se puede afirmar"


def lectura(prc: tuple, sobre: str, bajo: str) -> str:
    return sobre if prc[1] > 0 else bajo if prc[2] < 0 else "no se distinguen"


def caida(chica, grande) -> dict:
    (c, mc), (g, mg) = chica, grande
    prc, roc = (g["AUPRC"] - c["AUPRC"]) / g["AUPRC"], g["AUROC"] - c["AUROC"]
    vc, vg = json.loads(mc["por_vuelta"]), json.loads(mg["por_vuelta"])
    ks = sorted(vg, key=int)
    return {"prc": (float(prc.iloc[0]), *cuantiles(prc.iloc[1:])), "roc": (float(roc.iloc[0]), *cuantiles(roc.iloc[1:])),
            "v_prc": [(vg[k][0] - vc[k][0]) / vg[k][0] for k in ks], "v_roc": [vg[k][1] - vc[k][1] for k in ks],
            "casos": mc["casos"] == mg["casos"]}


def mejora(nueva, vieja) -> dict:
    (n, mn), (v, mv) = nueva, vieja
    prc, roc = n["AUPRC"] / v["AUPRC"] - 1, n["AUROC"] - v["AUROC"]
    vn, vv = json.loads(mn["por_vuelta"]), json.loads(mv["por_vuelta"])
    ks = sorted(vv, key=int)
    return {"prc": (float(prc.iloc[0]), *cuantiles(prc.iloc[1:])), "roc": (float(roc.iloc[0]), *cuantiles(roc.iloc[1:])),
            "v_prc": [vn[k][0] / vv[k][0] - 1 for k in ks], "v_roc": [vn[k][1] - vv[k][1] for k in ks],
            "casos": mn["casos"] == mv["casos"]}


def principal(modelos: list[str], conjuntos_pedidos: list[str]) -> None:
    version = leer_csv(REGISTRO_TABLAS)[-1]
    comprobar("Las tablas para los modelos son la versión registrada",
              sha256(CASOS) == version["sha256_casos"] and sha256(CODIGOS) == version["sha256_codigos"]
              and sha256(LISTAS) == version["sha256_listas_codigos"], f"(versión {version['version']})")
    distintos, procesadores, leidos_33 = {}, None, {}
    for ruta, valores in [(PARAMETROS, VALORES_33), (PARAMETROS_32, VALORES_32), (PARAMETROS_23, VALORES_23)]:
        leidos = {f["parametro"]: f["valor"].strip() for f in leer_csv(ruta)}
        distintos.update({k: leidos.get(k) for k, v in valores.items() if leidos.get(k) != v})
        if ruta == PARAMETROS_32:
            procesadores = leidos.get("procesadores")  # H47: no se transcribe; cada tabla debe tener el de ahora
        if ruta == PARAMETROS:
            leidos_33 = leidos
    comprobar("Los parámetros del script 25 y los fijos de la 3.2 coinciden con la segunda transcripción", not distintos,
              f"(distintos: {distintos})" if distintos else "")

    # 2. combinaciones y elegidas del 20
    del20 = valores_del_20()
    marcadas = {(f["variable"], f["modelo"]): f["codigo"] for f in leer_csv(CSV_AJUSTE_20) if f["ELEGIDA"] == "SI"}
    elegidas_20 = {}
    for v in VARIABLES:
        for mo in MODELOS:
            codigo = leidos_33.get(f"elegida_{v}_{mo}")
            if codigo is not None and marcadas.get((v, mo)) == codigo and codigo in del20:
                elegidas_20[(v, mo)] = codigo
    comprobar("Cada elegida de los parámetros es la que el script 20 marcó ELEGIDA, con sus valores de 20_combinaciones.csv",
              len(elegidas_20) == len(VARIABLES) * len(MODELOS), f"({len(elegidas_20)} de 12)")
    codigos_de = {mo: [k for k, (m_, _) in del20.items() if m_ == mo] for mo in MODELOS}
    c_de = {k: v["C"] for k, (m_, v) in del20.items() if m_ == "LR"}

    # 3. conjuntos
    insumos = RAIZ / VALORES_33["carpeta_insumos"]
    conj = conjuntos_otra_vez(insumos, RAIZ / VALORES_33["carpeta_subconjuntos"] / "subconjuntos.parquet")
    faltan_conj = [f"{v} {cj}" for v in VARIABLES for cj in conjuntos_pedidos if (v, cj) not in conj]
    comprobar("Cada conjunto se arma desde las tablas de los scripts 14, 19 y 24 (y las cinco de la hipótesis, de la "
              "transcripción)", not faltan_conj, f"(faltan: {faltan_conj[:5]})" if faltan_conj else "")
    cand = pd.read_parquet(insumos / "candidatas.parquet")
    cand = cand[cand["HOSPITAL"] == "CON"]
    malas = [v for v in VARIABLES if not set(HIPOTESIS) <= set(cand[(cand["VARIABLE"] == v) & (cand["TIPO"] == "VARIABLE")]["CANDIDATA"])]
    comprobar("Las cinco de la hipótesis son variables candidatas en las cuatro definiciones", not malas, algunas(malas))
    esperado = {}
    for (v, cj), d in conj.items():
        if cj not in conjuntos_pedidos or d["igual_a"]:
            continue
        for mo in modelos_de(cj):
            if mo in modelos:
                for codigo in codigos_de[mo]:
                    esperado[f"{v}__{cj}__{codigo}.parquet"] = (v, cj, mo, codigo, d["firma"])
    iguales_k10 = [f"{v} {cj}" for (v, cj), d in conj.items() if d["igual_a"]]
    print(f"    Conjuntos iguales al K10 (no se entrenan): {', '.join(iguales_k10) or 'ninguno'}", flush=True)

    # 4. tablas de predicciones
    carpeta = RAIZ / VALORES_33["carpeta_predicciones_conjuntos"]
    archivos = {r.name: r for r in sorted(carpeta.glob("*.parquet"))} if carpeta.exists() else {}
    revisadas = {n: r for n, r in archivos.items() if len(r.stem.split("__")) == 3 and r.stem.split("__")[1] in conjuntos_pedidos
                 and r.stem.split("__")[2][:-2] in modelos}
    comprobar("Están las tablas de todas las combinaciones de los conjuntos y modelos revisados, y ninguna otra",
              set(revisadas) == set(esperado) and esperado,
              f"(faltan {sorted(set(esperado) - set(revisadas))[:3]}; sobran {sorted(set(revisadas) - set(esperado))[:3]})"
              if set(revisadas) != set(esperado) else f"({len(esperado)} tablas)")
    huella = (sha256(SCRIPT_25), sha256(SCRIPT_21), sha256(SCRIPT_20), sha256(SCRIPT_17), *VERSIONES.values())
    tareas = [{"ruta": str(revisadas[n]), "variable": v, "conjunto": cj, "modelo": mo, "codigo": codigo, "firma": la_firma,
               "valores": del20[codigo][1], "version": version["version"], "procesadores": procesadores, "huella": huella}
              for n, (v, cj, mo, codigo, la_firma) in sorted(esperado.items()) if n in revisadas]
    medidas, malas_meta, malas_firma, malas_huella, malas_casos = {}, [], [], [], []
    n_proc = max(1, min(int(numero(procesadores)), len(tareas) or 1))
    print(f"    Revisando {len(tareas)} tablas, {n_proc} a la vez...", flush=True)
    with ProcessPoolExecutor(max_workers=n_proc) as procesos:
        for r, t_ in zip(procesos.map(revisar_tabla, tareas, chunksize=4), tareas):
            nombre = r["nombre"]
            malas_meta += [] if r["meta"] else [nombre]
            malas_firma += [] if r["firma"] else [nombre]
            malas_huella += [] if r["huella"] else [nombre]
            malas_casos += [] if r["casos"] else [nombre]
            if r["error"]:
                errores.append(r["error"])
            if r["medidas"] is not None:
                medidas[(t_["variable"], t_["conjunto"], t_["codigo"])] = {**r["medidas"], "modelo": t_["modelo"],
                                                                           "codigo": t_["codigo"]}
    comprobar("La información de cada tabla coincide con su nombre: variable, conjunto, forma, modelo, la combinación y sus "
              "valores, con hospital, sin ponderar, semilla, versión de las tablas y número de procesadores (H47)",
              revisadas and not malas_meta, algunas(malas_meta))
    comprobar("El conjunto de cada tabla es el armado otra vez en esta prueba (la misma firma)", revisadas and not malas_firma,
              algunas(malas_firma))
    comprobar("Todas las tablas se hicieron con los scripts 25, 21, 20 y 17 de ahora (la misma huella SHA-256) y con "
              f"scikit-learn {VERSIONES['scikit_learn']} y XGBoost {VERSIONES['xgboost']} (D65)", revisadas and not malas_huella,
              algunas(malas_huella))
    comprobar("Cada tabla tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades "
              "entre 0 y 1", revisadas and not malas_casos, algunas(malas_casos))

    # 5. medidas, frente a los CSV
    try:
        aj = {(f["variable"], f["conjunto"], f["codigo"]): f for f in leer_csv(CSV_AJUSTE)}
        reg = {(f["variable"], f["conjunto"], f["codigo"], int(f["pliegue"])): f for f in leer_csv(CSV_REGISTRO)}
    except Exception as e:
        errores.append(f"al leer los CSV del script: {type(e).__name__}: {e}")
        aj, reg = {}, {}
    grupos = {}
    for (v, cj, _), m in medidas.items():
        grupos.setdefault((v, cj, m["modelo"]), []).append(m)
    limites = {k: limite_aqui(filas) for k, filas in grupos.items()}
    distintas, sin_pendiente = [], []
    for (v, cj, codigo), m in medidas.items():
        f = aj.get((v, cj, codigo))
        if f is None:
            distintas.append(f"{v} {cj} {codigo} (no está en {CSV_AJUSTE.name})")
            continue
        ok = all(iguales(m[k], numero(f[k]), TOLERANCIA) for k in ["AUPRC", "AUROC", "Brier", "EE", "AUPRC_promedio_vueltas"])
        ok = ok and all(iguales(m["AUPRC_vueltas"][i], numero(f[f"AUPRC_vuelta_{k}"]), TOLERANCIA) for i, k in enumerate(PLIEGUES))
        ok = ok and all(iguales(m["AUROC_vueltas"][i], numero(reg.get((v, cj, codigo, k), {}).get("AUROC")), TOLERANCIA)
                        for i, k in enumerate(PLIEGUES))
        ok = ok and iguales(m["intercepto"], numero(f["intercepto"]), TOLERANCIA_CALIBRACION)
        pendiente_csv = numero(f["pendiente"])
        if math.isnan(pendiente_csv) and not math.isnan(m["pendiente"]):
            # el script no llegó a la pendiente: se acepta solo en el LASSO y fuera del límite, donde no cambia la elección
            sin_pendiente.append(f"{v} {cj} {codigo}")
            ok = ok and m["modelo"] == "LR" and m["AUPRC"] < limites[(v, cj, m["modelo"])]
        else:
            ok = ok and iguales(m["pendiente"], pendiente_csv, TOLERANCIA_CALIBRACION)
        ok = ok and m["ceros"] == int(f["ceros"]) and m["reingresos_ceros"] == int(f["reingresos_ceros"])
        if not ok:
            distintas.append(f"{v} {cj} {codigo}")
    detalle = algunas(distintas) or f"({len(medidas)} tablas" + (
        f"; {len(sin_pendiente)} del LASSO, sin pendiente en el script y todas fuera del límite, por ejemplo "
        f"{', '.join(sorted(sin_pendiente)[:3])}" if sin_pendiente else "") + ")"
    comprobar("Las medidas de reportes/25_ajuste.csv y 25_registro.csv son las calculadas otra vez desde las predicciones "
              "(AUPRC y AUROC con scikit-learn, juntas y por vuelta; error estándar; Brier; calibración con scipy; casos en 0)",
              medidas and not distintas, detalle)

    # 6. elección
    eleg_aqui, distintas = {}, []
    for (v, cj), d in conj.items():
        if cj not in conjuntos_pedidos or d["igual_a"]:
            continue
        for mo in modelos_de(cj):
            if mo not in modelos:
                continue
            fv = [{"codigo": k, **medidas[(v, cj, k)]} for k in codigos_de[mo] if (v, cj, k) in medidas]
            if len(fv) != len(codigos_de[mo]):
                continue
            eleg_aqui[(v, cj, mo)] = elegir_aqui(fv, mo, c_de)
            marcada = [k for k in codigos_de[mo] if aj.get((v, cj, k), {}).get("ELEGIDA") == "SI"]
            if marcada != [eleg_aqui[(v, cj, mo)]]:
                distintas.append(f"{v} {cj} {mo}")
    comprobar("La regla de D71 a D73, escrita aquí, elige en cada conjunto y modelo la combinación marcada ELEGIDA en "
              "25_ajuste.csv", eleg_aqui and not distintas, algunas(distintas) or f"({len(eleg_aqui)} conjuntos y modelos)")

    # 7. reproducción del 21
    comparadas, distintas, max_dif = 0, [], 0.0
    for (v, cj, codigo), m_ in medidas.items():
        mo = m_["modelo"]
        if cj not in ("K10", "NUCLEO", "SIN_FILTRO", "FRECUENTES") or elegidas_20.get((v, mo)) != codigo:
            continue
        p25 = predicciones(carpeta / f"{v}__{cj}__{codigo}.parquet")
        carpeta_21 = RAIZ / VALORES_33["carpeta_predicciones_listas" if cj in ("SIN_FILTRO", "FRECUENTES")
                                       else "carpeta_predicciones_subconjuntos"]
        ruta = carpeta_21 / f"{v}__{mo}__{cj}.parquet"
        if not ruta.exists():
            continue
        p21 = predicciones(ruta)
        dif = float(np.max(np.abs(p25.to_numpy() - p21.reindex(p25.index).to_numpy())))
        comparadas += 1
        max_dif = max(max_dif, dif)
        if not dif <= TOLERANCIA_PREDICCION:
            distintas.append(f"{v} {cj} {mo} ({dif:.1e})")
    comprobar("Con la combinación elegida por el script 20, el K10, el núcleo, la sin filtro y las más frecuentes dan las "
              "predicciones del script 21", comparadas > 0 and not distintas,
              algunas(distintas) or f"({comparadas} tablas; diferencia máxima {max_dif:.1e})")

    # 8. repetición, con los modelos y los tramos de esta prueba
    try:
        ctx = cargar_script()
    except Exception as e:
        errores.append(f"al cargar el script: {type(e).__name__}: {e}")
        ctx = None
    v = VARIABLE_REPETICION
    for mo in modelos:
        cj = "HIPOTESIS_TRAMOS" if mo == "LR" else "HIPOTESIS"
        if cj not in conjuntos_pedidos:
            cj = next((x for x in conjuntos_pedidos if mo in modelos_de(x) and (v, x) in conj and not conj[(v, x)]["igual_a"]), None)
        ok, detalle = False, ""
        try:
            codigo = eleg_aqui[(v, cj, mo)]
            print(f"Entrenando otra vez la vuelta 1 de {v} {cj} {codigo}, con las respuestas de validación desordenadas...",
                  flush=True)
            nueva, cambiadas = vuelta_1(ctx, v, cj, mo, del20[codigo][1], True)
            guardada = predicciones(carpeta / f"{v}__{cj}__{codigo}.parquet").reindex(nueva.index).to_numpy()
            dif = float(np.max(np.abs(nueva.to_numpy() - guardada)))
            ok = cambiadas > 0 and dif <= TOLERANCIA_PREDICCION
            detalle = f"({v} {cj} {codigo}: cambiaron {cambiadas} respuestas; diferencia máxima {dif:.1e})"
        except Exception as e:
            errores.append(f"repetición de {mo}: {type(e).__name__}: {e}")
        comprobar(f"{mo}: la vuelta 1 entrenada otra vez aquí, uno tras otro, con un modelo armado en esta prueba"
                  + (" y los tramos rehechos aquí desde la tabla de casos" if cj and cj.endswith("_TRAMOS") else "")
                  + " y las respuestas de validación desordenadas, da las probabilidades guardadas", ok, detalle)

    # 9. métricas y veredictos
    carpeta_m = RAIZ / VALORES_33["carpeta_metricas_33"] / "conjuntos"
    esperadas_m = {}
    for (v2, mo), codigo in elegidas_20.items():
        if mo in modelos:
            esperadas_m[(v2, "A", mo)] = (carpeta_m / f"{v2}__A__{codigo}.parquet", codigo)
    for (v2, cj, mo), codigo in eleg_aqui.items():
        esperadas_m[(v2, cj, mo)] = (carpeta_m / f"{v2}__{cj}__{codigo}.parquet", codigo)
    existentes = {r for r in carpeta_m.glob("*.parquet")} if carpeta_m.exists() else set()
    de_aqui = {r for r in existentes if r.stem.split("__")[1] in conjuntos_pedidos + ["A"] and r.stem.split("__")[2][:-2] in modelos}
    faltan_m = [str(r.name) for r, _ in esperadas_m.values() if not r.exists()]
    sobran_m = sorted(r.name for r in de_aqui - {r for r, _ in esperadas_m.values()})
    comprobar("Hay una tabla de métricas por cada modelo completo y cada elegida de los conjuntos revisados, y ninguna de más",
              not faltan_m and not sobran_m, f"(faltan {faltan_m[:3]}; sobran {sobran_m[:3]})" if faltan_m or sobran_m else
              f"({len(esperadas_m)} tablas)")
    res, malas_h = {}, []
    for clave, (ruta, codigo) in esperadas_m.items():
        if not ruta.exists():
            continue
        meta = leer_meta(ruta)
        pred = (RAIZ / VALORES_33["carpeta_predicciones_ajuste"] / f"{clave[0]}__{codigo}.parquet" if clave[1] == "A"
                else carpeta / f"{clave[0]}__{clave[1]}__{codigo}.parquet")
        if meta.get("huella_predicciones") != sha256(pred) or meta.get("remuestreos") != "1000" or meta.get("semilla") != str(SEMILLA):
            malas_h.append(ruta.name)
        res[clave] = (pq.read_table(ruta).to_pandas().sort_values("remuestreo").reset_index(drop=True), meta)
    comprobar("Cada tabla de métricas se hizo con las predicciones de ahora (la misma huella), 1.000 remuestreos y la semilla "
              "2026", res and not malas_h, algunas(malas_h))
    carpeta_22 = RAIZ / VALORES_33["carpeta_metricas_33"] / "ajuste"
    distintas, vistas = [], 0
    for (v2, cj, mo), (df, meta) in res.items():
        r22 = carpeta_22 / f"{v2}__{elegidas_20.get((v2, mo))}.parquet"
        if cj != "A" or not r22.exists():
            continue
        vistas += 1
        otra = pq.read_table(r22).to_pandas().sort_values("remuestreo").reset_index(drop=True)
        if not (len(otra) == len(df) and np.allclose(otra["AUPRC"], df["AUPRC"], rtol=0, atol=1e-12)
                and np.allclose(otra["AUROC"], df["AUROC"], rtol=0, atol=1e-12)):
            distintas.append(f"{v2} {mo}")
    comprobar("Las métricas del modelo completo son las del script 22 (si están): los mismos remuestreos dan lo mismo",
              not distintas, algunas(distintas) or f"({vistas} tablas comparadas)")
    esperadas_c = {}

    def poner(tipo, v2, mo, nombre, desde, c, ver, lec, med=("caída relativa de la AUPRC", "caída del AUROC"), margen=True):
        esperadas_c[(tipo, v2, mo, nombre, desde, med[0])] = (*c["prc"], MARGEN_AUPRC if margen else None, ver, lec, c["v_prc"])
        esperadas_c[(tipo, v2, mo, nombre, desde, med[1])] = (*c["roc"], MARGEN_AUROC if margen else None, ver, lec, c["v_roc"])

    mal_casos = []
    for v2 in VARIABLES:
        for mo in modelos:
            a = res.get((v2, "A", mo))
            if a is None:
                continue
            for s in ("K10", "NUCLEO", "HIPOTESIS"):
                x = res.get((v2, s, mo))
                if x is not None:
                    c = caida(x, a)
                    mal_casos += [] if c["casos"] else [f"{v2} {mo} {s}"]
                    poner("SUBCONJUNTO_AJUSTADO", v2, mo, s, "A", c, regla_d64(c["prc"], c["roc"]),
                          lectura(c["prc"], "el completo es mejor", "el subconjunto es mejor"))
            at = res.get((v2, "A_TRAMOS", mo))
            if mo == "LR" and at is not None:
                c = mejora(at, a)
                poner("TRAMOS_COMPLETO", v2, mo, "A_TRAMOS", "A", c, "solo informa",
                      lectura(c["prc"], "con tramos es mejor", "sin tramos es mejor"),
                      med=("mejora relativa de la AUPRC", "mejora del AUROC"), margen=False)
                for s in ("K10", "NUCLEO", "HIPOTESIS"):
                    x = res.get((v2, s + "_TRAMOS", mo))
                    if x is not None:
                        c = caida(x, at)
                        poner("SUBCONJUNTO_TRAMOS", v2, mo, s + "_TRAMOS", "A_TRAMOS", c, regla_d64(c["prc"], c["roc"]),
                              lectura(c["prc"], "el completo es mejor", "el subconjunto es mejor"))
            sf = res.get((v2, "SIN_FILTRO", mo))
            if sf is not None:
                c = caida(a, sf)
                poner("SIN_FILTRO_AJUSTADA", v2, mo, "A", "SIN_FILTRO", c, regla_d64(c["prc"], c["roc"]),
                      lectura(c["prc"], "la sin filtro es mejor", "la A es mejor"))
            fr = res.get((v2, "FRECUENTES", mo))
            if fr is not None:
                c = caida(fr, a)
                ver = {"Pierde": "La A la supera", "No pierde": "La A no la supera"}.get(regla_d64(c["prc"], c["roc"]),
                                                                                       "No se puede afirmar")
                inv = caida(a, fr)
                if regla_d64(inv["prc"], inv["roc"]) == "Pierde":
                    ver = "La A pierde frente a ella (D64)"
                poner("FRECUENTES_AJUSTADA", v2, mo, "FRECUENTES", "A", c, ver,
                      lectura(c["prc"], "la A es mejor", "las más frecuentes son mejores"))
    try:
        puntas = set(conjuntos_pedidos) | {"A"}
        en_csv = {(f["tipo"], f["variable"], f["modelo"], f["nombre"], f["desde"], f["medida"]): f
                  for f in leer_csv(CSV_COMPARACIONES) if f["modelo"] in modelos and f["nombre"] in puntas
                  and f["desde"] in puntas}
    except Exception as e:
        errores.append(f"al leer {CSV_COMPARACIONES.name}: {type(e).__name__}: {e}")
        en_csv = {}
    comprobar("25_comparaciones.csv tiene exactamente las comparaciones posibles con las tablas de métricas que hay",
              set(en_csv) == set(esperadas_c) and esperadas_c,
              f"(faltan {sorted(set(esperadas_c) - set(en_csv))[:2]}; sobran {sorted(set(en_csv) - set(esperadas_c))[:2]})"
              if set(en_csv) != set(esperadas_c) else f"({len(esperadas_c)} filas)")

    def cerca(x, z) -> bool:
        return (x is None and math.isnan(z)) or (x is not None and not math.isnan(z) and abs(x - z) <= TOL_CSV)

    mal_val, mal_ver = [], []
    for k, (x, lo, hi, margen, ver, lec, vueltas) in esperadas_c.items():
        f = en_csv.get(k)
        if f is None:
            continue
        ok = (cerca(x, numero(f["valor"])) and cerca(lo, numero(f["inferior"])) and cerca(hi, numero(f["superior"]))
              and cerca(margen, numero(f["margen"])) and all(cerca(z, numero(f[f"vuelta_{i}"])) for i, z in zip(PLIEGUES, vueltas)))
        if not ok:
            mal_val.append(" ".join(k[:4]))
        if f["veredicto"] != ver or f["lectura"] != lec:
            mal_ver.append(" ".join(k[:4]))
    comprobar("Los valores, los intervalos, los márgenes y las caídas por vuelta de 25_comparaciones.csv coinciden con los "
              "recalculados aquí", esperadas_c and not mal_val, algunas(mal_val))
    comprobar("Los veredictos de D64, D75 y D79 y las lecturas coinciden con la segunda transcripción de las reglas",
              esperadas_c and not mal_ver, algunas(mal_ver))
    comprobar("Cada comparación junta tablas con los mismos casos", not mal_casos, algunas(mal_casos))


def main() -> None:
    p = argparse.ArgumentParser(description="Prueba independiente del script 25 (D87).")
    p.add_argument("--modelos", help="Solo estos modelos, separados por coma (por ejemplo, LR o XGB,RF)")
    p.add_argument("--conjuntos", help="Solo estos conjuntos, separados por coma")
    args = p.parse_args()
    modelos = args.modelos.split(",") if args.modelos else MODELOS
    conjuntos = args.conjuntos.split(",") if args.conjuntos else CONJUNTOS
    if set(modelos) - set(MODELOS) or set(conjuntos) - set(CONJUNTOS):
        raise SystemExit(f"Modelos posibles: {', '.join(MODELOS)}; conjuntos: {', '.join(CONJUNTOS)}.")
    todo = set(modelos) == set(MODELOS) and set(conjuntos) == set(CONJUNTOS)
    salida = ACTIVIDAD / "reportes" / ("pruebas_ajuste_conjuntos.md" if todo else
                                       f"pruebas_ajuste_conjuntos_{'_'.join(conjuntos) if len(conjuntos) < 4 else 'parcial'}"
                                       f"_{'_'.join(modelos)}.md")
    inicio = time.time()
    try:
        principal(modelos, conjuntos)
    except Exception as e:
        errores.append(f"{type(e).__name__}: {e}")
    comprobar("La prueba corrió entera, sin errores", not errores, f"({'; '.join(errores)})" if errores else "")
    todo_bien = all(ok for _, ok in resultados)
    print(f"\nRESULTADO: {'todas las comprobaciones se cumplen' if todo_bien else 'HAY FALLAS'} ({time.time() - inicio:.0f} s)")
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text("\n\n".join([
        "# Prueba independiente del ajuste de cada conjunto (script 25)",
        f"Generado por `{ACTIVIDAD.name}/pruebas/verificar_25_ajuste_conjuntos.py` el {date.today():%d-%m-%Y}, para los "
        f"conjuntos {', '.join(conjuntos)} y los modelos {', '.join(modelos)}. Revisa por otro camino lo que dejó el script 25: "
        "rehace los conjuntos, las medidas, las elecciones y los veredictos sin las funciones del script, compara con el script "
        "21 y vuelve a entrenar una vuelta, con los tramos armados aquí y las respuestas de validación desordenadas.",
        f"**Resultado: {'todas las comprobaciones se cumplen' if todo_bien else 'HAY FALLAS'}** ({len(resultados)} "
        f"comprobaciones, {sum(not ok for _, ok in resultados)} fallas, {time.time() - inicio:.0f} s).",
        "\n".join(f"- {texto}: **{'sí' if ok else 'NO'}**." for texto, ok in resultados),
    ]) + "\n", encoding="utf-8", newline="\n")
    print(f"Reporte guardado en {salida}")
    sys.exit(0 if todo_bien else 1)


if __name__ == "__main__":
    main()
