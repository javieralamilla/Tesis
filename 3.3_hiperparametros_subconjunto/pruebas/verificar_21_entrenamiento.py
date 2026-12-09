"""Prueba independiente del entrenamiento con los valores elegidos de la actividad 3.3 (script 21).

Revisa por otro camino lo que dejó el script 21. Las listas, las medidas y las elegidas se rehacen aquí con numpy, pandas,
pyarrow, scipy y scikit-learn, sin las funciones del script. Para volver a entrenar, del script se usan solo las
matrices (las funciones de los scripts 17 y 20, que sus pruebas ya revisaron); los modelos se arman aquí.

  1. Versión y parámetros. Las tablas para los modelos son la versión registrada, y los parámetros del 21 y los fijos
     de la 3.2 coinciden con una segunda transcripción escrita en este programa (D53, D61, D62, D74, D75 y D80).
  2. Elegidas. Cada elegida_<variable>_<modelo> es la combinación que el script 20 marcó ELEGIDA en
     reportes/20_ajuste.csv, y sus valores son los de reportes/20_combinaciones.csv.
  3. Listas. Cada lista se arma otra vez desde las tablas de los scripts 14 y 19: la sin filtro, la de todo el
     desarrollo en las cinco vueltas; las de referencia, en cada vuelta del tamaño de la A de esa vuelta y dentro de la
     sin filtro; la sin códigos, vacía. Su firma, calculada aquí, debe ser la de cada tabla. En la etapa de
     subconjuntos, las columnas de cada uno se cuentan otra vez desde la tabla de candidatas del script 19.
  4. Tablas de predicciones. Están todas las de los modelos revisados, y ninguna más. Cada una tiene la información que
     dice su nombre, con la combinación elegida, el número de procesadores de la 3.2 (H47), los scripts 21, 20 y 17 de
     ahora (la misma huella SHA-256) y las versiones de D65, y exactamente los casos con dato en su variable, cada uno
     con su pliegue, con probabilidades entre 0 y 1.
  5. Medidas. Se calculan otra vez desde las predicciones: deben ser las de reportes/21_resultados.csv y 21_registro.csv.
  6. Repetición. La vuelta 1 de una lista (o subconjunto) de cada modelo se entrena otra vez con un modelo armado aquí,
     con las respuestas del pliegue de validación desordenadas, uno tras otro: debe dar las probabilidades guardadas.
     En el LASSO, eso muestra además que entrenar en procesos aparte da lo mismo que uno tras otro.
  7. La A. Con las matrices de la lista A y los valores de la elegida, la vuelta 1 de REING_7D_CDM da las predicciones
     de la elegida del script 20: el 21 entrena igual que el 20.

Solo lee. Deja reportes/pruebas_entrenamiento_<etapa>.md, o pruebas_entrenamiento_<etapa>_<modelos>.md si se revisan
solo algunos modelos. Si una parte se corta por un error, sus comprobaciones quedan como no cumplidas y el error se informa.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65), después del script 21:
    python 3.3_hiperparametros_subconjunto/pruebas/verificar_21_entrenamiento.py --etapa listas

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
SCRIPT_21 = ACTIVIDAD / "scripts" / "21_entrenamiento.py"
SCRIPT_20 = ACTIVIDAD / "scripts" / "20_ajuste.py"
SCRIPT_17 = RAIZ / "3.2_entrenamiento_modelos" / "scripts" / "17_entrenar_modelos.py"
CSV_COMBINACIONES = ACTIVIDAD / "reportes" / "20_combinaciones.csv"
CSV_AJUSTE = ACTIVIDAD / "reportes" / "20_ajuste.csv"
CSV_RESULTADOS = ACTIVIDAD / "reportes" / "21_resultados.csv"
CSV_REGISTRO = ACTIVIDAD / "reportes" / "21_registro.csv"

# Segunda transcripción (no se lee de los archivos del script)
VARIABLES = ["REING_7D", "REING_7D_CDM", "REING_30D", "REING_30D_CDM"]
MODELOS = ["LR", "RF", "XGB"]
SEMILLA = 2026
PLIEGUES = [1, 2, 3, 4, 5]
P_MIN = 0.0001  # D67
LISTAS_PASO_2 = ["SIN_FILTRO", "FRECUENTES", "AZAR_1", "AZAR_2", "AZAR_3", "AZAR_4", "AZAR_5", "SIN_CODIGOS"]
VALORES_33 = {"lista_comparada": "A", "lista_elegida": "A", "carpeta_insumos": "data/processed/insumos_3.3",
              "listas_paso_2": "|".join(LISTAS_PASO_2), "procesos_lasso": "40",
              "carpeta_predicciones_ajuste": "data/processed/predicciones_3.3/ajuste",
              "carpeta_predicciones_listas": "data/processed/predicciones_3.3/listas",
              "carpeta_predicciones_subconjuntos": "data/processed/predicciones_3.3/subconjuntos",
              "carpeta_subconjuntos": "data/processed/subconjuntos_3.3"}
VALORES_32 = {"lr_l1_ratio": "1", "lr_solver": "liblinear", "lr_intercept_scaling": "100", "lr_max_iter": "1000",
              "lr_tol": "0,0001", "rf_n_estimators": "100", "rf_max_features": "sqrt", "rf_min_samples_split": "10",
              "xgb_tree_method": "hist", "xgb_device": "cpu", "ponderar_LR": "NO", "ponderar_RF": "NO",
              "ponderar_XGB": "NO", "ensayo_resuelto": "SI", "probabilidad_minima_logit": "0,0001",
              "listas_por_pliegue": "A|C|AGRUPADA", "listas_fijas": "SIN_FILTRO"}
VALORES_23 = {"semilla": "2026", "pliegues_validacion_cruzada": "5"}
VARIABLE_REPETICION = "REING_7D_CDM"  # la más chica
LISTA_REPETICION = "FRECUENTES"
VERSIONES = {"scikit_learn": "1.9.0", "xgboost": "3.3.0"}  # las de la propuesta y de D65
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


# ------------------------------------------------------------------ 2 y 3. elegidas y listas, otra vez
def valores_del_20() -> dict[str, dict]:
    enteros = {"min_samples_leaf", "multiplicador_raiz", "n_estimators", "max_depth"}
    perillas = {"LR": ["C"], "RF": ["min_samples_leaf", "multiplicador_raiz", "max_samples"],
                "XGB": ["n_estimators", "learning_rate", "max_depth", "min_child_weight", "subsample", "colsample_bytree"]}
    salida = {}
    for f in leer_csv(CSV_COMBINACIONES):
        salida[f["codigo"]] = {p: None if f[p] == "TODOS" else int(f[p]) if p in enteros else numero(f[p])
                               for p in perillas[f["modelo"]]}
    return salida


def listas_otra_vez(insumos: Path) -> tuple[dict, dict]:
    """(variable, lista) → [conjunto de códigos de la vuelta k, k = 1 a 5], armado desde las tablas, y los tamaños de
    la A por vuelta."""
    l14 = pd.read_parquet(LISTAS)
    l14["T"] = l14["BLOQUE"] + "|" + l14["NIVEL"] + "|" + l14["CODIGO"]
    l19 = pd.read_parquet(insumos / "listas_referencia.parquet")
    l19["T"] = l19["BLOQUE"] + "|" + l19["NIVEL"] + "|" + l19["CODIGO"]
    salida, tam_a = {}, {}
    for v in VARIABLES:
        sin_filtro = l14[(l14["VARIABLE"] == v) & (l14["LISTA"] == "SIN_FILTRO") & (l14["PLIEGUE"] == 0)]["T"].tolist()
        salida[(v, "SIN_FILTRO")] = [sorted(sin_filtro)] * len(PLIEGUES)
        salida[(v, "SIN_CODIGOS")] = [[] for _ in PLIEGUES]
        tam_a[v] = [int(((l14["VARIABLE"] == v) & (l14["LISTA"] == "A") & (l14["PLIEGUE"] == k)).sum()) for k in PLIEGUES]
        for lista in LISTAS_PASO_2[1:-1]:
            salida[(v, lista)] = [sorted(l19[(l19["VARIABLE"] == v) & (l19["LISTA"] == lista) & (l19["PLIEGUE"] == k)]["T"])
                                  for k in PLIEGUES]
    return salida, tam_a


def firma(por_vuelta: list[list[str]]) -> str:
    """La firma de una lista, como la guarda el script, calculada aquí: SHA-256 de «k:código,código…» por vuelta."""
    texto = "\n".join(f"{k}:" + ",".join(c) for k, c in zip(PLIEGUES, por_vuelta))
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:16]


# ------------------------------------------------------------------ 5. medidas, otra vez (como en la prueba del 20)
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


# ------------------------------------------------------------------ 6 y 7, con el script
def cargar_script():
    spec = importlib.util.spec_from_file_location("script_21", SCRIPT_21)
    m21 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m21)
    s20, s17, s18 = m21.cargar_scripts()
    par = m21.cargar_parametros(s20, s17, s18)
    col = s17.cargar_predictoras(par)
    datos = s17.cargar_datos(par, col)
    m21.agregar_listas_referencia(par, datos)
    return m21, s20, s17, par, col, datos


def modelo_propio(modelo: str, valores: dict, columnas: int, procesadores: int):
    """Los valores fijos de la 3.2 (D62 y H36, sin ponderar), escritos aquí, más los de la elegida."""
    if modelo == "LR":
        return LogisticRegression(C=valores["C"], l1_ratio=1.0, solver="liblinear", intercept_scaling=100.0,
                                  max_iter=1000, tol=0.0001, random_state=SEMILLA)
    if modelo == "RF":
        return RandomForestClassifier(n_estimators=100, min_samples_split=10, random_state=SEMILLA, n_jobs=procesadores,
                                      min_samples_leaf=valores["min_samples_leaf"], max_samples=valores["max_samples"],
                                      max_features=min(columnas, valores["multiplicador_raiz"] * math.isqrt(columnas)))
    return xgboost.XGBClassifier(tree_method="hist", device="cpu", objective="binary:logistic", random_state=SEMILLA,
                                 n_jobs=procesadores, **valores)


def vuelta_1(m21, s20, s17, par, col, datos, variable, modelo, valores, lista, sub, desordenar):
    """La vuelta 1: las matrices, del script; el modelo, de esta prueba, entrenado aquí mismo (uno tras otro)."""
    vd = s17.preparar_variable(datos, variable)
    cambiadas = 0
    if desordenar:
        y = vd["y"].copy()
        filas = np.flatnonzero(vd["pliegue"] == 1)
        nuevas = np.random.default_rng(SEMILLA).permutation(y[filas])
        cambiadas = int((nuevas != y[filas]).sum())
        y[filas] = nuevas
        vd = {**vd, "y": y}
    vueltas, _ = s20.preparar_vueltas(vd, datos, col, {**par, "lista_ajuste": lista}, s17, modelo == "LR", [1])
    vt = vueltas[0]
    if sub is not None:
        quedan = set(sub["variables"])
        usar = np.array([c in quedan or str(c).startswith("codigo ") for c in vt["candidata"]], dtype=bool)
        vt = {**vt, "X_ent": vt["X_ent"][:, usar], "X_val": vt["X_val"][:, usar], "columnas": int(usar.sum())}
    m = modelo_propio(modelo, valores, vt["columnas"], par["procesadores"])
    m.fit(vt["X_ent"], vt["y_ent"])
    pr = m.predict_proba(vt["X_val"])[:, 1].astype(np.float64)
    return pd.Series(pr, index=vd["id_egreso"][vt["valid_idx"]]), cambiadas


def principal(etapa: str, modelos: list[str]) -> None:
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
    comprobar("Los parámetros del script 21 y los fijos de la 3.2 coinciden con la segunda transcripción", not distintos,
              f"(distintos: {distintos})" if distintos else "")

    # 2. elegidas
    valores20 = valores_del_20()
    marcadas = {(f["variable"], f["modelo"]): f["codigo"] for f in leer_csv(CSV_AJUSTE) if f["ELEGIDA"] == "SI"}
    elegidas, malas = {}, []
    for v in VARIABLES:
        for mo in MODELOS:
            codigo = leidos_33.get(f"elegida_{v}_{mo}")
            if codigo is None or marcadas.get((v, mo)) != codigo or codigo not in valores20:
                malas.append(f"{v} {mo}")
            else:
                elegidas[(v, mo)] = (codigo, valores20[codigo])
    comprobar("Cada elegida de los parámetros es la que el script 20 marcó ELEGIDA, con sus valores de "
              "20_combinaciones.csv", not malas, f"(distintas: {malas})" if malas else "(12 variables y modelos)")

    # 3. listas o subconjuntos
    insumos = RAIZ / VALORES_33["carpeta_insumos"]
    esperado = {}  # nombre de archivo → (variable, modelo, nombre, firma)
    subs = {}
    if etapa == "listas":
        listas, tam_a = listas_otra_vez(insumos)
        ok = True
        for v in VARIABLES:
            universo = set(listas[(v, "SIN_FILTRO")][0])
            for lista in LISTAS_PASO_2[1:-1]:
                tam = [len(x) for x in listas[(v, lista)]]
                ok = ok and tam == tam_a[v] and all(set(x) <= universo for x in listas[(v, lista)])
        comprobar("Las listas de referencia del script 19 tienen en cada vuelta los códigos de la A de esa vuelta y salen "
                  "de la sin filtro (D75)", ok)
        for v in VARIABLES:
            for mo in modelos:
                for lista in LISTAS_PASO_2:
                    esperado[f"{v}__{mo}__{lista}.parquet"] = (v, mo, lista, firma(listas[(v, lista)]))
    else:
        tabla = pd.read_parquet(RAIZ / VALORES_33["carpeta_subconjuntos"] / "subconjuntos.parquet")
        cand = pd.read_parquet(insumos / "candidatas.parquet")
        cand = cand[cand["HOSPITAL"] == "CON"]
        for (v, s), g in tabla.groupby(["VARIABLE", "SUBCONJUNTO"]):
            nombres = list(dict.fromkeys(g["CANDIDATA"].astype(str)))
            filas = cand[(cand["VARIABLE"] == v) & cand["CANDIDATA"].isin(nombres)]
            subs[(v, s)] = {"variables": filas[filas["TIPO"] == "VARIABLE"]["CANDIDATA"].tolist(),
                            "columnas": int(filas["COLUMNAS"].sum()), "candidatas": len(nombres),
                            "encontradas": len(filas)}
            la_firma = hashlib.sha256("\n".join(sorted(nombres)).encode("utf-8")).hexdigest()[:16]
            for mo in modelos:
                esperado[f"{v}__{mo}__{s}.parquet"] = (v, mo, s, la_firma)
        comprobar("Cada candidata de los subconjuntos está en la tabla de candidatas del script 19, con hospital",
                  subs and all(x["candidatas"] == x["encontradas"] for x in subs.values()))

    # 4. tablas de predicciones
    carpeta = RAIZ / VALORES_33["carpeta_predicciones_listas" if etapa == "listas" else "carpeta_predicciones_subconjuntos"]
    archivos = {r.name: r for r in sorted(carpeta.glob("*.parquet"))} if carpeta.exists() else {}
    de_modelos = {n: r for n, r in archivos.items() if len(r.stem.split("__")) == 3 and r.stem.split("__")[1] in modelos}
    comprobar("Están las tablas de todos los modelos revisados, y ninguna otra", set(de_modelos) == set(esperado),
              f"(faltan {sorted(set(esperado) - set(de_modelos))[:5]}; sobran {sorted(set(de_modelos) - set(esperado))[:5]})"
              if set(de_modelos) != set(esperado) else f"({len(esperado)} tablas)")
    casos = pd.read_parquet(CASOS, columns=["ID_EGRESO", "PLIEGUE"] + VARIABLES)
    huella = (sha256(SCRIPT_21), sha256(SCRIPT_20), sha256(SCRIPT_17), *VERSIONES.values())
    medidas, malas_meta, malas_firma, malas_huella, malas_casos = {}, [], [], [], []
    for nombre, ruta in sorted(de_modelos.items()):
        if nombre not in esperado:
            continue
        v, mo, n, la_firma = esperado[nombre]
        try:
            meta = leer_meta(ruta)
            codigo, valores = elegidas.get((v, mo), (None, None))
            ok = (meta.get("etapa") == etapa and meta.get("variable") == v and meta.get("modelo") == mo
                  and meta.get("nombre") == n and meta.get("codigo") == codigo
                  and json.loads(meta.get("valores", "null")) == valores and meta.get("hospital") == "CON"
                  and meta.get("ponderacion") == "NO" and meta.get("semilla") == str(SEMILLA)
                  and meta.get("version_tablas") == version["version"]
                  and numero(meta.get("procesadores")) == numero(procesadores))  # H47
            if not ok:
                malas_meta.append(nombre)
            if meta.get("firma") != la_firma:
                malas_firma.append(nombre)
            if (meta.get("script_21"), meta.get("script_20"), meta.get("script_17"),
                    *(meta.get(k) for k in VERSIONES)) != huella:
                malas_huella.append(nombre)
            pred = pd.read_parquet(ruta)
            con = casos[casos[v].notna()]
            unidos = con.merge(pred, on="ID_EGRESO", how="inner", suffixes=("", "_pred"))
            p = unidos["PROBABILIDAD"].to_numpy(np.float64)
            ok = (len(pred) == len(con) == len(unidos) and not pred["ID_EGRESO"].duplicated().any()
                  and bool((unidos["PLIEGUE"].astype(int) == unidos["PLIEGUE_pred"].astype(int)).all())
                  and bool(np.isfinite(p).all() and (p >= 0).all() and (p <= 1).all()))
            if not ok:
                malas_casos.append(nombre)
                continue
            medidas[(v, mo, n)] = medir(unidos[v].to_numpy(np.float64), p, unidos["PLIEGUE"].to_numpy())
            print(f"    {nombre}: AUPRC {medidas[(v, mo, n)]['AUPRC']:.4f}", flush=True)
        except Exception as e:
            errores.append(f"{nombre}: {type(e).__name__}: {e}")
            malas_casos.append(nombre)
    comprobar("La información de cada tabla coincide con su nombre: etapa, variable, modelo, lista o subconjunto, la "
              "elegida y sus valores, con hospital, sin ponderar, semilla, versión de las tablas y número de procesadores "
              "(H47)", de_modelos and not malas_meta, f"(distintas: {malas_meta[:5]})" if malas_meta else "")
    comprobar("La lista (o el subconjunto) de cada tabla es la armada otra vez en esta prueba (la misma firma)",
              de_modelos and not malas_firma, f"(distintas: {malas_firma[:5]})" if malas_firma else "")
    comprobar("Todas las tablas se hicieron con los scripts 21, 20 y 17 de ahora (la misma huella SHA-256) y con "
              f"scikit-learn {VERSIONES['scikit_learn']} y XGBoost {VERSIONES['xgboost']} (D65)",
              de_modelos and not malas_huella, f"(distintas: {malas_huella[:5]})" if malas_huella else "")
    comprobar("Cada tabla tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades "
              "entre 0 y 1", de_modelos and not malas_casos, f"(distintas: {malas_casos[:5]})" if malas_casos else "")

    # 5. medidas, frente a los CSV; y los códigos o columnas de cada vuelta, frente al registro
    try:
        res = {(f["variable"], f["modelo"], f["nombre"]): f for f in leer_csv(CSV_RESULTADOS) if f["etapa"] == etapa}
        reg = {(f["variable"], f["modelo"], f["nombre"], int(f["pliegue"])): f for f in leer_csv(CSV_REGISTRO)
               if f["etapa"] == etapa}
    except Exception as e:
        errores.append(f"al leer los CSV del script: {type(e).__name__}: {e}")
        res, reg = {}, {}
    distintas = []
    for (v, mo, n), m in medidas.items():
        f = res.get((v, mo, n))
        if f is None:
            distintas.append(f"{v} {mo} {n} (no está en {CSV_RESULTADOS.name})")
            continue
        ok = all(iguales(m[k], numero(f[k]), TOLERANCIA) for k in ["AUPRC", "AUROC", "Brier", "EE", "AUPRC_promedio_vueltas"])
        ok = ok and all(iguales(m["AUPRC_vueltas"][i], numero(f[f"AUPRC_vuelta_{k}"]), TOLERANCIA) for i, k in enumerate(PLIEGUES))
        ok = ok and all(iguales(m["AUROC_vueltas"][i], numero(reg.get((v, mo, n, k), {}).get("AUROC")), TOLERANCIA)
                        for i, k in enumerate(PLIEGUES))
        ok = ok and iguales(m["intercepto"], numero(f["intercepto"]), TOLERANCIA_CALIBRACION)
        ok = ok and iguales(m["pendiente"], numero(f["pendiente"]), TOLERANCIA_CALIBRACION)
        ok = ok and m["ceros"] == int(f["ceros"]) and m["reingresos_ceros"] == int(f["reingresos_ceros"])
        if not ok:
            distintas.append(f"{v} {mo} {n}")
    comprobar("Las medidas de reportes/21_resultados.csv y 21_registro.csv son las calculadas otra vez desde las "
              "predicciones (AUPRC y AUROC con scikit-learn, juntas y por vuelta; error estándar; Brier; calibración con "
              "scipy; casos en 0)", medidas and not distintas,
              f"(distintas: {distintas[:5]})" if distintas else f"({len(medidas)} tablas)")
    distintas = []
    for (v, mo, n) in medidas:
        for i, k in enumerate(PLIEGUES):
            r = reg.get((v, mo, n, k), {})
            if etapa == "listas":
                ok = numero(r.get("codigos")) == len(listas[(v, n)][i])
            else:
                ok = numero(r.get("columnas")) == subs[(v, n)]["columnas"]
            if not ok:
                distintas.append(f"{v} {mo} {n} vuelta {k}")
    comprobar("En cada vuelta, el registro trae los códigos de la lista (o las columnas del subconjunto) contados otra "
              "vez en esta prueba", medidas and not distintas, f"(distintas: {distintas[:5]})" if distintas else "")

    # 6 y 7: las matrices, del script; los modelos, de esta prueba
    try:
        m21, s20, s17, par, col, datos = cargar_script()
        subs_script = m21.cargar_subconjuntos(par, datos) if etapa == "subconjuntos" else {}
    except Exception as e:
        errores.append(f"al cargar el script: {type(e).__name__}: {e}")
        m21 = None
    for mo in modelos:
        ok, detalle = False, ""
        try:
            v = VARIABLE_REPETICION
            if etapa == "listas":
                n, lista, sub = LISTA_REPETICION, LISTA_REPETICION, None
            else:
                n = sorted(s for (vs, s) in subs if vs == v)[0]
                sub, lista = subs_script[(v, n)], subs_script[(v, n)]["nombre_lista"]
            print(f"Entrenando otra vez la vuelta 1 de {v} {mo} {n}, con las respuestas de validación desordenadas...",
                  flush=True)
            nueva, cambiadas = vuelta_1(m21, s20, s17, par, col, datos, v, mo, elegidas[(v, mo)][1], lista, sub, True)
            pred = pd.read_parquet(carpeta / f"{v}__{mo}__{n}.parquet").set_index("ID_EGRESO")["PROBABILIDAD"]
            diferencia = float(np.max(np.abs(nueva.to_numpy() - pred.reindex(nueva.index).to_numpy())))
            ok = cambiadas > 0 and diferencia <= TOLERANCIA_PREDICCION
            detalle = f"({v} {mo} {n}: cambiaron {cambiadas} respuestas; diferencia máxima {diferencia:.1e})"
        except Exception as e:
            errores.append(f"repetición de {mo}: {type(e).__name__}: {e}")
        comprobar(f"{mo}: la vuelta 1 entrenada otra vez aquí, uno tras otro, con un modelo armado en esta prueba y las "
                  "respuestas de validación desordenadas, da las probabilidades guardadas", ok, detalle)
    carpeta_20 = RAIZ / VALORES_33["carpeta_predicciones_ajuste"]
    for mo in modelos:
        ok, detalle = False, ""
        try:
            v = VARIABLE_REPETICION
            codigo, valores = elegidas[(v, mo)]
            print(f"Entrenando la vuelta 1 de {v} con la lista A y la elegida {codigo}...", flush=True)
            nueva, _ = vuelta_1(m21, s20, s17, par, col, datos, v, mo, valores, "A", None, False)
            p20 = pd.read_parquet(carpeta_20 / f"{v}__{codigo}.parquet").set_index("ID_EGRESO")["PROBABILIDAD"]
            diferencia = float(np.max(np.abs(nueva.to_numpy() - p20.reindex(nueva.index).to_numpy())))
            ok = diferencia <= TOLERANCIA_PREDICCION
            detalle = f"({codigo}: diferencia máxima {diferencia:.1e})"
        except Exception as e:
            errores.append(f"la A con {mo}: {type(e).__name__}: {e}")
        comprobar(f"{mo}: con la lista A y los valores de la elegida, la vuelta 1 de {VARIABLE_REPETICION} da las "
                  "predicciones de la elegida del script 20", ok, detalle)


def main() -> None:
    p = argparse.ArgumentParser(description="Prueba independiente del script 21 (D74, D75, D79 y D80).")
    p.add_argument("--etapa", default="listas", choices=["listas", "subconjuntos"])
    p.add_argument("--modelos", help="Solo estos modelos, separados por coma (por ejemplo, XGB,RF)")
    args = p.parse_args()
    modelos = args.modelos.split(",") if args.modelos else MODELOS
    if set(modelos) - set(MODELOS):
        raise SystemExit(f"Modelos posibles: {', '.join(MODELOS)}.")
    salida = ACTIVIDAD / "reportes" / (f"pruebas_entrenamiento_{args.etapa}.md" if set(modelos) == set(MODELOS)
                                       else f"pruebas_entrenamiento_{args.etapa}_{'_'.join(modelos)}.md")
    inicio = time.time()
    try:
        principal(args.etapa, modelos)
    except Exception as e:
        errores.append(f"{type(e).__name__}: {e}")
    comprobar("La prueba corrió entera, sin errores", not errores, f"({'; '.join(errores)})" if errores else "")
    todo_bien = all(ok for _, ok in resultados)
    print(f"\nRESULTADO: {'todas las comprobaciones se cumplen' if todo_bien else 'HAY FALLAS'} ({time.time() - inicio:.0f} s)")
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text("\n\n".join([
        "# Prueba independiente del entrenamiento con los valores elegidos (script 21)",
        f"Generado por `{ACTIVIDAD.name}/pruebas/verificar_21_entrenamiento.py` el {date.today():%d-%m-%Y}, etapa "
        f"{args.etapa}, para {', '.join(modelos)}. Revisa por otro camino lo que dejó el script 21: rehace las elegidas, "
        "las listas y las medidas sin las funciones del script, vuelve a entrenar una vuelta con las respuestas de "
        "validación desordenadas y comprueba que con la lista A dé lo mismo que el script 20.",
        f"**Resultado: {'todas las comprobaciones se cumplen' if todo_bien else 'HAY FALLAS'}** ({len(resultados)} "
        f"comprobaciones, {sum(not ok for _, ok in resultados)} fallas, {time.time() - inicio:.0f} s).",
        "\n".join(f"- {texto}: **{'sí' if ok else 'NO'}**." for texto, ok in resultados),
    ]) + "\n", encoding="utf-8", newline="\n")
    print(f"Reporte guardado en {salida}")
    sys.exit(0 if todo_bien else 1)


if __name__ == "__main__":
    main()
