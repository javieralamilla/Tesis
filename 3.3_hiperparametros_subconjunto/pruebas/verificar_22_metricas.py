"""Prueba independiente de las métricas y veredictos de la 3.3 (actividad 3.3, script 22).

Revisa por otro camino lo que dejó el script 22, sin usar sus funciones: las áreas y el Brier con scikit-learn, la
calibración con scipy (el máximo de la verosimilitud, no el método de Newton del script), los remuestreos con la receta
de D63 escrita aquí, y las comparaciones, sus lecturas y sus veredictos con una segunda transcripción de D64, D75 y D79.

  1. Versión y parámetros. Las tablas para los modelos son la versión registrada; los parámetros que usa el 22 y la semilla
     coinciden con una segunda transcripción, y las elegidas de los parámetros son las que el script 20 marcó ELEGIDA.
  2. Tablas. Hay una tabla de métricas por cada tabla de predicciones (las 12 elegidas del 20, las listas y subconjuntos del
     21 y la A sin hospital del 23), y ninguna de más; la información de cada tabla de predicciones es la que debe tener;
     cada tabla de métricas se hizo con esas predicciones y con los scripts 22 y 18 de ahora, y trae el valor sin
     remuestreo y los 1.000 remuestreos, sin vacíos.
  3. Remuestreos. La lista de pacientes y el primer remuestreo, rehechos aquí, son los de todas las tablas de la 3.3 y
     los de las tablas de métricas de la 3.2.
  4. Sin remuestreo. La AUPRC, el AUROC, el Brier y la prevalencia con scikit-learn; los casos, los reingresos y los casos
     con 0, recontados; el intercepto y la pendiente, en general y por año, con scipy y la regla de los 0 escrita aquí.
  5. Con remuestreo. En cada tabla, el primer y el último remuestreo rehechos desde cero, con pesos: deben dar las métricas
     guardadas; en una tabla de cada modelo, también la calibración de cada año de esos remuestreos.
  6. CSV de métricas. Cada valor e intervalo de 22_metricas.csv, recalculado desde las tablas (percentiles 2,5 y 97,5) o
     desde las predicciones (cada vuelta y cada año).
  7. Comparaciones. Están todas las posibles, y sus valores, intervalos, veredictos, lecturas y caídas por vuelta son los
     recalculados aquí remuestreo por remuestreo: la A desde la sin filtro (D64), cada referencia desde la A (D75), el
     aporte del filtro, cada subconjunto desde el modelo completo (D79), la A sin hospital y la A ajustada frente a la de
     la 3.2.

Solo lee; deja reportes/pruebas_metricas.md. Corre hasta 40 procesos a la vez.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65), después del script 22:
    python 3.3_hiperparametros_subconjunto/pruebas/verificar_22_metricas.py

Termina con código 0 si todas las comprobaciones se cumplen y con 1 si alguna falla.
"""

import csv
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.optimize import brentq, minimize
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
DATOS = RAIZ / "data" / "processed"
CASOS = DATOS / "modelos_casos.parquet"
REGISTRO_TABLAS = RAIZ / "docs" / "version_tablas_modelos.csv"
PARAMETROS = ACTIVIDAD / "reglas" / "parametros.csv"
PARAMETROS_32 = RAIZ / "3.2_entrenamiento_modelos" / "reglas" / "parametros.csv"
PARAMETROS_23 = RAIZ / "2.3_validacion_particion" / "reglas" / "parametros.csv"
AJUSTE_20 = ACTIVIDAD / "reportes" / "20_ajuste.csv"
SCRIPT_22 = ACTIVIDAD / "scripts" / "22_metricas.py"
SCRIPT_18 = RAIZ / "3.2_entrenamiento_modelos" / "scripts" / "18_metricas.py"
CSV_METRICAS = ACTIVIDAD / "reportes" / "22_metricas.csv"
CSV_COMPARACIONES = ACTIVIDAD / "reportes" / "22_comparaciones.csv"
SALIDA = ACTIVIDAD / "reportes" / "pruebas_metricas.md"

# Segunda transcripción de D41, D63, D64, D67, D75, D79, D80 y D84 (no se lee del script)
SEMILLA, REMUESTREOS, P_MIN = 2026, 1000, 0.0001
MARGEN_AUROC, MARGEN_AUPRC = 0.02, 0.10
VARIABLES = ["REING_7D", "REING_7D_CDM", "REING_30D", "REING_30D_CDM"]
MODELOS = ["XGB", "RF", "LR"]
LISTAS = ["SIN_FILTRO", "FRECUENTES", "AZAR_1", "AZAR_2", "AZAR_3", "AZAR_4", "AZAR_5", "SIN_CODIGOS"]
REFERENCIAS = ["FRECUENTES", "AZAR_1", "AZAR_2", "AZAR_3", "AZAR_4", "AZAR_5"]
VALORES_32 = {"sorteos": "1000", "confianza": "95", "probabilidad_minima_logit": "0,0001", "margen_auroc": "0,02",
              "margen_auprc": "0,1"}
VALORES_33 = {"lista_comparada": "A", "lista_elegida": "A", "listas_paso_2": "|".join(LISTAS),
              "carpeta_predicciones_ajuste": "data/processed/predicciones_3.3/ajuste",
              "carpeta_predicciones_listas": "data/processed/predicciones_3.3/listas",
              "carpeta_predicciones_subconjuntos": "data/processed/predicciones_3.3/subconjuntos",
              "carpeta_predicciones_sin_hospital": "data/processed/predicciones_3.3/sin_hospital",
              "carpeta_metricas_33": "data/processed/metricas_3.3"}
CARPETAS = {"ajuste": "carpeta_predicciones_ajuste", "listas": "carpeta_predicciones_listas",
            "subconjuntos": "carpeta_predicciones_subconjuntos", "sin_hospital": "carpeta_predicciones_sin_hospital"}
TOL_AREAS, TOL_CALIBRACION, TOL_CSV = 1e-9, 1e-5, 6e-7
PROCESOS = 40
resultados = []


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


def leer_meta(ruta: Path) -> dict:
    return {k.decode(): v.decode() for k, v in (pq.read_schema(ruta).metadata or {}).items()}


def algunas(malas) -> str:
    malas = sorted(set(malas))
    return "ninguna" if not malas else f"{len(malas)}, por ejemplo {malas[0]}"


def logit_regla(p: np.ndarray) -> np.ndarray:
    """D67: solo los 0 y los 1 exactos cambian."""
    q = p.copy()
    q[p == 0] = P_MIN
    q[p == 1] = 1 - P_MIN
    return np.log(q) - np.log1p(-q)


def intercepto_scipy(y, lp, w) -> float:
    f = lambda a: np.sum(w * (y - 1 / (1 + np.exp(-(a + lp))))) / np.sum(w)
    return brentq(f, -30, 30, xtol=1e-12)


def pendiente_scipy(y, lp, w) -> float:
    total = np.sum(w)

    def f(t):
        eta = t[0] + t[1] * lp
        r = w * (1 / (1 + np.exp(-eta)) - y) / total
        return np.sum(w * (np.logaddexp(0, eta) - y * eta)) / total, np.array([r.sum(), (r * lp).sum()])
    s = minimize(f, x0=[0.0, 1.0], jac=True, method="L-BFGS-B", options={"gtol": 1e-12, "ftol": 1e-16, "maxiter": 10000})
    return float(s.x[1])


def pesos(b: int, n_pacientes: int) -> np.ndarray:
    """D63: n_pacientes extracciones con reposición con numpy.random.default_rng([semilla, b])."""
    extraidos = np.random.default_rng([SEMILLA, b]).integers(0, n_pacientes, size=n_pacientes)
    cuenta = np.zeros(n_pacientes, dtype=np.int64)
    np.add.at(cuenta, extraidos, 1)
    return cuenta


def revisar_tabla(tarea: dict) -> dict:
    """Una tabla, en su proceso: las métricas sin remuestreo y en el primer y el último remuestreo, recalculadas."""
    v = tarea["variable"]
    casos = pd.read_parquet(CASOS, columns=["ID_EGRESO", "ID_PACIENTE", "ANIO_ALTA", "PLIEGUE", v])
    pacientes = np.sort(casos["ID_PACIENTE"].unique())
    anios = sorted(int(t) for t in casos["ANIO_ALTA"].unique())
    pred = pd.read_parquet(tarea["prediccion"])
    df = pd.read_parquet(tarea["metricas"]).sort_values("remuestreo").reset_index(drop=True)
    meta = leer_meta(Path(tarea["metricas"]))
    con = casos[casos[v].notna()]
    u = con.merge(pred, on="ID_EGRESO", how="inner", suffixes=("", "_p"))
    malos = []
    if len(pred) != len(con) or len(u) != len(con) or (u["PLIEGUE"].astype(int) != u["PLIEGUE_p"].astype(int)).any():
        malos.append("casos")
    y, p = u[v].to_numpy(dtype=float), u["PROBABILIDAD"].to_numpy()
    lp, anio, pliegue = logit_regla(p), u["ANIO_ALTA"].to_numpy(), u["PLIEGUE"].to_numpy()
    cero, uno = df.iloc[0], np.ones(len(y))
    if any(abs(cero[k] - x) > TOL_AREAS for k, x in {
            "AUPRC": average_precision_score(y, p), "AUROC": roc_auc_score(y, p), "Brier": brier_score_loss(y, p),
            "prevalencia": y.mean()}.items()):
        malos.append("areas")
    if (int(meta["casos"]), int(meta["reingresos"]), int(meta["ceros"]), int(meta["reingresos_ceros"])) != \
            (len(y), int(y.sum()), int((p == 0).sum()), int(y[p == 0].sum())):
        malos.append("conteo")
    if abs(cero["intercepto"] - intercepto_scipy(y, lp, uno)) > TOL_CALIBRACION or \
            abs(cero["pendiente"] - pendiente_scipy(y, lp, uno)) > TOL_CALIBRACION:
        malos.append("calibracion")
    for t in anios:
        k = anio == t
        if abs(cero[f"intercepto_{t}"] - intercepto_scipy(y[k], lp[k], uno[k])) > TOL_CALIBRACION or \
                abs(cero[f"pendiente_{t}"] - pendiente_scipy(y[k], lp[k], uno[k])) > TOL_CALIBRACION:
            malos.append(f"calibracion_{t}")
    indice = np.searchsorted(pacientes, u["ID_PACIENTE"].to_numpy())
    for b in (1, REMUESTREOS):
        w = pesos(b, len(pacientes))[indice].astype(float)
        fila = df.iloc[b]
        esperado = {"AUPRC": average_precision_score(y, p, sample_weight=w), "AUROC": roc_auc_score(y, p, sample_weight=w),
                    "Brier": brier_score_loss(y, p, sample_weight=w), "prevalencia": np.average(y, weights=w)}
        if any(abs(fila[k] - x) > TOL_AREAS for k, x in esperado.items()) or \
                abs(fila["intercepto"] - intercepto_scipy(y, lp, w)) > TOL_CALIBRACION or \
                abs(fila["pendiente"] - pendiente_scipy(y, lp, w)) > TOL_CALIBRACION:
            malos.append(f"remuestreo_{b}")
        if tarea["anios_remuestreo"]:
            for t in anios:
                k = anio == t
                if abs(fila[f"intercepto_{t}"] - intercepto_scipy(y[k], lp[k], w[k])) > TOL_CALIBRACION or \
                        abs(fila[f"pendiente_{t}"] - pendiente_scipy(y[k], lp[k], w[k])) > TOL_CALIBRACION:
                    malos.append(f"remuestreo_{b}_{t}")
    return {"clave": tarea["clave"], "malos": malos,
            "anio": {t: (float(y[anio == t].mean()), float(p[anio == t].mean())) for t in anios},
            "vuelta": {int(k): (average_precision_score(y[pliegue == k], p[pliegue == k]),
                                roc_auc_score(y[pliegue == k], p[pliegue == k])) for k in np.unique(pliegue)},
            "huella_pacientes": hashlib.sha256(pacientes.astype(np.int64).tobytes()).hexdigest(),
            "huella_1": hashlib.sha256(pesos(1, len(pacientes)).tobytes()).hexdigest()}


def cuantiles(x) -> tuple[float, float]:
    q = pd.Series(x).quantile([0.025, 0.975])
    return float(q.iloc[0]), float(q.iloc[1])


def regla_d64(prc: tuple, roc: tuple) -> str:
    if prc[1] > MARGEN_AUPRC or roc[1] > MARGEN_AUROC:
        return "Pierde"
    return "No pierde" if prc[2] <= MARGEN_AUPRC and roc[2] <= MARGEN_AUROC else "No se puede afirmar"


def lectura(prc: tuple, sobre: str, bajo: str) -> str:
    return sobre if prc[1] > 0 else bajo if prc[2] < 0 else "no se distinguen"


def caida(chica: tuple, grande: tuple) -> dict:
    """De `chica` desde `grande`: la AUPRC como proporción de `grande` y el AUROC en puntos, con cada vuelta."""
    (c, mc), (g, mg) = chica, grande
    prc = (g["AUPRC"] - c["AUPRC"]) / g["AUPRC"]
    roc = g["AUROC"] - c["AUROC"]
    vc, vg = json.loads(mc["por_vuelta"]), json.loads(mg["por_vuelta"])
    ks = sorted(vg, key=int)
    return {"prc": (float(prc.iloc[0]), *cuantiles(prc.iloc[1:])), "roc": (float(roc.iloc[0]), *cuantiles(roc.iloc[1:])),
            "v_prc": [(vg[k][0] - vc[k][0]) / vg[k][0] for k in ks], "v_roc": [vg[k][1] - vc[k][1] for k in ks],
            "casos": mc["casos"] == mg["casos"]}


def main() -> None:
    inicio = time.time()
    # ---------------------------------------------------------------- 1. versión, parámetros y elegidas
    version = leer_csv(REGISTRO_TABLAS)[-1]
    comprobar("Las tablas para los modelos son la versión registrada",
              all(sha256(DATOS / a) == version[c] for a, c in [("modelos_casos.parquet", "sha256_casos"),
                                                                ("modelos_codigos.parquet", "sha256_codigos"),
                                                                ("listas_codigos.parquet", "sha256_listas_codigos")]),
              f"(versión {version['version']})")
    par33 = {f["parametro"]: f["valor"].strip() for f in leer_csv(PARAMETROS)}
    par32 = {f["parametro"]: f["valor"].strip() for f in leer_csv(PARAMETROS_32)}
    par23 = {f["parametro"]: f["valor"].strip() for f in leer_csv(PARAMETROS_23)}
    distintos = [k for k, v in VALORES_33.items() if par33.get(k) != v] + [k for k, v in VALORES_32.items() if par32.get(k) != v]
    comprobar("Los parámetros que usa el script 22 coinciden con la segunda transcripción y la semilla es 2026", not distintos
              and par23.get("semilla") == str(SEMILLA), f"(distintos: {distintos or 'ninguno'})")
    marcadas = {(f["variable"], f["modelo"]): f["codigo"] for f in leer_csv(AJUSTE_20) if f["ELEGIDA"] == "SI"}
    elegidas = {(v, m): par33.get(f"elegida_{v}_{m}") for v in VARIABLES for m in MODELOS}
    comprobar("Las elegidas de los parámetros son las que el script 20 marcó ELEGIDA", elegidas == marcadas,
              f"(distintas: {algunas(f'{v} {m}' for (v, m) in elegidas if elegidas[(v, m)] != marcadas.get((v, m)))})")
    procesadores = par32.get("procesadores", "")

    # ---------------------------------------------------------------- 2. tablas
    tablas, malas_info = {}, []  # (origen, variable, modelo, nombre) -> ruta de la tabla de predicciones
    for (v, m), codigo in elegidas.items():
        tablas[("ajuste", v, m, "A")] = RAIZ / par33["carpeta_predicciones_ajuste"] / f"{v}__{codigo}.parquet"
    for origen in ("listas", "subconjuntos", "sin_hospital"):
        carpeta = RAIZ / par33[CARPETAS[origen]]
        for ruta in sorted(carpeta.glob("*.parquet")) if carpeta.exists() else []:
            p = ruta.stem.split("__")
            if origen == "sin_hospital" and len(p) == 2:
                tablas[(origen, p[0], p[1], "A_SIN_HOSPITAL")] = ruta
            elif origen != "sin_hospital" and len(p) == 3:
                tablas[(origen, p[0], p[1], p[2])] = ruta
            else:
                malas_info.append(f"{origen}/{ruta.name} (nombre)")
    firmas = {}
    ruta_subs = RAIZ / "data" / "processed" / "subconjuntos_3.3" / "subconjuntos.parquet"
    if ruta_subs.exists():
        for (v, s), g in pd.read_parquet(ruta_subs).groupby(["VARIABLE", "SUBCONJUNTO"]):
            nombres = sorted(set(g["CANDIDATA"].astype(str)))
            firmas[(v, str(s))] = hashlib.sha256("\n".join(nombres).encode("utf-8")).hexdigest()[:16]
    comunes = {"semilla": str(SEMILLA), "version_tablas": version["version"], "procesadores": procesadores, "ponderacion": "NO"}
    for (origen, v, m, n), ruta in tablas.items():
        meta = leer_meta(ruta) if ruta.exists() else {}
        debe = {**comunes, "variable": v, "modelo": m, "codigo": elegidas.get((v, m))}
        if origen == "ajuste":
            debe.update(lista="A", hospital="CON")
        elif origen == "sin_hospital":
            debe.update(lista="A", hospital="SIN")
        else:
            debe.update(etapa=origen, nombre=n, hospital="CON")
            if origen == "listas" and n not in LISTAS:
                malas_info.append(f"{origen}/{ruta.name} (lista)")
            if origen == "subconjuntos" and meta.get("firma") != firmas.get((v, n)):
                malas_info.append(f"{origen}/{ruta.name} (firma)")
        if any(meta.get(k) != x for k, x in debe.items()):
            malas_info.append(f"{origen}/{ruta.name}")
    comprobar("La información de cada tabla de predicciones es la que debe tener (elegida, lista o subconjunto y su firma, hospital, semilla, versión y procesadores)",
              not malas_info, f"({len(tablas)} tablas; distintas: {algunas(malas_info)})")
    carpeta_met = RAIZ / par33["carpeta_metricas_33"]
    rutas_met = {k: carpeta_met / k[0] / ruta.name for k, ruta in tablas.items()}
    existentes = {r for o in CARPETAS for r in (carpeta_met / o).glob("*.parquet")} if carpeta_met.exists() else set()
    comprobar("Hay una tabla de métricas por cada tabla de predicciones, y ninguna de más", existentes == set(rutas_met.values()),
              f"({len(existentes)} de {len(rutas_met)}; sin métricas: {algunas(r.name for r in set(rutas_met.values()) - existentes)}; "
              f"de más: {algunas(r.name for r in existentes - set(rutas_met.values()))})")
    huella_22, huella_18 = sha256(SCRIPT_22), sha256(SCRIPT_18)
    leidas, malas_huella, malas_filas = {}, [], []
    for k, ruta in rutas_met.items():
        if ruta not in existentes:
            continue
        df = pd.read_parquet(ruta).sort_values("remuestreo").reset_index(drop=True)
        meta = leer_meta(ruta)
        leidas[k] = (df, meta)
        if meta.get("huella_predicciones") != sha256(tablas[k]) or meta.get("huella_script") != huella_22 \
                or meta.get("huella_script_18") != huella_18:
            malas_huella.append(f"{k[0]}/{ruta.name}")
        if df["remuestreo"].tolist() != list(range(REMUESTREOS + 1)) or df.drop(columns="remuestreo").isna().any().any():
            malas_filas.append(f"{k[0]}/{ruta.name}")
    comprobar("Cada tabla de métricas se hizo con las predicciones y los scripts 22 y 18 de ahora (las mismas huellas)",
              not malas_huella, f"(distintas: {algunas(malas_huella)})")
    comprobar(f"Cada tabla de métricas tiene el valor sin remuestreo y los {REMUESTREOS} remuestreos, sin valores vacíos",
              not malas_filas, f"(distintas: {algunas(malas_filas)})")

    # ---------------------------------------------------------------- 3, 4 y 5. remuestreos y métricas rehechas
    primera = {}
    for k in leidas:
        primera.setdefault(k[2], k)  # una tabla de cada modelo
    tareas = [{"clave": k, "variable": k[1], "prediccion": str(tablas[k]), "metricas": str(rutas_met[k]),
               "anios_remuestreo": primera[k[2]] == k} for k in leidas if tablas[k].exists()]
    rehechas = {}
    with ProcessPoolExecutor(max_workers=min(PROCESOS, max(1, len(tareas)), os.cpu_count() or 1)) as pozo:
        for r in pozo.map(revisar_tabla, tareas):
            rehechas[r["clave"]] = r
            print(f"  revisada {r['clave'][0]}/{rutas_met[r['clave']].stem}" + (f": {r['malos']}" if r["malos"] else ""), flush=True)
    huellas = {(r["huella_pacientes"], r["huella_1"]) for r in rehechas.values()}
    en_33 = {(m["huella_pacientes"], m["huella_remuestreo_1"]) for _, m in leidas.values()}
    carpeta_32 = RAIZ / par32["carpeta_metricas"]
    en_32 = {(m.get("huella_pacientes"), m.get("huella_sorteo_1")) for m in
             (leer_meta(r) for r in (carpeta_32.glob("*.parquet") if carpeta_32.exists() else []))}
    comprobar("Los remuestreos por paciente, rehechos aquí, son los de todas las tablas de la 3.3 y de la 3.2 (lista de pacientes y primer remuestreo)",
              len(huellas) == 1 and en_33 == huellas and en_32 == huellas, f"(3.3: {len(en_33)} huellas; 3.2: {len(en_32)} huellas)")
    que = lambda *claves: algunas(f"{k[0]}/{rutas_met[k].stem}" for k, r in rehechas.items()
                                  if any(x.split("_")[0] in claves or x in claves for x in r["malos"]))
    comprobar("Cada tabla de predicciones tiene exactamente los casos con dato en su variable, cada uno con su pliegue",
              que("casos") == "ninguna", f"(distintas: {que('casos')})")
    comprobar("Sin remuestreo, la AUPRC, el AUROC, el Brier y la prevalencia coinciden con scikit-learn", que("areas") == "ninguna",
              f"({len(rehechas)} tablas; distintas: {que('areas')})")
    comprobar("Los casos, los reingresos, los casos con probabilidad 0 y sus reingresos coinciden con un recuento",
              que("conteo") == "ninguna", f"(distintas: {que('conteo')})")
    comprobar("Sin remuestreo, el intercepto y la pendiente, en general y de cada año, coinciden con scipy",
              que("calibracion") == "ninguna", f"(distintas: {que('calibracion')})")
    comprobar("El primer y el último remuestreo, rehechos desde cero, dan las métricas guardadas en todas las tablas",
              que("remuestreo") == "ninguna", f"({2 * len(rehechas)} remuestreos; distintas: {que('remuestreo')})")

    # ---------------------------------------------------------------- 6. CSV de métricas
    csv_m = pd.read_csv(CSV_METRICAS, sep=";", decimal=",", encoding="utf-8-sig", dtype={"grupo": str, "nombre": str})
    mal_csv, esperadas_m = [], 0
    for k, (df, meta) in leidas.items():
        sub = csv_m[(csv_m["fuente"] == k[0]) & (csv_m["variable"] == k[1]) & (csv_m["modelo"] == k[2]) & (csv_m["nombre"] == k[3])]
        sub = {(f["grupo"], f["metrica"]): (f["valor"], f["inferior"], f["superior"]) for _, f in sub.iterrows()}
        cero, esperado = df.iloc[0], {}
        for x in ["prevalencia", "AUPRC", "AUROC", "Brier", "intercepto", "pendiente"]:
            esperado[("TODOS", x)] = (cero[x], *cuantiles(df[x].iloc[1:]))
        esperado[("TODOS", "cociente_AUPRC_prevalencia")] = (cero["AUPRC"] / cero["prevalencia"], np.nan, np.nan)
        esperado[("TODOS", "Brier_referencia")] = (cero["prevalencia"] * (1 - cero["prevalencia"]), np.nan, np.nan)
        esperado[("TODOS", "casos_con_0")] = (float(meta["ceros"]), np.nan, np.nan)
        esperado[("TODOS", "reingresos_con_0")] = (float(meta["reingresos_ceros"]), np.nan, np.nan)
        r = rehechas.get(k)
        for t, (obs, pre) in (r["anio"] if r else {}).items():
            for x in ["intercepto", "pendiente"]:
                esperado[(str(t), x)] = (cero[f"{x}_{t}"], *cuantiles(df[f"{x}_{t}"].iloc[1:]))
            esperado[(str(t), "observado")], esperado[(str(t), "predicho")] = (obs, np.nan, np.nan), (pre, np.nan, np.nan)
        for vt, (prc, roc) in (r["vuelta"] if r else {}).items():
            esperado[(f"VUELTA_{vt}", "AUPRC")], esperado[(f"VUELTA_{vt}", "AUROC")] = (prc, np.nan, np.nan), (roc, np.nan, np.nan)
        esperadas_m += len(esperado)
        for clave, valores in esperado.items():
            leido = sub.get(clave)
            if leido is None or any((np.isnan(z) and not pd.isna(x)) or (not np.isnan(z) and (pd.isna(x) or abs(x - z) > TOL_CSV))
                                    for x, z in zip(leido, valores)):
                mal_csv.append(f"{k[0]}/{k[1]} {k[2]} {k[3]} {clave}")
    comprobar("Cada valor e intervalo de 22_metricas.csv coincide con el recalculado aquí", not mal_csv and len(csv_m) == esperadas_m,
              f"({len(csv_m)} filas, se esperaban {esperadas_m}; distintas: {algunas(mal_csv)})")

    # ---------------------------------------------------------------- 7. comparaciones
    metricas_32 = {}
    for v in VARIABLES:
        for m in MODELOS:
            ruta = carpeta_32 / f"{v}__{m}__A__con_hospital__sin_ponderar.parquet"
            if ruta.exists():
                metricas_32[(v, m)] = (pd.read_parquet(ruta).sort_values("sorteo").reset_index(drop=True), leer_meta(ruta))
    esperadas, mal_casos = {}, []

    def anotar(tipo, v, m, nombre, desde, c, veredicto, lec, medidas=("caída relativa de la AUPRC", "caída del AUROC"), margen=True):
        esperadas[(tipo, v, m, nombre, desde, medidas[0])] = (*c["prc"], MARGEN_AUPRC if margen else None, veredicto, lec, c["v_prc"])
        esperadas[(tipo, v, m, nombre, desde, medidas[1])] = (*c["roc"], MARGEN_AUROC if margen else None, veredicto, lec, c["v_roc"])
        if not c["casos"]:
            mal_casos.append(f"{tipo} {v} {m} {nombre}")

    for v in VARIABLES:
        for m in MODELOS:
            a = leidas.get(("ajuste", v, m, "A"))
            if a is None:
                continue
            sf = leidas.get(("listas", v, m, "SIN_FILTRO"))
            if sf is not None:
                c = caida(a, sf)
                anotar("SIN_FILTRO", v, m, "A", "SIN_FILTRO", c, regla_d64(c["prc"], c["roc"]),
                       lectura(c["prc"], "la sin filtro es mejor", "la A es mejor"))
            superadas, faltan, comparadas = 0, [], 0
            for r in REFERENCIAS + ["SIN_CODIGOS"]:
                t = leidas.get(("listas", v, m, r))
                if t is None:
                    faltan += [r] if r in REFERENCIAS else []
                    continue
                c, inverso = caida(t, a), caida(a, t)
                ver = {"Pierde": "La A la supera", "No pierde": "La A no la supera"}.get(regla_d64(c["prc"], c["roc"]), "No se puede afirmar")
                if regla_d64(inverso["prc"], inverso["roc"]) == "Pierde":
                    ver = "La A pierde frente a ella (D64)"
                if r in REFERENCIAS:
                    comparadas += 1
                    superadas += ver == "La A la supera"
                    anotar("REFERENCIA", v, m, r, "A", c, ver, lectura(c["prc"], "la A es mejor", "la referencia es mejor"))
                else:
                    anotar("SIN_CODIGOS", v, m, r, "A", c, ver + " (solo informa)", lectura(c["prc"], "la A es mejor", "sin códigos es mejor"))
            if comparadas or faltan:
                aporte = ("falta comparar " + ", ".join(faltan)) if faltan else \
                    "demostrado" if superadas == len(REFERENCIAS) else "reducir la dimensión"
                esperadas[("APORTE", v, m, "referencias", "A", "listas de referencia que la A supera")] = (
                    float(superadas), None, None, None, aporte, f"{superadas} de {comparadas}", [None] * 5)
            for k in [k for k in leidas if k[0] == "subconjuntos" and k[1] == v and k[2] == m]:
                c = caida(leidas[k], a)
                anotar("SUBCONJUNTO", v, m, k[3], "A", c, regla_d64(c["prc"], c["roc"]),
                       lectura(c["prc"], "el completo es mejor", "el subconjunto es mejor"))
            sh = leidas.get(("sin_hospital", v, m, "A_SIN_HOSPITAL"))
            if sh is not None:
                c = caida(sh, a)
                anotar("SIN_HOSPITAL", v, m, "A_SIN_HOSPITAL", "A", c, regla_d64(c["prc"], c["roc"]) + " (solo informa)",
                       lectura(c["prc"], "con hospital es mejor", "sin hospital es mejor"))
            if (v, m) in metricas_32:
                t32, m32 = metricas_32[(v, m)]
                mej, dif = a[0]["AUPRC"] / t32["AUPRC"] - 1, a[0]["AUROC"] - t32["AUROC"]
                v33, v32 = json.loads(a[1]["por_vuelta"]), json.loads(m32["por_vuelta"])
                ks = sorted(v33, key=int)
                c = {"prc": (float(mej.iloc[0]), *cuantiles(mej.iloc[1:])), "roc": (float(dif.iloc[0]), *cuantiles(dif.iloc[1:])),
                     "v_prc": [v33[k][0] / v32[k][0] - 1 for k in ks], "v_roc": [v33[k][1] - v32[k][1] for k in ks],
                     "casos": a[1]["casos"] == m32["casos"]}
                anotar("AJUSTE_32", v, m, "A", "A de la 3.2", c, "solo informa",
                       lectura(c["prc"], "la ajustada es mejor", "la de la 3.2 es mejor"),
                       ("mejora relativa de la AUPRC", "mejora del AUROC"), margen=False)

    numero = lambda x: None if x == "" else float(x.replace(",", "."))
    en_csv = {(f["tipo"], f["variable"], f["modelo"], f["nombre"], f["desde"], f["medida"]): f for f in leer_csv(CSV_COMPARACIONES)}
    comprobar("22_comparaciones.csv tiene exactamente las comparaciones posibles con las tablas que hay", set(en_csv) == set(esperadas),
              f"({len(esperadas)} filas; faltan {len(set(esperadas) - set(en_csv))}, sobran {len(set(en_csv) - set(esperadas))})")

    def igual(x, z) -> bool:
        return (x is None and z is None) or (x is not None and z is not None and abs(x - z) <= TOL_CSV)
    malas_v, malas_t = [], []
    for k in set(en_csv) & set(esperadas):
        f, e = en_csv[k], esperadas[k]
        numeros = [numero(f[c]) for c in ("valor", "inferior", "superior", "margen")] + [numero(f[f"vuelta_{i}"]) for i in range(1, 6)]
        if not all(igual(x, z) for x, z in zip(numeros, [*e[:4], *e[6]])):
            malas_v.append(" / ".join(k[:4]))
        if f["veredicto"] != e[4] or f["lectura"] != e[5]:
            malas_t.append(" / ".join(k[:4]))
    comprobar("Los valores, los intervalos, los márgenes y las caídas por vuelta de 22_comparaciones.csv coinciden con los recalculados aquí",
              not malas_v, f"(distintas: {algunas(malas_v)})")
    comprobar("Los veredictos de D64, D75 y D79, el aporte del filtro y las lecturas coinciden con la segunda transcripción de las reglas",
              not malas_t, f"(distintos: {algunas(malas_t)})")
    comprobar("Cada comparación junta tablas con los mismos casos", not mal_casos, f"(distintas: {algunas(mal_casos)})")
    comprobar("La prueba corrió entera, sin errores", True)

    # ---------------------------------------------------------------- reporte
    bien = all(ok for _, ok in resultados)
    print(f"\nRESULTADO: {'todas las comprobaciones se cumplen' if bien else 'HAY FALLAS'} ({time.time() - inicio:.0f} s)")
    cuantas = ", ".join(f"{o} {sum(k[0] == o for k in leidas)}" for o in CARPETAS)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text("\n\n".join([
        "# Prueba independiente de las métricas de la 3.3 (script 22)",
        f"Generado por `{ACTIVIDAD.name}/pruebas/verificar_22_metricas.py` el {date.today():%d-%m-%Y}. Revisa por otro camino lo que "
        "dejó el script 22: las áreas y el Brier con scikit-learn, la calibración con scipy, los remuestreos con la receta de D63 "
        "escrita aquí, y las comparaciones, sus veredictos y sus lecturas con una segunda transcripción de D64, D75 y D79.",
        f"Tablas para los modelos: versión {version['version']}. Tablas de métricas revisadas: {len(leidas)} ({cuantas}).",
        f"**Resultado: {'todas las comprobaciones se cumplen' if bien else 'HAY FALLAS'}** ({len(resultados)} comprobaciones, "
        f"{sum(not ok for _, ok in resultados)} fallas, {time.time() - inicio:.0f} s).",
        "\n".join(f"- {texto}: **{'sí' if ok else 'NO'}**." for texto, ok in resultados)]) + "\n", encoding="utf-8", newline="\n")
    print(f"Reporte guardado en {SALIDA}")
    sys.exit(0 if bien else 1)


if __name__ == "__main__":
    main()
