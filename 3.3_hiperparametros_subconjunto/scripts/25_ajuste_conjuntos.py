"""Ajuste de los hiperparámetros de cada conjunto de candidatas (actividad 3.3, script 25).

Responde a la revisión del profesor guía del 19 de diciembre de 2026 (D87). Los pasos 2 y 4 de D69 compararon las listas de
referencia y los subconjuntos con los valores ajustados para la lista A (D74). El profesor guía pidió ajustar cada conjunto
con el mismo protocolo (observación 1), comparar también las cinco variables de la hipótesis (observación 4) y repetir la
comprobación del LASSO con las numéricas en tramos (observación 2). Todo con el conjunto de desarrollo, en los mismos cinco
pliegues por paciente (D52) y con el hospital (D55); el conjunto de prueba no se toca.

  1. Conjuntos. Del script 24, el subconjunto estable (K10) y el núcleo común (NUCLEO), que en REING_7D y REING_7D_CDM es
     el mismo K10 y no se repite; las cinco variables de la hipótesis (HIPOTESIS), y del script 19, la lista sin filtro y
     la de los códigos más frecuentes. Con el sufijo _TRAMOS, el mismo conjunto en el LASSO con las numéricas en tramos;
     A_TRAMOS es el modelo completo (la lista A) en tramos.
  2. Combinaciones. Las mismas del script 20 (D71 a D73), con sus códigos y la misma regla de elección: entran las que no
     bajan de la mejor AUPRC menos un error estándar de la mejor; el LASSO elige entre ellas el C más chico, y el Random
     Forest y XGBoost, la de pendiente de calibración más cercana a 1.
  3. Tramos, solo en el LASSO. Cada numérica del conjunto se cambia por una columna sí/no por tramo. Los cortes son los
     deciles del entrenamiento de cada vuelta (valores que están en los datos); los cortes repetidos se juntan, así que una
     numérica con muchos casos en un mismo valor (como el 0 de las hospitalizaciones previas) queda con menos tramos. Cada
     columna se divide por su desviación típica en el entrenamiento, como las demás sí/no (D60). Los árboles no cambian.
  4. Entrenamiento. Las matrices salen de las funciones de los scripts 17, 20 y 21. XGBoost y el Random Forest, una
     combinación tras otra, con los procesadores de la 3.2 (H47); el LASSO, todas las combinaciones y vueltas pendientes de
     una variable a la vez, cada ajuste en su propio proceso (como el 21), y cada combinación se guarda apenas tiene sus
     cinco vueltas.
  5. Métricas y veredictos (etapa metricas), con los mismos 1.000 remuestreos por paciente de la 3.2 y la función del
     script 22: cada subconjunto ajustado frente al modelo completo (D79); cada subconjunto con tramos frente al completo
     con tramos (D79); el completo con tramos frente al de siempre (solo informa); la A frente a la sin filtro ajustada
     (D64), y las más frecuentes ajustadas frente a la A (D75). Al lado, el veredicto con los valores de la A (script 22).
  6. Salida. Las predicciones de cada combinación, fuera de Git, con sus valores, el número de procesadores, sus medidas,
     su registro y sus verificaciones en su información; las métricas de las elegidas, también fuera de Git; y
     reportes/25_ajuste.csv, 25_registro.csv, 25_metricas.csv, 25_comparaciones.csv y 25_ajuste_conjuntos.md, rehechos
     desde las tablas guardadas.

Etapas: ajuste (con --modelos, --conjuntos y --variables), reporte (rehace los reportes desde las tablas guardadas) y
metricas. Una combinación ya guardada con los mismos valores no se repite: si la ejecución se corta, el mismo comando sigue
con lo que falta. Una tabla hecha con otra combinación, otro conjunto, otra semilla, otra versión de las tablas u otro
número de procesadores (H47) detiene la ejecución. XGBoost y el Random Forest usan los procesadores de la 3.2; el LASSO,
hasta procesos_lasso procesos a la vez; la etapa metricas, hasta los procesadores de la 3.2: no se corren a la vez.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65 y dentro de tmux):
    python 3.3_hiperparametros_subconjunto/scripts/25_ajuste_conjuntos.py --etapa ajuste --modelos LR
    python 3.3_hiperparametros_subconjunto/scripts/25_ajuste_conjuntos.py --etapa ajuste --modelos XGB,RF --conjuntos K10,NUCLEO,HIPOTESIS
    python 3.3_hiperparametros_subconjunto/scripts/25_ajuste_conjuntos.py --etapa metricas
"""

import argparse
import hashlib
import importlib.util
import json
import os
import platform
import time
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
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
import xgboost
from joblib import Parallel, delayed
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
SCRIPT_21 = ACTIVIDAD / "scripts" / "21_entrenamiento.py"
SCRIPT_22 = ACTIVIDAD / "scripts" / "22_metricas.py"
PARAMETROS = ACTIVIDAD / "reglas" / "parametros.csv"
REPORTE = ACTIVIDAD / "reportes" / "25_ajuste_conjuntos.md"
CSV_AJUSTE = ACTIVIDAD / "reportes" / "25_ajuste.csv"
CSV_REGISTRO = ACTIVIDAD / "reportes" / "25_registro.csv"
CSV_METRICAS = ACTIVIDAD / "reportes" / "25_metricas.csv"
CSV_COMPARACIONES = ACTIVIDAD / "reportes" / "25_comparaciones.csv"
CSV_22 = ACTIVIDAD / "reportes" / "22_comparaciones.csv"  # las mismas comparaciones con los valores de la A (D74)

ETAPAS = ["ajuste", "reporte", "metricas"]
ORDEN_MODELOS = ["LR", "XGB", "RF"]  # D87: primero el LASSO, del que depende la decisión 1
NOMBRE_MODELO = {"LR": "LASSO", "RF": "Random Forest", "XGB": "XGBoost"}
TRAMOS = "_TRAMOS"
COMPLETO = "A"                              # el modelo completo: la lista A de cada vuelta (script 20)
SUBCONJUNTOS = ["K10", "NUCLEO", "HIPOTESIS"]
LISTAS = ["SIN_FILTRO", "FRECUENTES"]
CONJUNTOS_VALIDOS = SUBCONJUNTOS + LISTAS + [b + TRAMOS for b in [COMPLETO] + SUBCONJUNTOS]
NOMBRE_BASE = {COMPLETO: "el modelo completo (la lista A)", "K10": "el subconjunto estable (K10)", "NUCLEO": "el núcleo común",
               "HIPOTESIS": "las cinco variables de la hipótesis", "SIN_FILTRO": "la lista sin filtro",
               "FRECUENTES": "los códigos más frecuentes"}
CAIDA_PRC, CAIDA_ROC = "caída relativa de la AUPRC", "caída del AUROC"
MEJORA_PRC, MEJORA_ROC = "mejora relativa de la AUPRC", "mejora del AUROC"
PRINCIPALES = ["prevalencia", "AUPRC", "AUROC", "Brier", "intercepto", "pendiente"]
CAMPOS_COMP = ["tipo", "variable", "modelo", "nombre", "desde", "codigo", "medida", "unidad", "valor", "inferior", "superior",
               "margen", "veredicto", "lectura"]
CAMPOS_ANTES = ["antes_valor", "antes_inferior", "antes_superior", "antes_veredicto"]
TEXTOS = {
    "combinaciones": "Cada conjunto prueba las combinaciones del script 20, con sus mismos códigos y valores (D71 a D73), y las elegidas del script 20 son las marcadas en 20_ajuste.csv",
    "listas": "Las listas de referencia tienen en cada vuelta los códigos de la A de esa vuelta y salen de la sin filtro (D75); la sin filtro es la de todo el desarrollo (D53)",
    "subconjunto": "Cada subconjunto entra con exactamente las columnas de sus candidatas, las mismas en las cinco vueltas (D79 y D80)",
    "tramos": "En el LASSO con tramos, cada numérica entra con una columna sí/no por tramo, cortada en los deciles del entrenamiento de su vuelta (los mismos tramos rehechos desde los valores originales), con un solo tramo por caso y ningún tramo vacío en el entrenamiento",
    "valores": "Cada modelo se entrenó con los valores de su combinación y los fijos de la 3.2, sin ponderar (D62 y D61), leídos de vuelta desde el modelo",
    "sklearn": "La AUPRC y el AUROC de las predicciones juntas coinciden con las funciones de scikit-learn",
}
TEXTOS_METRICAS = {
    "informacion": "La información de cada tabla de predicciones es la esperada: la combinación, el conjunto y su firma, con hospital, la semilla, la versión de las tablas y los procesadores (H47)",
    "casos": "Cada tabla de predicciones tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades entre 0 y 1",
    "sklearn": "Sin remuestreo, la AUPRC, el AUROC y el Brier coinciden con las funciones de scikit-learn",
    "calibracion": "La calibración (general y por año) llegó a la solución sin remuestreo y en todos los remuestreos",
    "remuestreos": "Los remuestreos por paciente son los mismos en todas las tablas, y los del script 22 (la misma huella de la lista de pacientes y del primer remuestreo, D63)",
    "completo_22": "Las métricas del modelo completo calculadas aquí son las del script 22 (los mismos remuestreos dan los mismos valores)",
    "mismos_casos": "Cada comparación junta dos tablas con los mismos casos",
}


# ------------------------------------------------------------------ 1. scripts y parámetros
def cargar_modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cargar_scripts():
    """El 21 trae al 20 (combinaciones, matrices, entrenamiento, medidas y elección), al 17 (tablas, matrices y modelos) y al
    18 (áreas y calibración), y sus propias funciones de listas y subconjuntos; el 22, las métricas con los remuestreos y
    las caídas. Así el 25 arma, entrena, elige y mide exactamente igual que ellos."""
    s21 = cargar_modulo("script_21", SCRIPT_21)
    s20, s17, s18 = s21.cargar_scripts()
    s22 = cargar_modulo("script_22", SCRIPT_22)
    return s22, s21, s20, s17, s18


def base_y_forma(conjunto: str) -> tuple[str, str]:
    return (conjunto[:-len(TRAMOS)], "TRAMOS") if conjunto.endswith(TRAMOS) else (conjunto, "LINEAL")


def modelos_de(conjunto: str) -> list[str]:
    """Los tramos son solo del LASSO: los árboles ya ven la forma de cada numérica."""
    return ["LR"] if conjunto.endswith(TRAMOS) else ORDEN_MODELOS


def cargar_parametros(s21, s20, s17, s18) -> dict:
    """Los de la 3.2, los del ajuste (script 20) y los del 21 con las elegidas, más los del 25."""
    par = s21.cargar_parametros(s20, s17, s18)
    par["carpeta_metricas_32"] = par.pop("carpeta_metricas")  # la de la 3.2: el 25 solo usa la de la 3.3
    filas = {f["parametro"]: f["valor"].strip() for f in s17.leer_csv(PARAMETROS)}

    def leer(nombre: str) -> str:
        if nombre not in filas:
            raise SystemExit(f"Falta el parámetro '{nombre}' en {PARAMETROS}.")
        return filas[nombre]

    conjuntos = s17.separar(leer("conjuntos_25"))
    if not conjuntos or len(set(conjuntos)) != len(conjuntos) or set(conjuntos) - set(CONJUNTOS_VALIDOS):
        raise SystemExit(f"conjuntos_25 debe nombrar, sin repetir, conjuntos de {', '.join(CONJUNTOS_VALIDOS)}.")
    hipotesis = s17.separar(leer("candidatas_hipotesis"))
    if not hipotesis or len(set(hipotesis)) != len(hipotesis):
        raise SystemExit("candidatas_hipotesis debe nombrar, sin repetir, las variables de la hipótesis.")
    try:
        tramos = int(leer("tramos_numericas"))
    except ValueError:
        raise SystemExit("tramos_numericas debe ser un número entero.") from None
    if tramos < 2:
        raise SystemExit("tramos_numericas debe ser 2 o más.")
    par.update(conjuntos=conjuntos, hipotesis=hipotesis, tramos=tramos,
               carpeta_conjuntos=RAIZ / leer("carpeta_predicciones_conjuntos"),
               carpeta_metricas=RAIZ / leer("carpeta_metricas_33") / "conjuntos")
    otras = {par["carpeta_ajuste"], par["carpeta_listas"], par["carpeta_pred_subconjuntos"]}
    if par["carpeta_conjuntos"] in otras:
        raise SystemExit("carpeta_predicciones_conjuntos no puede ser la carpeta de los scripts 20 o 21.")
    if any(par["ponderar"].values()):
        raise SystemExit("D87 usa el protocolo de D71 a D73, sin ponderar (D61).")
    return par


# ------------------------------------------------------------------ 2. conjuntos
def definir_conjuntos(par: dict, datos: dict, col: dict, s21) -> tuple[dict, bool]:
    """(variable, conjunto) → lo que hace falta para armarlo: la lista de códigos que leen las funciones de los scripts 17 y
    20, el subconjunto (las variables que quedan) del 21, su firma, la forma (LINEAL o TRAMOS) y si es igual a otro."""
    info = s21.agregar_listas_referencia(par, datos)
    ok_listas = s21.comprobar_listas(par, datos, info)
    necesita_24 = any(base_y_forma(c)[0] in ("K10", "NUCLEO") for c in par["conjuntos"])
    ruta_24 = par["carpeta_subconjuntos"] / "subconjuntos.parquet"
    if necesita_24 and not ruta_24.exists():
        raise SystemExit(f"No está {ruta_24}: el K10 y el núcleo salen de la votación (script 24, D78).")
    subs = s21.cargar_subconjuntos(par, datos) if ruta_24.exists() else {}
    cand = pd.read_parquet(par["carpeta_insumos"] / "candidatas.parquet")
    cand = cand[cand["HOSPITAL"] == "CON"]
    conjuntos = {}
    for v in par["variables"]:
        k5 = range(1, par["pliegues"] + 1)
        por_vuelta = [datos["lista_de"][(v, par["lista_ajuste"], k)] for k in k5]
        textos = [f"{k}:" + ",".join(sorted("|".join(datos["triples"][i]) for i in tr)) for k, tr in zip(k5, por_vuelta)]
        bases = {COMPLETO: {"lista": par["lista_ajuste"], "sub": None, "firma": s21.firma(textos), "candidatas": None,
                            "codigos": [len(t) for t in por_vuelta]}}
        for lista in LISTAS:
            bases[lista] = {"lista": lista, "sub": None, "firma": info[(v, lista)]["firma"], "candidatas": None,
                            "codigos": info[(v, lista)]["codigos"]}
        for s in ("K10", "NUCLEO"):
            sub = subs.get((v, s))
            if sub is not None:
                bases[s] = {"lista": sub["nombre_lista"], "sub": sub, "firma": sub["firma"],
                            "candidatas": sorted(sub["variables"] + sub["codigos"]), "codigos": [len(sub["codigos"])] * len(k5)}
        cv = cand[cand["VARIABLE"] == v].set_index("CANDIDATA")
        faltan = [n for n in par["hipotesis"] if n not in cv.index or cv.loc[n, "TIPO"] != "VARIABLE"]
        if faltan:
            raise SystemExit(f"candidatas_hipotesis: {', '.join(faltan)} no son variables candidatas de {v} (script 19).")
        nombre = s21.PREFIJO_SUBCONJUNTO + "HIPOTESIS"
        datos["lista_de"][(v, nombre, 0)] = np.array([], dtype=np.int64)  # sin códigos, la misma en las cinco vueltas
        sub = {"nombre_lista": nombre, "variables": list(par["hipotesis"]), "codigos": [],
               "columnas": int(cv.loc[par["hipotesis"], "COLUMNAS"].sum()), "firma": s21.firma(sorted(par["hipotesis"]))}
        bases["HIPOTESIS"] = {"lista": nombre, "sub": sub, "firma": sub["firma"], "candidatas": sorted(par["hipotesis"]),
                              "codigos": [0] * len(k5)}
        for cj in par["conjuntos"]:
            base, forma = base_y_forma(cj)
            if base not in bases:
                raise SystemExit(f"{v}: no está el subconjunto {base} en {ruta_24.name} (script 24).")
            b = bases[base]
            d = {**b, "base": base, "forma": forma, "conjunto": cj, "igual_a": None,
                 "firma": s21.firma([b["firma"], f"tramos={par['tramos']}"]) if forma == "TRAMOS" else b["firma"]}
            if base == "NUCLEO" and "K10" in bases and bases["K10"]["candidatas"] == b["candidatas"]:
                d["igual_a"] = "K10" + (TRAMOS if forma == "TRAMOS" else "")  # D87: no se entrena dos veces lo mismo
            conjuntos[(v, cj)] = d
    return conjuntos, ok_listas


# ------------------------------------------------------------------ 3. matrices y tramos
def cortes(x: np.ndarray, n: int) -> np.ndarray:
    """Los cortes de hasta n tramos: los cuantiles 1/n, 2/n… (n − 1)/n del entrenamiento, que son valores de los datos
    (inverted_cdf), sin repetir y sin el máximo, para que ningún tramo quede vacío en el entrenamiento."""
    q = np.unique(np.quantile(x, np.arange(1, n) / n, method="inverted_cdf"))
    return q[q < x.max()]


def tramo(x: np.ndarray, c: np.ndarray) -> np.ndarray:
    """Tramo 0: hasta el primer corte (incluido); tramo i: sobre el corte i − 1 y hasta el corte i; el último: sobre el
    último corte. Un valor de validación fuera del rango del entrenamiento cae en el primer o el último tramo."""
    return np.searchsorted(c, x, side="left")


def aplicar_tramos(vt: dict, vd: dict, col: dict, par: dict) -> tuple[dict, bool]:
    """Cambia en la matriz del LASSO de una vuelta cada numérica por sus tramos. Los cortes se calculan con los valores ya
    transformados (D60: logaritmo y estandarización, que no cambian el orden) y se comprueban por otro camino: los mismos
    tramos rehechos desde los valores originales de la tabla de casos, con la mediana del entrenamiento en el faltante."""
    pos = {c: j for j, c in enumerate(vt["candidata"]) if c in col["numericas"]}
    nombres = [c for c in col["numericas"] if c in pos]
    if not nombres:
        return {}, True
    j_num = [pos[c] for c in nombres]
    Xe, Xv = vt["X_ent"][:, j_num].toarray(), vt["X_val"][:, j_num].toarray()
    entren = np.flatnonzero(vd["pliegue"] != vt["pliegue"])
    crudos = vd["numeros"][:, [col["numericas"].index(c) for c in nombres]].astype(np.float64)
    crudos = np.where(np.isnan(crudos), np.nanmedian(crudos[entren], axis=0), crudos)
    ne, nv = Xe.shape[0], Xv.shape[0]
    bloques_e, bloques_v, de, por_variable, ok = [], [], [], {}, len(entren) == ne
    for i, c in enumerate(nombres):
        cc = cortes(Xe[:, i], par["tramos"])
        te, tv = tramo(Xe[:, i], cc), tramo(Xv[:, i], cc)
        n_t = len(cc) + 1
        cr = cortes(crudos[entren, i], par["tramos"])
        ok = (ok and len(cr) == len(cc) and np.array_equal(te, tramo(crudos[entren, i], cr))
              and np.array_equal(tv, tramo(crudos[vt["valid_idx"], i], cr)) and bool((np.bincount(te, minlength=n_t) > 0).all()))
        bloques_e.append(sp.csr_matrix((np.ones(ne), (np.arange(ne), te)), shape=(ne, n_t)))
        bloques_v.append(sp.csr_matrix((np.ones(nv), (np.arange(nv), tv)), shape=(nv, n_t)))
        de += [c] * n_t
        por_variable[c] = n_t
    Be, Bv = sp.hstack(bloques_e, format="csr"), sp.hstack(bloques_v, format="csr")
    ok = (ok and bool((np.asarray(Be.sum(axis=1)).ravel() == len(nombres)).all())
          and bool((np.asarray(Bv.sum(axis=1)).ravel() == len(nombres)).all()))
    # D60: cada sí/no dividida por su desviación típica en el entrenamiento; la proporción, con el conteo exacto de cada
    # tramo dividido por los casos (el promedio de scipy suma 1/n muchas veces y cambia el último decimal)
    p = np.asarray(Be.sum(axis=0)).ravel() / ne
    desv = np.sqrt(p * (1 - p))
    desv[desv == 0] = 1.0
    escala = sp.diags(1.0 / desv)
    resto = np.setdiff1d(np.arange(vt["X_ent"].shape[1]), j_num)
    vt["X_ent"] = sp.hstack([Be @ escala, vt["X_ent"][:, resto]], format="csr")
    vt["X_val"] = sp.hstack([Bv @ escala, vt["X_val"][:, resto]], format="csr")
    vt["candidata"] = np.array(de + list(vt["candidata"][resto]), dtype=object)
    vt["columnas"] = int(vt["X_ent"].shape[1])
    return por_variable, bool(ok)


def preparar_conjunto(vd, datos, col, par, s21, s20, s17, cj: dict, para_lr: bool) -> tuple[list[dict], dict]:
    """Las matrices de las cinco vueltas de un conjunto, con las funciones de los scripts 21, 20 y 17 (y sus
    verificaciones), y en el LASSO con tramos, sus tramos."""
    vueltas, verif = s21.preparar(vd, datos, col, par, s20, s17, cj["lista"], para_lr, cj["sub"])
    if cj["forma"] == "TRAMOS":
        if not para_lr:
            raise SystemExit("Los tramos son solo del LASSO (D87).")
        ok = True
        for vt in vueltas:
            vt["tramos"], bien = aplicar_tramos(vt, vd, col, par)
            ok = ok and bien
        verif["tramos"] = ok
    return vueltas, verif


# ------------------------------------------------------------------ 4. entrenamiento del LASSO, en procesos
def ajustar_lasso(clave: tuple, X_ent, y_ent, X_val, parametros: dict) -> dict:
    """Un ajuste del LASSO en su propio proceso, como en el script 21 (liblinear usa un generador común a todo el proceso:
    en hilos daría otras probabilidades). Solo usa bibliotecas."""
    modelo = LogisticRegression(**parametros)
    inicio = time.perf_counter()
    with warnings.catch_warnings(record=True) as avisos:
        warnings.simplefilter("always")
        modelo.fit(X_ent, y_ent)
        p = modelo.predict_proba(X_val)[:, 1]
    segundos = time.perf_counter() - inicio
    try:
        import resource
        memoria = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 ** 2
    except ImportError:  # Windows
        memoria = float("nan")
    return {"clave": clave, "p": p, "segundos": segundos, "iteraciones": int(np.max(modelo.n_iter_)),
            "con_peso": modelo.coef_.ravel() != 0, "parametros": modelo.get_params(), "memoria_gb": memoria,
            "avisos": sorted({f"{a.category.__name__}: {str(a.message)[:150]}" for a in avisos}),
            "convergencia": any(issubclass(a.category, ConvergenceWarning) for a in avisos)}


def pesos_c(s20) -> dict:
    """Lo que tardó cada valor de C en el ajuste con la A (20_ajuste.csv): solo para lanzar primero los ajustes largos."""
    if not s20.CSV_AJUSTE.exists():
        return {}
    t = pd.read_csv(s20.CSV_AJUSTE, sep=";", dtype=str, encoding="utf-8-sig")
    t = t[t["modelo"] == "LR"]
    return {c: float(g["minutos"].str.replace(",", ".").astype(float).sum()) + 1e-3 for c, g in t.groupby("codigo")}


def entrenar_lasso(pendientes: list[tuple], preparadas: dict, par: dict, s20, s17, al_terminar) -> None:
    """pendientes: (conjunto, combinación). Todos los ajustes a la vez, hasta procesos_lasso procesos, los más largos
    primero. Cada combinación se guarda (al_terminar) apenas llegan sus cinco vueltas."""
    tareas = []
    for cj, c in pendientes:
        for vt in preparadas[cj][0]:
            modelo = s20.crear_modelo(s17, c, par, vt["columnas"])
            tareas.append(((cj, c["codigo"], vt["pliegue"]), vt["X_ent"], vt["y_ent"], vt["X_val"], modelo.get_params()))
    peso = pesos_c(s20)
    tareas.sort(key=lambda t: (-t[1].nnz * peso.get(t[0][1], 1.0), t[0]))
    n = max(1, min(par["procesos_lasso"], len(tareas)))
    carpeta = "/dev/shm" if os.path.isdir("/dev/shm") else None
    print(f"    {len(tareas)} ajustes del LASSO, {n} a la vez...", flush=True)
    llegadas, hechas = {}, 0
    for r in Parallel(n_jobs=n, backend="loky", return_as="generator_unordered", temp_folder=carpeta,
                      max_nbytes="1M", mmap_mode="r")(delayed(ajustar_lasso)(*t) for t in tareas):
        cj, codigo, k = r["clave"]
        llegadas.setdefault((cj, codigo), {})[k] = r
        hechas += 1
        print(f"    {cj} {codigo}, vuelta {k}: {r['segundos']:.1f} s, {r['iteraciones']} pasadas ({hechas} de {len(tareas)})",
              flush=True)
        if len(llegadas[(cj, codigo)]) == par["pliegues"]:
            al_terminar(cj, codigo, llegadas.pop((cj, codigo)))


# ------------------------------------------------------------------ 5. guardar y leer
def nombre_archivo(variable: str, conjunto: str, codigo: str) -> str:
    return f"{variable}__{conjunto}__{codigo}.parquet"


def leer_meta(ruta: Path) -> dict:
    return {k.decode(): v.decode() for k, v in (pq.read_schema(ruta).metadata or {}).items()}


def estado(ruta: Path, v: str, cj: str, c: dict, cjd: dict, par: dict, version: dict) -> str:
    if not ruta.exists():
        return "falta"
    meta = leer_meta(ruta)
    igual = (meta.get("etapa") == "conjuntos" and meta.get("variable") == v and meta.get("conjunto") == cj
             and meta.get("modelo") == c["modelo"] and meta.get("codigo") == c["codigo"]
             and json.loads(meta.get("valores", "null")) == c["valores"] and meta.get("firma") == cjd["firma"]
             and meta.get("semilla") == str(par["semilla"]) and meta.get("version_tablas") == version["version"]
             and meta.get("procesadores") == str(par["procesadores"]))  # H47
    return "guardada" if igual else "distinta"


def guardar(v, cj, cjd, c, vd, prob, filas, medidas, verif, detalle, par, git, version, huellas) -> None:
    """Escribe con otro nombre y renombra al final: si se corta, no queda una tabla a medias."""
    par["carpeta_conjuntos"].mkdir(parents=True, exist_ok=True)
    ruta = par["carpeta_conjuntos"] / nombre_archivo(v, cj, c["codigo"])
    tabla = pa.table({"ID_EGRESO": vd["id_egreso"], "PLIEGUE": vd["pliegue"].astype(np.int8), "PROBABILIDAD": prob})
    meta = {"etapa": "conjuntos", "variable": v, "conjunto": cj, "base": cjd["base"], "forma": cjd["forma"],
            "modelo": c["modelo"], "codigo": c["codigo"], "valores": json.dumps(c["valores"]), "firma": cjd["firma"],
            "tramos": str(par["tramos"]) if cjd["forma"] == "TRAMOS" else "", "detalle": json.dumps(detalle, ensure_ascii=False),
            "hospital": "CON", "ponderacion": "NO", "semilla": str(par["semilla"]), "procesadores": str(par["procesadores"]),
            "procesos_lasso": str(par["procesos_lasso"]), "version_tablas": version["version"], "commit": git[0],
            "cambios_sin_confirmar": git[1], "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"), "script_25": huellas["25"],
            "script_21": huellas["21"], "script_20": huellas["20"], "script_17": huellas["17"], "numpy": np.__version__,
            "scikit_learn": sklearn.__version__, "xgboost": xgboost.__version__, "joblib": joblib.__version__,
            "medidas": json.dumps(medidas), "vueltas": json.dumps(filas, ensure_ascii=False), "verificaciones": json.dumps(verif)}
    temporal = ruta.with_name(ruta.name + f".{os.getpid()}.tmp")
    pq.write_table(tabla.replace_schema_metadata(meta), temporal)
    os.replace(temporal, ruta)


def esperadas(conjuntos: dict, combos: dict) -> dict:
    """(variable, conjunto, código) → (combinación, datos del conjunto): lo que debería haber en la carpeta."""
    return {(v, cj, c["codigo"]): (c, d) for (v, cj), d in conjuntos.items() if d["igual_a"] is None
            for m in modelos_de(cj) for c in combos[m]}


def leer_guardadas(par: dict, esperado: dict, version: dict) -> tuple[list[dict], list[str]]:
    filas, ajenas = [], []
    carpeta = par["carpeta_conjuntos"]
    for ruta in sorted(carpeta.glob("*.parquet")) if carpeta.exists() else []:
        partes = ruta.stem.split("__")
        clave = tuple(partes) if len(partes) == 3 else None
        if clave not in esperado or estado(ruta, *clave[:2], *esperado[clave], par, version) != "guardada":
            ajenas.append(ruta.name)
            continue
        meta = leer_meta(ruta)
        c, d = esperado[clave]
        filas.append({"variable": clave[0], "conjunto": clave[1], "modelo": c["modelo"], "codigo": c["codigo"],
                      "valores": c["valores"], "detalle": json.loads(meta["detalle"]), **json.loads(meta["medidas"]),
                      "vueltas": json.loads(meta["vueltas"]), "verificaciones": json.loads(meta["verificaciones"]),
                      "fecha": meta["fecha"], "commit": meta["commit"], "ruta": ruta})
    return filas, ajenas


def elecciones(filas: list[dict], conjuntos: dict, combos: dict, par: dict, s20) -> dict:
    """La elegida de cada variable, conjunto y modelo que tiene guardadas todas sus combinaciones (D71 a D73)."""
    resultado = {}
    for (v, cj), d in conjuntos.items():
        if d["igual_a"] is not None:
            continue
        for m in modelos_de(cj):
            codigos = [c["codigo"] for c in combos[m]]
            fv = sorted([f for f in filas if (f["variable"], f["conjunto"], f["modelo"]) == (v, cj, m)],
                        key=lambda f: codigos.index(f["codigo"]))
            if len(fv) == len(codigos):
                resultado[(v, cj, m)] = s20.elegir(fv, m, par["errores_estandar"])
    return resultado


# ------------------------------------------------------------------ 6. métricas y comparaciones
def calcular_tabla_25(tarea: dict) -> dict:
    """En cada proceso: las métricas de una tabla con la función del script 22, que lee el script 18 por su ruta."""
    s22 = cargar_modulo("script_22", Path(tarea["script_22"]))
    return s22.calcular_tabla(tarea)


HUELLAS_ARCHIVO = {}


def huella_archivo(ruta: Path) -> str:
    """SHA-256 de un archivo, recordado mientras no cambien su tamaño ni su fecha (los reportes se rehacen seguido)."""
    st = ruta.stat()
    clave = (str(ruta), st.st_size, st.st_mtime_ns)
    if clave not in HUELLAS_ARCHIVO:
        h = hashlib.sha256()
        with open(ruta, "rb") as f:
            for bloque in iter(lambda: f.read(1 << 20), b""):
                h.update(bloque)
        HUELLAS_ARCHIVO[clave] = h.hexdigest()
    return HUELLAS_ARCHIVO[clave]


def tareas_metricas(par, elegidas_20, eleg, conjuntos, combos, version, git, huellas, s17, s20) -> list[dict]:
    """Una tarea del script 22 por cada modelo completo (la elegida del 20) y por cada elegida del 25."""
    comun = {"semilla": str(par["semilla"]), "version_tablas": version["version"], "procesadores": str(par["procesadores"]),
             "ponderacion": "NO", "hospital": "CON"}
    por_codigo = {c["codigo"]: c for cs in combos.values() for c in cs}
    base = {"casos": str(s17.CASOS), "script_18": str(s20.SCRIPT_18), "script_22": str(SCRIPT_22), "version": version["version"],
            "commit": git[0], "huella_script": huellas["metricas"], "huella_18": huellas["18"],
            "parametros": {"semilla": par["semilla"], "remuestreos": par["sorteos"], "p_min": par["p_min"]}}
    tareas = []
    for (v, m), c in elegidas_20.items():
        pred = par["carpeta_ajuste"] / s20.nombre_archivo(v, c)
        tareas.append({**base, "fuente": "ajuste", "prediccion": str(pred), "variable": v, "modelo": m, "nombre": COMPLETO,
                       "codigo": c["codigo"], "valores": c["valores"], "firma": None,
                       "esperado": {**comun, "variable": v, "modelo": m, "codigo": c["codigo"], "lista": par["lista_ajuste"]},
                       "salida": str(par["carpeta_metricas"] / f"{v}__{COMPLETO}__{c['codigo']}.parquet")})
    for (v, cj, m), e in eleg.items():
        c = por_codigo[e["elegida"]]
        pred = par["carpeta_conjuntos"] / nombre_archivo(v, cj, c["codigo"])
        tareas.append({**base, "fuente": "conjuntos", "prediccion": str(pred), "variable": v, "modelo": m, "nombre": cj,
                       "codigo": c["codigo"], "valores": c["valores"], "firma": conjuntos[(v, cj)]["firma"],
                       "esperado": {**comun, "variable": v, "modelo": m, "codigo": c["codigo"], "conjunto": cj},
                       "salida": str(par["carpeta_metricas"] / nombre_archivo(v, cj, c["codigo"]))})
    for t in tareas:
        t["huella"] = huella_archivo(Path(t["prediccion"]))
    return tareas


def vigente(t: dict, par: dict) -> bool:
    """Las métricas guardadas sirven si salen de la misma tabla de predicciones, de los mismos scripts 25, 22 y 18 y con
    los mismos parámetros."""
    salida = Path(t["salida"])
    if not salida.exists():
        return False
    meta = leer_meta(salida)
    return (meta.get("huella_predicciones") == t["huella"] and meta.get("huella_script") == t["huella_script"]
            and meta.get("huella_script_18") == t["huella_18"] and meta.get("semilla") == str(par["semilla"])
            and meta.get("remuestreos") == str(par["sorteos"]) and meta.get("version_tablas") == t["version"]
            and meta.get("probabilidad_minima_logit") == repr(par["p_min"]))


def calcular_metricas(tareas: list[dict], par: dict) -> list[dict]:
    """Las tablas de métricas que faltan, en paralelo; devuelve las que no se guardaron por fallar una verificación."""
    pendientes = [t for t in tareas if not vigente(t, par)]
    print(f"{len(tareas)} tablas de predicciones para medir (los modelos completos y las elegidas); {len(pendientes)} sin "
          f"métricas al día. Hasta {par['procesadores']} a la vez.", flush=True)
    fallidas = []
    if pendientes:
        with ProcessPoolExecutor(max_workers=min(par["procesadores"], len(pendientes))) as procesos:
            futuros = [procesos.submit(calcular_tabla_25, t) for t in pendientes]
            for i, f in enumerate(as_completed(futuros), 1):
                r = f.result()
                print(f"[{i}/{len(pendientes)}] {r['nombre'].removesuffix('.parquet')}: "
                      + (f"guardada ({r['segundos']:.0f} s)" if r["guardada"] else "NO SE GUARDÓ (falló una verificación)"),
                      flush=True)
                if not r["guardada"]:
                    fallidas.append(r)
    return fallidas


def leer_metricas(tareas: list[dict], par: dict) -> dict:
    """(conjunto, variable, modelo) → (tabla de remuestreos, información), con lo que está al día."""
    res = {}
    for t in tareas:
        if vigente(t, par):
            tabla = pq.read_table(t["salida"])
            res[(t["nombre"], t["variable"], t["modelo"])] = (
                tabla.to_pandas().sort_values("remuestreo").reset_index(drop=True),
                {k.decode(): x.decode() for k, x in tabla.schema.metadata.items()}, t["codigo"])
    return res


def leer_antes() -> dict:
    """Lo que dio cada comparación con los valores de la A (D74), de reportes/22_comparaciones.csv."""
    if not CSV_22.exists():
        return {}
    numero = lambda x: float(x.replace(",", ".")) if x not in ("", None) else float("nan")
    t = pd.read_csv(CSV_22, sep=";", dtype=str, encoding="utf-8-sig", keep_default_na=False)
    return {(f["tipo"], f["variable"], f["modelo"], f["nombre"], f["desde"], f["medida"]):
            (numero(f["valor"]), numero(f["inferior"]), numero(f["superior"]), f["veredicto"]) for _, f in t.iterrows()}


def comparar(par: dict, res: dict, s22, s18) -> tuple[list[dict], list[str]]:
    """Las comparaciones de D87 con lo calculado. Devuelve las filas y los pares con casos distintos."""
    filas, malos = [], []
    antes = leer_antes()
    margenes = {"auprc": par["margen_auprc"], "auroc": par["margen_auroc"]}

    def agregar(tipo, v, m, nombre, desde, codigo, c, vueltas, veredicto, lectura, medidas=(CAIDA_PRC, CAIDA_ROC),
                con_margen=True, clave_antes=None):
        for medida, clave, unidad in [(medidas[0], "auprc", "proporción"), (medidas[1], "auroc", "puntos")]:
            x, lo, hi = c[clave]
            a = antes.get((*clave_antes, medida)) if clave_antes else None
            filas.append({"tipo": tipo, "variable": v, "modelo": m, "nombre": nombre, "desde": desde, "codigo": codigo,
                          "medida": medida, "unidad": unidad, "valor": x, "inferior": lo, "superior": hi,
                          "margen": margenes[clave] if con_margen else None, "veredicto": veredicto, "lectura": lectura,
                          "vueltas": vueltas[clave], "antes": a})

    def pareja(a, b, nombre) -> bool:
        if a[1]["casos"] != b[1]["casos"]:
            malos.append(nombre)
        return True

    for v in par["variables"]:
        for m in ORDEN_MODELOS:
            a = res.get((COMPLETO, v, m))
            if a is None:
                continue
            for s in SUBCONJUNTOS:  # D79, cada subconjunto con su propio ajuste
                x = res.get((s, v, m))
                if x is None:
                    continue
                pareja(x, a, f"{v} {m} {s}")
                c = s22.caidas(x[0], a[0], par, s18)
                agregar("SUBCONJUNTO_AJUSTADO", v, m, s, COMPLETO, x[2], c, s22.por_vueltas(x[1], a[1]),
                        s18.veredicto_lista(c["auprc"], c["auroc"], par),
                        s22.leer_intervalo(*c["auprc"][1:], "el completo es mejor", "el subconjunto es mejor"),
                        clave_antes=("SUBCONJUNTO", v, m, s, COMPLETO) if s != "HIPOTESIS" else None)
            if m == "LR":
                at = res.get((COMPLETO + TRAMOS, v, m))
                if at is not None:  # el completo con tramos frente al de siempre: solo informa
                    pareja(at, a, f"{v} {m} {COMPLETO + TRAMOS}")
                    pa_, pb = at[0]["AUPRC"].to_numpy(), a[0]["AUPRC"].to_numpy()
                    mej, dif = pa_ / pb - 1, at[0]["AUROC"].to_numpy() - a[0]["AUROC"].to_numpy()
                    c = {"auprc": (float(mej[0]), *s18.intervalo(mej[1:], par["confianza"])),
                         "auroc": (float(dif[0]), *s18.intervalo(dif[1:], par["confianza"]))}
                    vt_, va = json.loads(at[1]["por_vuelta"]), json.loads(a[1]["por_vuelta"])
                    ks = sorted(va, key=int)
                    agregar("TRAMOS_COMPLETO", v, m, COMPLETO + TRAMOS, COMPLETO, at[2], c,
                            {"auprc": [vt_[k][0] / va[k][0] - 1 for k in ks], "auroc": [vt_[k][1] - va[k][1] for k in ks]},
                            "solo informa", s22.leer_intervalo(*c["auprc"][1:], "con tramos es mejor", "sin tramos es mejor"),
                            medidas=(MEJORA_PRC, MEJORA_ROC), con_margen=False)
                    for s in SUBCONJUNTOS:  # D79 en la forma con tramos: los dos con la misma forma
                        x = res.get((s + TRAMOS, v, m))
                        if x is None:
                            continue
                        pareja(x, at, f"{v} {m} {s + TRAMOS}")
                        c = s22.caidas(x[0], at[0], par, s18)
                        agregar("SUBCONJUNTO_TRAMOS", v, m, s + TRAMOS, COMPLETO + TRAMOS, x[2], c, s22.por_vueltas(x[1], at[1]),
                                s18.veredicto_lista(c["auprc"], c["auroc"], par),
                                s22.leer_intervalo(*c["auprc"][1:], "el completo es mejor", "el subconjunto es mejor"))
            sf = res.get(("SIN_FILTRO", v, m))  # D64, la sin filtro con su propio ajuste
            if sf is not None:
                pareja(a, sf, f"{v} {m} SIN_FILTRO")
                c = s22.caidas(a[0], sf[0], par, s18)
                agregar("SIN_FILTRO_AJUSTADA", v, m, COMPLETO, "SIN_FILTRO", sf[2], c, s22.por_vueltas(a[1], sf[1]),
                        s18.veredicto_lista(c["auprc"], c["auroc"], par),
                        s22.leer_intervalo(*c["auprc"][1:], "la sin filtro es mejor", "la A es mejor"),
                        clave_antes=("SIN_FILTRO", v, m, COMPLETO, "SIN_FILTRO"))
            fr = res.get(("FRECUENTES", v, m))  # D75, las más frecuentes con su propio ajuste
            if fr is not None:
                pareja(fr, a, f"{v} {m} FRECUENTES")
                c = s22.caidas(fr[0], a[0], par, s18)
                ver = {"Pierde": "La A la supera", "No pierde": "La A no la supera"}.get(
                    s18.veredicto_lista(c["auprc"], c["auroc"], par), "No se puede afirmar")
                inverso = s22.caidas(a[0], fr[0], par, s18)
                if s18.veredicto_lista(inverso["auprc"], inverso["auroc"], par) == "Pierde":
                    ver = "La A pierde frente a ella (D64)"
                agregar("FRECUENTES_AJUSTADA", v, m, "FRECUENTES", COMPLETO, fr[2], c, s22.por_vueltas(fr[1], a[1]), ver,
                        s22.leer_intervalo(*c["auprc"][1:], "la A es mejor", "las más frecuentes son mejores"),
                        clave_antes=("REFERENCIA", v, m, "FRECUENTES", COMPLETO))
    return filas, malos


def comparar_con_22(res: dict, par: dict) -> tuple[bool, str]:
    """El modelo completo medido aquí y por el script 22: con los mismos remuestreos deben dar lo mismo."""
    carpeta = par["carpeta_metricas"].parent / "ajuste"  # las del script 22: metricas_3.3/ajuste/<variable>__<código>
    distintas, vistas = [], 0
    for (n, v, m), (df, _, codigo) in res.items():
        if n != COMPLETO:
            continue
        ruta = carpeta / f"{v}__{codigo}.parquet"
        if not ruta.exists():
            continue
        vistas += 1
        otra = pq.read_table(ruta).to_pandas().sort_values("remuestreo").reset_index(drop=True)
        if not (len(otra) == len(df) and np.allclose(otra["AUPRC"], df["AUPRC"], rtol=0, atol=1e-12)
                and np.allclose(otra["AUROC"], df["AUROC"], rtol=0, atol=1e-12)):
            distintas.append(f"{v} {m}")
    return not distintas, (f"; distintas: {', '.join(distintas)}" if distintas else f" ({vistas} tablas del script 22)"
                           if vistas else " (no están las del script 22: no se compara)")


# ------------------------------------------------------------------ 7. reportes
def escribir_ajuste_y_registro(filas: list[dict], eleg: dict, elegidas_20: dict, par: dict, s20) -> None:
    vc = s20.valor_csv
    perillas = ["C"] + [p for m in ("RF", "XGB") for p, _, _ in s20.PERILLAS[m]]
    k = par["pliegues"]
    orden = lambda f: (par["variables"].index(f["variable"]), par["conjuntos"].index(f["conjunto"]),
                       ORDEN_MODELOS.index(f["modelo"]), f["codigo"])
    campos = (["variable", "conjunto", "modelo", "codigo"] + perillas
              + ["columnas", "casos", "reingresos", "prevalencia", "AUPRC", "AUPRC_promedio_vueltas", "EE"]
              + [f"AUPRC_vuelta_{i}" for i in range(1, k + 1)]
              + ["AUROC", "Brier", "intercepto", "pendiente", "ceros", "reingresos_ceros", "unos", "candidatas_con_peso",
                 "columnas_con_peso", "minutos", "VALORES_DE_LA_A", "MEJOR", "DENTRO_DEL_LIMITE", "ELEGIDA"])
    salida, registro = [], []
    for f in sorted(filas, key=orden):
        e = eleg.get((f["variable"], f["conjunto"], f["modelo"]))
        a = elegidas_20.get((f["variable"], f["modelo"]))
        lr = f["modelo"] == "LR"
        salida.append({"variable": f["variable"], "conjunto": f["conjunto"], "modelo": f["modelo"], "codigo": f["codigo"],
                       **{p: s20.valor_perilla(p, f["valores"][p]) if p in f["valores"] else "" for p in perillas},
                       "columnas": "|".join(str(r["columnas"]) for r in f["vueltas"]),
                       **{x: vc(f[x]) for x in ["casos", "reingresos", "prevalencia", "AUPRC", "AUPRC_promedio_vueltas", "EE",
                                                 "AUROC", "Brier", "intercepto", "pendiente", "ceros", "reingresos_ceros", "unos"]},
                       **{f"AUPRC_vuelta_{i + 1}": vc(x) for i, x in enumerate(f["AUPRC_vueltas"])},
                       "candidatas_con_peso": vc(float(np.mean([r["candidatas_con_peso"] for r in f["vueltas"]]))) if lr else "",
                       "columnas_con_peso": vc(float(np.mean([r["columnas_con_peso"] for r in f["vueltas"]]))) if lr else "",
                       "minutos": vc(sum(r["segundos"] for r in f["vueltas"]) / 60),
                       "VALORES_DE_LA_A": "" if a is None else vc(a["codigo"] == f["codigo"]),
                       "MEJOR": "" if e is None else vc(e["mejor"] == f["codigo"]),
                       "DENTRO_DEL_LIMITE": "" if e is None else vc(f["codigo"] in e["dentro"]),
                       "ELEGIDA": "" if e is None else vc(e["elegida"] == f["codigo"])})
        for i, r in enumerate(f["vueltas"]):
            registro.append({"variable": f["variable"], "conjunto": f["conjunto"], "modelo": f["modelo"], "codigo": f["codigo"],
                             **{x: vc(r[x]) for x in ["pliegue", "casos_entrenamiento", "reingresos_entrenamiento",
                                                       "casos_validacion", "columnas", "codigos", "columnas_por_pregunta",
                                                       "segundos", "memoria_gb", "iteraciones", "llego_a_la_solucion",
                                                       "columnas_con_peso", "candidatas_con_peso"]},
                             "AUPRC": vc(f["AUPRC_vueltas"][i]), "AUROC": vc(f["AUROC_vueltas"][i]),
                             "fecha": f["fecha"], "commit": f["commit"], "avisos": r["avisos"]})
    s20.escribir_csv(CSV_AJUSTE, campos, salida)
    s20.escribir_csv(CSV_REGISTRO, ["variable", "conjunto", "modelo", "codigo", "pliegue", "casos_entrenamiento",
                                    "reingresos_entrenamiento", "casos_validacion", "columnas", "codigos",
                                    "columnas_por_pregunta", "segundos", "memoria_gb", "iteraciones", "llego_a_la_solucion",
                                    "columnas_con_peso", "candidatas_con_peso", "AUPRC", "AUROC", "fecha", "commit", "avisos"],
                     registro)


def escribir_metricas_y_comparaciones(res: dict, comp: list[dict], par: dict, s18, s20) -> None:
    dec = s18.decimal_csv
    salida = []
    for (n, v, m), (df, meta, codigo) in sorted(res.items(), key=lambda x: (par["variables"].index(x[0][1]),
                                                                           ORDEN_MODELOS.index(x[0][2]), x[0][0])):
        base = {"variable": v, "modelo": m, "conjunto": n, "codigo": codigo}
        cero = df.iloc[0]

        def fila(grupo, metrica, valor, columna=None):
            lo, hi = s18.intervalo(df[columna].to_numpy()[1:], par["confianza"]) if columna else (None, None)
            salida.append({**base, "grupo": grupo, "metrica": metrica, "valor": dec(valor), "inferior": dec(lo),
                           "superior": dec(hi)})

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
    s20.escribir_csv(CSV_METRICAS, ["variable", "modelo", "conjunto", "codigo", "grupo", "metrica", "valor", "inferior",
                                    "superior"], salida)
    vueltas = [f"vuelta_{k}" for k in range(1, par["pliegues"] + 1)]
    s20.escribir_csv(CSV_COMPARACIONES, CAMPOS_COMP + vueltas + CAMPOS_ANTES, [
        {**{k: (dec(f[k]) if k in ("valor", "inferior", "superior", "margen") else f[k]) for k in CAMPOS_COMP},
         **{n: dec(x) for n, x in zip(vueltas, f["vueltas"])},
         **(dict(zip(CAMPOS_ANTES, [dec(f["antes"][0]), dec(f["antes"][1]), dec(f["antes"][2]), f["antes"][3]]))
            if f["antes"] else {k: "" for k in CAMPOS_ANTES})} for f in comp])


def escribir_reporte(ctx: dict, filas: list[dict], ajenas: list[str], eleg: dict, res: dict, comp: list[dict],
                     verif: dict, verif_met: list, fallo: str | None, duracion: float, etapa: str) -> None:
    par, s20, s18, conjuntos, combos = ctx["par"], ctx["s20"], ctx["s18"], ctx["conjuntos"], ctx["combos"]
    num, tabla, entero = s20.num, s20.tabla_md, s20.entero_txt
    pct = lambda x, d=1: s18.pct(x, d)
    git, version = ctx["git"], ctx["version"]
    lin = ["# Ajuste de los hiperparámetros de cada conjunto (script 25)", "",
           f"Última ejecución: etapa `{etapa}`, el {datetime.now():%Y-%m-%d %H:%M}, en {num(duracion / 60, 1)} minutos. Commit "
           f"del código: `{git[0]}` (cambios sin confirmar en los scripts o las reglas de la 3.2 o la 3.3: {git[1]}). Tablas "
           f"para los modelos: versión {version['version']} del {version['fecha']}. Python {platform.python_version()}, numpy "
           f"{np.__version__}, pandas {pd.__version__}, scipy {scipy.__version__}, scikit-learn {sklearn.__version__}, XGBoost "
           f"{xgboost.__version__}. Semilla {par['semilla']}; hasta {par['procesadores']} procesadores; el LASSO, hasta "
           f"{par['procesos_lasso']} ajustes a la vez. Con hospital y sin ponderar, en los cinco pliegues por paciente (D52).", "",
           "Responde a la revisión del profesor guía del 19 de diciembre de 2026 (D87): cada conjunto se ajusta con el mismo "
           "protocolo que la lista A (las combinaciones y la regla del script 20) y se compara con el modelo completo, que es "
           "la elegida del script 20 con la lista A. Ninguna cifra sale del conjunto de prueba. LASSO es la regresión logística "
           "con penalización L1.", ""]
    if fallo:
        lin += [f"**Esta ejecución se detuvo:** {fallo}", ""]
    lin += ["## 1. Verificaciones", ""]
    agregadas = dict(verif)
    for f in filas:
        for k, ok in f["verificaciones"].items():
            agregadas[k] = agregadas.get(k, True) and ok
    textos = {**ctx["s17"].TEXTOS_VUELTA, **ctx["s17"].TEXTOS_COMBINACION, **TEXTOS}
    lin += [f"- {'✓' if ok else '✗ FALLÓ:'} {textos.get(k, k)}" for k, ok in agregadas.items()]
    lin += [f"- {'✓' if ok else '✗ FALLÓ:'} {texto}" for texto, ok in verif_met]
    total = len(esperadas(conjuntos, combos))
    lin += ["", f"Combinaciones guardadas: {len(filas)} de {total}. Una combinación se guarda solo si pasa todas las "
            "verificaciones de su vuelta y de sus predicciones."]
    if ajenas:
        lin += ["", f"Tablas de la carpeta que no corresponden a lo que se espera ahora (no se usan): {', '.join(ajenas[:20])}"
                + (" …" if len(ajenas) > 20 else "") + "."]

    lin += ["", "## 2. Los conjuntos", "",
            "El K10 y el núcleo son los del script 24 (H52); el núcleo de una definición que es igual a su K10 no se entrena "
            "otra vez. Las cinco de la hipótesis son las de la propuesta: "
            + ", ".join(f"`{x}`" for x in par["hipotesis"]) + ". La sin filtro y las más frecuentes son las del script 19 "
            f"(D75). En los conjuntos con tramos, cada numérica del LASSO entra en hasta {par['tramos']} tramos, cortados en los "
            "deciles del entrenamiento de cada vuelta; los cortes repetidos se juntan.", ""]
    filas_c = []
    for (v, cj), d in conjuntos.items():
        if d["igual_a"]:
            filas_c.append([f"`{v}`", cj, f"igual a {d['igual_a']}: no se entrena", "", ""])
            continue
        candidatas = "todas las de la lista" if d["candidatas"] is None else str(len(d["candidatas"]))
        cods = ", ".join(str(x) for x in d["codigos"])
        tramos_txt = ""
        if d["forma"] == "TRAMOS":
            f = next((x for x in filas if (x["variable"], x["conjunto"]) == (v, cj) and x["detalle"].get("tramos")), None)
            if f:
                t1 = f["detalle"]["tramos"][0]
                tramos_txt = "; ".join(f"{n} {k}" for n, k in t1.items())
        filas_c.append([f"`{v}`", cj, candidatas, cods, tramos_txt or "—"])
    lin += [tabla(["Variable", "Conjunto", "Candidatas", "Códigos en las vueltas 1 a 5", "Tramos de cada numérica (vuelta 1)"],
                  filas_c), ""]

    lin += ["## 3. El ajuste de cada conjunto", "",
            "La elegida con la regla del script 20 (D71 a D73) y, al lado, la AUPRC del mismo conjunto con los valores de "
            "la A (la combinación que el script 20 eligió para el modelo completo, que está en la misma grilla): la "
            "diferencia es lo que gana el conjunto con su propio ajuste. Con los mismos pliegues con que se elige: algo "
            "optimista (D70).", ""]
    por = {(f["variable"], f["conjunto"], f["codigo"]): f for f in filas}
    filas_a = []
    for (v, cj, m), e in sorted(eleg.items(), key=lambda x: (par["variables"].index(x[0][0]), par["conjuntos"].index(x[0][1]),
                                                             ORDEN_MODELOS.index(x[0][2]))):
        f = por[(v, cj, e["elegida"])]
        a = ctx["elegidas_20"].get((v, m))
        fa = por.get((v, cj, a["codigo"])) if a else None
        cambio = (f["AUPRC"] / fa["AUPRC"] - 1) if fa else float("nan")
        filas_a.append([f"`{v}`", cj, NOMBRE_MODELO[m], e["elegida"], s20.mostrar_valores(f), num(f["AUPRC"], 4),
                        num(f["EE"], 4), num(f["pendiente"], 2), f"{len(e['dentro'])} de {len(combos[m])}",
                        f"{a['codigo']}: {num(fa['AUPRC'], 4)}" if fa else "—",
                        pct(cambio) if np.isfinite(cambio) else "—"])
    lin += [tabla(["Variable", "Conjunto", "Modelo", "Elegida", "Valores", "AUPRC", "Error estándar", "Pendiente",
                   "Dentro del límite", "Con los valores de la A", "Cambio de la AUPRC"], filas_a) if filas_a
            else "Todavía ninguna: falta terminar algún conjunto.", ""]

    pares = {}
    for f in comp:
        pares.setdefault((f["tipo"], f["variable"], f["modelo"], f["nombre"], f["desde"]), {})[f["medida"]] = f
    tipo = lambda t: [(k, d) for k, d in pares.items() if k[0] == t]
    prc = lambda c: f"{pct(c['valor'])} ({pct(c['inferior'])} a {pct(c['superior'])})"
    roc = lambda c: f"{num(c['valor'], 4, True)} ({num(c['inferior'], 4, True)} a {num(c['superior'], 4, True)})"
    antes_txt = lambda c: "—" if not c["antes"] else f"{pct(c['antes'][0])}; {c['antes'][3]}"
    margen_txt = (f"Márgenes del objetivo específico 3: {pct(par['margen_auprc'], 0)} de AUPRC y {num(par['margen_auroc'], 2)} de "
                  "AUROC. **Pierde** si el intervalo de alguna caída pasa entero su margen; **no pierde** si los dos quedan "
                  "enteros dentro; si no, **no se puede afirmar** (D64 y D79).")
    lin += ["## 4. Los subconjuntos, con su propio ajuste, frente al modelo completo (D79 y D87)", "",
            "Cuánto cae cada subconjunto desde el modelo completo, con los mismos 1.000 remuestreos por paciente. " + margen_txt
            + " La última columna es la misma comparación con los valores de la A (script 22, D74).", ""]
    d79 = tipo("SUBCONJUNTO_AJUSTADO")
    lin += [tabla(["Variable", "Modelo", "Subconjunto", "Elegida", "Caída de la AUPRC (% relativo)", "Caída del AUROC (puntos)",
                   "Veredicto", "Lectura", "Con los valores de la A"],
                  [[f"`{k[1]}`", NOMBRE_MODELO[k[2]], k[3], d[CAIDA_PRC]["codigo"], prc(d[CAIDA_PRC]), roc(d[CAIDA_ROC]),
                    d[CAIDA_PRC]["veredicto"], d[CAIDA_PRC]["lectura"], antes_txt(d[CAIDA_PRC])] for k, d in d79])
            if d79 else "Todavía no hay métricas: corre la etapa metricas cuando terminen los conjuntos.", ""]
    pierden = [f"`{k[1]}` con {NOMBRE_MODELO[k[2]]} ({k[3]})" for k, d in d79 if d[CAIDA_PRC]["veredicto"] == "Pierde"]
    if d79:
        lin += [("**Pierden:** " + "; ".join(pierden) + ". Se informa tal cual y se lleva al profesor guía antes de la 4.1 "
                 "(D79).") if pierden else "Ningún subconjunto ajustado pierde.", ""]

    lin += ["## 5. El LASSO con las numéricas en tramos (observación 2)", "",
            "Primero, el modelo completo con tramos frente al de siempre (solo informa: ¿la forma de las numéricas mejora al "
            "LASSO?). Después, cada subconjunto con tramos frente al completo con tramos, los dos con la misma forma y cada "
            "uno con su propio C. " + margen_txt, ""]
    t_c = tipo("TRAMOS_COMPLETO")
    if t_c:
        lin += [tabla(["Variable", "Elegida", "Mejora de la AUPRC (% relativo)", "Mejora del AUROC (puntos)", "Lectura"],
                      [[f"`{k[1]}`", d[MEJORA_PRC]["codigo"], prc(d[MEJORA_PRC]), roc(d[MEJORA_ROC]), d[MEJORA_PRC]["lectura"]]
                       for k, d in t_c]), ""]
    t_s = tipo("SUBCONJUNTO_TRAMOS")
    lin += [tabla(["Variable", "Subconjunto", "Elegida", "Caída de la AUPRC (% relativo)", "Caída del AUROC (puntos)",
                   "Veredicto", "Lectura"],
                  [[f"`{k[1]}`", k[3], d[CAIDA_PRC]["codigo"], prc(d[CAIDA_PRC]), roc(d[CAIDA_ROC]), d[CAIDA_PRC]["veredicto"],
                    d[CAIDA_PRC]["lectura"]] for k, d in t_s]) if t_s else "Todavía no hay métricas de los conjuntos con tramos.", ""]

    lin += ["## 6. La lista A frente a la sin filtro y a las más frecuentes, cada una con su propio ajuste (D64, D75 y D87)", "",
            "La A desde la sin filtro, con la regla de D64; las más frecuentes desde la A, con la regla al revés (D75): la A "
            "**la supera** si el intervalo de alguna caída pasa entero el margen; **no la supera** si los dos quedan dentro; si "
            "no, **no se puede afirmar**; si las más frecuentes fueran mejores que la A más allá del margen, **la A pierde "
            "frente a ella**. Las cinco listas al azar quedan con los valores de la A (D74). La última columna es la misma "
            "comparación con los valores de la A (script 22).", ""]
    t3 = tipo("SIN_FILTRO_AJUSTADA") + tipo("FRECUENTES_AJUSTADA")
    lin += [tabla(["Variable", "Modelo", "Comparación", "Elegida de la lista", "Caída de la AUPRC (% relativo)",
                   "Caída del AUROC (puntos)", "Veredicto", "Lectura", "Con los valores de la A"],
                  [[f"`{k[1]}`", NOMBRE_MODELO[k[2]], "la A desde la sin filtro" if k[0] == "SIN_FILTRO_AJUSTADA"
                    else "las más frecuentes desde la A", d[CAIDA_PRC]["codigo"], prc(d[CAIDA_PRC]), roc(d[CAIDA_ROC]),
                    d[CAIDA_PRC]["veredicto"], d[CAIDA_PRC]["lectura"], antes_txt(d[CAIDA_PRC])] for k, d in t3])
            if t3 else "Todavía no hay métricas de las listas.", ""]
    alerta = [f"`{k[1]}` con {NOMBRE_MODELO[k[2]]}" for k, d in t3 if d[CAIDA_PRC]["veredicto"] in ("Pierde",
                                                                                                    "La A pierde frente a ella (D64)")]
    if t3:
        lin += [("**La A pierde:** " + "; ".join(alerta) + ". Se lleva al profesor guía (D64).") if alerta
                else "La A no pierde frente a ninguna de las dos listas ajustadas.", ""]

    filas_m = []
    for (n, v, m), (df, meta, codigo) in sorted(res.items(), key=lambda x: (par["variables"].index(x[0][1]),
                                                                           ORDEN_MODELOS.index(x[0][2]), x[0][0])):
        c = df.iloc[0]
        iv = {k: s18.intervalo(df[k].to_numpy()[1:], par["confianza"]) for k in PRINCIPALES}
        filas_m.append([f"`{v}`", NOMBRE_MODELO[m], n, codigo, entero(meta["casos"]),
                        s18.con_intervalo(c["AUPRC"], *iv["AUPRC"], decimales=4), num(c["AUPRC"] / c["prevalencia"], 2),
                        s18.con_intervalo(c["AUROC"], *iv["AUROC"]),
                        s18.con_intervalo(c["intercepto"], *iv["intercepto"], signo=True),
                        s18.con_intervalo(c["pendiente"], *iv["pendiente"], decimales=2),
                        f"{entero(meta['ceros'])} ({entero(meta['reingresos_ceros'])})"])
    lin += ["## 7. Las métricas de cada tabla", "",
            "Entre paréntesis, el intervalo de los remuestreos por paciente. El cociente es la AUPRC dividida por la prevalencia. "
            "Intercepto con el logit como offset (ideal 0) y pendiente (ideal 1) (D43). La última columna, los casos con "
            "probabilidad 0 y, entre paréntesis, cuántos reingresaron (D67).", "",
            tabla(["Variable", "Modelo", "Conjunto", "Combinación", "Casos", "AUPRC", "Cociente", "AUROC", "Intercepto",
                   "Pendiente", "Casos en 0 (reingresan)"], filas_m) if filas_m else "Todavía no hay métricas.", ""]

    faltan = []
    for m in ORDEN_MODELOS:
        for (v, cj), d in conjuntos.items():
            if d["igual_a"] or m not in modelos_de(cj):
                continue
            n = sum(1 for f in filas if (f["variable"], f["conjunto"], f["modelo"]) == (v, cj, m))
            if n < len(combos[m]):
                faltan.append([NOMBRE_MODELO[m], f"`{v}`", cj, f"{n} de {len(combos[m])}"])
    lin += ["## 8. Lo que falta", "",
            tabla(["Modelo", "Variable", "Conjunto", "Guardadas"], faltan) if faltan
            else f"Nada: están las {len(filas)} combinaciones.", ""]
    s20.escribir_texto(REPORTE, "\n".join(lin) + "\n")


def rehacer_salidas(ctx: dict, verif: dict, fallo: str | None, inicio: float, etapa: str, fallidas=()) -> dict:
    """Rehace los cinco reportes desde las tablas guardadas: el ajuste y, con las métricas que estén al día, las
    comparaciones."""
    par = ctx["par"]
    filas, ajenas = leer_guardadas(par, esperadas(ctx["conjuntos"], ctx["combos"]), ctx["version"])
    eleg = elecciones(filas, ctx["conjuntos"], ctx["combos"], par, ctx["s20"])
    escribir_ajuste_y_registro(filas, eleg, ctx["elegidas_20"], par, ctx["s20"])
    tareas = tareas_metricas(par, ctx["elegidas_20"], eleg, ctx["conjuntos"], ctx["combos"], ctx["version"], ctx["git"],
                             ctx["huellas"], ctx["s17"], ctx["s20"])
    res = leer_metricas(tareas, par)
    comp, malos = comparar(par, res, ctx["s22"], ctx["s18"])
    verif_met = []
    if res or fallidas:
        for clave in ["informacion", "casos", "sklearn", "calibracion"]:
            malas = [f"{k[1]} {k[2]} {k[0]}" for k, (_, meta, _) in res.items()
                     if not json.loads(meta["verificaciones"]).get(clave, False)]
            malas += [r["nombre"] for r in fallidas if not r["verificaciones"].get(clave, True)]
            verif_met.append((TEXTOS_METRICAS[clave] + (f" (fallan: {', '.join(sorted(set(malas)))})" if malas else
                                                        f" ({len(res)} tablas)"), not malas))
        huellas = {(meta["huella_pacientes"], meta["huella_remuestreo_1"], meta["semilla"], meta["remuestreos"])
                   for _, meta, _ in res.values()}
        del_22 = set()
        carpeta_22 = par["carpeta_metricas"].parent / "ajuste"
        for ruta in sorted(carpeta_22.glob("*.parquet"))[:1] if carpeta_22.exists() else []:
            meta = leer_meta(ruta)
            del_22.add((meta.get("huella_pacientes"), meta.get("huella_remuestreo_1"), meta.get("semilla"), meta.get("remuestreos")))
        verif_met.append((TEXTOS_METRICAS["remuestreos"] + ("" if del_22 else " (no están las del script 22: solo entre las de aquí)"),
                          len(huellas) <= 1 and (not del_22 or not huellas or huellas == del_22)))
        ok22, detalle = comparar_con_22(res, par)
        verif_met.append((TEXTOS_METRICAS["completo_22"] + detalle, ok22))
        verif_met.append((TEXTOS_METRICAS["mismos_casos"] + (f" (distintos: {', '.join(malos)})" if malos else ""), not malos))
    escribir_metricas_y_comparaciones(res, comp, par, ctx["s18"], ctx["s20"])
    escribir_reporte(ctx, filas, ajenas, eleg, res, comp, verif, verif_met, fallo, time.time() - inicio, etapa)
    return {"filas": filas, "eleg": eleg, "res": res, "comp": comp, "verif_met": verif_met, "ajenas": ajenas}


# ------------------------------------------------------------------ principal
def leer_argumentos(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Ajusta los hiperparámetros de cada conjunto de la 3.3 (D87).")
    p.add_argument("--etapa", required=True, choices=ETAPAS, help="ajuste, reporte o metricas")
    p.add_argument("--modelos", help="Solo estos modelos, en este orden, separados por coma (por ejemplo, LR o XGB,RF)")
    p.add_argument("--conjuntos", help="Solo estos conjuntos, en este orden, separados por coma (por ejemplo, K10,HIPOTESIS)")
    p.add_argument("--variables", help="Solo estas variables, separadas por coma")
    return p.parse_args(argv)


def main(argv=None) -> None:
    args = leer_argumentos(argv)
    inicio = time.time()
    s22, s21, s20, s17, s18 = cargar_scripts()
    par = cargar_parametros(s21, s20, s17, s18)
    col = s17.cargar_predictoras(par)
    modelos = args.modelos.split(",") if args.modelos else ORDEN_MODELOS
    variables = args.variables.split(",") if args.variables else par["variables"]
    pedidos = args.conjuntos.split(",") if args.conjuntos else par["conjuntos"]
    if set(modelos) - set(ORDEN_MODELOS) or set(variables) - set(par["variables"]) or set(pedidos) - set(par["conjuntos"]):
        raise SystemExit(f"Modelos posibles: {', '.join(ORDEN_MODELOS)}; variables: {', '.join(par['variables'])}; "
                         f"conjuntos: {', '.join(par['conjuntos'])} (conjuntos_25).")
    print(f"Etapa {args.etapa}. Comprobando la versión de las tablas y las elegidas del script 20...", flush=True)
    version = s17.comprobar_version()
    git = s20.estado_git()
    h25, h22, h18 = s17.sha256(Path(__file__)), s17.sha256(SCRIPT_22), s17.sha256(s20.SCRIPT_18)
    huellas = {"25": h25, "21": s17.sha256(SCRIPT_21), "20": s17.sha256(s21.SCRIPT_20), "17": s17.sha256(s20.SCRIPT_17),
               "18": h18, "metricas": hashlib.sha256(f"{h25}|{h22}".encode()).hexdigest()}
    combos = s20.todas_las_combinaciones(par)
    elegidas_20, _ = s21.comprobar_elegidas(s20, s17, par, version)
    verif = {"combinaciones": s20.verificar_combinaciones(combos, par)}
    datos = s17.cargar_datos(par, col)
    print(f"Tablas leídas: {s17.fmt(len(datos['casos']))} casos y {s17.fmt(datos['pares'])} pares caso–código "
          f"({time.time() - inicio:.0f} s).", flush=True)
    conjuntos, verif["listas"] = definir_conjuntos(par, datos, col, s21)
    ctx = {"par": par, "s22": s22, "s21": s21, "s20": s20, "s17": s17, "s18": s18, "conjuntos": conjuntos, "combos": combos,
           "elegidas_20": elegidas_20, "version": version, "git": git, "huellas": huellas}
    por_codigo = {c["codigo"]: c for cs in combos.values() for c in cs}

    def salir(fallo: str) -> SystemExit:
        rehacer_salidas(ctx, verif, fallo, inicio, args.etapa)
        return SystemExit(f"{fallo} Revise {REPORTE}.")

    if not all(verif.values()):
        raise salir("Las combinaciones o las listas no cumplen sus reglas.")
    if args.etapa == "reporte":
        rehacer_salidas(ctx, verif, None, inicio, args.etapa)
        print(f"Listo. Reporte: {REPORTE}", flush=True)
        return
    if args.etapa == "metricas":
        r = rehacer_salidas(ctx, verif, None, inicio, args.etapa)
        tareas = tareas_metricas(par, elegidas_20, r["eleg"], conjuntos, combos, version, git, huellas, s17, s20)
        fallidas = calcular_metricas(tareas, par)
        r = rehacer_salidas(ctx, verif, None, inicio, args.etapa, fallidas)
        for f in r["comp"]:  # para ver los veredictos en la salida, sin abrir el reporte
            if f["medida"] in (CAIDA_PRC, MEJORA_PRC):
                print(f"  {f['tipo']} {f['variable']} {f['modelo']} {f['nombre']} ({f['codigo']}): {f['veredicto']} "
                      f"(AUPRC {f['valor'] * 100:+.1f} %, {f['inferior'] * 100:.1f} a {f['superior'] * 100:.1f})", flush=True)
        if fallidas or not all(ok for _, ok in r["verif_met"]):
            raise SystemExit(f"Falló una verificación de las métricas: revise {REPORTE}.")
        print(f"Listo en {(time.time() - inicio) / 60:.1f} minutos. Reporte: {REPORTE}", flush=True)
        return

    def cerrar(v, cj, c, vd, y, prob, filas_v, vc, vv, vueltas) -> None:
        cjd = conjuntos[(v, cj)]
        medidas = s20.medir(y, prob, vd["pliegue"], par, s18) if vc["probabilidades"] else {}
        vc["sklearn"] = bool(medidas) and s20.coincide_sklearn(y, prob, medidas)
        todas = {**vv, **vc}
        for k, ok in todas.items():
            verif[k] = verif.get(k, True) and ok
        if not all(todas.values()):
            raise salir(f"Falló una verificación en {v} {cj} {c['codigo']}: no se guardó.")
        for r, a, b in zip(filas_v, medidas["AUPRC_vueltas"], medidas["AUROC_vueltas"]):
            r.update(AUPRC=a, AUROC=b)
        detalle = {"base": cjd["base"], "forma": cjd["forma"], "variables": cjd["sub"]["variables"] if cjd["sub"] else None,
                   "codigos_por_vuelta": [vt["codigos"] for vt in vueltas],
                   "columnas_por_vuelta": [vt["columnas"] for vt in vueltas],
                   "tramos": [vt.get("tramos", {}) for vt in vueltas] if cjd["forma"] == "TRAMOS" else None}
        guardar(v, cj, cjd, c, vd, prob, filas_v, medidas, todas, detalle, par, git, version, huellas)
        print(f"    {v} {cj} {c['codigo']}: AUPRC {medidas['AUPRC']:.4f} (error estándar {medidas['EE']:.4f}), AUROC "
              f"{medidas['AUROC']:.3f}, pendiente {medidas['pendiente']:.2f}", flush=True)

    for m in modelos:
        for v in variables:
            pend = {}
            for cj in pedidos:
                d = conjuntos[(v, cj)]
                if d["igual_a"] is not None or m not in modelos_de(cj):
                    continue
                for c in combos[m]:
                    ruta = par["carpeta_conjuntos"] / nombre_archivo(v, cj, c["codigo"])
                    e = estado(ruta, v, cj, c, d, par, version)
                    if e == "distinta":
                        raise salir(f"{ruta} se hizo con otra combinación, otro conjunto, otra semilla, otra versión de las "
                                    "tablas u otro número de procesadores (H47): muévala fuera de la carpeta antes de seguir.")
                    if e == "falta":
                        pend.setdefault(cj, []).append(c)
            if not pend:
                print(f"{v}, {NOMBRE_MODELO[m]}: ya está todo guardado en {', '.join(pedidos)}.", flush=True)
                continue
            print(f"{v}, {NOMBRE_MODELO[m]}: " + "; ".join(f"{cj} {len(cs)}" for cj, cs in pend.items()) + " por entrenar.",
                  flush=True)
            vd = s17.preparar_variable(datos, v)
            y = vd["y"].astype(np.float64)
            if m == "LR":
                preparadas = {}
                for cj in pend:
                    vueltas, vv = preparar_conjunto(vd, datos, col, par, s21, s20, s17, conjuntos[(v, cj)], True)
                    if not all(vv.values()):
                        raise salir(f"Falló una verificación de las matrices de {v} {cj}: no se entrenó.")
                    for vt in vueltas:
                        # Como en el script 21: fit ordena en su lugar los índices de columna, y en los procesos la matriz
                        # es de solo lectura; se ordenan aquí, una vez. X_val no se toca.
                        vt["X_ent"].sum_duplicates()
                    preparadas[cj] = (vueltas, vv)

                def al_terminar(cj, codigo, por_vuelta):
                    c = por_codigo[codigo]
                    vueltas, vv = preparadas[cj]
                    resultados = {(cj, k): r for k, r in por_vuelta.items()}
                    prob, filas_v, vc = s21.armar_lasso(c, vd, vueltas, resultados, cj, par, s20)
                    cerrar(v, cj, c, vd, y, prob, filas_v, vc, vv, vueltas)

                entrenar_lasso([(cj, c) for cj, cs in pend.items() for c in cs], preparadas, par, s20, s17, al_terminar)
                del preparadas
            else:
                for cj, cs in pend.items():
                    print(f"  {cj}: armando las matrices de las {par['pliegues']} vueltas...", flush=True)
                    vueltas, vv = preparar_conjunto(vd, datos, col, par, s21, s20, s17, conjuntos[(v, cj)], False)
                    if not all(vv.values()):
                        raise salir(f"Falló una verificación de las matrices de {v} {cj}: no se entrenó.")
                    for c in cs:
                        print(f"  [{v} {cj}] {c['codigo']}: {s20.mostrar_valores(c)}", flush=True)
                        prob, filas_v, vc, _ = s20.entrenar(c, vd, vueltas, par, s17)
                        cerrar(v, cj, c, vd, y, prob, filas_v, vc, vv, vueltas)
                    del vueltas
            r = rehacer_salidas(ctx, verif, None, inicio, args.etapa)
            for cj in pend:
                e = r["eleg"].get((v, cj, m))
                if e:
                    print(f"{v} {cj}, {NOMBRE_MODELO[m]}: la mejor es {e['mejor']}; se elige {e['elegida']}.", flush=True)
    rehacer_salidas(ctx, verif, None, inicio, args.etapa)
    print(f"Listo en {(time.time() - inicio) / 60:.1f} minutos. Reporte: {REPORTE}", flush=True)


if __name__ == "__main__":
    main()
