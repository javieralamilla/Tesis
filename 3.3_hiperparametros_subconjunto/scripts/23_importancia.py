"""Importancia por permutación de cada candidata (actividad 3.3, script 23).

Paso 3 de D69, antes de la votación (D76, D77, D80 y D85). Mide en qué se apoya cada modelo elegido, con el hospital y sin
él: con el modelo de cada vuelta ya entrenado, desordena una candidata entre los casos del pliegue de validación, predice
de nuevo y mira cuánto cae la AUPRC. Cuanto más cae, más usaba el modelo esa candidata.

  1. Modelos. La combinación elegida de cada variable y modelo (H48), con la lista A de cada vuelta, en los mismos cinco
     pliegues por paciente. Sin hospital se quitan sus columnas y nada más cambia. Con hospital, las predicciones deben
     ser las que guardó el script 20 para la elegida; si no, se detiene.
  2. Qué se desordena. Cada candidata del script 19 (las variables y los códigos de la lista de todo el desarrollo, D80),
     con todas sus columnas juntas; cada grupo de casi iguales, entero (D77), y todos los códigos a la vez, que solo
     informa (D85). Un código que no está en la lista de una vuelta cae 0 en esa vuelta: ese modelo no lo tiene (D80).
  3. Cómo. Cinco repeticiones por vuelta, con la semilla [2026, vuelta, número, repetición]. El número es el orden de la
     candidata en la tabla del script 19 con hospital, así que el desorden es el mismo en los tres modelos y con y sin
     hospital. Un grupo lleva 1000 más el menor número de sus miembros, y todos los códigos juntos, el 2000.
  4. El atajo. Solo se vuelve a predecir a los casos que cambian: a los demás el modelo les daría lo mismo. En cada vuelta
     se comprueba, con tres desórdenes, que da lo mismo que predecir a todos. Para eso el Random Forest suma sus árboles
     siempre en el mismo orden: scikit-learn los suma en el orden en que terminan, y un caso predicho aparte podía quedar
     separado en el último decimal de otro con las mismas variables, lo que movía la AUPRC (H50).
  5. La caída. La de la AUPRC, como proporción de la del pliegue sin desordenar, y la del AUROC, en puntos. La importancia
     es el promedio de las 25 caídas (5 repeticiones en 5 vueltas); al lado van su error estándar entre vueltas y en
     cuántas vueltas es positiva. No elige nada: la votación la hace el script 24 (D78).
  6. Salida. Una tabla por variable, modelo y versión (con o sin hospital) con cada caída, fuera de Git; las predicciones
     sin hospital, que lee el script 22 para repetir H44 (D84), y reportes/23_importancias.csv, 23_registro.csv y
     23_importancia.md, rehechos desde las tablas guardadas.

Si se corta, el mismo comando sigue con lo que falta. XGBoost y el Random Forest usan los procesadores de la 3.2; el LASSO
se entrena con cada ajuste en su propio proceso, como en el script 21. Nunca abre el conjunto de prueba.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65 y dentro de tmux):
    python 3.3_hiperparametros_subconjunto/scripts/23_importancia.py
    python 3.3_hiperparametros_subconjunto/scripts/23_importancia.py --solo-reporte
"""

import argparse
import importlib.util
import json
import os
import time
import warnings
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import scipy.sparse as sp
import sklearn
import xgboost
from joblib import Parallel, delayed
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
SCRIPT_21 = ACTIVIDAD / "scripts" / "21_entrenamiento.py"
PARAMETROS = ACTIVIDAD / "reglas" / "parametros.csv"
REPORTE = ACTIVIDAD / "reportes" / "23_importancia.md"
CSV_IMPORTANCIAS = ACTIVIDAD / "reportes" / "23_importancias.csv"
CSV_REGISTRO = ACTIVIDAD / "reportes" / "23_registro.csv"

ORDEN_MODELOS = ["XGB", "LR", "RF"]  # como en el script 21: el más rápido primero y el más largo al final
MODELOS_REPORTE = ["XGB", "RF", "LR"]
NOMBRE_MODELO = {"XGB": "XGBoost", "RF": "Random Forest", "LR": "LASSO"}
VERSIONES = ["CON", "SIN"]
NUMERO_GRUPOS, NUMERO_CODIGOS = 1000, 2000
TODOS_LOS_CODIGOS = "TODOS LOS CODIGOS"
TOLERANCIA = 1e-12  # H37: el Random Forest suma los votos en el orden en que terminan los árboles
PRIMERAS = 15       # cuántas muestra el reporte
MAXIMO_POR_TANDA = 40  # unidades que se desordenan y predicen de una vez
COLUMNAS_TABLA = ["CANDIDATA", "TIPO", "NUMERO", "PLIEGUE", "REPETICION", "EN_LA_LISTA", "CASOS_CAMBIADOS", "CAIDA_AUPRC",
                  "CAIDA_AUROC"]
TEXTOS = {
    "elegidas": "Cada variable y modelo usa la combinación que el script 20 eligió y guardó (D74)",
    "unidades": "Se desordena cada candidata del script 19, cada grupo de casi iguales y todos los códigos juntos, cada uno con su número (D77, D80 y D85)",
    "valores": "Cada modelo se entrenó con los valores de la elegida y los fijos de la 3.2, sin ponderar, leídos de vuelta desde el modelo",
    "igual_al_20": "Con hospital, cada modelo entrenado otra vez da las predicciones que guardó el script 20 para la elegida",
    "sin_hospital": "Sin hospital, la matriz pierde solo las columnas de HOSPITAL",
    "presentes": "En cada vuelta están los códigos que trae su lista, y cada columna es de una sola candidata o de un código que no compite (D80)",
    "atajo": "Predecir solo a los casos que cambian da lo mismo que predecir a todos (tres desórdenes por vuelta)",
    "intactas": "Al desordenar cambian solo las columnas de la candidata, y a cada caso le tocan las de un mismo caso (tres desórdenes por vuelta)",
    "sklearn": "La AUPRC y el AUROC de cada pliegue sin desordenar coinciden con las funciones de scikit-learn",
    "sin_peso": "En el LASSO, una candidata con todos sus pesos en 0 cae exactamente 0 (D76)",
    "completa": "Cada candidata, grupo o conjunto tiene todas sus repeticiones en las cinco vueltas",
    "una_por_caso": "Cada caso con dato tiene exactamente una probabilidad, de la vuelta en que estuvo en validación",
    "probabilidades": "Las probabilidades están entre 0 y 1, sin valores vacíos",
}


# ------------------------------------------------------------------ 1. scripts y parámetros
def cargar_modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cargar_parametros(s21, s20, s17, s18) -> dict:
    """Los del script 21 (con los de la 3.2, el ajuste y las elegidas), más las repeticiones y las dos carpetas del 23."""
    par = s21.cargar_parametros(s20, s17, s18)
    filas = {f["parametro"]: f["valor"].strip() for f in s17.leer_csv(PARAMETROS)}
    for nombre in ["repeticiones_permutacion", "carpeta_importancias", "carpeta_predicciones_sin_hospital"]:
        if nombre not in filas:
            raise SystemExit(f"Falta el parámetro '{nombre}' en {PARAMETROS}.")
    par.update(repeticiones=int(filas["repeticiones_permutacion"]), carpeta_importancias=RAIZ / filas["carpeta_importancias"],
               carpeta_sin_hospital=RAIZ / filas["carpeta_predicciones_sin_hospital"])
    if par["repeticiones"] < 1:
        raise SystemExit("repeticiones_permutacion debe ser al menos 1.")
    return par


# ------------------------------------------------------------------ 2. qué se desordena
def cargar_unidades(par: dict, datos: dict, version: dict, s20) -> dict:
    """(variable, versión) → lo que se desordena: las candidatas del script 19, sus grupos y todos los códigos juntos. Cada
    uno con su nombre, su tipo, su número para la semilla y las etiquetas de sus miembros en las matrices."""
    ruta = par["carpeta_insumos"] / "candidatas.parquet"
    if not ruta.exists():
        raise SystemExit(f"No está {ruta}: hay que correr antes el script 19 (D80).")
    meta = s20.leer_meta(ruta)
    if (meta.get("semilla"), meta.get("lista_elegida"), meta.get("version_tablas")) != (
            str(par["semilla"]), par["lista_elegida"], version["version"]):
        raise SystemExit(f"{ruta.name} no se hizo con la semilla, la lista elegida y la versión de las tablas de ahora.")
    t = pd.read_parquet(ruta)
    indice = {tr: i for i, tr in enumerate(datos["triples"])}
    vueltas = range(1, par["pliegues"] + 1)
    unidades = {}
    for v in par["variables"]:
        con = t[(t["VARIABLE"] == v) & (t["HOSPITAL"] == "CON")].sort_values("ORDEN")
        numero = dict(zip(con["CANDIDATA"], con["ORDEN"].astype(int)))  # el mismo número con y sin hospital
        for h in VERSIONES:
            g = t[(t["VARIABLE"] == v) & (t["HOSPITAL"] == h)].sort_values("ORDEN")
            etiqueta, lista = {}, []
            for f in g.to_dict("records"):
                n = f["CANDIDATA"]
                codigo = f["TIPO"] == "CODIGO"
                etiqueta[n] = f"codigo {indice[(f['BLOQUE'], f['NIVEL'], f['CODIGO'])]}" if codigo else n
                lista.append({"nombre": n, "tipo": f["TIPO"], "numero": numero[n], "miembros": [n], "etiquetas": [etiqueta[n]],
                              "columnas": int(f["COLUMNAS"]), "en_vuelta": {k: bool(f[f"EN_PLIEGUE_{k}"]) for k in vueltas}})
            for _, x in g[g["GRUPO"].notna()].groupby("GRUPO"):
                miembros = sorted(x["CANDIDATA"], key=numero.get)
                lista.append({"nombre": " + ".join(miembros), "tipo": "GRUPO", "numero": NUMERO_GRUPOS + numero[miembros[0]],
                              "miembros": miembros, "etiquetas": [etiqueta[n] for n in miembros]})
            lista.append({"nombre": TODOS_LOS_CODIGOS, "tipo": "CODIGOS", "numero": NUMERO_CODIGOS, "miembros": [], "etiquetas": []})
            unidades[(v, h)] = lista
    return unidades


def comprobar_unidades(par: dict, col: dict, datos: dict, unidades: dict) -> bool:
    """Las candidatas son las predictoras (sin HOSPITAL en la versión sin él) y los códigos de la lista de todo el
    desarrollo; ningún número se repite, y una candidata lleva el mismo con y sin hospital."""
    ok = True
    for v in par["variables"]:
        codigos = {f"codigo {i}" for i in datos["lista_de"][(v, par["lista_elegida"], 0)].tolist()}
        numeros = {}
        for h in VERSIONES:
            u = unidades[(v, h)]
            esperadas = set(col["predictoras"]) - ({par["col_hospital"]} if h == "SIN" else set())
            sola = {x["nombre"]: x["etiquetas"][0] for x in u if x["tipo"] in ("VARIABLE", "CODIGO")}
            numeros[h] = {x["nombre"]: x["numero"] for x in u}
            ok = (ok and {x["nombre"] for x in u if x["tipo"] == "VARIABLE"} == esperadas
                  and {x["etiquetas"][0] for x in u if x["tipo"] == "CODIGO"} == codigos
                  and len(numeros[h]) == len(u) == len(set(numeros[h].values()))
                  and max(x["numero"] for x in u if x["tipo"] in ("VARIABLE", "CODIGO")) < NUMERO_GRUPOS
                  and all(len(x["miembros"]) > 1 and x["etiquetas"] == [sola[n] for n in x["miembros"]] for x in u if x["tipo"] == "GRUPO")
                  and sum(x["tipo"] == "CODIGOS" for x in u) == 1)
        ok = ok and all(numeros["CON"].get(n) == x for n, x in numeros["SIN"].items())
    return ok


def ubicar_columnas(candidata: np.ndarray) -> dict:
    """Etiqueta → (primera columna, la que sigue a la última). Las columnas de una candidata van seguidas en la matriz."""
    nombres = candidata.astype(str)
    cortes = np.r_[0, np.flatnonzero(nombres[1:] != nombres[:-1]) + 1, len(nombres)]
    donde = {nombres[a]: (int(a), int(b)) for a, b in zip(cortes[:-1], cortes[1:])}
    if len(donde) != len(cortes) - 1:
        raise SystemExit("Las columnas de una candidata no van seguidas en la matriz.")
    return donde


def bloques_de(unidad: dict, donde: dict) -> list[tuple[int, int]]:
    """Los bloques de columnas de una candidata, un grupo o todos los códigos, con los miembros que están en la vuelta."""
    if unidad["tipo"] == "CODIGOS":
        return sorted(b for e, b in donde.items() if e.startswith("codigo "))
    return sorted(donde[e] for e in unidad["etiquetas"] if e in donde)


def unir_seguidos(bloques: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Los bloques que van uno tras otro, como uno solo: los códigos juntos se toman de una vez, no columna por columna."""
    tramos = []
    for a, b in bloques:
        if tramos and tramos[-1][1] == a:
            tramos[-1] = (tramos[-1][0], b)
        else:
            tramos.append((a, b))
    return tramos


def comprobar_columnas(unidades: list[dict], donde: dict, k: int) -> bool:
    """D80: en la vuelta están justo los códigos que dice el script 19, cada variable tiene sus columnas, y lo que sobra
    son códigos que solo están en la lista de la vuelta y no compiten."""
    ok, vistas = True, set()
    for u in unidades:
        if u["tipo"] in ("VARIABLE", "CODIGO"):
            b = donde.get(u["etiquetas"][0])
            ok = ok and (b is not None) == u["en_vuelta"][k] and (b is None or b[1] - b[0] == u["columnas"])
            vistas.add(u["etiquetas"][0])
    return ok and all(e.startswith("codigo ") for e in set(donde) - vistas)


# ------------------------------------------------------------------ 3. modelos
def quitar_hospital(vt: dict, par: dict) -> dict:
    """La misma vuelta sin las columnas de HOSPITAL. Cada columna se prepara sola (D60), así que da lo mismo quitarlas
    después que no ponerlas."""
    quedan = vt["candidata"] != par["col_hospital"]
    return {**vt, "X_ent": vt["X_ent"][:, quedan], "X_val": vt["X_val"][:, quedan], "candidata": vt["candidata"][quedan],
            "columnas": int(quedan.sum())}


def ajustar_lasso(clave: tuple, X_ent, y_ent, parametros: dict) -> dict:
    """Un ajuste del LASSO en su propio proceso, como en el script 21, que además devuelve el modelo."""
    modelo = LogisticRegression(**parametros)
    inicio = time.perf_counter()
    with warnings.catch_warnings(record=True) as avisos:
        warnings.simplefilter("always")
        modelo.fit(X_ent, y_ent)
    return {"clave": clave, "modelo": modelo, "segundos": time.perf_counter() - inicio,
            "avisos": sorted({f"{a.category.__name__}: {str(a.message)[:150]}" for a in avisos}),
            "convergencia": any(issubclass(a.category, ConvergenceWarning) for a in avisos)}


def entrenar_lasso(trabajos: list[tuple], c: dict, par: dict, s20, s17) -> dict:
    """trabajos: (clave, vuelta). Todos a la vez, hasta procesos_lasso; las matrices pasan por memoria compartida."""
    tareas = []
    for clave, vt in trabajos:
        vt["X_ent"].sum_duplicates()  # ordena los índices antes de repartirla: en los procesos es de solo lectura (D83)
        modelo = s20.crear_modelo(s17, c, par, vt["columnas"])
        tareas.append((clave, vt["X_ent"], vt["y_ent"], modelo.get_params()))
    tareas.sort(key=lambda t: (-t[1].nnz, t[0]))
    n = max(1, min(par["procesos_lasso"], len(tareas)))
    carpeta = "/dev/shm" if os.path.isdir("/dev/shm") else None
    print(f"    {len(tareas)} ajustes del LASSO, {n} a la vez...", flush=True)
    salida = {}
    for r in Parallel(n_jobs=n, backend="loky", return_as="generator_unordered", temp_folder=carpeta, max_nbytes="1M",
                      mmap_mode="r")(delayed(ajustar_lasso)(*t) for t in tareas):
        salida[r["clave"]] = r
        print(f"    {r['clave'][0]} hospital, vuelta {r['clave'][1]}: {s20.num(r['segundos'], 1)} s, "
              f"{int(np.max(r['modelo'].n_iter_))} pasadas ({len(salida)} de {len(tareas)})", flush=True)
    return salida


def entrenar_arboles(c: dict, vt: dict, par: dict, s20, s17) -> dict:
    """XGBoost o el Random Forest de una vuelta, con todos los procesadores, como en el script 20."""
    modelo = s20.crear_modelo(s17, c, par, vt["columnas"])
    inicio = time.perf_counter()
    with warnings.catch_warnings(record=True) as avisos:
        warnings.simplefilter("always")
        modelo.fit(vt["X_ent"], vt["y_ent"])
    return {"modelo": modelo, "segundos": time.perf_counter() - inicio, "convergencia": False,
            "avisos": sorted({f"{a.category.__name__}: {str(a.message)[:150]}" for a in avisos})}


def valores_bien(modelo, c: dict, par: dict, columnas: int, s20) -> bool:
    return all(modelo.get_params().get(k, "falta") == x for k, x in s20.esperado(c, par, columnas).items())


# ------------------------------------------------------------------ 4. desordenar y medir
def probabilidad(modelo, X: sp.csr_matrix, procesadores: int) -> np.ndarray:
    """La probabilidad de reingreso de cada caso. El Random Forest suma sus árboles siempre en el mismo orden, con los casos
    repartidos entre los procesadores (H50): predict_proba de scikit-learn los suma en el orden en que terminan, que cambia
    de una llamada a otra. Así un caso da exactamente lo mismo, se prediga junto con todos o aparte. XGBoost y el LASSO dan
    siempre lo mismo: se predicen como siempre."""
    if not hasattr(modelo, "estimators_"):
        return modelo.predict_proba(X)[:, 1]
    if X.shape[0] == 0:
        return np.zeros(0)
    X = modelo._validate_X_predict(X)  # lo que hace predict_proba antes de recorrer los árboles
    cortes = np.linspace(0, X.shape[0], min(procesadores, X.shape[0]) + 1).astype(int)

    def trozo(a: int, b: int) -> np.ndarray:
        Xi, suma = X[a:b], np.zeros(b - a)
        for arbol in modelo.estimators_:
            suma += arbol.predict_proba(Xi, check_input=False)[:, 1]
        return suma

    with ThreadPoolExecutor(max_workers=procesadores) as hilos:
        partes = list(hilos.map(trozo, cortes[:-1], cortes[1:]))
    return np.concatenate(partes) / len(modelo.estimators_)


def medir(y: np.ndarray, p: np.ndarray, s18) -> tuple[float, float]:
    """La AUPRC (precisión promedio) y el AUROC, con la función del script 18."""
    orden = np.argsort(-p, kind="mergesort")
    fin = np.r_[np.flatnonzero(np.diff(p[orden])), len(p) - 1]
    return s18.areas(y[orden], np.ones(len(y)), fin)


def etiquetar(B: sp.csc_matrix) -> np.ndarray:
    """Un valor por caso que dice qué tiene en esas columnas: dos casos con el mismo valor tienen lo mismo."""
    n, m = B.shape
    if m == 1:  # una numérica, una sí/no o un código
        return B.toarray().ravel()
    if np.bincount(B.indices, minlength=n).max(initial=0) <= 1:  # una categoría: a lo más una columna por caso
        e = np.zeros(n, dtype=np.int32)
        e[B.indices] = np.repeat(np.arange(1, m + 1), np.diff(B.indptr))
        return e
    tiene = np.zeros((n, m), dtype=bool)  # muchos códigos a la vez: qué códigos tiene cada caso
    tiene[B.indices, np.repeat(np.arange(m), np.diff(B.indptr))] = True
    bits = np.packbits(tiene, axis=1)
    return np.unique(bits.view(np.dtype((np.void, bits.shape[1]))).ravel(), return_inverse=True)[1].ravel()


def armar(X: sp.csr_matrix, partes: list[tuple], orden: np.ndarray, filas: np.ndarray) -> sp.csr_matrix:
    """Esas filas de la matriz, con cada bloque de columnas (primera, siguiente, columnas) tomado del caso que le tocó a
    cada una en el desorden; las demás columnas quedan igual."""
    propias, trozos, desde = X[filas], [], 0
    for j0, j1, B in partes:
        trozos += [propias[:, desde:j0], B[orden[filas]]]
        desde = j1
    return sp.hstack(trozos + [propias[:, desde:]], format="csr")


def en_tandas(unidades: list[dict], Xc: sp.csc_matrix) -> list[list[dict]]:
    """Las unidades, de a tandas que se predicen de una vez: a lo más dos pliegues completos por repetición, contando para
    cada código los casos que se espera que cambien, 2p(1 − p) si lo tiene una proporción p, y todos para lo demás."""
    n = Xc.shape[0]
    tandas, filas = [], np.inf
    for u in sorted(unidades, key=lambda u: u["tipo"] == "CODIGO"):
        p = (Xc.indptr[u["bloques"][0][1]] - Xc.indptr[u["bloques"][0][0]]) / n if u["tipo"] == "CODIGO" else None
        cambian = n if p is None else 2 * p * (1 - p) * n
        if filas + cambian > 2 * n or len(tandas[-1]) >= MAXIMO_POR_TANDA:
            tandas.append([])
            filas = 0
        tandas[-1].append(u)
        filas += cambian
    return tandas


def desordenar(X: sp.csr_matrix, u: dict, k: int, r: int, semilla: int) -> dict:
    """El desorden de la repetición r: a qué caso le toca qué, cuáles cambian y cómo quedan."""
    orden = np.random.default_rng([semilla, k, u["numero"], r]).permutation(X.shape[0])
    cambia = np.zeros(X.shape[0], dtype=bool)
    for e in u["contenido"]:
        cambia |= e != e[orden]
    filas = np.flatnonzero(cambia)
    return {"unidad": u, "repeticion": r, "orden": orden, "filas": filas, "X": armar(X, u["partes"], orden, filas)}


def medir_vuelta(modelo, vt: dict, y: np.ndarray, unidades: list[dict], par: dict, s18, repeticiones: int) -> tuple:
    """Todas las caídas de una vuelta. Arma los desórdenes de a tandas, predice cada tanda de una vez y mide en paralelo."""
    k = vt["pliegue"]
    X = vt["X_val"].copy()
    X.sort_indices()  # la suma del LASSO va siempre en el mismo orden: una candidata sin peso cae exactamente 0
    Xc = X.tocsc()
    n = X.shape[0]
    donde = ubicar_columnas(vt["candidata"])
    ref = probabilidad(modelo, X, par["procesadores"])
    ap, auc = medir(y, ref, s18)
    verif = {"presentes": comprobar_columnas(unidades, donde, k), "atajo": True, "intactas": True, "sin_peso": True,
             "sklearn": abs(ap - average_precision_score(y, ref)) < 1e-9 and abs(auc - roc_auc_score(y, ref)) < 1e-9}
    pesos = np.abs(modelo.coef_).ravel() if hasattr(modelo, "coef_") else None
    filas, presentes = [], []
    for u in unidades:
        bloques = bloques_de(u, donde)
        if bloques:
            presentes.append({**u, "bloques": bloques, "tramos": unir_seguidos(bloques)})
        else:  # el modelo de esta vuelta no la tiene (D80)
            filas += [(u["nombre"], u["tipo"], u["numero"], k, r, False, 0, 0.0, 0.0) for r in range(1, repeticiones + 1)]
    # tres desórdenes de cada vuelta se predicen además enteros: una variable, un código y un grupo, distintos en cada vuelta
    muestra = {de_tipo[(7 * k) % len(de_tipo)] for de_tipo in
               ([u["nombre"] for u in presentes if u["tipo"] == t] for t in ("VARIABLE", "CODIGO", "GRUPO")) if de_tipo}
    predichos = 0

    def completar(d: dict, p: np.ndarray) -> np.ndarray:
        """La predicción de todos: la de siempre y, en los casos que cambian, la nueva."""
        nueva = ref.copy()
        nueva[d["filas"]] = p
        return nueva

    def una(d: dict, p: np.ndarray) -> tuple:
        ap_d, auc_d = medir(y, completar(d, p), s18)
        u = d["unidad"]
        return (u["nombre"], u["tipo"], u["numero"], k, d["repeticion"], True, len(d["filas"]), (ap - ap_d) / ap, auc - auc_d)

    with ThreadPoolExecutor(max_workers=par["procesadores"]) as hilos:
        for tanda in en_tandas(presentes, Xc):
            for u in tanda:
                u["partes"] = [(j0, j1, Xc[:, j0:j1].tocsr()) for j0, j1 in u["tramos"]]
                u["contenido"] = [etiquetar(Xc[:, j0:j1]) for j0, j1 in u["tramos" if u["tipo"] == "CODIGOS" else "bloques"]]
            ds = list(hilos.map(lambda a: desordenar(X, a[0], k, a[1], par["semilla"]),
                                [(u, r) for u in tanda for r in range(1, repeticiones + 1)]))
            cortes = np.cumsum([0] + [len(d["filas"]) for d in ds])
            p = probabilidad(modelo, sp.vstack([d["X"] for d in ds], format="csr"), par["procesadores"]) if cortes[-1] else np.array([])
            predichos += int(cortes[-1])
            nuevas = list(hilos.map(una, ds, [p[a:b] for a, b in zip(cortes[:-1], cortes[1:])]))
            filas += nuevas
            for d, a, b in zip(ds, cortes[:-1], cortes[1:]):
                u = d["unidad"]
                if d["repeticion"] == 1 and u["nombre"] in muestra:
                    entera = armar(X, u["partes"], d["orden"], np.arange(n))
                    verif["atajo"] &= bool(np.abs(modelo.predict_proba(entera)[:, 1] - completar(d, p[a:b])).max() <= TOLERANCIA)
                    dentro = np.zeros(X.shape[1], dtype=bool)
                    for j0, j1 in u["tramos"]:
                        dentro[j0:j1] = True
                    verif["intactas"] &= bool((entera[:, ~dentro] != X[:, ~dentro]).nnz == 0
                                              and (entera[:, dentro] != X[d["orden"]][:, dentro]).nnz == 0)
            if pesos is not None:
                for f in nuevas:
                    u = next(x for x in tanda if x["nombre"] == f[0])
                    if sum(float(pesos[j0:j1].sum()) for j0, j1 in u["bloques"]) == 0:
                        verif["sin_peso"] &= f[7] == 0 and f[8] == 0
            for u in tanda:
                del u["partes"], u["contenido"]
    info = {"AUPRC": ap, "AUROC": auc, "casos_predichos": predichos, "desordenes": len(presentes) * repeticiones,
            "candidatas_con_peso": None if pesos is None else sum(
                float(pesos[j0:j1].sum()) > 0 for u in presentes if u["tipo"] in ("VARIABLE", "CODIGO") for j0, j1 in u["bloques"])}
    return filas, info, verif


# ------------------------------------------------------------------ 5. una combinación: cinco vueltas
def medir_combinacion(v: str, c: dict, h: str, vd: dict, vueltas: list[dict], modelos: dict | None, unidades: list[dict],
                      par: dict, s20, s17, s18) -> tuple:
    """Entrena (o recibe) el modelo de cada vuelta, predice el pliegue tal cual y mide todas las caídas."""
    n = len(vd["idx"])
    y = vd["y"].astype(np.float64)
    prob, asignadas = np.full(n, np.nan), np.zeros(n, dtype=np.int64)
    guardada = None
    if h == "CON":
        t = pq.read_table(par["carpeta_ajuste"] / s20.nombre_archivo(v, c))
        if not np.array_equal(t["ID_EGRESO"].to_numpy(), vd["id_egreso"]):
            raise SystemExit(f"La tabla del script 20 de {v} {c['codigo']} no tiene los mismos casos, en el mismo orden.")
        guardada = t["PROBABILIDAD"].to_numpy()
    filas, registro, verif = [], [], {"valores": True}
    for vt in vueltas:
        k = vt["pliegue"]
        r = modelos[(h, k)] if modelos is not None else entrenar_arboles(c, vt, par, s20, s17)
        modelo, val = r["modelo"], vt["valid_idx"]
        verif["valores"] &= valores_bien(modelo, c, par, vt["columnas"], s20)
        p = modelo.predict_proba(vt["X_val"])[:, 1]
        prob[val] = p
        asignadas[val] += 1
        distinta = float(np.abs(p - guardada[val]).max()) if guardada is not None else None
        if distinta is not None:
            verif["igual_al_20"] = distinta <= TOLERANCIA
        if not all(verif.get(x, True) for x in ("valores", "igual_al_20")):
            print(f"    vuelta {k}: el modelo no es el de la elegida; no se mide (frente al script 20, {distinta})", flush=True)
            return None, None, verif, None
        inicio = time.perf_counter()
        fk, info, vk = medir_vuelta(modelo, vt, y[val], unidades, par, s18, par["repeticiones"])
        segundos = time.perf_counter() - inicio
        filas += fk
        for a, ok in vk.items():
            verif[a] = verif.get(a, True) and bool(ok)
        pasadas = int(np.max(modelo.n_iter_)) if c["modelo"] == "LR" else None
        registro.append({"pliegue": k, "casos_entrenamiento": len(vt["y_ent"]), "reingresos_entrenamiento": int(vt["y_ent"].sum()),
                         "casos_validacion": len(val), "reingresos_validacion": int(y[val].sum()), "columnas": vt["columnas"],
                         "codigos": vt["codigos"], "AUPRC": info["AUPRC"], "AUROC": info["AUROC"], "diferencia_con_el_20": distinta,
                         "segundos_entrenar": round(r["segundos"], 1), "pasadas": pasadas,
                         "llego_a_la_solucion": None if pasadas is None else (
                             "SI" if pasadas < par["lr"]["max_iter"] and not r["convergencia"] else "NO"),
                         "candidatas_con_peso": info["candidatas_con_peso"], "desordenes": info["desordenes"],
                         "casos_predichos": info["casos_predichos"], "segundos_desordenar": round(segundos, 1),
                         "memoria_gb": round(s17.memoria_gb(), 1), "avisos": " / ".join(r["avisos"])})
        print(f"    vuelta {k}: {s20.num(r['segundos'], 1)} s de entrenar; AUPRC {s20.num(info['AUPRC'], 4)}; "
              f"{s20.entero_txt(info['desordenes'])} desórdenes en {s20.num(segundos, 1)} s"
              + (f"; frente al script 20, {s20.valor_csv(distinta)}" if distinta is not None else ""), flush=True)
        del modelo, r
    tabla = pd.DataFrame(filas, columns=COLUMNAS_TABLA)
    porciones = tabla.groupby("CANDIDATA").size()
    verif["completa"] = bool(set(porciones.index) == {u["nombre"] for u in unidades}
                             and (porciones == par["pliegues"] * par["repeticiones"]).all()
                             and np.isfinite(tabla[["CAIDA_AUPRC", "CAIDA_AUROC"]].to_numpy()).all())
    verif["una_por_caso"] = bool((asignadas == 1).all()) and not pd.Index(vd["id_egreso"]).duplicated().any()
    verif["probabilidades"] = bool(np.isfinite(prob).all() and (prob >= 0).all() and (prob <= 1).all())
    return tabla, prob, verif, registro


# ------------------------------------------------------------------ 6. guardar y leer
def ruta_importancias(par: dict, v: str, m: str, h: str) -> Path:
    return par["carpeta_importancias"] / f"{v}__{m}__{h}.parquet"


def ruta_sin_hospital(par: dict, v: str, m: str) -> Path:
    return par["carpeta_sin_hospital"] / f"{v}__{m}.parquet"


def informacion(v: str, c: dict, h: str, par: dict, version: dict, git: tuple, huellas: dict) -> dict:
    """Lo que dice cada tabla de sí misma. Los primeros campos son los que el script 22 pide a la A sin hospital (D84)."""
    return {"variable": v, "modelo": c["modelo"], "codigo": c["codigo"], "valores": json.dumps(c["valores"]), "lista": par["lista_elegida"],
            "hospital": h, "ponderacion": "NO", "semilla": str(par["semilla"]), "procesadores": str(par["procesadores"]),
            "version_tablas": version["version"], "repeticiones": str(par["repeticiones"]), "huella_candidatas": huellas["candidatas"],
            "commit": git[0], "cambios_sin_confirmar": git[1], "fecha": f"{datetime.now():%Y-%m-%d %H:%M}", "script_23": huellas["23"],
            "script_21": huellas["21"], "script_20": huellas["20"], "script_18": huellas["18"], "script_17": huellas["17"],
            "numpy": np.__version__, "scikit_learn": sklearn.__version__, "xgboost": xgboost.__version__, "joblib": joblib.__version__}


def escribir(tabla: pa.Table, meta: dict, ruta: Path) -> None:
    """Escribe con otro nombre y renombra al final: si se corta, no queda una tabla a medias."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_name(ruta.name + f".{os.getpid()}.tmp")
    pq.write_table(tabla.replace_schema_metadata(meta), temporal)
    os.replace(temporal, ruta)


def estado(ruta: Path, esperado: dict, s20) -> str:
    if not ruta.exists():
        return "falta"
    meta = s20.leer_meta(ruta)
    fijos = ["variable", "modelo", "codigo", "valores", "lista", "hospital", "ponderacion", "semilla", "procesadores", "version_tablas",
             "repeticiones", "huella_candidatas"]
    return "guardada" if all(meta.get(k) == esperado[k] for k in fijos) else "distinta"


def leer_guardadas(par: dict, elegidas: dict, version: dict, git: tuple, huellas: dict, s20) -> tuple[dict, list[str]]:
    """(variable, modelo, versión) → (tabla, información), y las tablas que no son de lo que se pide ahora."""
    guardadas, ajenas, esperadas = {}, [], set()
    for (v, m), c in elegidas.items():
        for h in VERSIONES:
            esperado = informacion(v, c, h, par, version, git, huellas)
            rutas = [ruta_importancias(par, v, m, h)] + ([ruta_sin_hospital(par, v, m)] if h == "SIN" else [])
            esperadas |= set(rutas)
            estados = [estado(r, esperado, s20) for r in rutas]
            if estados == ["guardada"] * len(rutas):
                guardadas[(v, m, h)] = (pd.read_parquet(rutas[0]), s20.leer_meta(rutas[0]))
            ajenas += [f"{r.parent.name}/{r.name}" for r, e in zip(rutas, estados) if e == "distinta"]
    for carpeta in (par["carpeta_importancias"], par["carpeta_sin_hospital"]):
        ajenas += [f"{carpeta.name}/{r.name}" for r in sorted(carpeta.glob("*.parquet")) if r not in esperadas]
    return guardadas, ajenas


# ------------------------------------------------------------------ 7. resumen y reportes
def resumir(tabla: pd.DataFrame) -> pd.DataFrame:
    """La importancia de cada una: el promedio de sus caídas, con su error estándar entre vueltas, cuánto varía entre
    repeticiones y en cuántas vueltas es positiva. El puesto es entre las candidatas; un grupo, o todos los códigos, lleva el
    que tendría si compitiera entero (D77)."""
    por_vuelta = tabla.groupby(["CANDIDATA", "PLIEGUE"], sort=False)[["CAIDA_AUPRC", "CAIDA_AUROC"]].mean().reset_index()
    g, gv = tabla.groupby("CANDIDATA", sort=False), por_vuelta.groupby("CANDIDATA", sort=False)
    raiz = np.sqrt(tabla["PLIEGUE"].nunique())
    s = pd.DataFrame({
        "TIPO": g["TIPO"].first(), "NUMERO": g["NUMERO"].first(), "VUELTAS": tabla[tabla["EN_LA_LISTA"]].groupby("CANDIDATA")["PLIEGUE"].nunique(),
        "IMPORTANCIA": g["CAIDA_AUPRC"].mean(), "EE": gv["CAIDA_AUPRC"].std(ddof=1) / raiz,
        "DESVIACION_REPETICIONES": np.sqrt(tabla.groupby(["CANDIDATA", "PLIEGUE"])["CAIDA_AUPRC"].var(ddof=1).groupby("CANDIDATA").mean()),
        "MENOR_VUELTA": gv["CAIDA_AUPRC"].min(), "MAYOR_VUELTA": gv["CAIDA_AUPRC"].max(),
        "VUELTAS_POSITIVAS": gv["CAIDA_AUPRC"].agg(lambda x: int((x > 0).sum())),
        "IMPORTANCIA_AUROC": g["CAIDA_AUROC"].mean(), "EE_AUROC": gv["CAIDA_AUROC"].std(ddof=1) / raiz,
        "CASOS_CAMBIADOS": g["CASOS_CAMBIADOS"].mean()}).fillna({"VUELTAS": 0}).astype({"VUELTAS": int})
    s = s.sort_values(["IMPORTANCIA", "NUMERO"], ascending=[False, True])
    compite = s["TIPO"].isin(["VARIABLE", "CODIGO"])
    s["PUESTO"] = np.where(compite, compite.cumsum(), compite.cumsum() + 1)
    return s


def escribir_csvs(resumenes: dict, guardadas: dict, par: dict, s20) -> None:
    vc = s20.valor_csv
    campos = ["variable", "hospital", "modelo", "candidata", "tipo", "numero", "vueltas_en_la_lista", "importancia", "error_estandar",
              "desviacion_repeticiones", "menor_vuelta", "mayor_vuelta", "vueltas_positivas", "importancia_AUROC",
              "error_estandar_AUROC", "casos_cambiados", "puesto"]
    orden = lambda c: (par["variables"].index(c[0]), VERSIONES.index(c[2]), MODELOS_REPORTE.index(c[1]))
    filas, registro = [], []
    for (v, m, h) in sorted(resumenes, key=orden):
        for nombre, x in resumenes[(v, m, h)].sort_values("NUMERO").iterrows():
            filas.append({"variable": v, "hospital": h, "modelo": m, "candidata": nombre, "tipo": x["TIPO"], "numero": int(x["NUMERO"]),
                          "vueltas_en_la_lista": int(x["VUELTAS"]), "importancia": vc(x["IMPORTANCIA"]), "error_estandar": vc(x["EE"]),
                          "desviacion_repeticiones": vc(x["DESVIACION_REPETICIONES"]), "menor_vuelta": vc(x["MENOR_VUELTA"]),
                          "mayor_vuelta": vc(x["MAYOR_VUELTA"]), "vueltas_positivas": int(x["VUELTAS_POSITIVAS"]),
                          "importancia_AUROC": vc(x["IMPORTANCIA_AUROC"]), "error_estandar_AUROC": vc(x["EE_AUROC"]),
                          "casos_cambiados": vc(x["CASOS_CAMBIADOS"]), "puesto": int(x["PUESTO"])})
        meta = guardadas[(v, m, h)][1]
        for r in json.loads(meta["vueltas"]):
            registro.append({"variable": v, "hospital": h, "modelo": m, "codigo": meta["codigo"],
                             **{k: (vc(x) if isinstance(x, float) else "" if x is None else x) for k, x in r.items()},
                             "fecha": meta["fecha"], "commit": meta["commit"]})
    s20.escribir_csv(CSV_IMPORTANCIAS, campos, filas)
    campos_r = ["variable", "hospital", "modelo", "codigo", "pliegue", "casos_entrenamiento", "reingresos_entrenamiento",
                "casos_validacion", "reingresos_validacion", "columnas", "codigos", "AUPRC", "AUROC", "diferencia_con_el_20",
                "segundos_entrenar", "pasadas", "llego_a_la_solucion", "candidatas_con_peso", "desordenes", "casos_predichos",
                "segundos_desordenar", "memoria_gb", "fecha", "commit", "avisos"]
    s20.escribir_csv(CSV_REGISTRO, campos_r, registro)


def escribir_reporte(par, version, git, unidades, resumenes, guardadas, ajenas, verif, fallo, duracion, s20, s17) -> None:
    num, tabla, entero = s20.num, s20.tabla_md, s20.entero_txt
    pct = lambda x: num(100 * x, 1) + " %"
    celda = lambda n, x: f"`{n}` {pct(x['IMPORTANCIA'])} ({num(100 * x['EE'], 1)})"
    lin = ["# Importancia por permutación (script 23)", "",
           f"Generado el {datetime.now():%Y-%m-%d %H:%M} con el commit `{git[0]}` (cambios sin confirmar en los scripts o las reglas: "
           f"{git[1]}), en {num(duracion / 60, 1)} minutos. Tablas para los modelos: versión {version['version']}. {len(guardadas)} de "
           f"{len(par['variables']) * len(ORDEN_MODELOS) * 2} combinaciones guardadas. Semilla {par['semilla']}, {par['repeticiones']} "
           f"repeticiones en cada una de las {par['pliegues']} vueltas.", "",
           "La importancia dice cuánto usa un modelo una candidata, no que cause el reingreso: es cuánto cae la AUPRC del pliegue de "
           "validación, como proporción, al desordenarla entre los casos, en el promedio de todas las repeticiones y vueltas (D76). Entre "
           "paréntesis, su error estándar entre vueltas, en puntos porcentuales. Aquí no se elige nada: la votación la hace el script 24 (D78).", ""]
    if fallo:
        lin += [f"**Se detuvo:** {fallo}", ""]
    agregadas = dict(verif)
    for _, meta in guardadas.values():
        for k, ok in json.loads(meta["verificaciones"]).items():
            agregadas[k] = agregadas.get(k, True) and ok
    textos = {**s17.TEXTOS_VUELTA, **s17.TEXTOS_COMBINACION, **TEXTOS}
    lin += ["## 1. Verificaciones", ""] + [f"- {'✓' if ok else '✗ FALLÓ'} {textos.get(k, k)}" for k, ok in agregadas.items()]
    if ajenas:
        lin += ["", f"Tablas que no corresponden a lo que se pide ahora, y que no se usan: {', '.join(ajenas)}."]
    filas = []
    for v in par["variables"]:
        for h in VERSIONES:
            u = unidades[(v, h)]
            for m in MODELOS_REPORTE:
                if (v, m, h) in guardadas:
                    rs = json.loads(guardadas[(v, m, h)][1]["vueltas"])
                    filas.append([f"`{v}`", h, NOMBRE_MODELO[m], sum(x["tipo"] in ("VARIABLE", "CODIGO") for x in u), sum(x["tipo"] == "GRUPO" for x in u),
                                  entero(sum(r["desordenes"] for r in rs)), num(float(np.mean([r["AUPRC"] for r in rs])), 4),
                                  num(sum(r["segundos_entrenar"] for r in rs) / 60, 1), num(sum(r["segundos_desordenar"] for r in rs) / 60, 1)])
    lin += ["", "## 2. Qué se midió", "", tabla(["Variable", "Hospital", "Modelo", "Candidatas", "Grupos", "Desórdenes", "AUPRC sin desordenar (promedio de vueltas)",
                                                "Minutos de entrenar", "Minutos de desordenar"], filas), ""]
    for i, (h, titulo) in enumerate([("CON", "con hospital"), ("SIN", "sin hospital")], start=3):
        lin += [f"## {i}. Las {PRIMERAS} primeras de cada modelo, {titulo}", "",
                "Solo las de importancia mayor que 0: las demás no pueden entrar a la votación (D78).", ""]
        for v in par["variables"]:
            hay = [m for m in MODELOS_REPORTE if (v, m, h) in resumenes]
            if not hay:
                continue
            listas = {m: list(resumenes[(v, m, h)].query("TIPO in ('VARIABLE', 'CODIGO') and IMPORTANCIA > 0").head(PRIMERAS).iterrows()) for m in hay}
            lin += [f"**`{v}`**", "", tabla(["Puesto"] + [NOMBRE_MODELO[m] for m in hay],
                                            [[j + 1] + [celda(*listas[m][j]) if j < len(listas[m]) else "" for m in hay] for j in range(PRIMERAS)]), ""]
    lin += ["## 5. Los grupos de casi iguales y todos los códigos juntos (D77 y D85)", "",
            "Entre paréntesis, el puesto que tendría si compitiera entero (solo si su importancia es mayor que 0). Los casi iguales se tapan entre "
            "sí: juntos pueden pesar más que la suma de cada uno por separado. Los grupos cuentan para la votación, por el resguardo de D77; todos "
            "los códigos juntos solo informa.", ""]
    for v in par["variables"]:
        hay = [(h, m) for h in VERSIONES for m in MODELOS_REPORTE if (v, m, h) in resumenes]
        if not hay:
            continue
        nombres = [u["nombre"] for u in unidades[(v, "CON")] if u["tipo"] in ("GRUPO", "CODIGOS")]
        filas = []
        for n in nombres:
            fila = [n if n == TODOS_LOS_CODIGOS else " + ".join(f"`{x}`" for x in n.split(" + "))]
            for h, m in hay:
                s = resumenes[(v, m, h)]
                fila.append("—" if n not in s.index else pct(s.loc[n, "IMPORTANCIA"])
                            + (f" ({int(s.loc[n, 'PUESTO'])}.º)" if s.loc[n, "IMPORTANCIA"] > 0 else ""))
            filas.append(fila)
        lin += [f"**`{v}`**", "", tabla(["Grupo"] + [f"{NOMBRE_MODELO[m]}, {h.lower()} hospital" for h, m in hay], filas), ""]
    filas = []
    for (v, m, h), s in sorted(resumenes.items(), key=lambda x: (par["variables"].index(x[0][0]), VERSIONES.index(x[0][2]), MODELOS_REPORTE.index(x[0][1]))):
        c = s[s["TIPO"].isin(["VARIABLE", "CODIGO"])]
        filas.append([f"`{v}`", h, NOMBRE_MODELO[m], len(c), int((c["IMPORTANCIA"] > 0).sum()), int(((c["IMPORTANCIA"] > 0) & (c["TIPO"] == "CODIGO")).sum()),
                      int((c["IMPORTANCIA"] > 2 * c["EE"]).sum()), int((c["IMPORTANCIA"] == 0).sum())])
    lin += ["## 6. Cuántas usa cada modelo", "",
            "Solo las de importancia mayor que 0 pueden entrar a la votación (D78). La penúltima columna, que solo informa, cuenta las que pasan el "
            "doble de su error estándar: las demás apenas se distinguen del ruido.", "",
            tabla(["Variable", "Hospital", "Modelo", "Candidatas", "Con importancia mayor que 0", "De ellas, códigos", "Más que el doble de su error estándar",
                   "Con 0 exacto"], filas), ""]
    faltan = [f"{v} {m} {h}" for v in par["variables"] for m in ORDEN_MODELOS for h in VERSIONES if (v, m, h) not in guardadas]
    lin += ["## 7. Lo que falta", "", "Nada." if not faltan else f"{len(faltan)}: {', '.join(faltan)}.", ""]
    s20.escribir_texto(REPORTE, "\n".join(lin))


# ------------------------------------------------------------------ principal
def preparar() -> dict:
    """Scripts, parámetros, versión de las tablas, elegidas, datos y lo que se desordena."""
    s21 = cargar_modulo("script_21", SCRIPT_21)
    s20, s17, s18 = s21.cargar_scripts()
    par = cargar_parametros(s21, s20, s17, s18)
    col = s17.cargar_predictoras(par)
    print("Comprobando la versión de las tablas y las elegidas del script 20...", flush=True)
    version = s17.comprobar_version()
    elegidas, _ = s21.comprobar_elegidas(s20, s17, par, version)
    datos = s17.cargar_datos(par, col)
    unidades = cargar_unidades(par, datos, version, s20)
    huellas = {"23": s17.sha256(Path(__file__)), "21": s17.sha256(SCRIPT_21), "20": s17.sha256(s21.SCRIPT_20), "18": s17.sha256(s20.SCRIPT_18),
               "17": s17.sha256(s20.SCRIPT_17), "candidatas": s17.sha256(par["carpeta_insumos"] / "candidatas.parquet")}
    return {"s20": s20, "s17": s17, "s18": s18, "par": par, "col": col, "version": version, "git": s20.estado_git(), "elegidas": elegidas,
            "datos": datos, "unidades": unidades, "huellas": huellas, "inicio": time.time(),
            "verif": {"elegidas": True, "unidades": comprobar_unidades(par, col, datos, unidades)}}


def rehacer_salidas(x: dict, fallo: str | None = None) -> None:
    guardadas, ajenas = leer_guardadas(x["par"], x["elegidas"], x["version"], x["git"], x["huellas"], x["s20"])
    resumenes = {k: resumir(t) for k, (t, _) in guardadas.items()}
    escribir_csvs(resumenes, guardadas, x["par"], x["s20"])
    escribir_reporte(x["par"], x["version"], x["git"], x["unidades"], resumenes, guardadas, ajenas, x["verif"], fallo,
                     time.time() - x["inicio"], x["s20"], x["s17"])


def medir_variable(x: dict, m: str, v: str) -> None:
    """Las versiones que falten de una variable y un modelo: con hospital y sin él."""
    par, s20, s17, s18 = x["par"], x["s20"], x["s17"], x["s18"]
    c = x["elegidas"][(v, m)]

    def salir(fallo: str) -> SystemExit:
        rehacer_salidas(x, fallo)
        return SystemExit(f"{fallo} Revise {REPORTE}.")

    pendientes = []
    for h in VERSIONES:
        esperado = informacion(v, c, h, par, x["version"], x["git"], x["huellas"])
        rutas = [ruta_importancias(par, v, m, h)] + ([ruta_sin_hospital(par, v, m)] if h == "SIN" else [])
        estados = [estado(r, esperado, s20) for r in rutas]
        if "distinta" in estados:
            raise salir(f"{rutas[estados.index('distinta')]} se hizo con otra combinación, otra semilla, otras candidatas, otra versión de las tablas "
                        "u otro número de procesadores (H47): muévala fuera de la carpeta antes de seguir.")
        if "falta" in estados:
            pendientes.append(h)
    if not pendientes:
        print(f"{v}, {NOMBRE_MODELO[m]}: ya está guardado.", flush=True)
        return
    print(f"{v}, {NOMBRE_MODELO[m]} ({c['codigo']}: {s20.mostrar_valores(c)}): {' y '.join(pendientes)} hospital", flush=True)
    vd = s17.preparar_variable(x["datos"], v)
    vueltas, vv = s20.preparar_vueltas(vd, x["datos"], x["col"], par, s17, m == "LR", list(range(1, par["pliegues"] + 1)))
    matrices = {}
    for h in pendientes:
        matrices[h] = vueltas if h == "CON" else [quitar_hospital(vt, par) for vt in vueltas]
        if h == "SIN":
            ancho = len(x["datos"]["niveles"][par["col_hospital"]])
            vv["sin_hospital"] = all(b["columnas"] == a["columnas"] - ancho and par["col_hospital"] not in set(b["candidata"])
                                     for a, b in zip(vueltas, matrices[h]))
    if not all(vv.values()):
        raise salir(f"Falló una verificación de las matrices de {v}: no se entrenó.")
    modelos = entrenar_lasso([((h, vt["pliegue"]), vt) for h in pendientes for vt in matrices[h]], c, par, s20, s17) if m == "LR" else None
    for h in pendientes:
        print(f"  {h} hospital", flush=True)
        tabla, prob, vc, registro = medir_combinacion(v, c, h, vd, matrices[h], modelos, x["unidades"][(v, h)], par, s20, s17, s18)
        todas = {**{k: ok for k, ok in vv.items() if k != "sin_hospital" or h == "SIN"}, **vc}
        for k, ok in todas.items():
            x["verif"][k] = x["verif"].get(k, True) and ok
        if not all(todas.values()):
            raise salir(f"Falló una verificación en {v} {m} {h} hospital ({', '.join(k for k, ok in todas.items() if not ok)}): no se guardó.")
        meta = informacion(v, c, h, par, x["version"], x["git"], x["huellas"])
        if h == "SIN":
            escribir(pa.table({"ID_EGRESO": vd["id_egreso"], "PLIEGUE": vd["pliegue"].astype(np.int8), "PROBABILIDAD": prob}), meta,
                     ruta_sin_hospital(par, v, m))
        tabla = tabla.astype({"NUMERO": np.int16, "PLIEGUE": np.int8, "REPETICION": np.int8, "CASOS_CAMBIADOS": np.int32})
        escribir(pa.Table.from_pandas(tabla, preserve_index=False), {**meta, "vueltas": json.dumps(registro, ensure_ascii=False),
                 "verificaciones": json.dumps(todas)}, ruta_importancias(par, v, m, h))
        primeras = resumir(tabla).query("TIPO in ('VARIABLE', 'CODIGO')").head(5)
        print("    " + "; ".join(f"{n} {s20.num(100 * z['IMPORTANCIA'], 1)} %" for n, z in primeras.iterrows()), flush=True)
    rehacer_salidas(x)


def leer_argumentos(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Importancia por permutación de cada candidata (actividad 3.3, paso 3 de D69).")
    p.add_argument("--modelos", help="Solo estos modelos, en este orden, separados por coma (por ejemplo, XGB,RF)")
    p.add_argument("--variables", help="Solo estas variables, separadas por coma")
    p.add_argument("--solo-reporte", action="store_true", help="Rehace los reportes desde las tablas guardadas, sin medir nada")
    return p.parse_args(argv)


def main(argv=None) -> None:
    args = leer_argumentos(argv)
    x = preparar()
    modelos = args.modelos.split(",") if args.modelos else ORDEN_MODELOS
    variables = args.variables.split(",") if args.variables else x["par"]["variables"]
    if set(modelos) - set(ORDEN_MODELOS) or set(variables) - set(x["par"]["variables"]):
        raise SystemExit(f"Modelos posibles: {', '.join(ORDEN_MODELOS)}; variables: {', '.join(x['par']['variables'])}.")
    if not x["verif"]["unidades"]:
        rehacer_salidas(x, "Las candidatas no son las del script 19.")
        raise SystemExit(f"Las candidatas no son las del script 19. Revise {REPORTE}.")
    if not args.solo_reporte:
        for m in modelos:
            for v in variables:
                medir_variable(x, m, v)
    rehacer_salidas(x)
    print(f"Listo en {(time.time() - x['inicio']) / 60:.1f} minutos. Reporte: {REPORTE}", flush=True)


if __name__ == "__main__":
    main()
