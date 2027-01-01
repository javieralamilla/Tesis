"""Prueba independiente de los conteos con cortes fijos en el LASSO con tramos (actividad 3.3, script 28).

Revisa por otro camino lo que dejó el script 28, sin usar ninguna de sus funciones. Las medidas, la elección, los deciles y las
reglas de D64 son las de la prueba del script 25, que están escritas aparte de los scripts; los cortes fijos, el criterio de D93 y
los modelos se escriben aquí. Para volver a entrenar, de los scripts se usan solo las matrices sin tramos (17, 20 y 21).

  1. Versión y parámetros. Las tablas para los modelos son la versión registrada, y los parámetros del 28, los del 25 y los fijos de
     la 3.2 coinciden con una segunda transcripción (D61, D62, D64, D71, D87 y D93).
  2. Conjuntos. Se arman otra vez desde las tablas de los scripts 14, 19 y 24; el núcleo de las de 7 días es el K10 y no se entrena.
  3. Tablas de predicciones. Están las de todos los conjuntos y valores de C, y ninguna más. Cada una tiene la información que dice
     su nombre, la firma de su conjunto, los procesadores de la 3.2 (H47), los scripts de ahora (la misma huella SHA-256) y las
     versiones de D65, y exactamente los casos con dato en su variable, con su pliegue.
  4. Medidas y elección. Las de reportes/28_ajuste.csv y 28_registro.csv son las calculadas aquí desde las predicciones, y la regla de
     D71 elige el mismo C. Como en la prueba del 25, se acepta una pendiente en blanco solo fuera del límite, donde no se elige.
  5. Tramos. En cada vuelta, los tramos de cada conteo, sus casos y sus reingresos en el entrenamiento, contados aquí desde la tabla de
     casos, son los que anotó el script; y las columnas de cada conjunto son las del mismo conjunto del script 25, más o menos solo la
     diferencia de los conteos: lo demás no cambió.
  6. Repetición. La vuelta 1 del completo y del K10, con las matrices, los tramos y el modelo armados aquí y las respuestas de validación
     desordenadas: con los conteos en cortes fijos da lo que guardó el script 28, y con los conteos en deciles, lo que guardó el 25. Usa
     el mayor C cuya vuelta 1 tardó a lo más MINUTOS_REPETICION.
  7. Métricas. Hay una tabla por cada elegida, hecha con las predicciones de ahora, 1.000 remuestreos y la semilla 2026, y las del
     script 25 con que se compara también son de sus predicciones de ahora. Dos remuestreos del K10 se rehacen aquí con scikit-learn.
  8. Comparaciones y decisión. Cada fila de reportes/28_comparaciones.csv se rehace aquí, y el criterio de D93, escrito aquí, da la
     decisión de reportes/28_decision.csv.

Solo lee. Deja reportes/pruebas_conteos_lasso.md. Si una parte se corta por un error, la prueba no pasa y el error se informa.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65), después de las etapas ajuste y metricas del 28:
    python 3.3_hiperparametros_subconjunto/pruebas/verificar_28_conteos_lasso.py

Termina con código 0 si todas las comprobaciones se cumplen y con 1 si alguna falla.
"""

import importlib.util
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import scipy.sparse as sp
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
REPORTES = ACTIVIDAD / "reportes"
PRUEBA_25 = ACTIVIDAD / "pruebas" / "verificar_25_ajuste_conjuntos.py"
SCRIPT_28 = ACTIVIDAD / "scripts" / "28_conteos_lasso.py"


def cargar_modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


v25 = cargar_modulo("verificar_25", PRUEBA_25)
comprobar, leer_csv, sha256, numero, leer_meta, iguales, algunas, firma = (
    getattr(v25, n) for n in ("comprobar", "leer_csv", "sha256", "numero", "leer_meta", "iguales", "algunas", "firma"))

# Segunda transcripción (no se lee de los archivos del script)
VARIABLES, PLIEGUES, SEMILLA = v25.VARIABLES, v25.PLIEGUES, 2026
BASES = ["A", "K10", "NUCLEO", "HIPOTESIS"]
CONTEOS = ["HOSP_PREVIAS", "HOSP_PREVIAS_NO_PLANIF", "CMA_PREVIAS", "SESIONES_PREVIAS"]
TOPE = 3
DECIDEN = ["A", "K10"]
MINIMO_MEJORAS = 4
VALORES_28 = {"conjuntos_28": "|".join(BASES), "conteos_cortes_fijos": "|".join(CONTEOS), "conteos_tope": str(TOPE),
              "conteos_deciden": "|".join(DECIDEN), "conteos_minimo_mejoras": str(MINIMO_MEJORAS),
              "carpeta_predicciones_conteos": "data/processed/predicciones_3.3/conteos"}
PREDICCIONES = RAIZ / "data" / "processed" / "predicciones_3.3"
METRICAS = RAIZ / "data" / "processed" / "metricas_3.3"
VARIABLE_REPETICION = "REING_7D_CDM"  # la más chica
MINUTOS_REPETICION = 10
REMUESTREOS_REHECHOS = [1, 2]
errores = v25.errores
CASOS_PROCESO = {}


def revisar_tabla(tarea: dict) -> dict:
    """Una tabla de predicciones, en su proceso: su información, sus casos, su detalle y sus medidas calculadas aquí."""
    v, ruta = tarea["variable"], Path(tarea["ruta"])
    salida = {"nombre": ruta.name, "meta": False, "firma": False, "huella": False, "casos": False, "medidas": None, "detalle": None,
              "error": ""}
    try:
        if "casos" not in CASOS_PROCESO:
            CASOS_PROCESO["casos"] = pd.read_parquet(v25.CASOS, columns=["ID_EGRESO", "PLIEGUE"] + VARIABLES)
        meta = leer_meta(ruta)
        esperado = {"etapa": "conteos", "variable": v, "conjunto": tarea["conjunto"], "forma": "CONTEOS", "modelo": "LR",
                    "codigo": tarea["codigo"], "hospital": "CON", "ponderacion": "NO", "semilla": str(SEMILLA),
                    "version_tablas": tarea["version"], "conteos": "|".join(CONTEOS), "tope": str(TOPE), "tramos": str(v25.TRAMOS)}
        salida["meta"] = (all(meta.get(k) == x for k, x in esperado.items())
                          and json.loads(meta.get("valores", "null")) == {"C": tarea["C"]}
                          and numero(meta.get("procesadores")) == numero(tarea["procesadores"]))  # H47
        salida["firma"] = meta.get("firma") == tarea["firma"]
        salida["huella"] = all(meta.get(k) == x for k, x in tarea["huella"].items())
        salida["detalle"] = json.loads(meta["detalle"])
        pred = pd.read_parquet(ruta)
        con = CASOS_PROCESO["casos"]
        con = con[con[v].notna()]
        u = con.merge(pred, on="ID_EGRESO", how="inner", suffixes=("", "_pred"))
        p = u["PROBABILIDAD"].to_numpy(np.float64)
        salida["casos"] = (len(pred) == len(con) == len(u) and not pred["ID_EGRESO"].duplicated().any()
                           and bool((u["PLIEGUE"].astype(int) == u["PLIEGUE_pred"].astype(int)).all())
                           and bool(np.isfinite(p).all() and (p >= 0).all() and (p <= 1).all()))
        if salida["casos"]:
            salida["medidas"] = v25.medir(u[v].to_numpy(np.float64), p, u["PLIEGUE"].to_numpy())
    except Exception as e:
        salida["error"] = f"{ruta.name}: {type(e).__name__}: {e}"
    return salida


# ------------------------------------------------------------------ 5 y 6. tramos, matrices y modelos, armados aquí
def fijos_aqui(ent: np.ndarray, val: np.ndarray) -> tuple[np.ndarray, np.ndarray, list[int]]:
    """D93, escrita aquí con pandas: (−∞, 0], (0, 1], (1, 2] y (2, ∞). Un tramo sin casos en el entrenamiento se junta con el que
    sigue; si era el último, con el anterior. Devuelve el tramo de cada caso y el valor de cada tramo que queda."""
    bordes = [-np.inf, *range(TOPE), np.inf]
    te, tv = (pd.cut(x, bins=bordes, labels=False).astype(int) for x in (ent, val))
    hay = [t for t in range(TOPE + 1) if (te == t).any()]
    a = np.array([next((i for i, h in enumerate(hay) if h >= t), len(hay) - 1) for t in range(TOPE + 1)])
    return a[te], a[tv], hay


def en_columnas(te: np.ndarray, tv: np.ndarray) -> tuple[sp.csr_matrix, sp.csr_matrix]:
    """Una columna por tramo, dividida por su desviación típica en el entrenamiento (D60)."""
    k = int(te.max()) + 1
    p = np.bincount(te, minlength=k) / len(te)
    escala = 1.0 / np.where(p * (1 - p) == 0, 1.0, np.sqrt(p * (1 - p)))
    return tuple(sp.csr_matrix((escala[t], (np.arange(len(t)), t)), shape=(len(t), k)) for t in (te, tv))


def matrices_vuelta_1(ctx, base: str, fijos: bool) -> dict:
    """La vuelta 1 de un conjunto: la matriz sin tramos, de los scripts; los tramos, de aquí. Las respuestas de validación van
    desordenadas: si el entrenamiento las mirara, las probabilidades cambiarían."""
    _, s20, s17, par, col, datos, subs = ctx
    vd = s17.preparar_variable(datos, VARIABLE_REPETICION)
    y, filas = vd["y"].copy(), np.flatnonzero(vd["pliegue"] == 1)
    nuevas = np.random.default_rng(SEMILLA).permutation(y[filas])
    cambiadas = int((nuevas != y[filas]).sum())
    y[filas] = nuevas
    vd = {**vd, "y": y}
    vueltas, _ = s20.preparar_vueltas(vd, datos, col, {**par, "lista_ajuste": "A" if base == "A" else "SUB_" + base}, s17, True, [1])
    vt = vueltas[0]
    X_e, X_v, cand = vt["X_ent"], vt["X_val"], vt["candidata"]
    if base != "A":
        quedan = set(subs[(VARIABLE_REPETICION, base)]["variables"])
        usar = np.array([c in quedan or str(c).startswith("codigo ") for c in cand], dtype=bool)
        X_e, X_v, cand = X_e[:, usar], X_v[:, usar], cand[usar]
    entren = np.flatnonzero(vd["pliegue"] != 1)
    crudos = pd.read_parquet(v25.CASOS, columns=["ID_EGRESO"] + v25.NUMERICAS).set_index("ID_EGRESO").loc[vd["id_egreso"]]
    numericas = [c for c in v25.NUMERICAS if c in set(cand)]
    be, bv = [], []
    for c in numericas:
        x = crudos[c].to_numpy(dtype=np.float64)
        x = np.where(np.isnan(x), np.nanmedian(x[entren]), x)
        if fijos and c in CONTEOS:
            e, w = en_columnas(*fijos_aqui(x[entren], x[vt["valid_idx"]])[:2])
        else:
            e, w, _ = v25.tramos_aqui(x[entren], x[vt["valid_idx"]])
        be.append(e)
        bv.append(w)
    resto = np.array([c not in numericas for c in cand], dtype=bool)
    X_e, X_v = sp.hstack(be + [X_e[:, resto]], format="csr"), sp.hstack(bv + [X_v[:, resto]], format="csr")
    X_e.sum_duplicates()
    return {"X_ent": X_e, "y_ent": vt["y_ent"], "X_val": X_v, "id": vd["id_egreso"][vt["valid_idx"]], "cambiadas": cambiadas}


def ajustar_aqui(X_ent, y_ent, X_val, C: float) -> np.ndarray:
    """El LASSO con los valores fijos de la 3.2 (D62 y H36, sin ponderar), escritos aquí."""
    m = LogisticRegression(C=C, l1_ratio=1.0, solver="liblinear", intercept_scaling=100.0, max_iter=1000, tol=0.0001,
                           random_state=SEMILLA)
    return m.fit(X_ent, y_ent).predict_proba(X_val)[:, 1]


# ------------------------------------------------------------------ las partes de la prueba
def parte_tablas() -> dict:
    """1 a 3: versión, parámetros, conjuntos y tablas de predicciones."""
    version = leer_csv(v25.REGISTRO_TABLAS)[-1]
    comprobar("Las tablas para los modelos son la versión registrada",
              sha256(v25.CASOS) == version["sha256_casos"] and sha256(v25.CODIGOS) == version["sha256_codigos"]
              and sha256(v25.LISTAS) == version["sha256_listas_codigos"], f"(versión {version['version']})")
    distintos, leidos_32 = {}, {}
    for ruta, valores in [(v25.PARAMETROS, {**v25.VALORES_33, **VALORES_28}), (v25.PARAMETROS_32, v25.VALORES_32),
                          (v25.PARAMETROS_23, v25.VALORES_23)]:
        leidos = {f["parametro"]: f["valor"].strip() for f in leer_csv(ruta)}
        distintos.update({k: leidos.get(k) for k, x in valores.items() if leidos.get(k) != x})
        leidos_32 = leidos if ruta == v25.PARAMETROS_32 else leidos_32
    comprobar("Los parámetros de los scripts 28 y 25 y los fijos de la 3.2 coinciden con la segunda transcripción", not distintos,
              f"(distintos: {distintos})" if distintos else "")

    conj_25 = v25.conjuntos_otra_vez(RAIZ / v25.VALORES_33["carpeta_insumos"],
                                     RAIZ / v25.VALORES_33["carpeta_subconjuntos"] / "subconjuntos.parquet")
    conj, faltan = {}, []
    for v in VARIABLES:
        for b in BASES:
            d = conj_25.get((v, b + "_TRAMOS"))
            if d is None:
                faltan.append(f"{v} {b}")
            elif not d["igual_a"]:
                candidatas = set(CONTEOS) if d["candidatas"] is None else set(CONTEOS) & set(d["candidatas"])
                conj[(v, b)] = {"firma": firma([d["firma"], "conteos=" + ",".join(CONTEOS), f"tope={TOPE}"]), "conteos": candidatas}
    comprobar("Cada conjunto se arma desde las tablas de los scripts 14, 19 y 24, y el núcleo de las de 7 días es el K10",
              not faltan and {v for v, b in conj if b == "NUCLEO"} == {"REING_30D", "REING_30D_CDM"}, algunas(faltan) or
              f"({len(conj)} conjuntos)")
    c_de = {k: x["C"] for k, (m, x) in v25.valores_del_20().items() if m == "LR"}
    esperado = {f"{v}__{b}_CONTEOS__{k}.parquet": (v, b, k) for v, b in conj for k in c_de}
    carpeta = PREDICCIONES / "conteos"
    archivos = {r.name: r for r in carpeta.glob("*.parquet")} if carpeta.exists() else {}
    comprobar("Están las tablas de todos los conjuntos y valores de C, y ninguna otra", set(archivos) == set(esperado) and esperado,
              f"({len(esperado)} tablas)" if set(archivos) == set(esperado) else
              f"(faltan {sorted(set(esperado) - set(archivos))[:3]}; sobran {sorted(set(archivos) - set(esperado))[:3]})")
    huella = {"script_28": sha256(SCRIPT_28), "script_25": sha256(v25.SCRIPT_25), "script_21": sha256(v25.SCRIPT_21),
              "script_20": sha256(v25.SCRIPT_20), "script_17": sha256(v25.SCRIPT_17), "scikit_learn": v25.VERSIONES["scikit_learn"]}
    tareas = [{"ruta": str(archivos[n]), "variable": v, "conjunto": b + "_CONTEOS", "codigo": k, "C": c_de[k],
               "firma": conj[(v, b)]["firma"], "version": version["version"], "procesadores": leidos_32.get("procesadores"),
               "huella": huella} for n, (v, b, k) in sorted(esperado.items()) if n in archivos]
    n_proc = max(1, min(int(numero(leidos_32.get("procesadores"))), len(tareas) or 1))
    print(f"    Revisando {len(tareas)} tablas, {n_proc} a la vez...", flush=True)
    malas, tablas = {k: [] for k in ("meta", "firma", "huella", "casos")}, {}
    with ProcessPoolExecutor(max_workers=n_proc) as procesos:
        for r in procesos.map(revisar_tabla, tareas):
            for k in malas:
                malas[k] += [] if r[k] else [r["nombre"]]
            if r["error"]:
                errores.append(r["error"])
            if r["medidas"] is not None:
                tablas[esperado[r["nombre"]]] = {**r["medidas"], "codigo": esperado[r["nombre"]][2], "detalle": r["detalle"]}
    comprobar("La información de cada tabla coincide con su nombre: variable, conjunto, forma, el C, los conteos y el tope, con "
              "hospital, sin ponderar, semilla, versión de las tablas y número de procesadores (H47)", tareas and not malas["meta"],
              algunas(malas["meta"]))
    comprobar("El conjunto de cada tabla es el armado otra vez en esta prueba (la misma firma)", tareas and not malas["firma"],
              algunas(malas["firma"]))
    comprobar("Todas las tablas se hicieron con los scripts 28, 25, 21, 20 y 17 de ahora (la misma huella SHA-256) y con scikit-learn "
              f"{v25.VERSIONES['scikit_learn']} (D65)", tareas and not malas["huella"], algunas(malas["huella"]))
    comprobar("Cada tabla tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades entre 0 y 1",
              tareas and not malas["casos"], algunas(malas["casos"]))
    return {"conj": conj, "c_de": c_de, "tablas": tablas}


def parte_medidas(ctx: dict) -> None:
    """4: las medidas de los CSV y la elección."""
    conj, c_de, tablas = ctx["conj"], ctx["c_de"], ctx["tablas"]
    aj = {(f["variable"], f["conjunto"].removesuffix("_CONTEOS"), f["codigo"]): f for f in leer_csv(REPORTES / "28_ajuste.csv")}
    reg = {(f["variable"], f["conjunto"].removesuffix("_CONTEOS"), f["codigo"], int(f["pliegue"])): f
           for f in leer_csv(REPORTES / "28_registro.csv")}
    ctx["registro"] = reg
    grupos = {k: [tablas[(*k, c)] for c in c_de if (*k, c) in tablas] for k in conj}
    limites = {k: v25.limite_aqui(fs) for k, fs in grupos.items() if fs}
    distintas, sin_pendiente = [], []
    for (v, b, codigo), m in tablas.items():
        f, nombre = aj.get((v, b, codigo)), f"{v} {b} {codigo}"
        if f is None:
            distintas.append(nombre)
            continue
        ok = all(iguales(m[k], numero(f[k]), v25.TOLERANCIA) for k in ["AUPRC", "AUROC", "Brier", "EE", "AUPRC_promedio_vueltas"])
        for i, k in enumerate(PLIEGUES):
            r = reg.get((v, b, codigo, k), {})
            ok = (ok and iguales(m["AUPRC_vueltas"][i], numero(f[f"AUPRC_vuelta_{k}"]), v25.TOLERANCIA)
                  and iguales(m["AUPRC_vueltas"][i], numero(r.get("AUPRC")), v25.TOLERANCIA)
                  and iguales(m["AUROC_vueltas"][i], numero(r.get("AUROC")), v25.TOLERANCIA))
        ok = ok and iguales(m["intercepto"], numero(f["intercepto"]), v25.TOLERANCIA_CALIBRACION)
        if math.isnan(numero(f["pendiente"])) and not math.isnan(m["pendiente"]):
            sin_pendiente.append(nombre)
            ok = ok and m["AUPRC"] < limites[(v, b)]
        else:
            ok = ok and iguales(m["pendiente"], numero(f["pendiente"]), v25.TOLERANCIA_CALIBRACION)
        ok = ok and m["ceros"] == int(f["ceros"]) and m["reingresos_ceros"] == int(f["reingresos_ceros"])
        distintas += [] if ok else [nombre]
    comprobar("Las medidas de reportes/28_ajuste.csv y 28_registro.csv son las calculadas otra vez desde las predicciones (AUPRC y AUROC "
              "con scikit-learn, juntas y por vuelta; error estándar; Brier; calibración con scipy; casos en 0)",
              tablas and len(aj) == len(tablas) and not distintas, algunas(distintas) or f"({len(tablas)} tablas" + (
                  f"; {len(sin_pendiente)} sin pendiente en el script, todas fuera del límite)" if sin_pendiente else ")"))
    elegidas, distintas = {}, []
    for k, fs in grupos.items():
        if len(fs) != len(c_de):
            distintas.append(" ".join(k) + " (faltan tablas)")
            continue
        elegidas[k] = v25.elegir_aqui(fs, "LR", c_de)
        distintas += [] if [c for c in c_de if aj.get((*k, c), {}).get("ELEGIDA") == "SI"] == [elegidas[k]] else [" ".join(k)]
    comprobar("La regla de D71, escrita aparte, elige en cada conjunto el C marcado ELEGIDA en 28_ajuste.csv", elegidas and not distintas,
              algunas(distintas) or f"({len(elegidas)} conjuntos)")
    ctx["elegidas"] = elegidas


def parte_tramos(ctx: dict) -> None:
    """5: los tramos de cada conteo contados aquí, y las columnas que no cambiaron."""
    casos = pd.read_parquet(v25.CASOS, columns=["PLIEGUE"] + CONTEOS + VARIABLES)
    aqui = {}
    for v in VARIABLES:
        con = casos[casos[v].notna()]
        for k in PLIEGUES:
            ent = con[con["PLIEGUE"] != k]
            for c in CONTEOS:
                x, y = ent[c].to_numpy(dtype=np.float64), ent[v].to_numpy(dtype=np.float64)
                te, _, hay = fijos_aqui(x, x[:1])
                g = pd.Series(y).groupby(te).agg(["size", "sum"])
                aqui[(v, k, c)] = {"valores": hay, "casos": g["size"].astype(int).tolist(), "reingresos": g["sum"].astype(int).tolist(),
                                   "tramos_deciles": len(v25.cortes_aqui(x, v25.TRAMOS)) + 1}
    del_25 = {}
    malos_t, malas_c, juntados = [], [], 0
    for (v, b, codigo), t in ctx["tablas"].items():
        d, nombre = t["detalle"], f"{v} {b} {codigo}"
        if (v, b) not in del_25:
            del_25[(v, b)] = json.loads(leer_meta(PREDICCIONES / "conjuntos" / f"{v}__{b}_TRAMOS__{codigo}.parquet")["detalle"])
        antes = del_25[(v, b)]
        for i, k in enumerate(PLIEGUES):
            esperado = {c: aqui[(v, k, c)] for c in CONTEOS if c in ctx["conj"][(v, b)]["conteos"]}
            malos_t += [] if d["conteos"][i] == esperado else [f"{nombre}, vuelta {k}"]
            nuevas = sum(len(x["valores"]) - x["tramos_deciles"] for x in esperado.values())
            otras = {c: n for c, n in d["tramos"][i].items() if c not in esperado}
            malas_c += [] if (d["columnas_por_vuelta"][i] == antes["columnas_por_vuelta"][i] + nuevas
                              and otras == {c: n for c, n in antes["tramos"][i].items() if c not in esperado}
                              and d["codigos_por_vuelta"][i] == antes["codigos_por_vuelta"][i]) else [f"{nombre}, vuelta {k}"]
            juntados += sum(len(x["valores"]) < TOPE + 1 for x in esperado.values()) if codigo == min(ctx["c_de"]) else 0
    comprobar("Los tramos de cada conteo, sus casos y sus reingresos en el entrenamiento de cada vuelta son los contados aquí desde la "
              "tabla de casos", ctx["tablas"] and not malos_t, algunas(malos_t) or (
                  f"(en {juntados} conteos y vueltas quedaron menos de {TOPE + 1} tramos, porque uno no tenía casos)" if juntados else
                  f"(los {TOPE + 1} tramos, en todos los conteos y vueltas)"))
    comprobar("Cada conjunto tiene las columnas del mismo conjunto del script 25, y solo cambian las de los conteos",
              ctx["tablas"] and not malas_c, algunas(malas_c))


def parte_repeticion(ctx: dict) -> None:
    """6: la vuelta 1 del completo y del K10, con los conteos en cortes fijos (lo del 28) y en deciles (lo del 25)."""
    v, c_de, reg = VARIABLE_REPETICION, ctx["c_de"], ctx["registro"]
    script, trabajos = v25.cargar_script(), []
    for b in DECIDEN:
        rapidos = [c for c in c_de if numero(reg[(v, b, c, 1)]["segundos"]) <= 60 * MINUTOS_REPETICION]
        codigo = max(rapidos, key=lambda c: c_de[c])
        for fijos in (True, False):
            trabajos.append((b, fijos, codigo, matrices_vuelta_1(script, b, fijos)))
    print("Entrenando otra vez la vuelta 1 de " + "; ".join(f"{v} {b} {c} {'con cortes fijos' if f else 'con deciles'}"
                                                           for b, f, c, _ in trabajos) + "...", flush=True)
    with ProcessPoolExecutor(max_workers=len(trabajos)) as procesos:
        futuros = [procesos.submit(ajustar_aqui, m["X_ent"], m["y_ent"], m["X_val"], c_de[c]) for _, _, c, m in trabajos]
        for (b, fijos, codigo, m), f in zip(trabajos, futuros):
            carpeta, sufijo = ("conteos", "_CONTEOS") if fijos else ("conjuntos", "_TRAMOS")
            guardada = v25.predicciones(PREDICCIONES / carpeta / f"{v}__{b}{sufijo}__{codigo}.parquet").reindex(m["id"]).to_numpy()
            dif = float(np.max(np.abs(f.result() - guardada)))
            comprobar(f"{b}, {'con cortes fijos' if fijos else 'con los deciles'}: la vuelta 1 entrenada otra vez aquí, con las matrices, "
                      "los tramos y el modelo de esta prueba y las respuestas de validación desordenadas, da las probabilidades que guardó "
                      f"el script {28 if fijos else 25}", m["cambiadas"] > 0 and dif <= v25.TOLERANCIA_PREDICCION,
                      f"({v} {codigo}: cambiaron {m['cambiadas']} respuestas; diferencia máxima {dif:.1e})")


def parte_metricas(ctx: dict) -> None:
    """7: las tablas de métricas, las de aquí y las del script 25 con que se compara."""
    marcadas = {(f["variable"], f["conjunto"]): f["codigo"] for f in leer_csv(v25.CSV_AJUSTE)
                if f["modelo"] == "LR" and f["ELEGIDA"] == "SI"}
    marcadas.update({(f["variable"], "A"): f["codigo"] for f in leer_csv(v25.CSV_AJUSTE_20)
                     if f["modelo"] == "LR" and f["ELEGIDA"] == "SI"})
    rutas = {}
    for (v, b), codigo in ctx["elegidas"].items():
        n = f"{v}__{b}_CONTEOS__{codigo}.parquet"
        rutas[(v, b, "CONTEOS")] = (METRICAS / "conteos" / n, PREDICCIONES / "conteos" / n, codigo)
        n = f"{v}__{b}_TRAMOS__{marcadas[(v, b + '_TRAMOS')]}.parquet"
        rutas[(v, b, "TRAMOS")] = (METRICAS / "conjuntos" / n, PREDICCIONES / "conjuntos" / n, marcadas[(v, b + "_TRAMOS")])
        c = marcadas[(v, b)]
        rutas[(v, b, "LINEAL")] = (METRICAS / "conjuntos" / f"{v}__{b}__{c}.parquet",
                                   PREDICCIONES / "ajuste" / f"{v}__{c}.parquet" if b == "A"
                                   else PREDICCIONES / "conjuntos" / f"{v}__{b}__{c}.parquet", c)
    hay = {r.name for r in (METRICAS / "conteos").glob("*.parquet")}
    nuestras = {r.name for (_, _, forma), (r, _, _) in rutas.items() if forma == "CONTEOS"}
    comprobar("Hay una tabla de métricas por cada elegida, y ninguna de más", hay == nuestras and nuestras,
              f"({len(nuestras)} tablas)" if hay == nuestras else f"(faltan {sorted(nuestras - hay)[:3]}; sobran {sorted(hay - nuestras)[:3]})")
    res, malas = {}, []
    for clave, (ruta, pred, codigo) in rutas.items():
        meta = leer_meta(ruta)
        if (meta.get("huella_predicciones") != sha256(pred) or meta.get("remuestreos") != "1000" or meta.get("semilla") != str(SEMILLA)
                or meta.get("codigo") != codigo):
            malas.append(ruta.name)
        res[clave] = (pq.read_table(ruta).to_pandas().sort_values("remuestreo").reset_index(drop=True), meta)
    comprobar("Cada tabla de métricas que se compara (las de aquí y las del script 25) se hizo con las predicciones de ahora (la misma "
              "huella), 1.000 remuestreos y la semilla 2026", res and not malas, algunas(malas) or f"({len(res)} tablas)")
    ctx["res"], ctx["codigos"] = res, {k: c for k, (_, _, c) in rutas.items()}

    v, distintas = VARIABLE_REPETICION, []
    casos = pd.read_parquet(v25.CASOS, columns=["ID_EGRESO", "ID_PACIENTE", v])
    pacientes = np.unique(casos["ID_PACIENTE"].to_numpy())
    casos = casos[casos[v].notna()]
    y, lugar = casos[v].to_numpy(dtype=int), np.searchsorted(pacientes, casos["ID_PACIENTE"].to_numpy())
    for forma in ("CONTEOS", "TRAMOS"):
        p = v25.predicciones(rutas[(v, "K10", forma)][1]).reindex(casos["ID_EGRESO"]).to_numpy()
        df = res[(v, "K10", forma)][0].set_index("remuestreo")
        for b in REMUESTREOS_REHECHOS:  # D63: tantas extracciones como pacientes, con reposición, con el generador [semilla, b]
            veces = np.bincount(np.random.default_rng([SEMILLA, b]).integers(0, len(pacientes), size=len(pacientes)),
                                minlength=len(pacientes))[lugar]
            if (abs(average_precision_score(y, p, sample_weight=veces) - df.loc[b, "AUPRC"]) > 1e-9
                    or abs(roc_auc_score(y, p, sample_weight=veces) - df.loc[b, "AUROC"]) > 1e-9):
                distintas.append(f"{forma} {b}")
    comprobar(f"Los remuestreos {' y '.join(map(str, REMUESTREOS_REHECHOS))} del K10 de {v}, rehechos aquí con scikit-learn, dan la AUPRC y "
              "el AUROC guardados, con cortes fijos y con deciles", not distintas, algunas(distintas))


def parte_comparaciones(ctx: dict) -> None:
    """8: cada comparación y la decisión, con las reglas escritas aquí."""
    res, codigos, esperadas, mal_casos = ctx["res"], ctx["codigos"], {}, []

    def poner(tipo, v, nombre, desde, decide, cods, c, veredicto, lectura, medidas, margenes=(None, None), antes=None) -> None:
        mal_casos.extend([] if c["casos"] else [f"{v} {nombre} {desde}"])
        for medida, k, margen in zip(medidas, ("prc", "roc"), margenes):
            esperadas[(tipo, v, nombre, desde, medida)] = {
                "numeros": [*c[k], margen, *c["v_" + k], *(antes[0][k] if antes else (None, None, None))],
                "textos": ["SI" if decide else "NO", *cods, veredicto, lectura, antes[1] if antes else ""]}

    def caida(v, b, forma) -> tuple[dict, str]:
        c = v25.caida(res[(v, b, forma)], res[(v, "A", forma)])
        return c, v25.regla_d64(c["prc"], c["roc"])

    for (v, b), codigo in ctx["elegidas"].items():
        nueva = res[(v, b, "CONTEOS")]
        for forma, desde, tipo in (("TRAMOS", b + "_TRAMOS", "CORTES_FIJOS"), ("LINEAL", b, "FRENTE_AL_DE_SIEMPRE")):
            c = v25.mejora(nueva, res[(v, b, forma)])
            lectura = v25.lectura(c["prc"], "mejora", "empeora")
            decide = forma == "TRAMOS" and b in DECIDEN
            poner(tipo, v, b + "_CONTEOS", desde, decide, (codigo, codigos[(v, b, forma)]), c, lectura if decide else "solo informa", lectura,
                  ("mejora relativa de la AUPRC", "mejora del AUROC"))
        if b != "A":
            c, veredicto = caida(v, b, "CONTEOS")
            poner("SUBCONJUNTO_CONTEOS", v, b + "_CONTEOS", "A_CONTEOS", False, (codigo, ctx["elegidas"][(v, "A")]), c, veredicto,
                  v25.lectura(c["prc"], "el completo es mejor", "el subconjunto es mejor"),
                  ("caída relativa de la AUPRC", "caída del AUROC"), (v25.MARGEN_AUPRC, v25.MARGEN_AUROC), caida(v, b, "TRAMOS"))
    en_csv = {(f["tipo"], f["variable"], f["nombre"], f["desde"], f["medida"]): f for f in leer_csv(REPORTES / "28_comparaciones.csv")}
    comprobar("28_comparaciones.csv tiene exactamente las comparaciones de D93", set(en_csv) == set(esperadas) and esperadas,
              f"({len(esperadas)} filas)" if set(en_csv) == set(esperadas) else
              f"(faltan {sorted(set(esperadas) - set(en_csv))[:2]}; sobran {sorted(set(en_csv) - set(esperadas))[:2]})")
    mal_numeros, mal_textos = [], []
    campos_n = ["valor", "inferior", "superior", "margen"] + [f"vuelta_{k}" for k in PLIEGUES] + [
        "con_deciles_valor", "con_deciles_inferior", "con_deciles_superior"]
    campos_t = ["decide", "codigo", "codigo_desde", "veredicto", "lectura", "con_deciles_veredicto"]
    for k in set(en_csv) & set(esperadas):
        f, e = en_csv[k], esperadas[k]
        bien = all(math.isnan(numero(f[c])) if x is None else abs(numero(f[c]) - x) <= v25.TOL_CSV for c, x in zip(campos_n, e["numeros"]))
        mal_numeros += [] if bien else [" ".join(k[:4])]
        mal_textos += [] if [f[c] for c in campos_t] == e["textos"] else [" ".join(k[:4])]
    comprobar("Los valores, los intervalos, los márgenes y los cambios por vuelta de 28_comparaciones.csv son los calculados aquí",
              esperadas and not mal_numeros, algunas(mal_numeros))
    comprobar("Las lecturas, los veredictos de D64, los C elegidos y qué comparaciones deciden coinciden con las reglas escritas aquí",
              esperadas and not mal_textos, algunas(mal_textos))
    comprobar("Cada comparación junta tablas con los mismos casos", not mal_casos, algunas(mal_casos))

    # D93: 8 comparaciones; se quedan los cortes fijos si mejoran 4 o más y no empeora ninguna
    limites = [esperadas[("CORTES_FIJOS", v, b + "_CONTEOS", b + "_TRAMOS", "mejora relativa de la AUPRC")]["numeros"][1:3]
               for v in VARIABLES for b in DECIDEN]
    mejoran, empeoran = sum(lo > 0 for lo, _ in limites), sum(hi < 0 for _, hi in limites)
    aqui = {"comparaciones": "8", "esperadas": "8", "mejoran": str(mejoran), "empeoran": str(empeoran),
            "no_se_distinguen": str(8 - mejoran - empeoran), "minimo_mejoras": str(MINIMO_MEJORAS),
            "decision": "Se quedan los cortes fijos" if mejoran >= MINIMO_MEJORAS and empeoran == 0
            else "Siguen los deciles del script 25"}
    leida = leer_csv(REPORTES / "28_decision.csv")
    comprobar("El criterio de D93, escrito aquí, da la decisión de 28_decision.csv", leida == [aqui],
              f"(mejoran {mejoran} de 8 y empeoran {empeoran}: {aqui['decision']})" if leida == [aqui] else f"(aquí: {aqui})")


def main() -> None:
    inicio, salida = time.time(), REPORTES / "pruebas_conteos_lasso.md"
    ctx = {}
    for nombre, parte in [("tablas", lambda: ctx.update(parte_tablas())), ("medidas", lambda: parte_medidas(ctx)),
                          ("tramos", lambda: parte_tramos(ctx)), ("repetición", lambda: parte_repeticion(ctx)),
                          ("métricas", lambda: parte_metricas(ctx)), ("comparaciones", lambda: parte_comparaciones(ctx))]:
        try:
            parte()
            print(f"    ({nombre}: {time.time() - inicio:.0f} s)", flush=True)
        except Exception as e:
            errores.append(f"{nombre}: {type(e).__name__}: {e}")
    comprobar("La prueba corrió entera, sin errores", not errores, f"({'; '.join(errores[:5])})" if errores else "")
    resultados = v25.resultados
    todo_bien = all(ok for _, ok in resultados)
    print(f"\nRESULTADO: {'todas las comprobaciones se cumplen' if todo_bien else 'HAY FALLAS'} ({time.time() - inicio:.0f} s)")
    salida.write_text("\n\n".join([
        "# Prueba independiente de los conteos con cortes fijos en el LASSO (script 28)",
        f"Generado por `{ACTIVIDAD.name}/pruebas/verificar_28_conteos_lasso.py` el {date.today():%d-%m-%Y}. Revisa por otro camino lo que "
        "dejó el script 28: rehace los conjuntos, las medidas, la elección, los tramos, las comparaciones y la decisión sin sus funciones, "
        "y vuelve a entrenar una vuelta, con los conteos en cortes fijos y en deciles.",
        f"**Resultado: {'todas las comprobaciones se cumplen' if todo_bien else 'HAY FALLAS'}** ({len(resultados)} comprobaciones, "
        f"{sum(not ok for _, ok in resultados)} fallas, {time.time() - inicio:.0f} s).",
        "\n".join(f"- {texto}: **{'sí' if ok else 'NO'}**." for texto, ok in resultados)]) + "\n", encoding="utf-8", newline="\n")
    print(f"Reporte guardado en {salida}")
    sys.exit(0 if todo_bien else 1)


if __name__ == "__main__":
    main()
