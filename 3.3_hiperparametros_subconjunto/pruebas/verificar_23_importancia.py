"""Prueba independiente de la importancia por permutación de la actividad 3.3 (script 23).

Revisa por otro camino lo que dejó el script 23, sin usar ninguna de sus funciones. Para volver a entrenar, usa solo las
matrices (las funciones de los scripts 17 y 20, que sus pruebas ya revisaron); los modelos y los desórdenes se hacen aquí.

  1. Versión, parámetros y elegidas. Las tablas para los modelos son la versión registrada, los parámetros coinciden con una
     segunda transcripción y cada elegida es la que el script 20 marcó, con sus valores de reportes/20_combinaciones.csv.
  2. Tablas. Están las 24 de importancias (cuatro variables, tres modelos, con y sin hospital) y las 12 de predicciones sin
     hospital, y ninguna más. Cada una dice lo que es: la elegida, la lista A, si tiene el hospital, la semilla, las cinco
     repeticiones, los procesadores de la 3.2 (H47) y los scripts 23, 21, 20, 18 y 17 de ahora (la misma huella SHA-256).
  3. Qué se desordenó. Las candidatas se arman otra vez: las 30 variables (sin HOSPITAL en la versión sin él) y los códigos
     de la lista A de todo el desarrollo, desde la tabla del script 14; los grupos, desde la del 19. Cada una tiene su número,
     sus 25 caídas (cinco repeticiones en cinco vueltas) y la marca de si estaba en la lista de la vuelta; si no estaba, cae 0.
  4. El mismo desorden. Al desordenar una candidata, la cantidad de casos que cambian es la misma en los tres modelos y con y
     sin hospital.
  5. Predicciones sin hospital. Cada tabla tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y
     probabilidades entre 0 y 1.
  6. Medidas. La AUPRC y el AUROC de cada vuelta sin desordenar se calculan otra vez con scikit-learn desde las predicciones
     (con hospital, las del script 20), y los promedios, errores estándar, puestos y demás columnas de los CSV, desde las tablas.
  7. Repetición. La vuelta 1 de REING_7D_CDM se entrena otra vez, con los tres modelos, con y sin hospital, y con las
     respuestas del pliegue de validación desordenadas: debe dar las probabilidades guardadas. Con esos modelos se calculan
     otra vez, moviendo los valores de toda la matriz y prediciendo todos los casos, las caídas de una numérica, una categoría,
     dos códigos, los grupos y todos los códigos juntos: deben ser las guardadas. En el LASSO, una candidata con todos sus
     pesos en 0 debe tener 0 exacto.

Solo lee. Deja reportes/pruebas_importancia.md. Si una parte se corta por un error, sus comprobaciones quedan como no
cumplidas y el error se informa.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65), después del script 23:
    python 3.3_hiperparametros_subconjunto/pruebas/verificar_23_importancia.py

Termina con código 0 si todas las comprobaciones se cumplen y con 1 si alguna falla.
"""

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
import scipy.sparse as sp
import xgboost
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
A32 = RAIZ / "3.2_entrenamiento_modelos"
DATOS = RAIZ / "data" / "processed"
CASOS, CODIGOS, LISTAS = DATOS / "modelos_casos.parquet", DATOS / "modelos_codigos.parquet", DATOS / "listas_codigos.parquet"
REGISTRO_TABLAS = RAIZ / "docs" / "version_tablas_modelos.csv"
PARAMETROS, PARAMETROS_32 = ACTIVIDAD / "reglas" / "parametros.csv", A32 / "reglas" / "parametros.csv"
PARAMETROS_23 = RAIZ / "2.3_validacion_particion" / "reglas" / "parametros.csv"
SCRIPTS = {"script_23": ACTIVIDAD / "scripts" / "23_importancia.py", "script_21": ACTIVIDAD / "scripts" / "21_entrenamiento.py",
           "script_20": ACTIVIDAD / "scripts" / "20_ajuste.py", "script_18": A32 / "scripts" / "18_metricas.py",
           "script_17": A32 / "scripts" / "17_entrenar_modelos.py"}
REPORTES = ACTIVIDAD / "reportes"
SALIDA = REPORTES / "pruebas_importancia.md"

# Segunda transcripción (no se lee de los archivos del script)
VARIABLES = ["REING_7D", "REING_7D_CDM", "REING_30D", "REING_30D_CDM"]
MODELOS = ["XGB", "RF", "LR"]
VERSIONES = ["CON", "SIN"]
PREDICTORAS = ["EDAD", "ESTADIA", "PESO_GRD", "HOSP_PREVIAS", "HOSP_PREVIAS_NO_PLANIF", "DIAS_ULTIMA_HOSP", "CMA_PREVIAS",
               "SESIONES_PREVIAS", "INDICE_COMORBILIDAD", "SEVERIDAD", "RIESGO_MORTALIDAD", "N_DIAGNOSTICOS", "N_PROCEDIMIENTOS",
               "VENTANA_CORTADA", "UCI_UTI", "TRASLADO", "SEXO", "PREVISION_GRUPO", "REGION", "TIPO_INGRESO", "CDM", "TIPO_ALTA",
               "ESPECIALIDAD_INTERVENCION", "ESPECIALIDAD", "TIPO_PROCEDENCIA", "SERVICIO_INGRESO", "SERVICIO_ALTA",
               "PUEBLO_ORIGINARIO", "NACIONALIDAD_EXTRANJERA", "HOSPITAL"]
SEMILLA, PLIEGUES, REPETICIONES = 2026, [1, 2, 3, 4, 5], [1, 2, 3, 4, 5]
NUMERO_HOSPITAL, SUMA_GRUPOS, NUMERO_JUNTOS, JUNTOS = 30, 1000, 2000, "TODOS LOS CODIGOS"
VALORES_33 = {"lista_comparada": "A", "lista_elegida": "A", "carpeta_insumos": "data/processed/insumos_3.3",
              "repeticiones_permutacion": "5", "carpeta_importancias": "data/processed/importancias_3.3",
              "carpeta_predicciones_ajuste": "data/processed/predicciones_3.3/ajuste",
              "carpeta_predicciones_sin_hospital": "data/processed/predicciones_3.3/sin_hospital"}
VALORES_32 = {"lr_l1_ratio": "1", "lr_solver": "liblinear", "lr_intercept_scaling": "100", "lr_max_iter": "1000",
              "lr_tol": "0,0001", "rf_n_estimators": "100", "rf_max_features": "sqrt", "rf_min_samples_split": "10",
              "xgb_tree_method": "hist", "xgb_device": "cpu", "ponderar_LR": "NO", "ponderar_RF": "NO", "ponderar_XGB": "NO",
              "ensayo_resuelto": "SI", "listas_por_pliegue": "A|C|AGRUPADA"}
VALORES_23 = {"semilla": "2026", "pliegues_validacion_cruzada": "5"}
VERSIONES_BIBLIOTECAS = {"scikit_learn": "1.9.0", "xgboost": "3.3.0"}  # las de la propuesta y de D65
VARIABLE_REPETICION = "REING_7D_CDM"  # la más chica
TOL_CSV = 2e-5                    # los CSV traen seis cifras significativas
TOL_PREDICCION = 1e-12            # H37: el Random Forest suma los votos en el orden en que terminan los árboles
TOL_CAIDA = {"XGB": 1e-9, "LR": 1e-9, "RF": 1e-6}  # por eso mismo, dos casos empatados pueden dejar de estarlo
resultados, errores = [], []


def comprobar(nombre: str, cumple, detalle: str = "") -> None:
    resultados.append((f"{nombre} {detalle}".rstrip(), bool(cumple)))
    print(f"[{'OK' if cumple else 'FALLA'}] {nombre} {detalle}".rstrip(), flush=True)


def primeros(malos) -> str:
    malos = [str(x) for x in malos]
    return f"({len(malos)} mal: {'; '.join(malos[:3])})" if malos else ""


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


def cerca(a: float, b: float, tolerancia: float = TOL_CSV) -> bool:
    if math.isnan(a) or math.isnan(b):
        return math.isnan(a) and math.isnan(b)
    return abs(a - b) <= tolerancia * max(abs(b), 1e-9) + 1e-15


# ------------------------------------------------------------------ 1 y 3. elegidas y candidatas, otra vez
def valores_del_20() -> dict[str, dict]:
    enteros = {"min_samples_leaf", "multiplicador_raiz", "n_estimators", "max_depth"}
    perillas = {"LR": ["C"], "RF": ["min_samples_leaf", "multiplicador_raiz", "max_samples"],
                "XGB": ["n_estimators", "learning_rate", "max_depth", "min_child_weight", "subsample", "colsample_bytree"]}
    return {f["codigo"]: {p: None if f[p] == "TODOS" else int(f[p]) if p in enteros else numero(f[p]) for p in perillas[f["modelo"]]}
            for f in leer_csv(REPORTES / "20_combinaciones.csv")}


def candidatas_otra_vez(insumos: Path) -> dict:
    """(variable, versión) → nombre → (tipo, número, miembros, vueltas en que está)."""
    c = pd.read_parquet(insumos / "candidatas.parquet")
    l14 = pd.read_parquet(LISTAS)
    l14 = l14[l14["LISTA"] == "A"]
    salida = {}
    for v in VARIABLES:
        de = {k: set(zip(g["BLOQUE"], g["NIVEL"], g["CODIGO"])) for k, g in l14[l14["VARIABLE"] == v].groupby("PLIEGUE")}
        con = c[(c["VARIABLE"] == v) & (c["HOSPITAL"] == "CON")]
        orden = {f.CANDIDATA: int(f.ORDEN) for f in con.itertuples()}
        codigos = {f.CANDIDATA: (f.BLOQUE, f.NIVEL, f.CODIGO) for f in con.itertuples() if f.TIPO == "CODIGO"}
        bien = (set(orden) - set(codigos) == set(PREDICTORAS) and orden["HOSPITAL"] == NUMERO_HOSPITAL
                and set(codigos.values()) == de[0] and len(codigos) == len(de[0]) and sorted(orden.values()) == list(range(1, len(orden) + 1)))
        for h in VERSIONES:
            u = {n: ("CODIGO" if n in codigos else "VARIABLE", orden[n], [n],
                     {k for k in PLIEGUES if n not in codigos or codigos[n] in de[k]}) for n in orden if not (h == "SIN" and n == "HOSPITAL")}
            g = c[(c["VARIABLE"] == v) & (c["HOSPITAL"] == h) & c["GRUPO"].notna()]
            for _, x in g.groupby("GRUPO"):
                m = sorted(x["CANDIDATA"], key=orden.get)
                u[" + ".join(m)] = ("GRUPO", SUMA_GRUPOS + orden[m[0]], m, set().union(*(u[n][3] for n in m)))
            u[JUNTOS] = ("CODIGOS", NUMERO_JUNTOS, sorted(codigos), {k for k in PLIEGUES if de[k]})
            salida[(v, h)] = (u, bien, {k: len(de[k]) for k in PLIEGUES})
    return salida


def revisar_tabla(t: pd.DataFrame, esperadas: dict) -> list[str]:
    """Qué falla en lo que se desordenó y en las candidatas ausentes."""
    malo = []
    if set(zip(t["CANDIDATA"], t["TIPO"], t["NUMERO"])) != {(n, e[0], e[1]) for n, e in esperadas.items()}:
        malo.append("candidatas, tipos o números")
    cuantas = t.groupby("CANDIDATA").size()
    if t.duplicated(["CANDIDATA", "PLIEGUE", "REPETICION"]).any() or not (cuantas == len(PLIEGUES) * len(REPETICIONES)).all() \
            or set(t["PLIEGUE"]) != set(PLIEGUES) or set(t["REPETICION"]) != set(REPETICIONES):
        malo.append("repeticiones por vuelta")
    esta = np.array([k in esperadas.get(n, ("", 0, [], set()))[3] for n, k in zip(t["CANDIDATA"], t["PLIEGUE"])])
    if not np.array_equal(esta, t["EN_LA_LISTA"].to_numpy()):
        malo.append("si está en la lista de la vuelta")
    if t.loc[~esta, ["CAIDA_AUPRC", "CAIDA_AUROC", "CASOS_CAMBIADOS"]].to_numpy().any():
        malo.append("una candidata ausente con caída o casos cambiados")
    if not np.isfinite(t[["CAIDA_AUPRC", "CAIDA_AUROC"]].to_numpy()).all():
        malo.append("caídas vacías")
    return malo


def resumen_otra_vez(t: pd.DataFrame) -> dict:
    """Candidata → las columnas de 23_importancias.csv, con el módulo statistics."""
    s = {}
    for n, g in t.groupby("CANDIDATA"):
        pl, a, b = g["PLIEGUE"].tolist(), g["CAIDA_AUPRC"].tolist(), g["CAIDA_AUROC"].tolist()
        por = {k: [x for x, q in zip(a, pl) if q == k] for k in PLIEGUES}
        medias = [statistics.fmean(por[k]) for k in PLIEGUES]
        medias_b = [statistics.fmean([x for x, q in zip(b, pl) if q == k]) for k in PLIEGUES]
        s[n] = {"tipo": g["TIPO"].iloc[0], "numero": int(g["NUMERO"].iloc[0]), "vueltas_en_la_lista": g.loc[g["EN_LA_LISTA"], "PLIEGUE"].nunique(),
                "importancia": statistics.fmean(a), "error_estandar": statistics.stdev(medias) / math.sqrt(5),
                "desviacion_repeticiones": math.sqrt(statistics.fmean(statistics.variance(por[k]) for k in PLIEGUES)),
                "menor_vuelta": min(medias), "mayor_vuelta": max(medias), "vueltas_positivas": sum(m > 0 for m in medias),
                "importancia_AUROC": statistics.fmean(b), "error_estandar_AUROC": statistics.stdev(medias_b) / math.sqrt(5),
                "casos_cambiados": statistics.fmean(g["CASOS_CAMBIADOS"].tolist())}
    return s


def puestos_bien(filas: dict, s: dict) -> bool:
    """Las candidatas, de la de mayor importancia a la de menor; con la misma, la de menor número. Un grupo, o los códigos
    juntos, lleva el puesto siguiente al de las candidatas que no son menores que él."""
    cand = sorted((int(f["puesto"]), n) for n, f in filas.items() if s[n]["tipo"] in ("VARIABLE", "CODIGO"))
    if [p for p, _ in cand] != list(range(1, len(cand) + 1)):
        return False
    for (_, a), (_, b) in zip(cand, cand[1:]):
        x, y = s[a]["importancia"], s[b]["importancia"]
        if x < y - 1e-12 or (x == y and s[a]["numero"] > s[b]["numero"]):
            return False
    for n, f in filas.items():
        if s[n]["tipo"] not in ("VARIABLE", "CODIGO"):
            g = s[n]["importancia"]
            mayores = [sum(s[c]["importancia"] >= g + d for _, c in cand) for d in (1e-12, -1e-12)]
            if not mayores[0] <= int(f["puesto"]) - 1 <= mayores[1]:
                return False
    return True


# ------------------------------------------------------------------ 7. repetición
def cargar_matrices():
    """Las funciones de los scripts 17, 20 y 21 que leen las tablas y arman las matrices."""
    spec = importlib.util.spec_from_file_location("script_21", SCRIPTS["script_21"])
    m21 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m21)
    s20, s17, s18 = m21.cargar_scripts()
    par = m21.cargar_parametros(s20, s17, s18)
    col = s17.cargar_predictoras(par)
    return s20, s17, par, col, s17.cargar_datos(par, col)


def modelo_propio(modelo: str, valores: dict, columnas: int, procesadores: int):
    """Los valores fijos de la 3.2 (D62 y H36, sin ponderar), escritos aquí, más los de la elegida."""
    if modelo == "LR":
        return LogisticRegression(C=valores["C"], l1_ratio=1.0, solver="liblinear", intercept_scaling=100.0, max_iter=1000,
                                  tol=0.0001, random_state=SEMILLA)
    if modelo == "RF":
        return RandomForestClassifier(n_estimators=100, min_samples_split=10, random_state=SEMILLA, n_jobs=procesadores,
                                      min_samples_leaf=valores["min_samples_leaf"], max_samples=valores["max_samples"],
                                      max_features=min(columnas, valores["multiplicador_raiz"] * math.isqrt(columnas)))
    return xgboost.XGBClassifier(tree_method="hist", device="cpu", objective="binary:logistic", random_state=SEMILLA,
                                 n_jobs=procesadores, **valores)


def desordenada(X: sp.csr_matrix, columnas: np.ndarray, num: int, repeticion: int) -> tuple[sp.csr_matrix, int]:
    """Toda la matriz, con los valores de esas columnas movidos al caso que los recibe. Devuelve también cuántos cambian."""
    n = X.shape[0]
    orden = np.random.Generator(np.random.PCG64(np.random.SeedSequence([SEMILLA, 1, num, repeticion]))).permutation(n)
    recibe = np.empty(n, dtype=np.int64)
    recibe[orden] = np.arange(n)  # el caso i recibe lo de orden[i]: lo del caso o va a parar a recibe[o]
    c = X.tocoo()
    M = sp.csr_matrix((c.data, (np.where(columnas[c.col], recibe[c.row], c.row), c.col)), shape=X.shape)
    M.sort_indices()
    return M, int(((M != X).getnnz(axis=1) > 0).sum())


def elegir_unidades(t1: pd.DataFrame, h: str) -> list[str]:
    """Qué se calcula otra vez: una numérica, una categoría, dos códigos (el que más casos cambia y el de mayor caída), los
    grupos y todos los códigos juntos. t1: las caídas guardadas de la vuelta 1."""
    cod = t1[(t1["TIPO"] == "CODIGO") & t1["EN_LA_LISTA"]].groupby("CANDIDATA")[["CASOS_CAMBIADOS", "CAIDA_AUPRC"]].mean()
    return list(dict.fromkeys(["EDAD", "HOSPITAL" if h == "CON" else "TIPO_ALTA", cod["CASOS_CAMBIADOS"].idxmax(), cod["CAIDA_AUPRC"].idxmax()]
                              + sorted(t1.loc[t1["TIPO"] == "GRUPO", "CANDIDATA"].unique()) + [JUNTOS]))


def repetir(m: str, h: str, matrices: tuple, valores: dict, guardadas: pd.Series, tabla: pd.DataFrame, esperadas: dict, y: pd.Series) -> None:
    """Entrena la vuelta 1 otra vez y calcula otra vez algunas caídas."""
    s20, s17, par, col, datos, vt, ids, cambiadas, codigos = matrices
    quedan = np.array([h == "CON" or c != "HOSPITAL" for c in vt["candidata"]], dtype=bool)
    X_ent, X, candidata = vt["X_ent"][:, quedan], vt["X_val"][:, quedan].tocsr(), vt["candidata"][quedan]
    X.sort_indices()
    modelo = modelo_propio(m, valores, int(quedan.sum()), par["procesadores"])
    modelo.fit(X_ent, vt["y_ent"])
    p = modelo.predict_proba(X)[:, 1].astype(np.float64)
    diferencia = float(np.abs(p - guardadas.reindex(ids).to_numpy()).max())
    nombre = f"{m}, {h.lower()} hospital"
    comprobar(f"{nombre}: la vuelta 1 de {VARIABLE_REPETICION}, entrenada otra vez aquí con un modelo armado en esta prueba y las "
              "respuestas de validación desordenadas, da las probabilidades guardadas", cambiadas > 0 and diferencia <= TOL_PREDICCION,
              f"(cambiaron {cambiadas} respuestas; diferencia máxima {diferencia:.1e})")
    real = y.reindex(ids).to_numpy(dtype=float)
    ap, auc = average_precision_score(real, p), roc_auc_score(real, p)
    t1 = tabla[tabla["PLIEGUE"] == 1]
    guardado = t1.set_index(["CANDIDATA", "REPETICION"])
    etiqueta = np.array([codigos.get(c, c) for c in candidata], dtype=object)  # los códigos, por su nombre
    es_codigo = np.array([str(c).startswith("codigo ") for c in candidata], dtype=bool)
    malas, peor = [], 0.0
    unidades = elegir_unidades(t1, h)
    for u in unidades:
        _, num, miembros, _ = esperadas[u]
        columnas = es_codigo if u == JUNTOS else np.isin(etiqueta.astype(str), miembros)
        for r in (1, 5):
            M, cambian = desordenada(X, columnas, num, r)
            q = modelo.predict_proba(M)[:, 1].astype(np.float64)
            f = guardado.loc[(u, r)]
            d = max(abs((ap - average_precision_score(real, q)) / ap - f["CAIDA_AUPRC"]), abs(auc - roc_auc_score(real, q) - f["CAIDA_AUROC"]))
            peor = max(peor, d)
            if d > TOL_CAIDA[m] or cambian != f["CASOS_CAMBIADOS"]:
                malas.append(f"{u}, repetición {r}: {d:.1e}, {cambian} casos cambiados y no {int(f['CASOS_CAMBIADOS'])}")
    comprobar(f"{nombre}: las caídas de la vuelta 1 de {VARIABLE_REPETICION}, calculadas otra vez moviendo los valores en toda la matriz "
              "y prediciendo todos los casos, son las guardadas", not malas,
              f"({len(unidades)} candidatas y grupos, dos repeticiones de cada uno; diferencia máxima {peor:.1e})" if not malas else primeros(malas))
    if m == "LR":
        peso = pd.Series(np.abs(modelo.coef_).ravel()).groupby(etiqueta.astype(str)).sum()
        sin_peso = [n for n, e in esperadas.items() if e[0] in ("VARIABLE", "CODIGO") and 1 in e[3] and peso[n] == 0]
        caidas = t1[t1["CANDIDATA"].isin(sin_peso)][["CAIDA_AUPRC", "CAIDA_AUROC"]].to_numpy()
        comprobar(f"{nombre}: las candidatas con todos sus pesos en 0 tienen caída 0 exacta (D76)", not caidas.any(), f"({len(sin_peso)} en la vuelta 1)")


def principal() -> None:
    # 1. versión, parámetros y elegidas
    version = leer_csv(REGISTRO_TABLAS)[-1]
    comprobar("Las tablas para los modelos son la versión registrada",
              sha256(CASOS) == version["sha256_casos"] and sha256(CODIGOS) == version["sha256_codigos"]
              and sha256(LISTAS) == version["sha256_listas_codigos"], f"(versión {version['version']})")
    leidos, distintos = {}, {}
    for ruta, valores in [(PARAMETROS, VALORES_33), (PARAMETROS_32, VALORES_32), (PARAMETROS_23, VALORES_23)]:
        leidos[ruta] = {f["parametro"]: f["valor"].strip() for f in leer_csv(ruta)}
        distintos.update({k: leidos[ruta].get(k) for k, x in valores.items() if leidos[ruta].get(k) != x})
    comprobar("Los parámetros que usa el script 23 coinciden con la segunda transcripción", not distintos, f"(distintos: {distintos})" if distintos else "")
    procesadores = leidos[PARAMETROS_32]["procesadores"]  # H47: no se transcribe; cada tabla debe tener el de ahora
    valores20 = valores_del_20()
    marcadas = {(f["variable"], f["modelo"]): f["codigo"] for f in leer_csv(REPORTES / "20_ajuste.csv") if f["ELEGIDA"] == "SI"}
    elegidas = {(v, m): leidos[PARAMETROS].get(f"elegida_{v}_{m}") for v in VARIABLES for m in MODELOS}
    malas = [f"{v} {m}" for (v, m), c in elegidas.items() if c is None or marcadas.get((v, m)) != c or c not in valores20]
    comprobar("Cada elegida de los parámetros es la que el script 20 marcó ELEGIDA", not malas, primeros(malas) or "(12 variables y modelos)")

    # 2. tablas
    insumos, carpeta = RAIZ / VALORES_33["carpeta_insumos"], RAIZ / VALORES_33["carpeta_importancias"]
    c_sin, c_20 = RAIZ / VALORES_33["carpeta_predicciones_sin_hospital"], RAIZ / VALORES_33["carpeta_predicciones_ajuste"]
    todas = [(v, m, h) for v in VARIABLES for m in MODELOS for h in VERSIONES]
    rutas = {(v, m, h): carpeta / f"{v}__{m}__{h}.parquet" for v, m, h in todas}
    rutas_sin = {(v, m): c_sin / f"{v}__{m}.parquet" for v in VARIABLES for m in MODELOS}
    hay, hay_sin = set(carpeta.glob("*.parquet")), set(c_sin.glob("*.parquet"))
    falta = [r.name for r in sorted((set(rutas.values()) - hay) | (set(rutas_sin.values()) - hay_sin))]
    sobra = [r.name for r in sorted((hay - set(rutas.values())) | (hay_sin - set(rutas_sin.values())))]
    comprobar("Están las 24 tablas de importancias y las 12 de predicciones sin hospital, y ninguna más", not falta and not sobra,
              f"(faltan: {falta}; sobran: {sobra})" if falta or sobra else "")
    huellas = {k: sha256(r) for k, r in SCRIPTS.items()}
    h_cand = sha256(insumos / "candidatas.parquet")
    metas, malas = {}, []
    for clave, ruta in [*rutas.items(), *rutas_sin.items()]:
        if not ruta.exists():
            continue
        v, m, h = (*clave, "SIN")[:3]
        meta = metas[clave] = leer_meta(ruta)
        esperado = {"variable": v, "modelo": m, "codigo": elegidas[(v, m)], "lista": "A", "hospital": h, "ponderacion": "NO", "semilla": str(SEMILLA),
                    "procesadores": procesadores, "version_tablas": version["version"], "repeticiones": str(len(REPETICIONES)),
                    "huella_candidatas": h_cand, **huellas, **VERSIONES_BIBLIOTECAS}
        mal = [k for k, x in esperado.items() if meta.get(k) != x]
        if not mal and json.loads(meta["valores"]) != valores20[elegidas[(v, m)]]:
            mal = ["valores"]
        if mal:
            malas.append(f"{ruta.name}: {', '.join(mal)}")
    comprobar("Cada tabla dice lo que es: la elegida con sus valores, la lista A, con o sin hospital, la semilla, las cinco repeticiones, los "
              "procesadores de la 3.2 (H47) y los scripts de ahora", not malas, primeros(malas))

    # 3 y 4. qué se desordenó
    esperadas = candidatas_otra_vez(insumos)
    tablas = {k: pd.read_parquet(r) for k, r in rutas.items() if r.exists()}
    malas = [f"candidatas de {v}" for (v, h), (_, bien, _) in esperadas.items() if not bien]
    malas += [f"{' '.join(k)}: {x}" for k, t in tablas.items() for x in revisar_tabla(t, esperadas[(k[0], k[2])][0])]
    ausentes = sum(len(PLIEGUES) - len(e[3]) for v in VARIABLES for e in esperadas[(v, "CON")][0].values() if e[0] == "CODIGO")
    comprobar("Se desordenó cada candidata de la lista de todo el desarrollo, cada grupo y todos los códigos juntos, con su número, cinco veces en "
              "cada vuelta, y un código que falta en la lista de una vuelta cae 0 en ella (D76, D77, D80 y D85)", not malas,
              primeros(malas) or f"(códigos que faltan en la lista de alguna vuelta: {ausentes} veces, en las cuatro variables)")
    malas = []
    for v in VARIABLES:
        juntas = [t.set_index(["CANDIDATA", "PLIEGUE", "REPETICION"])["CASOS_CAMBIADOS"].rename(f"{k[1]} {k[2]}") for k, t in tablas.items() if k[0] == v]
        d = pd.concat(juntas, axis=1).astype(float) if juntas else pd.DataFrame()
        d = d[d.nunique(axis=1) > 1]
        malas += [f"{v} {i[0]}, vuelta {i[1]}" for i in d.index]
    comprobar("Al desordenar una candidata cambian los mismos casos en los tres modelos y con y sin hospital (el mismo desorden)", not malas, primeros(malas))

    # 5 y 6. predicciones sin hospital y medidas
    casos = pd.read_parquet(CASOS, columns=["ID_EGRESO", "PLIEGUE", *VARIABLES]).set_index("ID_EGRESO")
    malas, malas_m = [], []
    for v in VARIABLES:
        con = casos[casos[v].notna()]
        y, pl = con[v].astype(float), con["PLIEGUE"]
        for m in MODELOS:
            for h in VERSIONES:
                ruta = rutas_sin[(v, m)] if h == "SIN" else c_20 / f"{v}__{elegidas[(v, m)]}.parquet"
                if not ruta.exists():
                    continue
                t = pd.read_parquet(ruta).set_index("ID_EGRESO")
                if h == "SIN" and not (t.index.is_unique and len(t) == len(con) and t.index.isin(con.index).all()
                                       and (t["PLIEGUE"].reindex(con.index).to_numpy() == pl.to_numpy()).all()
                                       and t["PROBABILIDAD"].between(0, 1).all()):
                    malas.append(ruta.name)
                    continue
                p = t["PROBABILIDAD"].reindex(con.index)
                meta = metas.get((v, m, h))
                for r in json.loads(meta["vueltas"]) if meta else []:
                    q = pl == r["pliegue"]
                    otra = (average_precision_score(y[q], p[q]), roc_auc_score(y[q], p[q]))
                    if abs(otra[0] - r["AUPRC"]) > 1e-9 or abs(otra[1] - r["AUROC"]) > 1e-9:
                        malas_m.append(f"{v} {m} {h}, vuelta {r['pliegue']}")
    comprobar("Cada tabla de predicciones sin hospital tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y "
              "probabilidades entre 0 y 1", not malas, primeros(malas))
    comprobar("La AUPRC y el AUROC de cada vuelta sin desordenar son los que calcula scikit-learn desde las predicciones guardadas (con hospital, "
              "las del script 20)", not malas_m, primeros(malas_m))
    filas = {}
    for f in leer_csv(REPORTES / "23_importancias.csv"):
        filas.setdefault((f["variable"], f["modelo"], f["hospital"]), {})[f["candidata"]] = f
    malas, malos_p = [f"falta o sobra {' '.join(k)}" for k in set(filas) ^ set(tablas)], []
    for k, t in tablas.items():
        s = resumen_otra_vez(t)
        if set(filas.get(k, {})) != set(s):
            malas.append(f"{' '.join(k)}: candidatas")
            continue
        for n, x in s.items():
            f = filas[k][n]
            mal = [c for c, valor in x.items() if (f[c] != valor if c == "tipo" else not cerca(numero(f[c]), float(valor)))]
            if mal:
                malas.append(f"{' '.join(k)} {n}: {', '.join(mal)}")
        if not puestos_bien(filas[k], s):
            malos_p.append(" ".join(k))
    comprobar("Los promedios, los errores estándar entre vueltas y las demás columnas de 23_importancias.csv son los calculados otra vez desde las "
              "tablas", not malas, primeros(malas))
    comprobar("El puesto de cada candidata y de cada grupo es el que le toca por su importancia", not malos_p, primeros(malos_p))
    malas, registro = [], leer_csv(REPORTES / "23_registro.csv")
    if len(registro) != len(tablas) * len(PLIEGUES):
        malas.append(f"{len(registro)} filas")
    niveles = pd.read_parquet(insumos / "candidatas.parquet", columns=["CANDIDATA", "COLUMNAS"]).query("CANDIDATA == 'HOSPITAL'")["COLUMNAS"].iloc[0]
    columnas = {(r["variable"], r["modelo"], r["hospital"], r["pliegue"]): int(r["columnas"]) for r in registro}
    for r in registro:
        v, m, h, k = r["variable"], r["modelo"], r["hospital"], int(r["pliegue"])
        con = casos[casos[v].notna()]
        u, _, cuantos = esperadas[(v, h)]
        t = tablas.get((v, m, h))
        val = con["PLIEGUE"] == k
        bien = (t is not None and int(r["casos_validacion"]) == int(val.sum()) and int(r["reingresos_validacion"]) == int(con.loc[val, v].sum())
                and int(r["casos_entrenamiento"]) == int((~val).sum()) and int(r["reingresos_entrenamiento"]) == int(con.loc[~val, v].sum())
                and int(r["codigos"]) == cuantos[k] and int(r["desordenes"]) == len(REPETICIONES) * sum(k in e[3] for e in u.values())
                and int(r["casos_predichos"]) == int(t.loc[t["PLIEGUE"] == k, "CASOS_CAMBIADOS"].sum())
                and columnas.get((v, m, "CON", str(k)), 0) - columnas.get((v, m, "SIN", str(k)), 0) == niveles
                and (m != "LR" or r["llego_a_la_solucion"] == "SI"))
        if not bien:
            malas.append(f"{v} {m} {h}, vuelta {k}")
    comprobar("23_registro.csv trae los casos, los códigos de la lista, los desórdenes y los casos vueltos a predecir de cada vuelta; sin hospital hay "
              "una columna menos por cada hospital, y el LASSO llegó siempre a la solución", not malas, primeros(malas))

    # 7. repetición de la vuelta 1
    v = VARIABLE_REPETICION
    y = casos.loc[casos[v].notna(), v].astype(float)
    try:
        s20, s17, par, col, datos = cargar_matrices()
        vd = s17.preparar_variable(datos, v)
        vuelta = np.flatnonzero(vd["pliegue"] == 1)
        otras = vd["y"].copy()
        otras[vuelta] = np.random.default_rng(SEMILLA).permutation(otras[vuelta])
        cambiadas = int((otras != vd["y"]).sum())
        codigos = {f"codigo {i}": tr[2] for i, tr in enumerate(datos["triples"])}
    except Exception as e:
        errores.append(f"al armar las matrices: {type(e).__name__}: {e}")
        return
    for m in MODELOS:
        try:
            vt = s20.preparar_vueltas({**vd, "y": otras}, datos, col, par, s17, m == "LR", [1])[0][0]
        except Exception as e:
            errores.append(f"matrices de {m}: {type(e).__name__}: {e}")
            continue
        matrices = (s20, s17, par, col, datos, vt, vd["id_egreso"][vt["valid_idx"]], cambiadas, codigos)
        for h in VERSIONES:
            try:
                ruta = rutas_sin[(v, m)] if h == "SIN" else c_20 / f"{v}__{elegidas[(v, m)]}.parquet"
                print(f"Entrenando otra vez la vuelta 1 de {v}, {m}, {h.lower()} hospital...", flush=True)
                repetir(m, h, matrices, valores20[elegidas[(v, m)]], pd.read_parquet(ruta).set_index("ID_EGRESO")["PROBABILIDAD"], tablas[(v, m, h)],
                        esperadas[(v, h)][0], y)
            except Exception as e:
                errores.append(f"repetición de {m} {h}: {type(e).__name__}: {e}")


def main() -> None:
    inicio = time.time()
    try:
        principal()
    except Exception as e:
        errores.append(f"{type(e).__name__}: {e}")
    comprobar("La prueba corrió entera, sin errores", not errores, f"({'; '.join(errores)})" if errores else "")
    bien = all(ok for _, ok in resultados)
    print(f"\nRESULTADO: {'todas las comprobaciones se cumplen' if bien else 'HAY FALLAS'} ({time.time() - inicio:.0f} s)")
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text("\n\n".join([
        "# Prueba independiente de la importancia por permutación (script 23)",
        f"Generado por `{ACTIVIDAD.name}/pruebas/verificar_23_importancia.py` el {date.today():%d-%m-%Y}. Revisa por otro camino lo que dejó el script "
        "23, sin usar sus funciones: rehace las candidatas, los promedios y los puestos, vuelve a entrenar una vuelta con cada modelo, con y sin "
        "hospital, y calcula otra vez varias caídas moviendo los valores en toda la matriz.",
        f"**Resultado: {'todas las comprobaciones se cumplen' if bien else 'HAY FALLAS'}** ({len(resultados)} comprobaciones, "
        f"{sum(not ok for _, ok in resultados)} fallas, {time.time() - inicio:.0f} s).",
        "\n".join(f"- {texto}: **{'sí' if ok else 'NO'}**." for texto, ok in resultados)]) + "\n", encoding="utf-8", newline="\n")
    print(f"Reporte guardado en {SALIDA}")
    sys.exit(0 if bien else 1)


if __name__ == "__main__":
    main()
