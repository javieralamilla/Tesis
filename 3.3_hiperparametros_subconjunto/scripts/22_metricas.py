"""Métricas y veredictos de la 3.3 (actividad 3.3, script 22).

Pasos 2 y 4 de D69 (D84). Lee las predicciones fuera de pliegue que dejaron los scripts 20 y 21 (y, cuando exista, el 23)
y calcula, con los mismos 1.000 remuestreos por paciente de la 3.2 (D63) y las funciones del script 18, las métricas de
cada tabla y los veredictos. No entrena nada.

  1. Qué lee. La elegida de cada variable y modelo del script 20 (la lista A con hospital, el modelo completo), las listas
     del paso 2 y los subconjuntos del paso 4 del script 21, y la lista A sin hospital del 23. Cada tabla debe tener
     exactamente los casos con dato en su variable, cada uno con su pliegue, y su información debe decir lo esperado (la
     elegida, la lista o el subconjunto, la semilla, la versión de las tablas y los procesadores, H47). Si en las carpetas
     del 21 o del 23 hay una tabla que no corresponde, se detiene antes de calcular.
  2. Métricas, como en el script 18 (D41, D43, D56 y D67): la AUPRC como precisión promedio, el AUROC, el Brier, la
     prevalencia, el intercepto con el logit como offset y la pendiente, en general y por año del alta, sin remuestreo y
     en cada remuestreo por paciente; el intervalo son los percentiles 2,5 y 97,5. Una tabla de métricas por cada tabla
     de predicciones, con el mismo nombre, en la carpeta de las métricas de la 3.3 (fuera de Git).
  3. Comprueba que los remuestreos son los de la 3.2: la huella de la lista de pacientes y la del primer remuestreo deben
     ser las de las tablas de métricas de la 3.2.
  4. Comparaciones, de a pares con los mismos remuestreos. La caída se divide siempre por el valor desde el que se cae
     (D67): la AUPRC en proporción y el AUROC en puntos.
       - La A desde la sin filtro (D64): pierde, no pierde o no se puede afirmar.
       - Cada lista de referencia desde la A (D75): la A la supera si la referencia pierde desde la A; si la referencia
         fuera mejor que la A más allá del margen, la A pierde frente a ella (D64). El aporte del filtro, por variable y
         modelo, es demostrado si la A supera a las más frecuentes y a las cinco al azar; si no, reducir la dimensión. La
         lista sin códigos, solo para informar.
       - Cada subconjunto desde el modelo completo (D79), con la regla de D64 y la calibración del subconjunto.
       - La A sin hospital desde la A con hospital, solo para informar, con la cifra de la 3.2 al lado (H44).
       - La A ajustada frente a la A de la 3.2: la mejora relativa de la AUPRC y la del AUROC, solo para informar.
     Cada comparación trae una lectura aparte (si el intervalo de la caída de la AUPRC queda sobre 0, bajo 0 o lo cruza)
     y la caída en cada una de las cinco vueltas, sin intervalo.
  5. Salida: reportes/22_metricas.csv, 22_comparaciones.csv y 22_metricas.md.

Calcula solo lo que falta: una tabla cuyas métricas ya están hechas con las mismas predicciones (misma huella), los
mismos scripts y los mismos parámetros no se repite. Se corre después de cada etapa del script 21 y después del 23.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65 y dentro de tmux):
    python 3.3_hiperparametros_subconjunto/scripts/22_metricas.py
"""

import hashlib
import importlib.util
import json
import os
import platform
import re
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import scipy
import sklearn
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
SCRIPT_21 = ACTIVIDAD / "scripts" / "21_entrenamiento.py"
PARAMETROS = ACTIVIDAD / "reglas" / "parametros.csv"
COMPARACIONES_32 = RAIZ / "3.2_entrenamiento_modelos" / "reportes" / "18_comparaciones.csv"
REPORTE = ACTIVIDAD / "reportes" / "22_metricas.md"
CSV_METRICAS = ACTIVIDAD / "reportes" / "22_metricas.csv"
CSV_COMPARACIONES = ACTIVIDAD / "reportes" / "22_comparaciones.csv"

FUENTES = ["ajuste", "listas", "subconjuntos", "sin_hospital"]
ORDEN_MODELOS = ["XGB", "RF", "LR"]
NOMBRE_MODELO = {"XGB": "XGBoost", "RF": "Random Forest", "LR": "LASSO"}
LISTA_A, SIN_HOSPITAL = "A", "A_SIN_HOSPITAL"
SIN_FILTRO, SIN_CODIGOS, ESTABLE = "SIN_FILTRO", "SIN_CODIGOS", "K10"
NOMBRE_LISTA = {LISTA_A: "A", SIN_HOSPITAL: "A sin hospital", SIN_FILTRO: "sin filtro", "FRECUENTES": "las más frecuentes",
                **{f"AZAR_{r}": f"al azar {r}" for r in range(1, 100)}, SIN_CODIGOS: "sin códigos", ESTABLE: "K10 (el estable)"}
PRINCIPALES = ["prevalencia", "AUPRC", "AUROC", "Brier", "intercepto", "pendiente"]
CAIDA_PRC, CAIDA_ROC = "caída relativa de la AUPRC", "caída del AUROC"
MEJORA_PRC, MEJORA_ROC = "mejora relativa de la AUPRC", "mejora del AUROC"
CAMPOS_COMP = ["tipo", "variable", "modelo", "nombre", "desde", "medida", "unidad", "valor", "inferior", "superior",
               "margen", "veredicto", "lectura"]
TEXTOS = {
    "informacion": "La información de cada tabla de predicciones es la esperada: la elegida, la lista o el subconjunto, con o sin hospital, la semilla, la versión de las tablas y los procesadores (H47)",
    "casos": "Cada tabla de predicciones tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades entre 0 y 1, sin vacíos",
    "sklearn": "Sin remuestreo, la AUPRC, el AUROC y el Brier coinciden con las funciones de scikit-learn",
    "calibracion": "La calibración (general y por año) llegó a la solución sin remuestreo y en todos los remuestreos",
    "remuestreos": "Los remuestreos por paciente son los mismos en todas las tablas y los de la 3.2 (la misma huella de la lista de pacientes y del primer remuestreo, D63)",
    "mismos_casos": "Cada comparación junta dos tablas con los mismos casos",
}


# ------------------------------------------------------------------ 1. scripts y parámetros
def cargar_modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def sha256(ruta: Path) -> str:
    resumen = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            resumen.update(bloque)
    return resumen.hexdigest()


def leer_meta(ruta: Path) -> dict:
    return {k.decode(): v.decode() for k, v in (pq.read_schema(ruta).metadata or {}).items()}


def cargar_parametros(s21, s20, s17, s18) -> dict:
    """Los de la 3.2 (remuestreos, confianza, regla de los 0 y márgenes, los del script 18), los del ajuste y los del 21
    con las elegidas, más las dos carpetas del 22."""
    par = s21.cargar_parametros(s20, s17, s18)
    par["carpeta_metricas_32"] = par.pop("carpeta_metricas")
    filas = {f["parametro"]: f["valor"].strip() for f in s17.leer_csv(PARAMETROS)}
    for clave, nombre in [("carpeta_metricas", "carpeta_metricas_33"),
                          ("carpeta_sin_hospital", "carpeta_predicciones_sin_hospital")]:
        if nombre not in filas:
            raise SystemExit(f"Falta el parámetro '{nombre}' en {PARAMETROS}.")
        par[clave] = RAIZ / filas[nombre]
    if par["carpeta_metricas"] == par["carpeta_metricas_32"]:
        raise SystemExit("Las métricas de la 3.3 no pueden ir en la carpeta de las de la 3.2.")
    return par


# ------------------------------------------------------------------ 2. qué tablas hay y qué debe decir cada una
def clave_subconjunto(s: str) -> tuple:
    """K10, K15... por número; después NUCLEO, AMPLIADO y los demás por orden alfabético."""
    m = re.fullmatch(r"K(\d+)", s)
    if m:
        return 0, int(m.group(1)), s
    return 1, {"NUCLEO": 0, "AMPLIADO": 1}.get(s, 2), s


def subconjuntos_vigentes(par: dict, s21) -> dict:
    """(variable, subconjunto) -> firma, desde la tabla del script 24, calculada como en el 21."""
    ruta = par["carpeta_subconjuntos"] / "subconjuntos.parquet"
    if not ruta.exists():
        return {}
    t = pd.read_parquet(ruta)
    return {(v, str(s)): s21.firma(sorted(dict.fromkeys(g["CANDIDATA"].astype(str))))
            for (v, s), g in t.groupby(["VARIABLE", "SUBCONJUNTO"], sort=False)}


def buscar_tablas(par: dict, elegidas: dict, version: dict, s20, s21) -> tuple[list[dict], list[str], dict]:
    """Las tablas de predicciones que hay, con lo que debe decir la información de cada una; las que no corresponden a
    nada esperado (ajenas), y cuántas se esperan de cada origen."""
    comun = {"semilla": str(par["semilla"]), "version_tablas": version["version"], "procesadores": str(par["procesadores"]),
             "ponderacion": "NO"}
    tareas, ajenas = [], []

    def agregar(fuente, ruta, v, m, nombre, extra, firma=None):
        c = elegidas[(v, m)]
        tareas.append({"fuente": fuente, "prediccion": ruta, "variable": v, "modelo": m, "nombre": nombre, "codigo": c["codigo"],
                       "valores": c["valores"], "firma": firma, "esperado": {
                           **comun, "variable": v, "modelo": m, "codigo": c["codigo"], **extra}})

    for (v, m), c in elegidas.items():
        agregar("ajuste", par["carpeta_ajuste"] / s20.nombre_archivo(v, c), v, m, LISTA_A,
                {"lista": par["lista_ajuste"], "hospital": "CON"})
    for ruta in sorted(par["carpeta_listas"].glob("*.parquet")) if par["carpeta_listas"].exists() else []:
        p = ruta.stem.split("__")
        if len(p) == 3 and (p[0], p[1]) in elegidas and p[2] in par["listas_paso_2"]:
            agregar("listas", ruta, p[0], p[1], p[2], {"etapa": "listas", "nombre": p[2], "hospital": "CON"})
        else:
            ajenas.append(f"listas/{ruta.name}")
    subs = subconjuntos_vigentes(par, s21)
    for ruta in sorted(par["carpeta_pred_subconjuntos"].glob("*.parquet")) if par["carpeta_pred_subconjuntos"].exists() else []:
        p = ruta.stem.split("__")
        if len(p) == 3 and (p[0], p[1]) in elegidas and (p[0], p[2]) in subs:
            agregar("subconjuntos", ruta, p[0], p[1], p[2], {"etapa": "subconjuntos", "nombre": p[2], "hospital": "CON"},
                    subs[(p[0], p[2])])
        else:
            ajenas.append(f"subconjuntos/{ruta.name}")
    for ruta in sorted(par["carpeta_sin_hospital"].glob("*.parquet")) if par["carpeta_sin_hospital"].exists() else []:
        p = ruta.stem.split("__")
        if len(p) == 2 and (p[0], p[1]) in elegidas:
            agregar("sin_hospital", ruta, p[0], p[1], SIN_HOSPITAL, {"lista": par["lista_ajuste"], "hospital": "SIN"})
        else:
            ajenas.append(f"sin_hospital/{ruta.name}")
    esperadas = {"ajuste": len(elegidas), "listas": len(elegidas) * len(par["listas_paso_2"]),
                 "subconjuntos": len(subs) * len(ORDEN_MODELOS), "sin_hospital": len(elegidas)}
    return tareas, ajenas, esperadas


# ------------------------------------------------------------------ 3. métricas de una tabla (en cada proceso)
def calcular_tabla(tarea: dict) -> dict:
    """Las métricas de una tabla de predicciones, sin remuestreo y en cada remuestreo por paciente, con las funciones del
    script 18. Corre en un proceso aparte: todo lo que necesita viene en `tarea`."""
    inicio = time.perf_counter()
    s18 = cargar_modulo("script_18", Path(tarea["script_18"]))
    v, par = tarea["variable"], tarea["parametros"]
    casos = pd.read_parquet(tarea["casos"], columns=["ID_EGRESO", "ID_PACIENTE", "ANIO_ALTA", "PLIEGUE", v])
    pacientes = np.unique(casos["ID_PACIENTE"].to_numpy())  # todos los de desarrollo: los mismos remuestreos en todo
    anios = [int(t) for t in np.unique(casos["ANIO_ALTA"].to_numpy())]
    con = casos[casos[v].notna()]
    tabla = pq.read_table(tarea["prediccion"])
    meta = {k.decode(): x.decode() for k, x in (tabla.schema.metadata or {}).items()}
    pred = tabla.to_pandas()

    verif = {"informacion": (all(meta.get(k) == x for k, x in tarea["esperado"].items())
                             and json.loads(meta.get("valores", "null")) == tarea["valores"]
                             and (tarea["firma"] is None or meta.get("firma") == tarea["firma"]))}
    repetidos = bool(pred["ID_EGRESO"].duplicated().any())
    u = con.merge(pred.drop_duplicates("ID_EGRESO"), on="ID_EGRESO", how="inner", suffixes=("", "_pred"))
    pr = u["PROBABILIDAD"].to_numpy(dtype=np.float64)
    verif["casos"] = (not repetidos and len(pred) == len(con) == len(u)
                      and bool((u["PLIEGUE"].astype(int) == u["PLIEGUE_pred"].astype(int)).all())
                      and bool(np.isfinite(pr).all() and (pr >= 0).all() and (pr <= 1).all()))
    nombre = f"{tarea['fuente']}/{Path(tarea['prediccion']).name}"
    if not all(verif.values()):
        return {"nombre": nombre, "verificaciones": verif, "guardada": False}

    y = u[v].to_numpy(dtype=np.float64)
    p_min = par["p_min"]
    q = np.where(pr == 0, p_min, np.where(pr == 1, 1 - p_min, pr))  # D67: solo los 0 y los 1 exactos
    orden = np.argsort(-pr, kind="mergesort")
    d = {"y": y, "p": pr, "lp": np.log(q / (1 - q)), "orden": orden, "y_o": y[orden],
         "fin": np.r_[np.flatnonzero(np.diff(pr[orden])), len(pr) - 1], "anios": anios,
         "grupo": np.searchsorted(anios, u["ANIO_ALTA"].to_numpy()).astype(np.int64), "cero": np.zeros(len(y), dtype=np.int64)}
    indice = np.searchsorted(pacientes, u["ID_PACIENTE"].to_numpy())
    punto, convergio = s18.medir(d, np.ones(len(y)), None)
    verif["sklearn"] = (abs(punto["AUPRC"] - average_precision_score(y, pr)) < 1e-9
                        and abs(punto["AUROC"] - roc_auc_score(y, pr)) < 1e-9
                        and abs(punto["Brier"] - brier_score_loss(y, pr)) < 1e-9)
    pliegue = u["PLIEGUE"].to_numpy()
    por_vuelta = {str(k): s18.areas(d["y_o"], (pliegue == k).astype(np.float64)[orden], d["fin"])
                  for k in sorted(np.unique(pliegue).tolist())}
    por_anio = {str(t): {"casos": int((d["grupo"] == i).sum()), "reingresos": int(y[d["grupo"] == i].sum()),
                         "observado": float(y[d["grupo"] == i].mean()), "predicho": float(pr[d["grupo"] == i].mean())}
                for i, t in enumerate(anios)}
    filas, huella_1 = [{"remuestreo": 0, **punto}], ""
    for b in range(1, par["remuestreos"] + 1):
        cuenta = s18.sorteo(par["semilla"], b, len(pacientes))
        if b == 1:
            huella_1 = hashlib.sha256(cuenta.astype(np.int64).tobytes()).hexdigest()
        r, ok = s18.medir(d, cuenta[indice].astype(np.float64), punto)
        convergio = convergio and ok
        filas.append({"remuestreo": b, **r})
    verif["calibracion"] = convergio
    ceros = pr == 0
    informacion = {
        "fuente": tarea["fuente"], "variable": v, "modelo": tarea["modelo"], "nombre": tarea["nombre"], "codigo": tarea["codigo"],
        "valores": json.dumps(tarea["valores"]), "firma": meta.get("firma", ""), "hospital": meta.get("hospital", ""),
        "huella_predicciones": tarea["huella"], "huella_script": tarea["huella_script"], "huella_script_18": tarea["huella_18"],
        "semilla": str(par["semilla"]), "remuestreos": str(par["remuestreos"]), "probabilidad_minima_logit": repr(p_min),
        "version_tablas": tarea["version"], "commit": tarea["commit"],
        "huella_pacientes": hashlib.sha256(pacientes.astype(np.int64).tobytes()).hexdigest(), "huella_remuestreo_1": huella_1,
        "casos": str(len(y)), "reingresos": str(int(y.sum())), "ceros": str(int(ceros.sum())),
        "reingresos_ceros": str(int(y[ceros].sum())), "unos": str(int((pr == 1).sum())), "anios": json.dumps(anios),
        "por_vuelta": json.dumps(por_vuelta), "por_anio": json.dumps(por_anio), "verificaciones": json.dumps(verif),
        "numpy": np.__version__, "scikit_learn": sklearn.__version__, "segundos": f"{time.perf_counter() - inicio:.1f}"}
    guardada = all(verif.values())
    if guardada:  # se escribe con otro nombre y se renombra al final: un corte no deja una tabla a medias
        salida = Path(tarea["salida"])
        salida.parent.mkdir(parents=True, exist_ok=True)
        temporal = salida.with_name(salida.name + f".{os.getpid()}.tmp")
        t = pa.Table.from_pandas(pd.DataFrame(filas), preserve_index=False)
        pq.write_table(t.replace_schema_metadata(informacion), temporal)
        os.replace(temporal, salida)
    return {"nombre": nombre, "verificaciones": verif, "guardada": guardada, "segundos": time.perf_counter() - inicio}


def vigente(salida: Path, huella: str, huellas: dict, par: dict, version: str) -> bool:
    """Las métricas guardadas sirven si salen de la misma tabla de predicciones, de los mismos scripts 22 y 18 y con los
    mismos parámetros."""
    if not salida.exists():
        return False
    meta = leer_meta(salida)
    return (meta.get("huella_predicciones") == huella and meta.get("huella_script") == huellas["22"]
            and meta.get("huella_script_18") == huellas["18"] and meta.get("semilla") == str(par["semilla"])
            and meta.get("remuestreos") == str(par["sorteos"]) and meta.get("version_tablas") == version
            and meta.get("probabilidad_minima_logit") == repr(par["p_min"]))


# ------------------------------------------------------------------ 4. comparaciones
def caidas(chica: pd.DataFrame, grande: pd.DataFrame, par: dict, s18) -> dict:
    """Cuánto cae `chica` desde `grande`, remuestreo por remuestreo: la AUPRC como proporción del valor de `grande`, el
    valor desde el que se cae (D67), y el AUROC en puntos. La fila 0 es el valor sin remuestreo."""
    if not np.array_equal(chica["remuestreo"].to_numpy(), grande["remuestreo"].to_numpy()):
        raise SystemExit("Dos tablas que se comparan no tienen los mismos remuestreos.")
    pc_, pg = chica["AUPRC"].to_numpy(), grande["AUPRC"].to_numpy()
    prc, roc = (pg - pc_) / pg, grande["AUROC"].to_numpy() - chica["AUROC"].to_numpy()
    return {"auprc": (float(prc[0]), *s18.intervalo(prc[1:], par["confianza"])),
            "auroc": (float(roc[0]), *s18.intervalo(roc[1:], par["confianza"]))}


def por_vueltas(chica: dict, grande: dict) -> dict:
    """La misma caída en cada vuelta, sin intervalo, desde la AUPRC y el AUROC de cada vuelta."""
    c, g = json.loads(chica["por_vuelta"]), json.loads(grande["por_vuelta"])
    return {"auprc": [(g[k][0] - c[k][0]) / g[k][0] for k in sorted(g, key=int)],
            "auroc": [g[k][1] - c[k][1] for k in sorted(g, key=int)]}


def leer_intervalo(lo: float, hi: float, sobre: str, bajo: str) -> str:
    return sobre if lo > 0 else bajo if hi < 0 else "no se distinguen"


def comparar_todo(par: dict, res: dict, s17, s18) -> tuple[list[dict], dict, list[str]]:
    """Todas las comparaciones posibles con lo calculado. res: (fuente, variable, modelo, nombre) -> (tabla, información).
    Devuelve las filas, el aporte de cada variable y modelo (D75) y los problemas encontrados (casos distintos)."""
    filas, aporte, malos = [], {}, []
    mismos = lambda a, b: a["casos"] == b["casos"]
    margenes = {"auprc": par["margen_auprc"], "auroc": par["margen_auroc"]}

    def agregar(tipo, v, m, nombre, desde, c, vueltas, veredicto, lectura, medidas=(CAIDA_PRC, CAIDA_ROC), con_margen=True):
        for medida, clave, unidad in [(medidas[0], "auprc", "proporción"), (medidas[1], "auroc", "puntos")]:
            x, lo, hi = c[clave]
            filas.append({"tipo": tipo, "variable": v, "modelo": m, "nombre": nombre, "desde": desde, "medida": medida,
                          "unidad": unidad, "valor": x, "inferior": lo, "superior": hi,
                          "margen": margenes[clave] if con_margen else None, "veredicto": veredicto, "lectura": lectura,
                          "vueltas": vueltas[clave]})

    for v in par["variables"]:
        for m in ORDEN_MODELOS:
            clave_a = ("ajuste", v, m, LISTA_A)
            if clave_a not in res:
                continue
            a, info_a = res[clave_a]

            def pareja(clave) -> bool:
                if clave not in res:
                    return False
                if not mismos(res[clave][1], info_a):
                    malos.append(f"{clave[0]} {v} {m} {clave[3]}")
                return True

            clave = ("listas", v, m, SIN_FILTRO)  # D64: la A desde la sin filtro
            if pareja(clave):
                sf, info_sf = res[clave]
                c = caidas(a, sf, par, s18)
                agregar("SIN_FILTRO", v, m, LISTA_A, SIN_FILTRO, c, por_vueltas(info_a, info_sf),
                        s18.veredicto_lista(c["auprc"], c["auroc"], par),
                        leer_intervalo(*c["auprc"][1:], "la sin filtro es mejor", "la A es mejor"))
            supera, faltan = [], []
            for lista in par["referencias"] + [SIN_CODIGOS]:  # D75: cada referencia desde la A
                clave = ("listas", v, m, lista)
                if not pareja(clave):
                    if lista != SIN_CODIGOS:
                        faltan.append(lista)
                    continue
                r, info_r = res[clave]
                c = caidas(r, a, par, s18)
                ver = {"Pierde": "La A la supera", "No pierde": "La A no la supera"}.get(
                    s18.veredicto_lista(c["auprc"], c["auroc"], par), "No se puede afirmar")
                inverso = caidas(a, r, par, s18)
                if s18.veredicto_lista(inverso["auprc"], inverso["auroc"], par) == "Pierde":
                    ver = "La A pierde frente a ella (D64)"
                if lista == SIN_CODIGOS:
                    ver += " (solo informa)"
                else:
                    supera.append(ver == "La A la supera")
                agregar("SIN_CODIGOS" if lista == SIN_CODIGOS else "REFERENCIA", v, m, lista, LISTA_A, c,
                        por_vueltas(info_r, info_a), ver,
                        leer_intervalo(*c["auprc"][1:], "la A es mejor", "la referencia es mejor" if lista != SIN_CODIGOS
                                       else "sin códigos es mejor"))
            if supera or faltan:
                aporte[(v, m)] = {"superadas": sum(supera), "comparadas": len(supera), "faltan": faltan,
                                  "aporte": ("falta comparar " + ", ".join(faltan)) if faltan
                                  else "demostrado" if all(supera) else "reducir la dimensión"}
            for (f, vs, ms, s) in sorted((k for k in res if k[0] == "subconjuntos" and k[1] == v and k[2] == m),
                                         key=lambda k: clave_subconjunto(k[3])):  # D79: el subconjunto desde el completo
                pareja((f, vs, ms, s))
                sub, info_s = res[(f, vs, ms, s)]
                c = caidas(sub, a, par, s18)
                agregar("SUBCONJUNTO", v, m, s, LISTA_A, c, por_vueltas(info_s, info_a),
                        s18.veredicto_lista(c["auprc"], c["auroc"], par),
                        leer_intervalo(*c["auprc"][1:], "el completo es mejor", "el subconjunto es mejor"))
            clave = ("sin_hospital", v, m, SIN_HOSPITAL)  # H44, solo para informar
            if pareja(clave):
                sh, info_sh = res[clave]
                c = caidas(sh, a, par, s18)
                agregar("SIN_HOSPITAL", v, m, SIN_HOSPITAL, LISTA_A, c, por_vueltas(info_sh, info_a),
                        s18.veredicto_lista(c["auprc"], c["auroc"], par) + " (solo informa)",
                        leer_intervalo(*c["auprc"][1:], "con hospital es mejor", "sin hospital es mejor"))
            b32 = par["metricas_32"].get((v, m))  # la A ajustada frente a la A de la 3.2, solo para informar
            if b32 is not None:
                t32, info_32 = b32
                if not mismos(info_32, info_a):
                    malos.append(f"3.2 {v} {m} A")
                pa_, pb = a["AUPRC"].to_numpy(), t32["AUPRC"].to_numpy()
                mej, dif = pa_ / pb - 1, a["AUROC"].to_numpy() - t32["AUROC"].to_numpy()
                c = {"auprc": (float(mej[0]), *s18.intervalo(mej[1:], par["confianza"])),
                     "auroc": (float(dif[0]), *s18.intervalo(dif[1:], par["confianza"]))}
                v33, v32 = json.loads(info_a["por_vuelta"]), json.loads(info_32["por_vuelta"])
                ks = sorted(v33, key=int)
                agregar("AJUSTE_32", v, m, LISTA_A, "A de la 3.2", c,
                        {"auprc": [v33[k][0] / v32[k][0] - 1 for k in ks], "auroc": [v33[k][1] - v32[k][1] for k in ks]},
                        "solo informa", leer_intervalo(*c["auprc"][1:], "la ajustada es mejor", "la de la 3.2 es mejor"),
                        medidas=(MEJORA_PRC, MEJORA_ROC), con_margen=False)
    for (v, m), a in aporte.items():  # una fila por variable y modelo: cuántas de las referencias supera la A y el aporte
        filas.append({"tipo": "APORTE", "variable": v, "modelo": m, "nombre": "referencias", "desde": LISTA_A,
                      "medida": "listas de referencia que la A supera", "unidad": "listas", "valor": a["superadas"],
                      "inferior": None, "superior": None, "margen": None, "veredicto": a["aporte"],
                      "lectura": f"{a['superadas']} de {a['comparadas']}", "vueltas": [None] * par["pliegues"]})
    return filas, aporte, malos


def leer_metricas_32(par: dict, s17) -> tuple[dict, set]:
    """La A con hospital y sin ponderar de la 3.2, con sus remuestreos (D63), y las huellas de todas las tablas de la 3.2."""
    carpeta = par["carpeta_metricas_32"]
    huellas, tablas = set(), {}
    for ruta in sorted(carpeta.glob("*.parquet")) if carpeta.exists() else []:
        meta = leer_meta(ruta)
        huellas.add((meta.get("huella_pacientes"), meta.get("huella_sorteo_1"), meta.get("semilla"), meta.get("sorteos")))
    for v in par["variables"]:
        for m in ORDEN_MODELOS:
            ruta = carpeta / s17.nombre_archivo({"variable": v, "modelo": m, "lista": "A", "hospital": True,
                                                 "ponderar": par["ponderar"][m]})
            if ruta.exists():
                t = pq.read_table(ruta)
                df = t.to_pandas().rename(columns={"sorteo": "remuestreo"}).sort_values("remuestreo").reset_index(drop=True)
                tablas[(v, m)] = (df, {k.decode(): x.decode() for k, x in t.schema.metadata.items()})
    return tablas, huellas


# ------------------------------------------------------------------ 5. salidas
def orden_tabla(item: tuple, par: dict) -> tuple:
    fuente, v, m, nombre = item[0]
    posicion = {"listas": lambda n: (par["listas_paso_2"].index(n), 0, ""),
                "subconjuntos": clave_subconjunto}.get(fuente, lambda n: (0, 0, ""))
    return FUENTES.index(fuente), par["variables"].index(v), ORDEN_MODELOS.index(m), posicion(nombre)


def escribir_csv(res: dict, filas: list[dict], par: dict, s18, s20) -> None:
    dec = s18.decimal_csv
    campos = ["fuente", "variable", "modelo", "nombre", "grupo", "metrica", "valor", "inferior", "superior"]
    salida = []
    for (fuente, v, m, nombre), (df, meta) in sorted(res.items(), key=lambda x: orden_tabla(x, par)):
        base = {"fuente": fuente, "variable": v, "modelo": m, "nombre": nombre}
        cero = df.iloc[0]

        def fila(grupo, metrica, valor, intervalo=None):
            lo, hi = s18.intervalo(df[intervalo].to_numpy()[1:], par["confianza"]) if intervalo else (None, None)
            salida.append({**base, "grupo": grupo, "metrica": metrica, "valor": dec(valor), "inferior": dec(lo), "superior": dec(hi)})

        for k in PRINCIPALES:
            fila("TODOS", k, cero[k], k)
        fila("TODOS", "cociente_AUPRC_prevalencia", cero["AUPRC"] / cero["prevalencia"])
        fila("TODOS", "Brier_referencia", cero["prevalencia"] * (1 - cero["prevalencia"]))
        fila("TODOS", "casos_con_0", int(meta["ceros"]))
        fila("TODOS", "reingresos_con_0", int(meta["reingresos_ceros"]))
        por_anio = json.loads(meta["por_anio"])
        for t in json.loads(meta["anios"]):
            for k in ["intercepto", "pendiente"]:
                fila(str(t), k, cero[f"{k}_{t}"], f"{k}_{t}")
            for k in ["observado", "predicho"]:
                fila(str(t), k, por_anio[str(t)][k])
        for k, (prc, roc) in json.loads(meta["por_vuelta"]).items():
            fila(f"VUELTA_{k}", "AUPRC", prc)
            fila(f"VUELTA_{k}", "AUROC", roc)
    s20.escribir_csv(CSV_METRICAS, campos, salida)
    vueltas = [f"vuelta_{k}" for k in range(1, par["pliegues"] + 1)]
    s20.escribir_csv(CSV_COMPARACIONES, CAMPOS_COMP + vueltas, [
        {**{k: (dec(f[k]) if k in ("valor", "inferior", "superior", "margen") else f[k]) for k in CAMPOS_COMP},
         **{n: dec(x) for n, x in zip(vueltas, f["vueltas"])}} for f in filas])


def leer_sin_hospital_32(s17) -> dict:
    """La caída sin hospital de la 3.2 (H44), de su CSV en Git."""
    if not COMPARACIONES_32.exists():
        return {}
    numero = lambda x: float(x.replace(",", "."))
    return {(f["variable"], f["modelo"], f["medida"]): (numero(f["valor"]), numero(f["inferior"]), numero(f["superior"]))
            for f in s17.leer_csv(COMPARACIONES_32) if f["tipo"] == "SIN_HOSPITAL"}


def escribir_reporte(par, version, git, huellas, res, filas, aporte, verificaciones, esperadas, duracion, s18, s20, s17) -> None:
    num, tabla, entero = s20.num, s20.tabla_md, s20.entero_txt
    pct = lambda x, d=1: s18.pct(x, d)
    prc = lambda c: f"{pct(c['valor'])} ({pct(c['inferior'])} a {pct(c['superior'])})"
    roc = lambda c: f"{num(c['valor'], 4, True)} ({num(c['inferior'], 4, True)} a {num(c['superior'], 4, True)})"
    vueltas = lambda c: f"{pct(min(c['vueltas']))} a {pct(max(c['vueltas']))}"
    var = lambda v: f"`{v}`"
    nombre = lambda n: NOMBRE_LISTA.get(n, n)
    pares = {}
    for f in filas:
        pares.setdefault((f["tipo"], f["variable"], f["modelo"], f["nombre"], f["desde"]), {})[f["medida"]] = f
    tipo = lambda t: [(k, d) for k, d in pares.items() if k[0] == t]
    optimismo = ("{} (D70 y D74): con XGBoost, a lo más 1,2 % de AUPRC en `REING_7D_CDM`, 0,6 % en `REING_7D`, 0,4 % en "
                 "`REING_30D_CDM` y 0,2 % en `REING_30D`; con los tres modelos, entre 0,1 % y 1,2 %. Una ventaja más chica que "
                 "eso no muestra que {}.")
    lectura_txt = ("La lectura dice si el intervalo de la caída de la AUPRC queda entero sobre 0, entero bajo 0 o lo cruza; no es "
                   "un veredicto.")
    lin = ["# Métricas y veredictos de la 3.3 (script 22)", "",
           f"Generado el {datetime.now():%Y-%m-%d %H:%M} con el commit `{git[0]}` (cambios sin confirmar en los scripts o las "
           f"reglas de la 3.2 o la 3.3: {git[1]}), en {num(duracion / 60, 1)} minutos. Tablas para los modelos: versión "
           f"{version['version']} del {version['fecha']}. Python {platform.python_version()}, numpy {np.__version__}, pandas "
           f"{pd.__version__}, scipy {scipy.__version__}, scikit-learn {sklearn.__version__}. Semilla {par['semilla']}; "
           f"{entero(par['sorteos'])} remuestreos por paciente, intervalos al {num(par['confianza'], 0)} %.", "",
           "Ninguna cifra de este reporte sale del conjunto de prueba: todas son predicciones fuera de pliegue del conjunto "
           "de desarrollo. Cada lista se entrenó con los valores elegidos con la lista A (D74), y el modelo completo del "
           "paso 4 es la elegida del script 20 (la A con hospital). LASSO es la regresión logística con penalización L1.", "",
           "## 1. Verificaciones", ""]
    lin += [f"- {'✓' if ok else '✗ FALLÓ'} {texto}" for texto, ok in verificaciones]
    lin += ["", "Tablas de métricas, por origen: " + "; ".join(
        f"{f}, {sum(k[0] == f for k in res)} de {esperadas[f]}" for f in FUENTES) + ". Los subconjuntos, cuando exista la "
        "tabla del script 24; la A sin hospital, la deja el script 23.", ""]

    def lista_casos(pierden, texto_si, texto_no):
        return [f"**{texto_si}:** " + "; ".join(f"{var(v)} con {NOMBRE_MODELO[m]}{e}" for v, m, e in pierden) + ".", ""] \
            if pierden else [texto_no, ""]

    d64 = tipo("SIN_FILTRO")
    lin += ["## 2. Paso 2: la A frente a la lista sin filtro (D64)", "",
            "Cuánto cae la A desde la sin filtro, con los mismos remuestreos por paciente. Márgenes del objetivo específico 3: "
            f"{pct(par['margen_auprc'], 0)} de AUPRC y {num(par['margen_auroc'], 2)} de AUROC. **Pierde** si el intervalo de "
            "alguna caída pasa entero su margen; **no pierde** si los dos quedan enteros dentro; si no, **no se puede afirmar**. "
            + lectura_txt + " La última columna da la caída de la AUPRC en las cinco vueltas, de la menor a la mayor, sin "
            "intervalo.", ""]
    if d64:
        lin += [tabla(["Variable", "Modelo", "AUPRC de la A", "AUPRC de la sin filtro", "Caída de la AUPRC (% relativo)",
                       "Caída del AUROC (puntos)", "Veredicto", "Lectura", "En las vueltas (% relativo)"],
                      [[var(k[1]), NOMBRE_MODELO[k[2]], num(res[("ajuste", k[1], k[2], LISTA_A)][0]["AUPRC"].iloc[0], 4),
                        num(res[("listas", k[1], k[2], SIN_FILTRO)][0]["AUPRC"].iloc[0], 4), prc(d[CAIDA_PRC]), roc(d[CAIDA_ROC]),
                        d[CAIDA_PRC]["veredicto"], d[CAIDA_PRC]["lectura"], vueltas(d[CAIDA_PRC])] for k, d in d64]), ""]
        conteo = pd.Series([d[CAIDA_PRC]["veredicto"] for _, d in d64]).value_counts().to_dict()
        lin += ["Veredictos: " + "; ".join(f"{x.lower()}, {n}" for x, n in conteo.items()) + ".", ""]
        lin += lista_casos([(k[1], k[2], "") for k, d in d64 if d[CAIDA_PRC]["veredicto"] == "Pierde"],
                           "La A pierde, y se lleva al profesor guía antes de seguir (D64 y D80)",
                           "La A no pierde en ninguna: no hay que llevar nada al profesor guía antes del paso 3 (D64).")
    else:
        lin += ["Faltan las predicciones de la lista sin filtro.", ""]

    d75 = [x for x in pares.items() if x[0][0] in ("REFERENCIA", "SIN_CODIGOS")]
    lin += ["## 3. Paso 2: la condición del profesor guía (D75)", "",
            "Cuánto cae cada lista de referencia desde la A, como la regla de D64 al revés: la A **la supera** si el intervalo de "
            "alguna caída pasa entero el margen; **no la supera** si los dos quedan enteros dentro; si no, **no se puede afirmar**. "
            "El aporte del filtro es **demostrado** si la A supera a las más frecuentes y a las cinco al azar; si no, es **reducir la "
            "dimensión**. La lista sin códigos solo informa cuánto aportan los códigos de la A. " + lectura_txt, "",
            optimismo.format("La A tiene a su favor que sus valores se eligieron con ella", "la A sea mejor"), ""]
    if aporte:
        lin += [tabla(["Variable", "Modelo", "Listas de referencia que la A supera", "Aporte del filtro"],
                      [[var(v), NOMBRE_MODELO[m], f"{a['superadas']} de {a['comparadas']}", a["aporte"]]
                       for (v, m), a in aporte.items()]), ""]
    if d75:
        lin += [tabla(["Variable", "Modelo", "Lista", "AUPRC", "Caída desde la A (% relativo)", "Caída del AUROC (puntos)", "Veredicto",
                       "Lectura", "En las vueltas (% relativo)"],
                      [[var(k[1]), NOMBRE_MODELO[k[2]], nombre(k[3]), num(res[("listas", k[1], k[2], k[3])][0]["AUPRC"].iloc[0], 4),
                        prc(d[CAIDA_PRC]), roc(d[CAIDA_ROC]), d[CAIDA_PRC]["veredicto"], d[CAIDA_PRC]["lectura"], vueltas(d[CAIDA_PRC])]
                       for k, d in d75]), ""]
        lin += lista_casos([(k[1], k[2], f", frente a {nombre(k[3])}") for k, d in d75 if "pierde frente" in d[CAIDA_PRC]["veredicto"]],
                           "La A pierde frente a una lista de referencia, y se lleva al profesor guía (D64)",
                           "Ninguna lista de referencia es mejor que la A más allá del margen.")
    else:
        lin += ["Faltan las predicciones de las listas de referencia.", ""]

    d79 = tipo("SUBCONJUNTO")
    lin += ["## 4. Paso 4: los subconjuntos frente al modelo completo (D79)", "",
            "Cuánto cae cada modelo restringido a un subconjunto desde el modelo completo, con la regla de D64. El subconjunto "
            "estable es K10 (D78); de K10 a K30 se ve cuántas variables hacen falta. Es una cifra algo optimista, porque los "
            "subconjuntos salieron de estos mismos pliegues: la oficial es la del conjunto de prueba en la 4.1.", ""]
    if d79:
        for v in par["variables"]:
            for m in ORDEN_MODELOS:
                fs = [(k, d) for k, d in d79 if k[1] == v and k[2] == m]
                if not fs:
                    continue
                a0 = res[("ajuste", v, m, LISTA_A)][0].iloc[0]
                cuerpo = [["Modelo completo", num(a0["AUPRC"], 4), "—", "—", num(a0["intercepto"], 3, True), num(a0["pendiente"], 2),
                           entero(res[("ajuste", v, m, LISTA_A)][1]["ceros"]), "—", "—", "—"]]
                for k, d in fs:
                    s0, info = res[("subconjuntos", v, m, k[3])][0].iloc[0], res[("subconjuntos", v, m, k[3])][1]
                    cuerpo.append([nombre(k[3]), num(s0["AUPRC"], 4), prc(d[CAIDA_PRC]), roc(d[CAIDA_ROC]),
                                   num(s0["intercepto"], 3, True), num(s0["pendiente"], 2), entero(info["ceros"]),
                                   d[CAIDA_PRC]["veredicto"], d[CAIDA_PRC]["lectura"], vueltas(d[CAIDA_PRC])])
                lin += [f"**{var(v)}, {NOMBRE_MODELO[m]}**", "",
                        tabla(["Subconjunto", "AUPRC", "Caída de la AUPRC (% relativo)", "Caída del AUROC (puntos)", "Intercepto",
                               "Pendiente", "Casos en 0", "Veredicto", "Lectura", "En las vueltas (% relativo)"], cuerpo), ""]
        lin += lista_casos([(k[1], k[2], "") for k, d in d79 if k[3] == ESTABLE and d[CAIDA_PRC]["veredicto"] == "Pierde"],
                           "El subconjunto estable pierde, y se lleva al profesor guía antes de la 4.1 (D79)",
                           "El subconjunto estable no pierde en ninguna variable y modelo.")
    else:
        lin += ["Todavía no hay predicciones de subconjuntos: los deja el script 21 después de la votación (script 24).", ""]

    h44, h32 = tipo("SIN_HOSPITAL"), leer_sin_hospital_32(s17)
    lin += ["## 5. La A sin hospital (solo informa, como H44)", "",
            "Cuánto cae la A sin el hospital desde la A con hospital, con los valores ajustados, y la misma caída de la 3.2.", ""]
    if h44:
        def de_32(v, m, medida, formato):
            x = h32.get((v, m, medida))
            return "—" if x is None else formato({"valor": x[0], "inferior": x[1], "superior": x[2]})
        lin += [tabla(["Variable", "Modelo", "Caída de la AUPRC (% relativo)", "En la 3.2 (% relativo)", "Caída del AUROC (puntos)",
                       "En la 3.2 (puntos)", "Veredicto", "Lectura"],
                      [[var(k[1]), NOMBRE_MODELO[k[2]], prc(d[CAIDA_PRC]), de_32(k[1], k[2], CAIDA_PRC, prc), roc(d[CAIDA_ROC]),
                        de_32(k[1], k[2], CAIDA_ROC, roc), d[CAIDA_PRC]["veredicto"], d[CAIDA_PRC]["lectura"]] for k, d in h44]), ""]
    else:
        lin += ["Todavía no hay predicciones sin hospital: las deja el script 23.", ""]

    aj = tipo("AJUSTE_32")
    lin += ["## 6. La A ajustada frente a la A de la 3.2 (solo informa)", "",
            "La mejora de ajustar los hiperparámetros, de a pares con los mismos remuestreos por paciente. " + optimismo.format(
                "La A ajustada tiene a su favor que sus valores se eligieron con estos mismos pliegues", "ajustar haya servido"), ""]
    if aj:
        lin += [tabla(["Variable", "Modelo", "AUPRC en la 3.2", "AUPRC ajustada", "Mejora de la AUPRC (% relativo)",
                       "Mejora del AUROC (puntos)", "Lectura", "Pendiente en la 3.2 y ajustada", "Casos en 0 en la 3.2 y ajustada"],
                      [[var(k[1]), NOMBRE_MODELO[k[2]], num(par["metricas_32"][(k[1], k[2])][0]["AUPRC"].iloc[0], 4),
                        num(res[("ajuste", k[1], k[2], LISTA_A)][0]["AUPRC"].iloc[0], 4), prc(d[MEJORA_PRC]), roc(d[MEJORA_ROC]),
                        d[MEJORA_PRC]["lectura"], f"{num(par['metricas_32'][(k[1], k[2])][0]['pendiente'].iloc[0], 2)} y "
                        f"{num(res[('ajuste', k[1], k[2], LISTA_A)][0]['pendiente'].iloc[0], 2)}",
                        f"{entero(par['metricas_32'][(k[1], k[2])][1]['ceros'])} y {entero(res[('ajuste', k[1], k[2], LISTA_A)][1]['ceros'])}"]
                       for k, d in aj]), ""]
    else:
        lin += ["No están las métricas de la A de la 3.2.", ""]

    filas_m = []
    for (fuente, v, m, n), (df, meta) in sorted(res.items(), key=lambda x: orden_tabla(x, par)):
        c = df.iloc[0]
        iv = {k: s18.intervalo(df[k].to_numpy()[1:], par["confianza"]) for k in PRINCIPALES}
        filas_m.append([var(v), NOMBRE_MODELO[m], nombre(n), entero(meta["casos"]),
                        s18.con_intervalo(c["AUPRC"], *iv["AUPRC"], decimales=4), num(c["AUPRC"] / c["prevalencia"], 2),
                        s18.con_intervalo(c["AUROC"], *iv["AUROC"]), s18.con_intervalo(c["Brier"], *iv["Brier"], decimales=4),
                        s18.con_intervalo(c["intercepto"], *iv["intercepto"], signo=True),
                        s18.con_intervalo(c["pendiente"], *iv["pendiente"], decimales=2),
                        f"{entero(meta['ceros'])} ({entero(meta['reingresos_ceros'])})"])
    lin += ["## 7. Las métricas de cada tabla", "",
            "Entre paréntesis, el intervalo de los remuestreos por paciente. El cociente es la AUPRC dividida por la prevalencia. "
            "Intercepto con el logit como offset (ideal 0) y pendiente (ideal 1) (D43). La última columna, los casos con "
            "probabilidad 0 y, entre paréntesis, cuántos reingresaron (D67).", "",
            tabla(["Variable", "Modelo", "Lista o subconjunto", "Casos", "AUPRC", "Cociente", "AUROC", "Brier", "Intercepto",
                   "Pendiente", "Casos en 0 (reingresan)"], filas_m), ""]
    filas_anio = []
    for (fuente, v, m, n), (df, meta) in sorted(res.items(), key=lambda x: orden_tabla(x, par)):
        if fuente != "ajuste":
            continue
        c, por_anio = df.iloc[0], json.loads(meta["por_anio"])
        for t in json.loads(meta["anios"]):
            x = por_anio[str(t)]
            filas_anio.append([var(v), NOMBRE_MODELO[m], t, entero(x["casos"]), pct(x["observado"], 2), pct(x["predicho"], 2),
                               s18.con_intervalo(c[f"intercepto_{t}"], *s18.intervalo(df[f"intercepto_{t}"].to_numpy()[1:], par["confianza"]), signo=True),
                               s18.con_intervalo(c[f"pendiente_{t}"], *s18.intervalo(df[f"pendiente_{t}"].to_numpy()[1:], par["confianza"]), decimales=2)])
    lin += ["## 8. La calibración por año del alta de la A ajustada (D56)", "",
            tabla(["Variable", "Modelo", "Año", "Casos", "Observado", "Predicho", "Intercepto", "Pendiente"], filas_anio), ""]
    s20.escribir_texto(REPORTE, "\n".join(lin))


# ------------------------------------------------------------------ principal
def preparar() -> dict:
    """Scripts, parámetros, versión de las tablas, elegidas y las tablas de predicciones que hay, con lo que debe decir cada
    una. Se detiene si alguna no corresponde a nada esperado."""
    s21 = cargar_modulo("script_21", SCRIPT_21)
    s20, s17, s18 = s21.cargar_scripts()
    par = cargar_parametros(s21, s20, s17, s18)
    par["referencias"] = [x for x in par["listas_paso_2"] if x not in (SIN_FILTRO, SIN_CODIGOS)]
    print("Comprobando la versión de las tablas y las elegidas del script 20...", flush=True)
    version = s17.comprobar_version()
    elegidas, _ = s21.comprobar_elegidas(s20, s17, par, version)
    tareas, ajenas, esperadas = buscar_tablas(par, elegidas, version, s20, s21)
    if ajenas:
        raise SystemExit(f"Hay tablas de predicciones que no corresponden a las elegidas, las listas del paso 2, los "
                         f"subconjuntos del script 24 o la A sin hospital: {', '.join(ajenas)}. Muévalas fuera de la carpeta "
                         "antes de seguir.")
    huellas = {"22": sha256(Path(__file__)), "18": sha256(s20.SCRIPT_18)}
    for t in tareas:
        t["huella"] = sha256(t["prediccion"])
        t["salida"] = par["carpeta_metricas"] / t["fuente"] / t["prediccion"].name
    return {"s21": s21, "s20": s20, "s17": s17, "s18": s18, "par": par, "version": version, "git": s20.estado_git(),
            "tareas": tareas, "esperadas": esperadas, "huellas": huellas}


def calcular(ctx: dict) -> list[dict]:
    """Calcula en paralelo las tablas sin métricas al día y devuelve las que no se guardaron por fallar una verificación."""
    par, version, huellas, s17, s20 = ctx["par"], ctx["version"], ctx["huellas"], ctx["s17"], ctx["s20"]
    parametros = {"semilla": par["semilla"], "remuestreos": par["sorteos"], "p_min": par["p_min"]}
    pendientes = [{**t, "prediccion": str(t["prediccion"]), "salida": str(t["salida"]), "casos": str(s17.CASOS),
                   "script_18": str(s20.SCRIPT_18), "parametros": parametros, "version": version["version"],
                   "commit": ctx["git"][0], "huella_script": huellas["22"], "huella_18": huellas["18"]}
                  for t in ctx["tareas"] if not vigente(t["salida"], t["huella"], huellas, par, version["version"])]
    cuantas = ", ".join(f"{f} {sum(1 for t in ctx['tareas'] if t['fuente'] == f)}" for f in FUENTES)
    print(f"{len(ctx['tareas'])} tablas de predicciones ({cuantas}); {len(pendientes)} sin métricas al día. Hasta "
          f"{par['procesadores']} a la vez.", flush=True)
    fallidas = []
    if pendientes:
        with ProcessPoolExecutor(max_workers=min(par["procesadores"], len(pendientes))) as procesos:
            futuros = [procesos.submit(calcular_tabla, t) for t in pendientes]
            for i, f in enumerate(as_completed(futuros), 1):
                r = f.result()
                print(f"[{i}/{len(pendientes)}] {r['nombre'].removesuffix('.parquet')}: "
                      + (f"guardada ({r['segundos']:.0f} s)" if r["guardada"] else "NO SE GUARDÓ (falló una verificación)"),
                      flush=True)
                if not r["guardada"]:
                    fallidas.append(r)
    return fallidas


def rehacer(ctx: dict, fallidas: list[dict], inicio: float) -> tuple[list, list[dict], dict]:
    """Lee las métricas al día, hace las comparaciones y escribe los dos CSV y el reporte. Devuelve las verificaciones, las
    filas de las comparaciones y el aporte."""
    par, version, huellas = ctx["par"], ctx["version"], ctx["huellas"]
    s17, s18, s20 = ctx["s17"], ctx["s18"], ctx["s20"]
    res = {}
    for t in ctx["tareas"]:
        if vigente(t["salida"], t["huella"], huellas, par, version["version"]):
            tabla = pq.read_table(t["salida"])
            res[(t["fuente"], t["variable"], t["modelo"], t["nombre"])] = (
                tabla.to_pandas().sort_values("remuestreo").reset_index(drop=True),
                {k.decode(): x.decode() for k, x in tabla.schema.metadata.items()})
    par["metricas_32"], huellas_32 = leer_metricas_32(par, s17)
    filas, aporte, malos = comparar_todo(par, res, s17, s18)

    verificaciones = []
    for clave in ["informacion", "casos", "sklearn", "calibracion"]:
        malas = [f"{k[0]}/{k[1]} {k[2]} {k[3]}" for k, (_, meta) in res.items() if not json.loads(meta["verificaciones"]).get(clave, False)]
        malas += [r["nombre"] for r in fallidas if not r["verificaciones"].get(clave, True)]
        verificaciones.append((f"{TEXTOS[clave]} ({len(res) + len(fallidas)} tablas"
                               + (f"; fallan: {', '.join(sorted(set(malas)))})" if malas else ")"), not malas))
    huellas_33 = {(meta["huella_pacientes"], meta["huella_remuestreo_1"], meta["semilla"], meta["remuestreos"])
                  for _, meta in res.values()}
    detalle = ("" if huellas_32 else ": no están las tablas de métricas de la 3.2") + (
        "" if len(huellas_33) <= 1 and (not huellas_32 or huellas_33 == huellas_32) else ": hay huellas distintas")
    verificaciones.append((TEXTOS["remuestreos"] + detalle, len(huellas_33) == 1 and huellas_33 == huellas_32))
    verificaciones.append((TEXTOS["mismos_casos"] + (f" (distintos: {', '.join(malos)})" if malos else ""), not malos))
    escribir_csv(res, filas, par, s18, s20)
    escribir_reporte(par, version, ctx["git"], huellas, res, filas, aporte, verificaciones, ctx["esperadas"],
                     time.time() - inicio, s18, s20, s17)
    return verificaciones, filas, aporte


def main() -> None:
    inicio = time.time()
    ctx = preparar()
    fallidas = calcular(ctx)
    verificaciones, filas, aporte = rehacer(ctx, fallidas, inicio)
    for f in filas:  # para ver los veredictos del paso 2 en la salida, sin abrir el reporte
        if f["tipo"] == "SIN_FILTRO" and f["medida"] == CAIDA_PRC:
            roc = next(g for g in filas if g["tipo"] == "SIN_FILTRO" and g["medida"] == CAIDA_ROC
                       and (g["variable"], g["modelo"]) == (f["variable"], f["modelo"]))
            print(f"  A frente a la sin filtro, {f['variable']} {f['modelo']}: {f['veredicto']} (AUPRC {f['valor'] * 100:.1f} %, "
                  f"{f['inferior'] * 100:.1f} a {f['superior'] * 100:.1f}; AUROC {roc['valor']:+.4f}, {roc['inferior']:+.4f} a "
                  f"{roc['superior']:+.4f})", flush=True)
    for (v, m), a in aporte.items():
        print(f"  Aporte del filtro, {v} {m}: {a['aporte']} (supera {a['superadas']} de {a['comparadas']})", flush=True)
    if not all(ok for _, ok in verificaciones):
        raise SystemExit(f"Falló una verificación: revise {REPORTE}.")
    print(f"Listo en {(time.time() - inicio) / 60:.1f} minutos. Reporte: {REPORTE}", flush=True)


if __name__ == "__main__":
    main()
