"""Prueba independiente del ajuste de los hiperparámetros de la actividad 3.3 (script 20).

Revisa por otro camino lo que dejó el script 20. Las combinaciones, las medidas y la elección se rehacen aquí con numpy,
pandas, pyarrow, scipy y scikit-learn, sin las funciones del script. Para volver a entrenar, del script se usan solo las
matrices (las mismas funciones del script 17, que su prueba ya revisó por otro camino); los modelos se arman aquí.

  1. Versión y parámetros. Las tablas para los modelos son la versión registrada, y los parámetros del ajuste (3.3) y
     los fijos de la 3.2 coinciden con una segunda transcripción escrita en este programa (D61, D62, D67 y D71 a D73).
  2. Combinaciones. La grilla de C y los sorteos del Random Forest y de XGBoost se rehacen aquí, con la semilla 2026 y
     el número de cada modelo: deben ser los de reportes/20_combinaciones.csv y los guardados en cada tabla.
  3. Tablas de predicciones. Están todas las combinaciones de los modelos revisados, en las cuatro variables. Cada una
     tiene la información que dice su nombre, con el número de procesadores de los parámetros de la 3.2 (H47); se hizo
     con los scripts 20 y 17 de ahora (la misma huella SHA-256) y con las versiones de D65, y tiene exactamente los
     casos con dato en su variable, cada uno con su pliegue, con probabilidades entre 0 y 1.
  4. Medidas. Se calculan otra vez desde las predicciones guardadas: la AUPRC y el AUROC con scikit-learn, juntas y por
     vuelta; el error estándar con statistics; el intercepto resolviendo su ecuación con scipy y la pendiente
     minimizando la pérdida logarítmica con scipy, con la regla de los 0 de D67. Deben ser las de reportes/20_ajuste.csv
     y 20_registro.csv.
  5. Elección. Se rehace con esas medidas y la regla de D71 a D73: debe dar las mismas marcas MEJOR, DENTRO_DEL_LIMITE y
     ELEGIDA.
  6. Repetición. La vuelta 1 de una combinación de cada modelo (la elegida en la primera variable) se entrena otra vez
     con un modelo armado aquí: los valores fijos de la 3.2 y los de la combinación, escritos en este programa. Las
     matrices se arman con las respuestas del pliegue de validación desordenadas. Debe dar las probabilidades
     guardadas: muestra que el cálculo se repite, que el modelo usó los valores sorteados y que no miró las respuestas
     que predice.
  7. La 3.2. Sobre las matrices del script, XGBoost y el Random Forest armados aquí con los valores de la 3.2 dan, en la
     vuelta 1 de REING_7D_CDM, las predicciones de la 3.2 (lista A con hospital y sin ponderar): las matrices son las
     de la 3.2. El LASSO con C = 1 guardado por el script da las predicciones de la 3.2 en las cuatro variables.

Solo lee. Deja reportes/pruebas_ajuste.md, o pruebas_ajuste_<modelos>.md si se revisan solo algunos modelos. Si una
parte se corta por un error, sus comprobaciones quedan como no cumplidas y el error se informa.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65), después del script 20:
    python 3.3_hiperparametros_subconjunto/pruebas/verificar_20_ajuste.py --modelos XGB,RF
    python 3.3_hiperparametros_subconjunto/pruebas/verificar_20_ajuste.py --modelos LR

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
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.optimize import brentq, minimize
from scipy.special import expit
import xgboost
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
SCRIPT_20 = ACTIVIDAD / "scripts" / "20_ajuste.py"
SCRIPT_17 = RAIZ / "3.2_entrenamiento_modelos" / "scripts" / "17_entrenar_modelos.py"
CSV_COMBINACIONES = ACTIVIDAD / "reportes" / "20_combinaciones.csv"
CSV_AJUSTE = ACTIVIDAD / "reportes" / "20_ajuste.csv"
CSV_REGISTRO = ACTIVIDAD / "reportes" / "20_registro.csv"

# Segunda transcripción de D52, D61, D62, D67, D70 y D71 a D73 (no se lee de los archivos del script)
VARIABLES = ["REING_7D", "REING_7D_CDM", "REING_30D", "REING_30D_CDM"]
MODELOS = ["LR", "RF", "XGB"]
SEMILLA = 2026
PLIEGUES = [1, 2, 3, 4, 5]
P_MIN = 0.0001           # D67: un 0 exacto cuenta como 0,0001 en el logit y un 1 exacto, como 0,9999
ERRORES_ESTANDAR = 1     # D71 a D73
C_MIN, C_MAX, C_POR_FACTOR = 1e-6, 1.0, 3                       # D71: 19 valores
RF_COMBINACIONES, RF_HOJA, RF_MULT, RF_CASOS = 20, (1, 1000), [1, 2, 3], [None, 0.5]  # D72
XGB_COMBINACIONES = 50   # D73, y sus rangos en sortear_xgb
VALORES_33 = {"lista_comparada": "A", "ajuste_lr_C": "0,000001|1", "ajuste_lr_valores_por_factor_10": "3",
              "ajuste_rf_combinaciones": "20", "ajuste_rf_min_samples_leaf": "1|1000|LOG",
              "ajuste_rf_multiplicador_raiz": "1|2|3", "ajuste_rf_max_samples": "TODOS|0,5",
              "ajuste_xgb_combinaciones": "50", "ajuste_xgb_n_estimators": "100|1500|LINEAL",
              "ajuste_xgb_learning_rate": "0,01|0,3|LOG", "ajuste_xgb_max_depth": "3|10|LINEAL",
              "ajuste_xgb_min_child_weight": "1|100|LOG", "ajuste_xgb_subsample": "0,5|1|LINEAL",
              "ajuste_xgb_colsample_bytree": "0,3|1|LINEAL", "ajuste_errores_estandar": "1",
              "variables_tiempos_ajuste": "REING_30D|REING_7D_CDM",
              "carpeta_predicciones_ajuste": "data/processed/predicciones_3.3/ajuste"}
VALORES_32 = {"lr_l1_ratio": "1", "lr_solver": "liblinear", "lr_intercept_scaling": "100", "lr_max_iter": "1000",
              "lr_tol": "0,0001", "rf_n_estimators": "100", "rf_max_features": "sqrt", "rf_min_samples_split": "10",
              "xgb_n_estimators": "100", "xgb_learning_rate": "0,3", "xgb_max_depth": "6", "xgb_tree_method": "hist",
              "xgb_device": "cpu", "ponderar_LR": "NO", "ponderar_RF": "NO", "ponderar_XGB": "NO",
              "ensayo_resuelto": "SI", "probabilidad_minima_logit": "0,0001",
              "carpeta_predicciones": "data/processed/predicciones_3.2"}
VALORES_23 = {"semilla": "2026", "pliegues_validacion_cruzada": "5"}
VALORES_DE_LA_32 = {"XGB": {"n_estimators": 100, "learning_rate": 0.3, "max_depth": 6, "min_child_weight": 1.0,
                            "subsample": 1.0, "colsample_bytree": 1.0},
                    "RF": {"min_samples_leaf": 1, "multiplicador_raiz": 1, "max_samples": None}}
VARIABLE_32 = "REING_7D_CDM"
VERSIONES = {"scikit_learn": "1.9.0", "xgboost": "3.3.0"}  # las de la propuesta y de D65
TOLERANCIA = 1e-6              # las medidas del CSV van con seis cifras significativas
TOLERANCIA_CALIBRACION = 1e-4  # el intercepto y la pendiente salen de otro método numérico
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


def numero(texto: str) -> float:
    return float("nan") if texto in ("", None) else float(texto.replace(",", "."))


def tres_cifras(x: float) -> float:
    """Redondeo a 3 cifras significativas (D71 a D73), escrito de otra forma que en el script."""
    return round(x, 2 - math.floor(math.log10(abs(x))))


def leer_meta(ruta: Path) -> dict:
    return {k.decode(): v.decode() for k, v in (pq.read_schema(ruta).metadata or {}).items()}


# ------------------------------------------------------------------ 2. las combinaciones, sorteadas otra vez
def grilla_lr() -> dict[str, dict]:
    n = round(math.log10(C_MAX / C_MIN) * C_POR_FACTOR) + 1
    return {f"LR{i + 1:02d}": {"C": tres_cifras(C_MIN * 10 ** (i / C_POR_FACTOR))} for i in range(n)}


def sortear_rf() -> dict[str, dict]:
    rng = np.random.default_rng([SEMILLA, 1])
    combos, vistas = {}, set()
    while len(combos) < RF_COMBINACIONES:
        hoja = int(round(math.exp(rng.uniform(math.log(RF_HOJA[0]), math.log(RF_HOJA[1])))))
        mult = RF_MULT[int(rng.integers(len(RF_MULT)))]
        casos = RF_CASOS[int(rng.integers(len(RF_CASOS)))]
        if (hoja, mult, casos) not in vistas:
            vistas.add((hoja, mult, casos))
            combos[f"RF{len(combos) + 1:02d}"] = {"min_samples_leaf": hoja, "multiplicador_raiz": mult, "max_samples": casos}
    return combos


def sortear_xgb() -> dict[str, dict]:
    rng = np.random.default_rng([SEMILLA, 2])
    combos, vistas = {}, set()
    while len(combos) < XGB_COMBINACIONES:
        v = {"n_estimators": int(rng.integers(100, 1501)),
             "learning_rate": tres_cifras(math.exp(rng.uniform(math.log(0.01), math.log(0.3)))),
             "max_depth": int(rng.integers(3, 11)),
             "min_child_weight": tres_cifras(math.exp(rng.uniform(math.log(1.0), math.log(100.0)))),
             "subsample": tres_cifras(rng.uniform(0.5, 1.0)),
             "colsample_bytree": tres_cifras(rng.uniform(0.3, 1.0))}
        if tuple(v.values()) not in vistas:
            vistas.add(tuple(v.values()))
            combos[f"XGB{len(combos) + 1:02d}"] = v
    return combos


def leer_combinaciones_csv() -> dict[str, dict]:
    enteros = {"min_samples_leaf", "multiplicador_raiz", "n_estimators", "max_depth"}
    perillas = {"LR": ["C"], "RF": ["min_samples_leaf", "multiplicador_raiz", "max_samples"],
                "XGB": ["n_estimators", "learning_rate", "max_depth", "min_child_weight", "subsample", "colsample_bytree"]}
    salida = {}
    for f in leer_csv(CSV_COMBINACIONES):
        v = {}
        for p in perillas[f["modelo"]]:
            x = f[p]
            v[p] = None if x == "TODOS" else int(x) if p in enteros else numero(x)
        salida[f["codigo"]] = v
    return salida


# ------------------------------------------------------------------ 4. las medidas, calculadas otra vez
def calibracion(y: np.ndarray, p: np.ndarray) -> tuple[float, float]:
    q = p.copy()
    q[p == 0], q[p == 1] = P_MIN, 1 - P_MIN
    lp = np.log(q) - np.log1p(-q)
    intercepto = brentq(lambda a: float(np.sum(y - expit(a + lp))), -50, 50, xtol=1e-14)
    if np.ptp(lp) == 0:
        return intercepto, float("nan")  # todas iguales: la pendiente no se puede calcular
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


def iguales(a: float, b: float, tolerancia: float) -> bool:
    if math.isnan(a) or math.isnan(b):
        return math.isnan(a) and math.isnan(b)
    return abs(a - b) <= tolerancia * max(1.0, abs(b))


# ------------------------------------------------------------------ 5. la elección, rehecha
def elegir(filas: list[dict], modelo: str) -> tuple[str, set, str]:
    """filas en el orden de sus códigos. La mejor: la primera con la mayor AUPRC."""
    mayor = max(f["AUPRC"] for f in filas)
    mejor = next(f for f in filas if f["AUPRC"] == mayor)
    limite = mejor["AUPRC"] - ERRORES_ESTANDAR * mejor["EE"]
    dentro = [f for f in filas if f["AUPRC"] >= limite]
    if modelo == "LR":
        elegida = sorted(dentro, key=lambda f: f["valores"]["C"])[0]
    else:
        con = [f for f in dentro if not math.isnan(f["pendiente"])]
        elegida = sorted(con, key=lambda f: (abs(f["pendiente"] - 1), -f["AUPRC"]))[0] if con else mejor
    return mejor["codigo"], {f["codigo"] for f in dentro}, elegida["codigo"]


# ------------------------------------------------------------------ 6 y 7, con el script
def cargar_script():
    spec = importlib.util.spec_from_file_location("script_20", SCRIPT_20)
    m20 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m20)
    s17, s18 = m20.cargar_scripts()
    par = m20.cargar_parametros(s17, s18)
    col = s17.cargar_predictoras(par)
    datos = s17.cargar_datos(par, col)
    return m20, s17, par, col, datos


def modelo_propio(modelo: str, valores: dict, columnas: int, procesadores: int):
    """El modelo armado en esta prueba: los valores fijos de la 3.2 (D62 y H36, sin ponderar), escritos aquí, más los de
    la combinación."""
    if modelo == "LR":
        return LogisticRegression(C=valores["C"], l1_ratio=1.0, solver="liblinear", intercept_scaling=100.0,
                                  max_iter=1000, tol=0.0001, random_state=SEMILLA)
    if modelo == "RF":
        return RandomForestClassifier(n_estimators=100, min_samples_split=10, random_state=SEMILLA, n_jobs=procesadores,
                                      min_samples_leaf=valores["min_samples_leaf"], max_samples=valores["max_samples"],
                                      max_features=min(columnas, valores["multiplicador_raiz"] * math.isqrt(columnas)))
    return xgboost.XGBClassifier(tree_method="hist", device="cpu", objective="binary:logistic", random_state=SEMILLA,
                                 n_jobs=procesadores, **valores)


def vuelta_1(m20, s17, par, col, datos, variable: str, modelo: str, valores: dict, desordenar: bool):
    """La vuelta 1: las matrices, del script; el modelo, de esta prueba. Con desordenar, las respuestas del pliegue 1 (el
    de validación) se desordenan antes de armar las matrices."""
    vd = s17.preparar_variable(datos, variable)
    cambiadas = 0
    if desordenar:
        y = vd["y"].copy()
        filas = np.flatnonzero(vd["pliegue"] == 1)
        nuevas = np.random.default_rng(SEMILLA).permutation(y[filas])
        cambiadas = int((nuevas != y[filas]).sum())
        y[filas] = nuevas
        vd = {**vd, "y": y}
    vueltas, _ = m20.preparar_vueltas(vd, datos, col, par, s17, modelo == "LR", [1])
    vt = vueltas[0]
    m = modelo_propio(modelo, valores, vt["columnas"], par["procesadores"])
    m.fit(vt["X_ent"], vt["y_ent"])
    p = m.predict_proba(vt["X_val"])[:, 1].astype(np.float64)
    return pd.Series(p, index=vd["id_egreso"][vt["valid_idx"]]), cambiadas


def principal(modelos: list[str]) -> None:
    version = leer_csv(REGISTRO_TABLAS)[-1]
    comprobar("Las tablas para los modelos son la versión registrada",
              sha256(CASOS) == version["sha256_casos"] and sha256(CODIGOS) == version["sha256_codigos"]
              and sha256(LISTAS) == version["sha256_listas_codigos"], f"(versión {version['version']})")
    distintos, procesadores = {}, None
    for ruta, valores in [(PARAMETROS, VALORES_33), (PARAMETROS_32, VALORES_32), (PARAMETROS_23, VALORES_23)]:
        leidos = {f["parametro"]: f["valor"].strip() for f in leer_csv(ruta)}
        distintos.update({k: leidos.get(k) for k, v in valores.items() if leidos.get(k) != v})
        if ruta == PARAMETROS_32:
            procesadores = leidos.get("procesadores")  # H47: no se transcribe; cada tabla debe tener el de ahora
    comprobar("Los parámetros del ajuste y los fijos de la 3.2 coinciden con la segunda transcripción", not distintos,
              f"(distintos: {distintos})" if distintos else "")

    # 2. combinaciones
    propias = {**grilla_lr(), **sortear_rf(), **sortear_xgb()}
    try:
        del_csv = leer_combinaciones_csv()
    except Exception as e:
        errores.append(f"al leer {CSV_COMBINACIONES.name}: {type(e).__name__}: {e}")
        del_csv = {}
    distintas = [c for c in sorted(set(del_csv) | set(propias)) if del_csv.get(c) != propias.get(c)]
    comprobar(f"Las combinaciones de reportes/20_combinaciones.csv son las sorteadas otra vez ({len(grilla_lr())} valores "
              f"de C, {RF_COMBINACIONES} del Random Forest con [2026, 1] y {XGB_COMBINACIONES} de XGBoost con [2026, 2])",
              not distintas, f"(distintas: {distintas[:10]})" if distintas else "")

    # 3. tablas de predicciones
    casos = pd.read_parquet(CASOS, columns=["ID_EGRESO", "PLIEGUE"] + VARIABLES)
    carpeta = RAIZ / VALORES_33["carpeta_predicciones_ajuste"]
    esperadas = {f"{v}__{c}.parquet" for v in VARIABLES for c in propias if c.rstrip("0123456789") in modelos}
    archivos = {r.name: r for r in sorted(carpeta.glob("*.parquet"))} if carpeta.exists() else {}
    de_modelos = {n: r for n, r in archivos.items() if r.stem.split("__")[-1].rstrip("0123456789") in modelos}
    comprobar("Están las tablas de todas las combinaciones de los modelos revisados en las cuatro variables, y ninguna otra",
              set(de_modelos) == esperadas,
              f"(faltan {len(esperadas - set(de_modelos))}; sobran {sorted(set(de_modelos) - esperadas)[:5]})"
              if set(de_modelos) != esperadas else f"({len(esperadas)} tablas)")
    medidas = {}
    malas_meta, malas_casos, malas_huella = [], [], []
    huella = (sha256(SCRIPT_20), sha256(SCRIPT_17), *VERSIONES.values())
    for nombre, ruta in sorted(de_modelos.items()):
        variable, codigo = ruta.stem.split("__")
        try:
            meta = leer_meta(ruta)
            ok = (meta.get("variable") == variable and meta.get("codigo") == codigo
                  and meta.get("modelo") == codigo.rstrip("0123456789") and meta.get("lista") == "A"
                  and meta.get("hospital") == "CON" and meta.get("ponderacion") == "NO"
                  and meta.get("semilla") == str(SEMILLA) and meta.get("version_tablas") == version["version"]
                  and json.loads(meta.get("valores", "null")) == propias.get(codigo)
                  and numero(meta.get("procesadores")) == numero(procesadores))  # H47
            if not ok:
                malas_meta.append(nombre)
            if (meta.get("script_20"), meta.get("script_17"), *(meta.get(k) for k in VERSIONES)) != huella:
                malas_huella.append(nombre)
            pred = pd.read_parquet(ruta)
            con = casos[casos[variable].notna()]
            unidos = con.merge(pred, on="ID_EGRESO", how="inner", suffixes=("", "_pred"))
            p = unidos["PROBABILIDAD"].to_numpy(np.float64)
            ok = (len(pred) == len(con) == len(unidos) and not pred["ID_EGRESO"].duplicated().any()
                  and bool((unidos["PLIEGUE"].astype(int) == unidos["PLIEGUE_pred"].astype(int)).all())
                  and bool(np.isfinite(p).all() and (p >= 0).all() and (p <= 1).all()))
            if not ok:
                malas_casos.append(nombre)
                continue
            medidas[(variable, codigo)] = medir(unidos[variable].to_numpy(np.float64), p, unidos["PLIEGUE"].to_numpy())
            print(f"    {nombre}: AUPRC {medidas[(variable, codigo)]['AUPRC']:.4f}", flush=True)
        except Exception as e:
            errores.append(f"{nombre}: {type(e).__name__}: {e}")
            malas_casos.append(nombre)
    comprobar("La información de cada tabla coincide con su nombre: variable, combinación y sus valores, lista A, con "
              "hospital, sin ponderar, semilla, versión de las tablas y número de procesadores (H47)",
              not malas_meta and de_modelos, f"(distintas: {malas_meta[:5]})" if malas_meta else "")
    comprobar("Todas las tablas se hicieron con los scripts 20 y 17 de ahora (la misma huella SHA-256) y con "
              f"scikit-learn {VERSIONES['scikit_learn']} y XGBoost {VERSIONES['xgboost']} (D65)",
              not malas_huella and de_modelos, f"(distintas: {malas_huella[:5]})" if malas_huella else "")
    comprobar("Cada tabla tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades "
              "entre 0 y 1", not malas_casos and de_modelos, f"(distintas: {malas_casos[:5]})" if malas_casos else "")

    # 4. medidas, frente a los CSV
    try:
        ajuste = {(f["variable"], f["codigo"]): f for f in leer_csv(CSV_AJUSTE)}
        registro = {(f["variable"], f["codigo"], int(f["pliegue"])): f for f in leer_csv(CSV_REGISTRO)}
    except Exception as e:
        errores.append(f"al leer los CSV del script: {type(e).__name__}: {e}")
        ajuste, registro = {}, {}
    distintas, sin_pendiente = [], []
    for (v, c), m in medidas.items():
        f = ajuste.get((v, c))
        if f is None:
            distintas.append(f"{v}__{c} (no está en {CSV_AJUSTE.name})")
            continue
        ok = all(iguales(m[k], numero(f[k]), TOLERANCIA) for k in ["AUPRC", "AUROC", "Brier", "EE", "AUPRC_promedio_vueltas"])
        ok = ok and all(iguales(m["AUPRC_vueltas"][i], numero(f[f"AUPRC_vuelta_{k}"]), TOLERANCIA) for i, k in enumerate(PLIEGUES))
        ok = ok and all(iguales(m["AUROC_vueltas"][i], numero(registro.get((v, c, k), {}).get("AUROC", "")), TOLERANCIA)
                        for i, k in enumerate(PLIEGUES))
        ok = ok and iguales(m["intercepto"], numero(f["intercepto"]), TOLERANCIA_CALIBRACION)
        pendiente_csv = numero(f["pendiente"])
        if math.isnan(pendiente_csv) and not math.isnan(m["pendiente"]):
            # el script no llegó a la pendiente (el Newton de la 3.2 no convergió): se acepta solo fuera del límite,
            # donde no cambia la elección
            sin_pendiente.append(f"{v}__{c}")
            ok = ok and f.get("DENTRO_DEL_LIMITE") == "NO"
        else:
            ok = ok and iguales(m["pendiente"], pendiente_csv, TOLERANCIA_CALIBRACION)
        ok = ok and m["ceros"] == int(f["ceros"]) and m["reingresos_ceros"] == int(f["reingresos_ceros"])
        if not ok:
            distintas.append(f"{v}__{c}")
    detalle = f"(distintas: {distintas[:5]})" if distintas else f"({len(medidas)} combinaciones"
    if sin_pendiente and not distintas:
        detalle += f"; sin pendiente en el script, todas fuera del límite: {', '.join(sin_pendiente[:5])}"
    comprobar("Las medidas de reportes/20_ajuste.csv y 20_registro.csv son las calculadas otra vez desde las predicciones "
              "(AUPRC y AUROC con scikit-learn, juntas y por vuelta; error estándar; Brier; calibración con scipy; casos en 0)",
              medidas and not distintas, detalle + ("" if distintas else ")"))

    # 5. elección
    distintas, revisadas = [], 0
    for v in VARIABLES:
        for mo in modelos:
            codigos = [c for c in propias if c.rstrip("0123456789") == mo]
            if not all((v, c) in medidas for c in codigos):
                distintas.append(f"{v} {mo} (incompleta)")
                continue
            filas = [{"codigo": c, "valores": propias[c], **medidas[(v, c)]} for c in codigos]
            mejor, dentro, elegida = elegir(filas, mo)
            revisadas += 1
            for c in codigos:
                f = ajuste.get((v, c), {})
                if (f.get("MEJOR") != ("SI" if c == mejor else "NO") or f.get("ELEGIDA") != ("SI" if c == elegida else "NO")
                        or f.get("DENTRO_DEL_LIMITE") != ("SI" if c in dentro else "NO")):
                    distintas.append(f"{v}__{c}")
    comprobar("La elección, rehecha con las medidas calculadas otra vez y la regla de D71 a D73, da las mismas marcas "
              "MEJOR, DENTRO_DEL_LIMITE y ELEGIDA", revisadas and not distintas,
              f"(distintas: {distintas[:5]})" if distintas else f"({revisadas} variables y modelos)")

    # 6 y 7: las matrices, del script; los modelos, de esta prueba
    try:
        m20, s17, par, col, datos = cargar_script()
    except Exception as e:
        errores.append(f"al cargar el script: {type(e).__name__}: {e}")
        m20 = None
    for mo in modelos:
        ok, detalle = False, ""
        try:
            v = VARIABLES[0]
            elegidas = [c for c in propias if c.rstrip("0123456789") == mo and ajuste.get((v, c), {}).get("ELEGIDA") == "SI"]
            codigo = elegidas[0] if elegidas else next(c for c in propias if c.rstrip("0123456789") == mo)
            print(f"Entrenando otra vez la vuelta 1 de {v}__{codigo}, con las respuestas de validación desordenadas...",
                  flush=True)
            nueva, cambiadas = vuelta_1(m20, s17, par, col, datos, v, mo, propias[codigo], True)
            pred = pd.read_parquet(carpeta / f"{v}__{codigo}.parquet").set_index("ID_EGRESO")["PROBABILIDAD"]
            diferencia = float(np.max(np.abs(nueva.to_numpy() - pred.reindex(nueva.index).to_numpy())))
            ok = cambiadas > 0 and diferencia <= TOLERANCIA_PREDICCION
            detalle = f"({v}__{codigo}: cambiaron {cambiadas} respuestas; diferencia máxima {diferencia:.1e})"
        except Exception as e:
            errores.append(f"repetición de {mo}: {type(e).__name__}: {e}")
        comprobar(f"{mo}: la vuelta 1 entrenada otra vez, con un modelo armado en esta prueba y las respuestas de "
                  "validación desordenadas, da las probabilidades guardadas", ok, detalle)
    carpeta_32 = RAIZ / VALORES_32["carpeta_predicciones"]
    for mo in [m for m in ("XGB", "RF") if m in modelos]:
        ok, detalle = False, ""
        try:
            print(f"Entrenando la vuelta 1 de {VARIABLE_32} con los valores de la 3.2 ({mo})...", flush=True)
            nueva, _ = vuelta_1(m20, s17, par, col, datos, VARIABLE_32, mo, VALORES_DE_LA_32[mo], False)
            p32 = pd.read_parquet(carpeta_32 / f"{VARIABLE_32}__{mo}__A__con_hospital__sin_ponderar.parquet")
            p32 = p32.set_index("ID_EGRESO")["PROBABILIDAD"]
            diferencia = float(np.max(np.abs(nueva.to_numpy() - p32.reindex(nueva.index).to_numpy())))
            ok = diferencia <= TOLERANCIA_PREDICCION
            detalle = f"(diferencia máxima {diferencia:.1e})"
        except Exception as e:
            errores.append(f"la 3.2 con {mo}: {type(e).__name__}: {e}")
        comprobar(f"{mo} con los valores de la 3.2, armado en esta prueba sobre las matrices del script, da en la "
                  f"vuelta 1 de {VARIABLE_32} las predicciones de la 3.2", ok, detalle)
    if "LR" in modelos:
        comparadas, diferencias = 0, []
        c_uno = next(c for c, x in grilla_lr().items() if x["C"] == 1.0)
        try:
            for v in VARIABLES:
                a = pd.read_parquet(carpeta / f"{v}__{c_uno}.parquet").set_index("ID_EGRESO")["PROBABILIDAD"]
                b = pd.read_parquet(carpeta_32 / f"{v}__LR__A__con_hospital__sin_ponderar.parquet").set_index("ID_EGRESO")["PROBABILIDAD"]
                diferencias.append(float(np.max(np.abs(a.to_numpy() - b.reindex(a.index).to_numpy()))) if len(a) == len(b) else float("inf"))
                comparadas += 1
        except Exception as e:
            errores.append(f"el LASSO con C = 1 frente a la 3.2: {type(e).__name__}: {e}")
        comprobar(f"El LASSO con C = 1 ({c_uno}) da las predicciones de la regresión logística de la 3.2 en las cuatro variables",
                  comparadas == len(VARIABLES) and max(diferencias) <= TOLERANCIA_PREDICCION,
                  f"(diferencia máxima {max(diferencias):.1e})" if diferencias else "")


def main() -> None:
    p = argparse.ArgumentParser(description="Prueba independiente del script 20 (D71 a D73 y D80).")
    p.add_argument("--modelos", help="Solo estos modelos, separados por coma (por ejemplo, XGB,RF)")
    args = p.parse_args()
    modelos = args.modelos.split(",") if args.modelos else MODELOS
    if set(modelos) - set(MODELOS):
        raise SystemExit(f"Modelos posibles: {', '.join(MODELOS)}.")
    salida = ACTIVIDAD / "reportes" / ("pruebas_ajuste.md" if set(modelos) == set(MODELOS)
                                       else f"pruebas_ajuste_{'_'.join(modelos)}.md")
    inicio = time.time()
    try:
        principal(modelos)
    except Exception as e:
        errores.append(f"{type(e).__name__}: {e}")
    comprobar("La prueba corrió entera, sin errores", not errores, f"({'; '.join(errores)})" if errores else "")
    todo_bien = all(ok for _, ok in resultados)
    print(f"\nRESULTADO: {'todas las comprobaciones se cumplen' if todo_bien else 'HAY FALLAS'} ({time.time() - inicio:.0f} s)")
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text("\n\n".join([
        "# Prueba independiente del ajuste de los hiperparámetros (script 20)",
        f"Generado por `{ACTIVIDAD.name}/pruebas/verificar_20_ajuste.py` el {date.today():%d-%m-%Y}, para "
        f"{', '.join(modelos)}. Revisa por otro camino lo que dejó el script 20: rehace las combinaciones, las medidas y "
        "la elección sin las funciones del script, y le pide al script que vuelva a entrenar una vuelta con las respuestas "
        "de validación desordenadas y con los valores de la 3.2.",
        f"**Resultado: {'todas las comprobaciones se cumplen' if todo_bien else 'HAY FALLAS'}** ({len(resultados)} "
        f"comprobaciones, {sum(not ok for _, ok in resultados)} fallas, {time.time() - inicio:.0f} s).",
        "\n".join(f"- {texto}: **{'sí' if ok else 'NO'}**." for texto, ok in resultados),
    ]) + "\n", encoding="utf-8")
    print(f"Reporte guardado en {salida}")
    sys.exit(0 if todo_bien else 1)


if __name__ == "__main__":
    main()
