"""Ajuste de los hiperparámetros con validación cruzada (actividad 3.3, script 20).

Paso 1 de D69 (Etapa 5 de la propuesta). Con la lista A de cada vuelta y con el hospital (D70), prueba en las cuatro
variables de reingreso las combinaciones de hiperparámetros de D71 a D73, cada una con los mismos cinco pliegues por
paciente de la 3.2 (D52), y elige una por variable y modelo.

  1. Combinaciones. El LASSO (regresión logística con multa L1) prueba una grilla de valores de C (D71); el Random Forest
     y XGBoost, combinaciones sorteadas dentro de sus rangos (D72 y D73), cada modelo con su propio generador, hecho con
     la semilla del proyecto y el número del modelo. Salen solo de reglas/parametros.csv: son las mismas cada vez que se
     corre, en cualquier equipo, y quedan en reportes/20_combinaciones.csv antes de entrenar.
  2. Matrices. Las de las cinco vueltas se arman una vez por variable con las funciones del script 17 (D60), pasan sus
     verificaciones y sirven para todas las combinaciones de ese modelo.
  3. Entrenamiento. Cada combinación se entrena sin cada pliegue y predice ese pliegue, como en la 3.2. Lo que no se
     ajusta queda con los valores de la 3.2 (D62 y H36), sin ponderar (D61).
  4. Medidas. Con las predicciones fuera de pliegue juntas (D63): la AUPRC como precisión promedio, el AUROC, el Brier,
     el intercepto y la pendiente de calibración (D43, con la regla de los 0 de D67) y los casos con probabilidad 0;
     además, la AUPRC de cada vuelta y su error estándar: la desviación típica de las cinco dividida por la raíz de 5
     (D71). En el LASSO, cuántas columnas y cuántas candidatas (variables y códigos) quedan con peso.
  5. Elección, cuando una variable tiene guardadas todas las combinaciones de un modelo. Entran las que no bajan de la
     mejor AUPRC menos un error estándar de la mejor: el LASSO elige entre ellas el C más chico (D71); el Random Forest
     y XGBoost, la de pendiente más cercana a 1 (D72 y D73).
  6. Salida. Las predicciones de cada combinación en la carpeta del ajuste (fuera de Git), con sus valores, el número de
     procesadores, sus medidas y su registro por vuelta guardados en la misma tabla; reportes/20_combinaciones.csv,
     20_ajuste.csv (una fila por variable y combinación, con la elegida), 20_registro.csv (una fila por vuelta) y
     20_ajuste.md. Estos cuatro se rehacen desde las tablas guardadas, así que dos sesiones pueden correr a la vez (D80).

Etapas: tiempos (la vuelta 1 de las variables de la prueba de tiempos con la combinación más cara de cada modelo, y lo
que tarda una permutación; no guarda predicciones y anota en reportes/20_tiempos.csv), ajuste, y reporte (solo rehace
los reportes desde las tablas guardadas). Una combinación ya guardada con los mismos valores no se repite: si la
ejecución se corta, el mismo comando sigue con las que faltan. El número de procesadores (de los parámetros de la 3.2)
no debe cambiar mientras dura el ajuste: XGBoost con fracciones de casos o de columnas da otras probabilidades con otro
número (H47); una tabla hecha con otro número no se usa, y el ajuste se detiene si la encuentra.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65 y dentro de tmux):
    python 3.3_hiperparametros_subconjunto/scripts/20_ajuste.py --etapa tiempos
    python 3.3_hiperparametros_subconjunto/scripts/20_ajuste.py --etapa ajuste --modelos XGB,RF
    python 3.3_hiperparametros_subconjunto/scripts/20_ajuste.py --etapa ajuste --modelos LR
"""

import argparse
import csv
import importlib.util
import json
import math
import os
import platform
import subprocess
import time
import warnings
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import scipy
import scipy.sparse as sp
import sklearn
import xgboost
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import average_precision_score, roc_auc_score

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
DIR_DATOS = RAIZ / "data" / "processed"
CASOS = DIR_DATOS / "modelos_casos.parquet"      # una fila por caso de estudio de desarrollo (script 16)
CODIGOS = DIR_DATOS / "modelos_codigos.parquet"  # una fila por caso y código (script 16)
LISTAS = DIR_DATOS / "listas_codigos.parquet"    # los códigos de cada lista, variable y pliegue (script 14)
REGISTRO_TABLAS = RAIZ / "docs" / "version_tablas_modelos.csv"
ACTIVIDAD_32 = RAIZ / "3.2_entrenamiento_modelos"
SCRIPT_17 = ACTIVIDAD_32 / "scripts" / "17_entrenar_modelos.py"
SCRIPT_18 = ACTIVIDAD_32 / "scripts" / "18_metricas.py"
METRICAS_32 = ACTIVIDAD_32 / "reportes" / "18_metricas.csv"  # solo para mostrar al lado lo que dio la 3.2
PARAMETROS = ACTIVIDAD / "reglas" / "parametros.csv"
REPORTE = ACTIVIDAD / "reportes" / "20_ajuste.md"
CSV_COMBINACIONES = ACTIVIDAD / "reportes" / "20_combinaciones.csv"
CSV_AJUSTE = ACTIVIDAD / "reportes" / "20_ajuste.csv"
CSV_REGISTRO = ACTIVIDAD / "reportes" / "20_registro.csv"
CSV_TIEMPOS = ACTIVIDAD / "reportes" / "20_tiempos.csv"

ETAPAS = ["tiempos", "ajuste", "reporte"]
ORDEN_MODELOS = ["XGB", "RF", "LR"]  # D80: primero XGBoost y después el Random Forest; el LASSO, en otra sesión
NOMBRE_MODELO = {"LR": "LASSO", "RF": "Random Forest", "XGB": "XGBoost"}
GENERADOR = {"RF": 1, "XGB": 2}  # cada modelo sortea con su propio generador: [semilla del proyecto, este número]
PERILLAS = {  # perilla, tipo y su lado más caro, en el orden en que se sortean
    "RF": [("min_samples_leaf", "entero", "min"), ("multiplicador_raiz", "opcion", "max"),
           ("max_samples", "opcion", "max")],
    "XGB": [("n_estimators", "entero", "max"), ("learning_rate", "real", "min"), ("max_depth", "entero", "max"),
            ("min_child_weight", "real", "min"), ("subsample", "real", "max"), ("colsample_bytree", "real", "max")],
}
CIFRAS = 3  # cifras significativas de los valores reales sorteados y de la grilla de C
CAMPOS_TIEMPOS = ["fecha", "modelo", "valores", "variable", "pliegue", "casos_entrenamiento", "reingresos_entrenamiento",
                  "casos_validacion", "columnas", "codigos", "segundos", "memoria_gb", "procesadores", "iteraciones",
                  "llego_a_la_solucion", "columnas_permutadas", "segundos_permutacion", "permutaciones_script_23",
                  "commit", "cambios_sin_confirmar", "version_tablas"]
TEXTOS = {
    "combinaciones": "Las combinaciones salen de reglas/parametros.csv: tantas como dice, distintas entre sí y dentro de sus rangos (D71 a D73)",
    "valores": "Cada modelo se entrenó con los valores de su combinación y los fijos de la 3.2, sin ponderar (D62 y D61), leídos de vuelta desde el modelo",
    "sklearn": "La AUPRC y el AUROC de las predicciones juntas coinciden con las funciones de scikit-learn",
}


# ------------------------------------------------------------------ utilidades
def num(x, decimales: int = 3, signo: bool = False) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "—"
    return f"{x:{'+' if signo else ''}.{decimales}f}".replace(".", ",").replace("-", "−")


def entero_txt(n) -> str:
    return f"{int(n):,}".replace(",", ".")


def positivo_txt(x) -> str:
    """Un número real sin notación científica, con coma decimal: 0,00000215 y no 2,15e-06."""
    return np.format_float_positional(float(x), trim="-").replace(".", ",")


def tabla_md(encabezados: list[str], filas: list[list]) -> str:
    lineas = ["| " + " | ".join(encabezados) + " |", "|" + "---|" * len(encabezados)]
    lineas += ["| " + " | ".join(str(x) for x in f) + " |" for f in filas]
    return "\n".join(lineas)


def escribir_csv(ruta: Path, campos: list[str], filas: list[dict]) -> None:
    """Escribe con otro nombre y renombra al final: otra sesión nunca lee un archivo a medias (D80)."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_name(ruta.name + f".{os.getpid()}.tmp")
    with open(temporal, "w", encoding="utf-8-sig", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=campos, delimiter=";", lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(filas)
    os.replace(temporal, ruta)


def escribir_texto(ruta: Path, texto: str) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_name(ruta.name + f".{os.getpid()}.tmp")
    temporal.write_text(texto, encoding="utf-8", newline="\n")  # igual en Windows y en Linux: la copia de Git es idéntica
    os.replace(temporal, ruta)


def leer_meta(ruta: Path) -> dict:
    return {k.decode(): v.decode() for k, v in (pq.read_schema(ruta).metadata or {}).items()}


def estado_git() -> tuple[str, str]:
    """El commit del código y si los scripts o las reglas de la 3.3 o de la 3.2 (de donde salen las funciones y los
    valores fijos) tienen cambios sin confirmar."""
    try:
        commit = subprocess.run(["git", "-C", str(RAIZ), "rev-parse", "--short", "HEAD"], capture_output=True,
                                text=True, timeout=30).stdout.strip()
        cambios = subprocess.run(["git", "-C", str(RAIZ), "status", "--porcelain", "--",
                                  f"{ACTIVIDAD.name}/scripts", f"{ACTIVIDAD.name}/reglas",
                                  f"{ACTIVIDAD_32.name}/scripts", f"{ACTIVIDAD_32.name}/reglas"],
                                 capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "sin git", "—"
    return (commit or "sin git"), ("SI" if cambios else "NO")


# ------------------------------------------------------------------ 1. scripts de la 3.2 y parámetros
def cargar_modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cargar_scripts():
    """El script 17 lee las tablas, arma las matrices y crea los modelos (D60 a D62); el 18 calcula las áreas y la
    calibración (D63, D43 y D67). Así el ajuste mide exactamente lo mismo que la 3.2."""
    s17 = cargar_modulo("script_17", SCRIPT_17)
    for nombre in ["CASOS", "CODIGOS", "LISTAS", "REGISTRO_TABLAS"]:
        setattr(s17, nombre, globals()[nombre])  # el script 17 lee las mismas tablas que este
    s18 = cargar_modulo("script_18", SCRIPT_18)
    return s17, s18


def cargar_parametros(s17, s18) -> dict:
    """Los de la 3.2 (variables, columnas, valores fijos, procesadores, semilla, pliegues y la regla de los 0 de D67) y
    los de la búsqueda, de reglas/parametros.csv de la 3.3."""
    par = s18.cargar_parametros(s17)
    filas = {f["parametro"]: f["valor"].strip() for f in s17.leer_csv(PARAMETROS)}

    def leer(nombre: str) -> str:
        if nombre not in filas:
            raise SystemExit(f"Falta el parámetro '{nombre}' en {PARAMETROS}.")
        return filas[nombre]

    def numero(texto: str, nombre: str) -> float:
        try:
            return float(texto.replace(",", "."))
        except ValueError:
            raise SystemExit(f"El parámetro '{nombre}' tiene un valor que no es un número: '{texto}'.") from None

    def contar(nombre: str) -> int:
        x = numero(leer(nombre), nombre)
        if x != int(x) or x < 1:
            raise SystemExit(f"El parámetro '{nombre}' debe ser un entero positivo.")
        return int(x)

    def rango(nombre: str, tipo: str) -> tuple[float, float, str]:
        partes = s17.separar(leer(nombre))
        if len(partes) != 3 or partes[2].upper() not in ("LOG", "LINEAL"):
            raise SystemExit(f"El parámetro '{nombre}' debe ser mínimo|máximo|LOG o mínimo|máximo|LINEAL.")
        a, b = numero(partes[0], nombre), numero(partes[1], nombre)
        if not 0 < a < b or (tipo == "entero" and (a != int(a) or b != int(b))):
            raise SystemExit(f"En '{nombre}' el mínimo debe ser positivo y menor que el máximo"
                             + (", y los dos, enteros." if tipo == "entero" else "."))
        return a, b, partes[2].upper()

    nombre = "ajuste_rf_multiplicador_raiz"
    multiplicadores = [numero(p, nombre) for p in s17.separar(leer(nombre))]
    if not multiplicadores or any(x != int(x) or x < 1 for x in multiplicadores) or len(set(multiplicadores)) < len(multiplicadores):
        raise SystemExit(f"'{nombre}' debe ser una lista de enteros positivos distintos, como 1|2|3.")
    nombre = "ajuste_rf_max_samples"
    casos_arbol = [None if p.upper() == "TODOS" else numero(p, nombre) for p in s17.separar(leer(nombre))]
    if not casos_arbol or any(x is not None and not 0 < x < 1 for x in casos_arbol) or len(set(casos_arbol)) < len(casos_arbol):
        raise SystemExit(f"'{nombre}' debe ser TODOS o fracciones entre 0 y 1, distintas, como TODOS|0,5.")

    partes = s17.separar(leer("ajuste_lr_C"))
    if len(partes) != 2:
        raise SystemExit("ajuste_lr_C debe ser mínimo|máximo.")
    c_min, c_max = numero(partes[0], "ajuste_lr_C"), numero(partes[1], "ajuste_lr_C")
    por_factor = contar("ajuste_lr_valores_por_factor_10")
    pasos = math.log10(c_max / c_min) * por_factor if 0 < c_min < c_max else -1.0
    if pasos <= 0 or abs(pasos - round(pasos)) > 1e-9:
        raise SystemExit("La grilla de C debe ir de un mínimo a un máximo positivos que estén a un número entero de "
                         "pasos (ajuste_lr_valores_por_factor_10 por cada factor de 10).")

    ajuste = {
        "LR": {"C_min": c_min, "C_max": c_max, "por_factor_10": por_factor},
        "RF": {"combinaciones": contar("ajuste_rf_combinaciones"),
               "perillas": {"min_samples_leaf": rango("ajuste_rf_min_samples_leaf", "entero"),
                            "multiplicador_raiz": [int(x) for x in multiplicadores], "max_samples": casos_arbol}},
        "XGB": {"combinaciones": contar("ajuste_xgb_combinaciones"),
                "perillas": {p: rango(f"ajuste_xgb_{p}", t) for p, t, _ in PERILLAS["XGB"]}},
    }
    errores = numero(leer("ajuste_errores_estandar"), "ajuste_errores_estandar")
    par.update(lista_ajuste=leer("lista_comparada"), ajuste=ajuste, errores_estandar=errores,
               variables_tiempos=s17.separar(leer("variables_tiempos_ajuste")),
               carpeta_ajuste=RAIZ / leer("carpeta_predicciones_ajuste"))
    if par["lista_ajuste"] not in par["listas_por_pliegue"]:
        raise SystemExit("lista_comparada debe ser una lista calculada sin cada pliegue: la A (D70).")
    if any(par["ponderar"].values()) or not par["ensayo_resuelto"]:
        raise SystemExit("D71 a D73 son sin ponderar (D61): ponderar_LR, ponderar_RF y ponderar_XGB deben ser NO, y "
                         "ensayo_resuelto, SI, en los parámetros de la 3.2.")
    if not par["variables_tiempos"] or set(par["variables_tiempos"]) - set(par["variables"]):
        raise SystemExit("variables_tiempos_ajuste debe nombrar variables objetivo.")
    if errores < 0 or set(par["modelos"]) != {"LR", "RF", "XGB"}:
        raise SystemExit("ajuste_errores_estandar debe ser 0 o más, y los modelos de la 3.2, LR, RF y XGB.")
    return par


# ------------------------------------------------------------------ 2. combinaciones
def redondear(x: float) -> float:
    return float(f"{x:.{CIFRAS}g}")


def combinacion(modelo: str, i: int, valores: dict) -> dict:
    return {"modelo": modelo, "codigo": f"{modelo}{i + 1:02d}", "valores": valores}


def grilla_c(par: dict) -> list[dict]:
    """D71: de C_min a C_max, por_factor_10 valores por cada factor de 10, en escala logarítmica."""
    a = par["ajuste"]["LR"]
    n = round(math.log10(a["C_max"] / a["C_min"]) * a["por_factor_10"]) + 1
    return [combinacion("LR", i, {"C": redondear(10 ** (math.log10(a["C_min"]) + i / a["por_factor_10"]))})
            for i in range(n)]


def sortear_valor(rng: np.random.Generator, tipo: str, esp) -> float | int | None:
    if tipo == "opcion":
        return esp[int(rng.integers(len(esp)))]
    a, b, escala = esp
    if tipo == "entero" and escala == "LINEAL":
        return int(rng.integers(int(a), int(b) + 1))
    x = math.exp(rng.uniform(math.log(a), math.log(b))) if escala == "LOG" else float(rng.uniform(a, b))
    return int(round(x)) if tipo == "entero" else redondear(x)


def sortear(modelo: str, par: dict) -> list[dict]:
    """D72 y D73: una combinación tras otra, cada perilla en el orden de PERILLAS. Una combinación repetida se sortea
    de nuevo. Pedir más combinaciones no cambia las primeras."""
    esp = par["ajuste"][modelo]
    rng = np.random.default_rng([par["semilla"], GENERADOR[modelo]])
    combos, vistas, intentos = [], set(), 0
    while len(combos) < esp["combinaciones"]:
        intentos += 1
        if intentos > 1000 * esp["combinaciones"]:
            raise SystemExit(f"No caben {esp['combinaciones']} combinaciones distintas de {modelo} en sus rangos.")
        valores = {p: sortear_valor(rng, t, esp["perillas"][p]) for p, t, _ in PERILLAS[modelo]}
        clave = tuple(valores.values())
        if clave not in vistas:
            vistas.add(clave)
            combos.append(combinacion(modelo, len(combos), valores))
    return combos


def todas_las_combinaciones(par: dict) -> dict[str, list[dict]]:
    return {"LR": grilla_c(par), "RF": sortear("RF", par), "XGB": sortear("XGB", par)}


def mas_cara(modelo: str, par: dict) -> dict:
    """La combinación que más tarda, para la prueba de tiempos (D80): cada perilla en su lado más caro."""
    if modelo == "LR":
        return {"modelo": "LR", "codigo": "LR_CARA", "valores": {"C": redondear(par["ajuste"]["LR"]["C_max"])}}
    valores = {}
    for p, tipo, caro in PERILLAS[modelo]:
        esp = par["ajuste"][modelo]["perillas"][p]
        if tipo == "opcion":
            valores[p] = (max if caro == "max" else min)(esp, key=lambda x: 1.0 if x is None else x)
        else:
            extremo = esp[1] if caro == "max" else esp[0]
            valores[p] = int(extremo) if tipo == "entero" else extremo
    return {"modelo": modelo, "codigo": f"{modelo}_CARA", "valores": valores}


def costo_relativo(c: dict, cara: dict) -> float:
    """Lo que tarda una combinación frente a la más cara, contando solo las perillas que mueven el tiempo casi en
    proporción (columnas y casos por árbol; árboles). Las demás solo lo bajan: el resultado sigue siendo un máximo."""
    v, w = c["valores"], cara["valores"]
    if c["modelo"] == "RF":
        return v["multiplicador_raiz"] / w["multiplicador_raiz"] * (v["max_samples"] or 1.0) / (w["max_samples"] or 1.0)
    if c["modelo"] == "XGB":
        return (v["n_estimators"] / w["n_estimators"] * v["subsample"] / w["subsample"]
                * v["colsample_bytree"] / w["colsample_bytree"])
    return 1.0


def verificar_combinaciones(combos: dict, par: dict) -> bool:
    ok = len(combos["LR"]) == len({c["valores"]["C"] for c in combos["LR"]})
    ok = ok and all(par["ajuste"]["LR"]["C_min"] <= c["valores"]["C"] <= par["ajuste"]["LR"]["C_max"] for c in combos["LR"])
    for m in ("RF", "XGB"):
        esp = par["ajuste"][m]
        claves = [tuple(c["valores"].values()) for c in combos[m]]
        ok = ok and len(claves) == esp["combinaciones"] == len(set(claves))
        for c in combos[m]:
            for p, tipo, _ in PERILLAS[m]:
                x, e = c["valores"][p], esp["perillas"][p]
                if tipo == "opcion":
                    ok = ok and x in e
                else:
                    ok = ok and e[0] <= x <= e[1] and (isinstance(x, int) if tipo == "entero" else isinstance(x, float))
    return bool(ok)


# ------------------------------------------------------------------ 3. matrices y modelos
def columnas_por_pregunta(multiplicador: int, columnas: int) -> int:
    """La raíz del número de columnas, como la usa scikit-learn (la parte entera), por el multiplicador (D72 y D74)."""
    return max(1, min(columnas, multiplicador * int(math.sqrt(columnas))))


def preparar_vueltas(vd: dict, datos: dict, col: dict, par: dict, s17, para_lr: bool,
                     pliegues: list[int]) -> tuple[list[dict], dict]:
    """Las matrices de cada vuelta, armadas como en el script 17 (D53 y D60), con sus verificaciones. Sirven para todas
    las combinaciones del modelo: solo cambian los hiperparámetros."""
    cats, usadas = s17.bloque_categorias(vd, datos, col, True, par)  # con hospital (D70)
    lista = par["lista_ajuste"]
    vueltas, verif = [], {k: True for k in s17.TEXTOS_VUELTA}
    for k in pliegues:
        valid = vd["pliegue"] == k
        entren_idx, valid_idx = np.flatnonzero(~valid), np.flatnonzero(valid)
        cods, pliegue_lista, triples = s17.bloque_codigos(vd, datos, lista, k, par)
        numeros, est = s17.numeros_de_la_vuelta(vd["numeros"], ~valid, len(par["col_log"]), len(col["numericas"]), para_lr)
        if para_lr:
            cats_v, prop_cat = s17.escalar_si_no(cats, entren_idx)
            cods_v, prop_cod = s17.escalar_si_no(cods, entren_idx)
        else:
            cats_v, cods_v, prop_cat, prop_cod = cats, cods, None, None
        X = sp.hstack([s17.densa_a_csr(numeros), cats_v, cods_v], format="csr")
        if not para_lr:
            X = X.astype(np.float32)
        v = s17.verificar_vuelta(vd, datos, col, par, k, lista, pliegue_lista, triples, entren_idx, valid_idx, X, cods,
                                 usadas, est, prop_cat, prop_cod, "LR" if para_lr else "arboles")
        verif = {t: verif[t] and v[t] for t in verif}
        # a qué candidata pertenece cada columna: las numéricas y sí/no, cada valor de una categoría y cada código
        candidata = np.array(col["numericas"] + col["si_no"]
                             + [c for c in usadas for _ in range(len(datos["niveles"][c]))]
                             + [f"codigo {t}" for t in triples], dtype=object)
        vueltas.append({"pliegue": k, "valid_idx": valid_idx, "X_ent": X[entren_idx], "X_val": X[valid_idx],
                        "y_ent": vd["y"][entren_idx], "columnas": X.shape[1], "codigos": len(triples),
                        "candidata": candidata})
        del X
    nombradas = set(col["numericas"] + col["si_no"] + usadas)
    verif["usadas"] = nombradas == set(col["predictoras"]) and not nombradas & set(col["no_predictoras"])
    return vueltas, verif


def crear_modelo(s17, c: dict, par: dict, columnas: int):
    """El modelo de la 3.2 (D62, sin ponderar), con los valores de la combinación."""
    modelo = s17.crear_modelo(c["modelo"], par, None)
    v = c["valores"]
    if c["modelo"] == "LR":
        modelo.set_params(C=v["C"])
    elif c["modelo"] == "RF":
        modelo.set_params(min_samples_leaf=v["min_samples_leaf"], max_samples=v["max_samples"],
                          max_features=columnas_por_pregunta(v["multiplicador_raiz"], columnas))
    else:
        modelo.set_params(**v)
    return modelo


def esperado(c: dict, par: dict, columnas: int) -> dict:
    """Los valores con que debe quedar cada modelo: los de la combinación y los fijos de la 3.2."""
    v = c["valores"]
    if c["modelo"] == "LR":
        lr = par["lr"]
        return {"C": v["C"], "l1_ratio": lr["l1_ratio"], "solver": lr["solver"], "intercept_scaling": lr["intercept_scaling"],
                "max_iter": lr["max_iter"], "tol": lr["tol"], "class_weight": None, "random_state": par["semilla"]}
    if c["modelo"] == "RF":
        return {"n_estimators": par["rf"]["n_estimators"], "min_samples_split": par["rf"]["min_samples_split"],
                "min_samples_leaf": v["min_samples_leaf"], "max_samples": v["max_samples"], "bootstrap": True,
                "max_features": columnas_por_pregunta(v["multiplicador_raiz"], columnas), "max_depth": None,
                "class_weight": None, "random_state": par["semilla"], "n_jobs": par["procesadores"]}
    return {**v, "tree_method": par["xgb"]["tree_method"], "device": par["xgb"]["device"], "scale_pos_weight": 1.0,
            "objective": "binary:logistic", "random_state": par["semilla"], "n_jobs": par["procesadores"]}


def entrenar(c: dict, vd: dict, vueltas: list[dict], par: dict, s17, mostrar: bool = True) -> tuple[np.ndarray, list[dict], dict, list]:
    """Una combinación en cada vuelta: entrena sin el pliegue y predice el pliegue (D52)."""
    n = len(vd["idx"])
    prob = np.full(n, np.nan)
    asignadas = np.zeros(n, dtype=np.int64)
    filas, modelos, valores_ok = [], [], True
    for vt in vueltas:
        modelo = crear_modelo(s17, c, par, vt["columnas"])
        valores_ok = valores_ok and all(modelo.get_params().get(k, "falta") == x
                                        for k, x in esperado(c, par, vt["columnas"]).items())
        inicio = time.perf_counter()
        with warnings.catch_warnings(record=True) as avisos:
            warnings.simplefilter("always")
            modelo.fit(vt["X_ent"], vt["y_ent"])
            p = modelo.predict_proba(vt["X_val"])[:, 1]
        segundos = time.perf_counter() - inicio
        prob[vt["valid_idx"]] = p
        asignadas[vt["valid_idx"]] += 1
        textos = sorted({f"{a.category.__name__}: {str(a.message)[:150]}" for a in avisos})
        fila = {"pliegue": vt["pliegue"], "casos_entrenamiento": len(vt["y_ent"]),
                "reingresos_entrenamiento": int(vt["y_ent"].sum()), "casos_validacion": len(vt["valid_idx"]),
                "columnas": vt["columnas"], "codigos": vt["codigos"],
                "columnas_por_pregunta": (columnas_por_pregunta(c["valores"]["multiplicador_raiz"], vt["columnas"])
                                          if c["modelo"] == "RF" else None),
                "segundos": round(segundos, 1), "memoria_gb": round(s17.memoria_gb(), 1), "iteraciones": None,
                "llego_a_la_solucion": None, "columnas_con_peso": None, "candidatas_con_peso": None,
                "avisos": " / ".join(textos)}
        detalle = ""
        if c["modelo"] == "LR":
            iteraciones = int(np.max(modelo.n_iter_))
            con_peso = modelo.coef_.ravel() != 0
            fila.update(iteraciones=iteraciones, columnas_con_peso=int(con_peso.sum()),
                        candidatas_con_peso=len(set(vt["candidata"][con_peso].tolist())),
                        llego_a_la_solucion="SI" if iteraciones < par["lr"]["max_iter"] and not any(
                            issubclass(a.category, ConvergenceWarning) for a in avisos) else "NO")
            detalle = f", {iteraciones} pasadas, {fila['candidatas_con_peso']} candidatas con peso"
        filas.append(fila)
        modelos.append(modelo)
        if mostrar:
            print(f"    vuelta {vt['pliegue']}: {segundos:.1f} s{detalle}", flush=True)
    verif = {"valores": valores_ok,
             "una_por_caso": bool((asignadas == 1).all()) and not pd.Index(vd["id_egreso"]).duplicated().any(),
             "probabilidades": bool(np.isfinite(prob).all() and (prob >= 0).all() and (prob <= 1).all())}
    return prob, filas, verif, modelos


# ------------------------------------------------------------------ 4. medidas
def medir(y: np.ndarray, pr: np.ndarray, pliegue: np.ndarray, par: dict, s18) -> dict:
    """Las medidas de las predicciones juntas, con las funciones del script 18 (D63, D43 y D67), la AUPRC de cada vuelta
    y su error estándar (D71)."""
    n = len(y)
    p_min = par["p_min"]
    q = np.where(pr == 0, p_min, np.where(pr == 1, 1 - p_min, pr))  # D67: solo los 0 y los 1 exactos
    orden = np.argsort(-pr, kind="mergesort")
    fin = np.r_[np.flatnonzero(np.diff(pr[orden])), n - 1]
    y_o = y[orden]
    auprc, auroc = s18.areas(y_o, np.ones(n), fin)
    pliegues = sorted(np.unique(pliegue).tolist())
    por_vuelta = [s18.areas(y_o, (pliegue == k).astype(np.float64)[orden], fin) for k in pliegues]
    auprc_v = np.array([a for a, _ in por_vuelta])
    lp = np.log(q / (1 - q))
    uno, cero = np.ones(n), np.zeros(n, dtype=np.int64)
    with np.errstate(all="ignore"):  # si el modelo no usa ninguna variable, la pendiente puede no tener solución
        a1, _, ok1 = s18.calibrar(y, lp, uno, cero, 1, [0.0], [1.0], False)
        a2, b2, ok2 = s18.calibrar(y, lp, uno, cero, 1, [0.0], [1.0], True)
    ceros = pr == 0
    return {"casos": n, "reingresos": int(y.sum()), "prevalencia": float(y.mean()), "AUPRC": auprc, "AUROC": auroc,
            "Brier": float(np.mean((pr - y) ** 2)), "AUPRC_vueltas": auprc_v.tolist(),
            "AUROC_vueltas": [b for _, b in por_vuelta], "AUPRC_promedio_vueltas": float(auprc_v.mean()),
            "EE": float(auprc_v.std(ddof=1) / math.sqrt(len(auprc_v))),
            "intercepto": float(a1[0]) if ok1 else float("nan"),
            "pendiente": float(b2[0]) if ok2 else float("nan"), "a_pendiente": float(a2[0]) if ok2 else float("nan"),
            "ceros": int(ceros.sum()), "reingresos_ceros": int(y[ceros].sum()), "unos": int((pr == 1).sum()),
            "distintas": int(len(fin))}


def coincide_sklearn(y: np.ndarray, pr: np.ndarray, m: dict) -> bool:
    return (abs(m["AUPRC"] - average_precision_score(y, pr)) < 1e-9
            and abs(m["AUROC"] - roc_auc_score(y, pr)) < 1e-9)


# ------------------------------------------------------------------ 5. elección
def elegir(filas: list[dict], modelo: str, n_ee: float) -> dict:
    """filas: las de una variable y un modelo, todas guardadas, en el orden de sus códigos. La mejor es la de mayor
    AUPRC (si empatan, la primera); el límite, su AUPRC menos n_ee errores estándar de ella misma."""
    mejor = max(filas, key=lambda f: f["AUPRC"])
    limite = mejor["AUPRC"] - n_ee * mejor["EE"]
    dentro = [f for f in filas if f["AUPRC"] >= limite]
    if modelo == "LR":
        elegida = min(dentro, key=lambda f: f["valores"]["C"])  # D71: la penalización más fuerte
        razon = "el C más chico"
    else:
        con_pendiente = [f for f in dentro if np.isfinite(f["pendiente"])]
        elegida = min(con_pendiente, key=lambda f: (abs(f["pendiente"] - 1), -f["AUPRC"])) if con_pendiente else mejor
        razon = "la de pendiente más cercana a 1" if con_pendiente else "la mejor (ninguna tiene pendiente)"
    return {"mejor": mejor["codigo"], "EE": mejor["EE"], "limite": limite, "dentro": [f["codigo"] for f in dentro],
            "elegida": elegida["codigo"], "razon": razon}


# ------------------------------------------------------------------ 6. guardar y rehacer los reportes
def nombre_archivo(variable: str, c: dict) -> str:
    return f"{variable}__{c['codigo']}.parquet"


def estado_archivo(ruta: Path, variable: str, c: dict, par: dict, version: dict) -> str:
    if not ruta.exists():
        return "falta"
    meta = leer_meta(ruta)
    igual = (meta.get("variable") == variable and meta.get("codigo") == c["codigo"]
             and json.loads(meta.get("valores", "null")) == c["valores"] and meta.get("lista") == par["lista_ajuste"]
             and meta.get("semilla") == str(par["semilla"]) and meta.get("version_tablas") == version["version"]
             and meta.get("procesadores") == str(par["procesadores"]))  # H47
    return "guardada" if igual else "distinta"


def guardar(c: dict, vd: dict, prob: np.ndarray, filas: list[dict], medidas: dict, verif: dict, par: dict,
            git: tuple[str, str], version: dict, huellas: dict) -> None:
    """Escribe primero un archivo temporal y lo renombra al final: si se corta, no queda una tabla a medias."""
    par["carpeta_ajuste"].mkdir(parents=True, exist_ok=True)
    ruta = par["carpeta_ajuste"] / nombre_archivo(vd["variable"], c)
    tabla = pa.table({"ID_EGRESO": vd["id_egreso"], "PLIEGUE": vd["pliegue"].astype(np.int8), "PROBABILIDAD": prob})
    meta = {"variable": vd["variable"], "modelo": c["modelo"], "codigo": c["codigo"], "valores": json.dumps(c["valores"]),
            "lista": par["lista_ajuste"], "hospital": "CON", "ponderacion": "NO", "semilla": str(par["semilla"]),
            "procesadores": str(par["procesadores"]),  # H47: con otro número, XGBoost da otras probabilidades
            "version_tablas": version["version"], "commit": git[0], "cambios_sin_confirmar": git[1],
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"), "script_20": huellas["20"], "script_17": huellas["17"],
            "numpy": np.__version__, "scikit_learn": sklearn.__version__, "xgboost": xgboost.__version__,
            "medidas": json.dumps(medidas), "vueltas": json.dumps(filas, ensure_ascii=False),
            "verificaciones": json.dumps(verif)}
    tabla = tabla.replace_schema_metadata(meta)
    temporal = ruta.with_name(ruta.name + ".tmp")
    pq.write_table(tabla, temporal)
    os.replace(temporal, ruta)


def leer_guardadas(par: dict, combos: dict, version: dict) -> tuple[list[dict], list[str]]:
    """Las combinaciones guardadas, desde la información de cada tabla. Las que no corresponden a las combinaciones de
    los parámetros actuales se informan aparte y no se usan."""
    por_codigo = {c["codigo"]: c for cs in combos.values() for c in cs}
    filas, ajenas = [], []
    carpeta = par["carpeta_ajuste"]
    for ruta in sorted(carpeta.glob("*.parquet")) if carpeta.exists() else []:
        variable, _, codigo = ruta.stem.partition("__")
        c = por_codigo.get(codigo)
        if c is None or variable not in par["variables"] or estado_archivo(ruta, variable, c, par, version) != "guardada":
            ajenas.append(ruta.name)
            continue
        meta = leer_meta(ruta)
        filas.append({"variable": variable, "modelo": c["modelo"], "codigo": codigo, "valores": c["valores"],
                      **json.loads(meta["medidas"]), "vueltas": json.loads(meta["vueltas"]),
                      "verificaciones": json.loads(meta["verificaciones"]), "fecha": meta["fecha"], "commit": meta["commit"]})
    return filas, ajenas


def elecciones(filas: list[dict], combos: dict, par: dict) -> dict:
    """La elegida de cada variable y modelo que tiene guardadas todas sus combinaciones."""
    resultado = {}
    for v in par["variables"]:
        for m in ORDEN_MODELOS:
            codigos = [c["codigo"] for c in combos[m]]
            fv = sorted([f for f in filas if f["variable"] == v and f["modelo"] == m], key=lambda f: codigos.index(f["codigo"]))
            if len(fv) == len(codigos):
                resultado[(v, m)] = elegir(fv, m, par["errores_estandar"])
    return resultado


def valor_csv(x) -> str:
    if x is None:
        return ""
    if isinstance(x, (bool, np.bool_)):
        return "SI" if x else "NO"
    if isinstance(x, (int, np.integer)):
        return str(int(x))
    if isinstance(x, float):  # seis cifras significativas, sin notación científica
        return "" if not np.isfinite(x) else np.format_float_positional(x, precision=6, fractional=False,
                                                                         trim="-").replace(".", ",")
    return str(x)


def valor_perilla(perilla: str, x) -> str:
    if perilla == "max_samples":
        return "TODOS" if x is None else valor_csv(x)
    return positivo_txt(x) if isinstance(x, float) else str(x)


def escribir_combinaciones(combos: dict) -> None:
    perillas = ["C"] + [p for m in ("RF", "XGB") for p, _, _ in PERILLAS[m]]
    filas = [{"modelo": c["modelo"], "codigo": c["codigo"],
              **{p: valor_perilla(p, c["valores"][p]) if p in c["valores"] else "" for p in perillas}}
             for m in ("LR", "RF", "XGB") for c in combos[m]]
    escribir_csv(CSV_COMBINACIONES, ["modelo", "codigo"] + perillas, filas)


def escribir_ajuste_y_registro(filas: list[dict], elegidas: dict, par: dict) -> None:
    perillas = ["C"] + [p for m in ("RF", "XGB") for p, _, _ in PERILLAS[m]]
    k = par["pliegues"]
    campos = (["variable", "modelo", "codigo"] + perillas
              + ["casos", "reingresos", "prevalencia", "AUPRC", "AUPRC_promedio_vueltas", "EE"]
              + [f"AUPRC_vuelta_{i}" for i in range(1, k + 1)]
              + ["AUROC", "Brier", "intercepto", "pendiente", "ceros", "reingresos_ceros", "unos",
                 "candidatas_con_peso", "columnas_con_peso", "minutos", "MEJOR", "DENTRO_DEL_LIMITE", "ELEGIDA"])
    salida = []
    for f in sorted(filas, key=lambda f: (par["variables"].index(f["variable"]), ORDEN_MODELOS.index(f["modelo"]), f["codigo"])):
        e = elegidas.get((f["variable"], f["modelo"]))
        lr = f["modelo"] == "LR"
        fila = {"variable": f["variable"], "modelo": f["modelo"], "codigo": f["codigo"],
                **{p: valor_perilla(p, f["valores"][p]) if p in f["valores"] else "" for p in perillas},
                **{x: valor_csv(f[x]) for x in ["casos", "reingresos", "prevalencia", "AUPRC", "AUPRC_promedio_vueltas",
                                                "EE", "AUROC", "Brier", "intercepto", "pendiente", "ceros",
                                                "reingresos_ceros", "unos"]},
                **{f"AUPRC_vuelta_{i + 1}": valor_csv(a) for i, a in enumerate(f["AUPRC_vueltas"])},
                "candidatas_con_peso": valor_csv(float(np.mean([r["candidatas_con_peso"] for r in f["vueltas"]]))) if lr else "",
                "columnas_con_peso": valor_csv(float(np.mean([r["columnas_con_peso"] for r in f["vueltas"]]))) if lr else "",
                "minutos": valor_csv(sum(r["segundos"] for r in f["vueltas"]) / 60),
                "MEJOR": "" if e is None else valor_csv(e["mejor"] == f["codigo"]),
                "DENTRO_DEL_LIMITE": "" if e is None else valor_csv(f["codigo"] in e["dentro"]),
                "ELEGIDA": "" if e is None else valor_csv(e["elegida"] == f["codigo"])}
        salida.append(fila)
    escribir_csv(CSV_AJUSTE, campos, salida)
    campos_r = ["variable", "modelo", "codigo", "pliegue", "casos_entrenamiento", "reingresos_entrenamiento",
                "casos_validacion", "columnas", "codigos", "columnas_por_pregunta", "segundos", "memoria_gb",
                "iteraciones", "llego_a_la_solucion", "columnas_con_peso", "candidatas_con_peso", "AUPRC", "AUROC",
                "fecha", "commit", "avisos"]
    registro = []
    for f in sorted(filas, key=lambda f: (par["variables"].index(f["variable"]), ORDEN_MODELOS.index(f["modelo"]), f["codigo"])):
        for i, r in enumerate(f["vueltas"]):
            registro.append({"variable": f["variable"], "modelo": f["modelo"], "codigo": f["codigo"],
                             **{x: valor_csv(r[x]) for x in campos_r[3:16]},
                             "AUPRC": valor_csv(f["AUPRC_vueltas"][i]), "AUROC": valor_csv(f["AUROC_vueltas"][i]),
                             "fecha": f["fecha"], "commit": f["commit"], "avisos": r["avisos"]})
    escribir_csv(CSV_REGISTRO, campos_r, registro)


# ------------------------------------------------------------------ 7. reporte
def mostrar_valores(c: dict) -> str:
    v = c["valores"]
    if c["modelo"] == "LR":
        return f"C = {positivo_txt(v['C'])}"
    if c["modelo"] == "RF":
        casos = "todos" if v["max_samples"] is None else f"{num(v['max_samples'] * 100, 0)} %"
        return (f"hoja mínima {entero_txt(v['min_samples_leaf'])}; columnas por pregunta: raíz × {v['multiplicador_raiz']}; "
                f"casos por árbol: {casos}")
    return (f"{entero_txt(v['n_estimators'])} árboles; tasa {positivo_txt(v['learning_rate'])}; profundidad {v['max_depth']}; "
            f"peso mínimo {positivo_txt(v['min_child_weight'])}; casos {positivo_txt(v['subsample'])}; "
            f"columnas {positivo_txt(v['colsample_bytree'])}")


def metricas_32() -> dict:
    """Lo que dio la 3.2 con la lista A, con hospital y sin ponderar (18_metricas.csv), para mostrarlo al lado."""
    if not METRICAS_32.exists():
        return {}
    t = pd.read_csv(METRICAS_32, sep=";", dtype=str, encoding="utf-8-sig")
    t = t[(t["lista"] == "A") & (t["hospital"] == "CON") & (t["ponderacion"] == "NO") & (t["grupo"] == "TODOS")]
    return {(r["variable"], r["modelo"], r["metrica"]): float(r["valor"].replace(",", ".")) for _, r in t.iterrows()}


def seccion_tiempos(combos: dict, par: dict) -> list[str]:
    lineas = ["## 2. Prueba de tiempos", ""]
    if not CSV_TIEMPOS.exists():
        return lineas + ["Todavía no se ejecuta.", ""]
    t = pd.read_csv(CSV_TIEMPOS, sep=";", dtype=str, encoding="utf-8-sig", keep_default_na=False)
    ultima = t.groupby(["modelo", "variable"], sort=False).tail(1)
    seg = lambda s: float(str(s).replace(",", "."))
    filas = []
    for _, f in ultima.iterrows():
        filas.append([NOMBRE_MODELO[f["modelo"]], f["valores"], f["variable"], entero_txt(f["casos_entrenamiento"]),
                      f["columnas"], num(seg(f["segundos"]) / 60, 1), f.get("procesadores", "") or "—",
                      f["memoria_gb"] or "—",
                      num(seg(f["segundos_permutacion"]), 1) if f["segundos_permutacion"] else "—"])
    lineas += [tabla_md(["Modelo", "La combinación más cara", "Variable", "Casos de entrenamiento", "Columnas",
                         "Minutos de la vuelta 1", "Procesadores", "Memoria máxima (GB)",
                         "Segundos de una permutación"], filas), ""]
    filas = []
    for m in ORDEN_MODELOS:
        tm = ultima[ultima["modelo"] == m]
        if not len(tm):
            continue
        medido = {r["variable"]: seg(r["segundos"]) for _, r in tm.iterrows()}
        por_variable = sum(medido.get(v, max(medido.values())) for v in par["variables"])  # sin medir: la más lenta
        cara = mas_cara(m, par)
        cota = len(combos[m]) * par["pliegues"] * por_variable / 3600
        ajustada = sum(costo_relativo(c, cara) for c in combos[m]) * par["pliegues"] * por_variable / 3600
        perm = tm[tm["segundos_permutacion"] != ""]
        horas_23 = (seg(perm.iloc[-1]["segundos_permutacion"]) * int(perm.iloc[-1]["permutaciones_script_23"]) / 3600
                    if len(perm) else float("nan"))
        filas.append([NOMBRE_MODELO[m], len(combos[m]), num(cota, 1), num(ajustada, 1) if m != "LR" else "—",
                      num(horas_23, 1)])
    lineas += [tabla_md(["Modelo", "Combinaciones", "Horas como máximo (todas como la más cara)",
                         "Horas como máximo, según las perillas sorteadas", "Horas de las permutaciones del script 23"],
                        filas), "",
               "Las horas son de las cinco vueltas en las cuatro variables, una combinación tras otra; una variable que no "
               "se midió cuenta como la más lenta de las medidas. La segunda columna escala el tiempo con las perillas que "
               "lo mueven casi en proporción (en el Random Forest, las columnas por pregunta y los casos por árbol; en "
               "XGBoost, los árboles y las fracciones de casos y de columnas) y deja las demás en su lado más caro, así "
               "que sigue siendo un máximo. Las permutaciones del script 23 son las candidatas de cada variable (las 30 "
               "variables y los códigos de la lista de todo el desarrollo), con y sin hospital, por 5 repeticiones y 5 "
               "vueltas, con el modelo más caro; con el elegido tardan menos, y faltan los grupos de D77.", ""]
    return lineas


def tabla_resultados(fv: list[dict], e: dict | None, modelo: str, ref: dict) -> list[str]:
    def marcas(f: dict) -> str:
        if not e:
            return ""
        partes = [x for x, si in [("mejor", e["mejor"] == f["codigo"]), ("**elegida**", e["elegida"] == f["codigo"])] if si]
        return ", ".join(partes) or ("dentro del límite" if f["codigo"] in e["dentro"] else "")

    filas = []
    if modelo == "LR":
        for f in sorted(fv, key=lambda f: f["valores"]["C"]):
            con_peso = [r["candidatas_con_peso"] for r in f["vueltas"]]
            filas.append([f["codigo"], positivo_txt(f["valores"]["C"]), num(f["AUPRC"], 4), num(f["AUPRC_promedio_vueltas"], 4),
                          num(f["EE"], 4), num(f["AUROC"], 3), num(f["pendiente"], 2),
                          f"{min(con_peso)} a {max(con_peso)}", max(r["iteraciones"] for r in f["vueltas"]),
                          num(sum(r["segundos"] for r in f["vueltas"]) / 60, 1), marcas(f)])
        enc = ["Código", "C", "AUPRC", "Promedio de las vueltas", "Error estándar", "AUROC", "Pendiente",
               "Candidatas con peso", "Pasadas (máximo)", "Minutos", ""]
    else:
        for f in sorted(fv, key=lambda f: -f["AUPRC"]):
            v = f["valores"]
            if modelo == "RF":
                perillas = [entero_txt(v["min_samples_leaf"]), f"raíz × {v['multiplicador_raiz']}",
                            "todos" if v["max_samples"] is None else positivo_txt(v["max_samples"])]
            else:
                perillas = [entero_txt(v["n_estimators"]), positivo_txt(v["learning_rate"]), v["max_depth"],
                            positivo_txt(v["min_child_weight"]), positivo_txt(v["subsample"]), positivo_txt(v["colsample_bytree"])]
            filas.append([f["codigo"], *perillas, num(f["AUPRC"], 4), num(f["AUPRC_promedio_vueltas"], 4), num(f["EE"], 4),
                          num(f["AUROC"], 3), num(f["pendiente"], 2), entero_txt(f["ceros"]),
                          num(sum(r["segundos"] for r in f["vueltas"]) / 60, 1), marcas(f)])
        perillas = (["Hoja mínima", "Columnas por pregunta", "Casos por árbol"] if modelo == "RF" else
                    ["Árboles", "Tasa", "Profundidad", "Peso mínimo", "Casos", "Columnas"])
        enc = ["Código", *perillas, "AUPRC", "Promedio de las vueltas", "Error estándar", "AUROC", "Pendiente",
               "Casos en 0", "Minutos", ""]
    lineas = [tabla_md(enc, filas), ""]
    if e:
        lineas += [f"La mejor es {e['mejor']}; su error estándar, {num(e['EE'], 4)}, y el límite, {num(e['limite'], 4)}. "
                   f"Quedan dentro {len(e['dentro'])} de {len(fv)}; se elige {e['razon']}: **{e['elegida']}**.", ""]
    return lineas


def escribir_reporte(par: dict, version: dict, git: tuple[str, str], etapa: str, combos: dict, filas: list[dict],
                     ajenas: list[str], elegidas: dict, verif_ejecucion: dict, fallo: str | None, duracion: float,
                     s17) -> None:
    lineas = ["# Ajuste de los hiperparámetros con validación cruzada (script 20)", "",
              f"Última ejecución: etapa `{etapa}`, el {datetime.now().strftime('%Y-%m-%d %H:%M')}, en {num(duracion / 60, 1)} minutos. "
              f"Commit del código: `{git[0]}` (cambios sin confirmar en los scripts o las reglas de la 3.2 o la 3.3: {git[1]}). "
              f"Tablas para los modelos: versión {version['version']} del {version['fecha']}. "
              f"Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, scipy {scipy.__version__}, "
              f"scikit-learn {sklearn.__version__}, XGBoost {xgboost.__version__}. Semilla {par['semilla']}; hasta "
              f"{par['procesadores']} procesadores. Lista {par['lista_ajuste']} de cada vuelta, con hospital y sin ponderar (D70).",
              "", "## 1. Verificaciones", ""]
    textos = {**s17.TEXTOS_VUELTA, **s17.TEXTOS_COMBINACION, **TEXTOS}
    guardadas_ok = {k: all(f["verificaciones"].get(k, True) for f in filas) for k in textos}
    for k, texto in textos.items():
        ok = verif_ejecucion.get(k, True) and guardadas_ok[k]
        lineas.append(f"- {'✓' if ok else '✗ FALLÓ:'} {texto}")
    lineas += ["", f"Combinaciones guardadas: {len(filas)} de {sum(len(c) for c in combos.values()) * len(par['variables'])}. "
               "Una combinación se guarda solo si pasa todas las verificaciones; las de las matrices se hacen en cada "
               "vuelta de cada variable."]
    if fallo:
        lineas += ["", f"**Esta ejecución se detuvo:** {fallo}"]
    if ajenas:
        lineas += ["", f"Tablas de la carpeta del ajuste que no corresponden a las combinaciones de los parámetros actuales "
                   f"(no se usan): {', '.join(ajenas)}."]
    lineas += [""] + seccion_tiempos(combos, par)
    lineas += ["## 3. Las combinaciones", "",
               f"Salen solo de `reglas/parametros.csv` y se guardan en `reportes/{CSV_COMBINACIONES.name}` antes de entrenar. "
               f"El LASSO prueba {len(combos['LR'])} valores de C (D71): "
               + ", ".join(positivo_txt(c["valores"]["C"]) for c in combos["LR"]) + ". "
               f"El Random Forest sortea {len(combos['RF'])} combinaciones con el generador [{par['semilla']}, {GENERADOR['RF']}] "
               f"(D72) y XGBoost {len(combos['XGB'])} con el [{par['semilla']}, {GENERADOR['XGB']}] (D73); una combinación "
               f"repetida se sortea de nuevo, y los valores reales quedan con {CIFRAS} cifras significativas.", ""]
    lineas += [tabla_md(["Código", "Valores"], [[c["codigo"], mostrar_valores(c)] for m in ("RF", "XGB") for c in combos[m]]), ""]
    lineas += ["## 4. Resultados por variable", "",
               "AUPRC: la precisión promedio de las predicciones fuera de pliegue juntas (D63), la que decide (D70). Al lado, "
               "el promedio de la AUPRC de las cinco vueltas y su error estándar (la desviación típica de las cinco "
               "dividida por la raíz de 5), que fija el límite (D71). Pendiente: la de calibración, con la regla de los 0 "
               "de D67. Un LASSO sin ninguna candidata con peso predice en cada vuelta una sola probabilidad, la tasa de "
               "reingreso de las otras cuatro: su pendiente no tiene sentido (suele salir negativa, porque una vuelta con "
               "más reingresos deja menos en las otras) y, si el cálculo no llega a la solución, queda «—».", ""]
    ref = metricas_32()
    for v in par["variables"]:
        fv_v = [f for f in filas if f["variable"] == v]
        if not fv_v:
            continue
        lineas += [f"### {v}", ""]
        for m in ORDEN_MODELOS:
            fv = [f for f in fv_v if f["modelo"] == m]
            if not fv:
                continue
            lineas += [f"**{NOMBRE_MODELO[m]}** ({len(fv)} de {len(combos[m])} combinaciones). En la 3.2: AUPRC "
                       f"{num(ref.get((v, m, 'AUPRC')), 4)} y pendiente {num(ref.get((v, m, 'pendiente')), 2)}.", ""]
            lineas += tabla_resultados(fv, elegidas.get((v, m)), m, ref)
    lineas += ["## 5. Las elegidas", "",
               f"Entran las combinaciones cuya AUPRC no baja de la mejor menos "
               + ("un error estándar" if par["errores_estandar"] == 1 else f"{positivo_txt(par['errores_estandar'])} errores estándar")
               + " de la mejor. Entre ellas, el LASSO elige el C más chico (D71), y el Random Forest y XGBoost, la de "
               "pendiente más cercana a 1 (D72 y D73). Estos valores se revisan y, con el visto bueno de la persona a cargo, "
               "se escriben en `reglas/parametros.csv` (la pausa de D80).", ""]
    por_codigo = {(f["variable"], f["codigo"]): f for f in filas}
    filas_e = []
    for (v, m), e in elegidas.items():
        f = por_codigo[(v, e["elegida"])]
        filas_e.append([v, NOMBRE_MODELO[m], e["elegida"], mostrar_valores(f), num(f["AUPRC"], 4), num(f["EE"], 4),
                        num(f["AUROC"], 3), num(f["pendiente"], 2), entero_txt(f["ceros"]),
                        num(ref.get((v, m, "AUPRC")), 4), num(ref.get((v, m, "pendiente")), 2)])
    lineas += [tabla_md(["Variable", "Modelo", "Código", "Valores", "AUPRC", "Error estándar", "AUROC", "Pendiente",
                         "Casos en 0", "AUPRC en la 3.2", "Pendiente en la 3.2"], filas_e) if filas_e
               else "Todavía ninguna: falta terminar alguna variable.", ""]
    lineas += ["## 6. Lo que falta", ""]
    faltan = []
    for m in ORDEN_MODELOS:
        for v in par["variables"]:
            n = sum(1 for f in filas if f["variable"] == v and f["modelo"] == m)
            if n < len(combos[m]):
                faltan.append([NOMBRE_MODELO[m], v, f"{n} de {len(combos[m])}"])
    lineas += [tabla_md(["Modelo", "Variable", "Guardadas"], faltan) if faltan else "Nada: están las "
               f"{len(filas)} combinaciones.", ""]
    lineas += ["## 7. Valores fijos de cada modelo", "",
               "Los de la 3.2 (D62 y H36, sin ponderar), escritos en los parámetros de la 3.2; el resto, los de la biblioteca. "
               "Las perillas del ajuste cambian en cada combinación.", ""]
    for m in ORDEN_MODELOS:
        c = combos[m][0]
        ajustadas = set(c["valores"]) | ({"max_features"} if m == "RF" else set())
        valores = {k: x for k, x in crear_modelo(s17, c, par, 500).get_params().items()
                   if x is not None and k not in ajustadas and k != "multiplicador_raiz"}
        lineas.append(f"- **{NOMBRE_MODELO[m]}:** " + ", ".join(f"`{k}` = {x}" for k, x in sorted(valores.items())))
    escribir_texto(REPORTE, "\n".join(lineas) + "\n")


def rehacer_salidas(par, version, git, etapa, combos, verif_ejecucion, fallo, inicio, s17) -> dict:
    filas, ajenas = leer_guardadas(par, combos, version)
    elegidas = elecciones(filas, combos, par)
    escribir_ajuste_y_registro(filas, elegidas, par)
    escribir_reporte(par, version, git, etapa, combos, filas, ajenas, elegidas, verif_ejecucion, fallo,
                     time.time() - inicio, s17)
    return elegidas


# ------------------------------------------------------------------ 8. prueba de tiempos
def permutar_bloque(X_val: sp.csr_matrix, j0: int, j1: int, rng: np.random.Generator) -> sp.csr_matrix:
    """Desordena entre los casos las columnas j0 a j1 − 1, juntas (D76); las demás quedan igual."""
    orden = rng.permutation(X_val.shape[0])
    return sp.hstack([X_val[:, :j0], X_val[:, j0:j1][orden], X_val[:, j1:]], format="csr")


def etapa_tiempos(datos, col, par, s17, modelos, git, version) -> dict:
    verif = {}
    # D76 y D78: las candidatas de cada variable (las 30 y los códigos de la lista de todo el desarrollo), con y sin
    # hospital (sin él, una menos), desordenadas 5 veces en cada vuelta
    con = sum(len(col["predictoras"]) + len(datos["lista_de"][(v, par["lista_ajuste"], 0)]) for v in par["variables"])
    permutaciones = (2 * con - len(par["variables"])) * 5 * par["pliegues"]
    nuevas = []
    for m in modelos:
        cara = mas_cara(m, par)
        for i, v in enumerate(par["variables_tiempos"]):
            print(f"[{m}] {v}, vuelta 1, la combinación más cara ({mostrar_valores(cara)})", flush=True)
            vd = s17.preparar_variable(datos, v)
            vueltas, vv = preparar_vueltas(vd, datos, col, par, s17, m == "LR", [1])
            _, filas, vc, modelos_v = entrenar(cara, vd, vueltas, par, s17)
            vc.pop("una_por_caso"), vc.pop("probabilidades")  # solo se predijo un pliegue
            for k, ok in {**vv, **vc}.items():
                verif[k] = verif.get(k, True) and ok
            r = filas[0]
            perm_seg, perm_cols = "", ""
            if i == 0:  # lo que tarda una permutación: el hospital, la variable con más columnas (D76)
                vt = vueltas[0]
                j = np.flatnonzero(vt["candidata"] == par["col_hospital"])
                inicio = time.perf_counter()
                Xp = permutar_bloque(vt["X_val"], int(j.min()), int(j.max()) + 1, np.random.default_rng(par["semilla"]))
                modelos_v[0].predict_proba(Xp)
                perm_seg, perm_cols = dec_csv(time.perf_counter() - inicio), str(len(j))
            nuevas.append({"fecha": datetime.now().strftime("%Y-%m-%d %H:%M"), "modelo": m, "valores": mostrar_valores(cara),
                           "variable": v, "pliegue": 1, "casos_entrenamiento": r["casos_entrenamiento"],
                           "reingresos_entrenamiento": r["reingresos_entrenamiento"],
                           "casos_validacion": r["casos_validacion"], "columnas": r["columnas"], "codigos": r["codigos"],
                           "segundos": dec_csv(r["segundos"]), "memoria_gb": dec_csv(r["memoria_gb"]),
                           "procesadores": 1 if m == "LR" else par["procesadores"],  # el LASSO (liblinear) usa uno
                           "iteraciones": r["iteraciones"] if r["iteraciones"] is not None else "",
                           "llego_a_la_solucion": r["llego_a_la_solucion"] or "", "columnas_permutadas": perm_cols,
                           "segundos_permutacion": perm_seg, "permutaciones_script_23": permutaciones if i == 0 else "",
                           "commit": git[0], "cambios_sin_confirmar": git[1], "version_tablas": version["version"]})
            del vueltas, modelos_v
    if all(verif.values()):
        anteriores = (pd.read_csv(CSV_TIEMPOS, sep=";", dtype=str, encoding="utf-8-sig", keep_default_na=False)
                      .to_dict("records") if CSV_TIEMPOS.exists() else [])
        escribir_csv(CSV_TIEMPOS, CAMPOS_TIEMPOS, anteriores + nuevas)
    return verif


def dec_csv(x) -> str:
    return "" if x is None or not np.isfinite(x) else f"{x:.1f}".replace(".", ",")


# ------------------------------------------------------------------ principal
def leer_argumentos(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Ajusta los hiperparámetros de la actividad 3.3 (D69 a D73 y D80).")
    p.add_argument("--etapa", required=True, choices=ETAPAS, help="tiempos, ajuste o reporte")
    p.add_argument("--modelos", help="Solo estos modelos, en este orden, separados por coma (por ejemplo, XGB,RF)")
    p.add_argument("--variables", help="Solo estas variables, separadas por coma")
    return p.parse_args(argv)


def main(argv=None) -> None:
    args = leer_argumentos(argv)
    inicio = time.time()
    s17, s18 = cargar_scripts()
    par = cargar_parametros(s17, s18)
    col = s17.cargar_predictoras(par)
    modelos = args.modelos.split(",") if args.modelos else ORDEN_MODELOS
    variables = args.variables.split(",") if args.variables else par["variables"]
    if set(modelos) - set(ORDEN_MODELOS) or set(variables) - set(par["variables"]):
        raise SystemExit(f"Modelos posibles: {', '.join(ORDEN_MODELOS)}; variables: {', '.join(par['variables'])}.")
    combos = todas_las_combinaciones(par)
    verif_ejecucion = {"combinaciones": verificar_combinaciones(combos, par)}
    escribir_combinaciones(combos)
    print(f"Etapa {args.etapa}. Combinaciones: {len(combos['LR'])} del LASSO, {len(combos['RF'])} del Random Forest y "
          f"{len(combos['XGB'])} de XGBoost. Comprobando la versión de las tablas...", flush=True)
    version = s17.comprobar_version()
    git = estado_git()
    huellas = {"20": s17.sha256(Path(__file__)), "17": s17.sha256(SCRIPT_17)}

    def salir(fallo: str) -> SystemExit:
        """Deja el reporte con lo que falló y devuelve la salida con error."""
        rehacer_salidas(par, version, git, args.etapa, combos, verif_ejecucion, fallo, inicio, s17)
        return SystemExit(f"{fallo} Revise {REPORTE}.")

    if not verif_ejecucion["combinaciones"]:
        raise salir("Las combinaciones no cumplen sus reglas.")
    if args.etapa == "reporte":
        rehacer_salidas(par, version, git, args.etapa, combos, verif_ejecucion, None, inicio, s17)
        print(f"Listo. Reporte: {REPORTE}", flush=True)
        return

    datos = s17.cargar_datos(par, col)
    print(f"Tablas leídas: {s17.fmt(len(datos['casos']))} casos y {s17.fmt(datos['pares'])} pares caso–código "
          f"({time.time() - inicio:.0f} s).", flush=True)
    if args.etapa == "tiempos":
        verif_ejecucion.update(etapa_tiempos(datos, col, par, s17, modelos, git, version))
        if not all(verif_ejecucion.values()):
            raise salir("Falló una verificación en la prueba de tiempos: no se anotó.")
        rehacer_salidas(par, version, git, args.etapa, combos, verif_ejecucion, None, inicio, s17)
        print(f"Listo en {(time.time() - inicio) / 60:.1f} minutos. Reporte: {REPORTE}", flush=True)
        return

    total = sum(len(combos[m]) for m in modelos) * len(variables)
    i = 0
    for m in modelos:
        for v in variables:
            pendientes = []
            for c in combos[m]:
                i += 1
                ruta = par["carpeta_ajuste"] / nombre_archivo(v, c)
                estado = estado_archivo(ruta, v, c, par, version)
                if estado == "distinta":
                    raise salir(f"{ruta} se hizo con otros valores, otra lista, otra semilla, otra versión de las "
                                "tablas u otro número de procesadores (H47): muévala fuera de la carpeta antes de "
                                "seguir.")
                if estado == "falta":
                    pendientes.append((i, c))
            if not pendientes:
                print(f"{v}, {NOMBRE_MODELO[m]}: las {len(combos[m])} combinaciones ya están guardadas.", flush=True)
                continue
            print(f"{v}, {NOMBRE_MODELO[m]}: armando las matrices de las {par['pliegues']} vueltas...", flush=True)
            vd = s17.preparar_variable(datos, v)
            y = vd["y"].astype(np.float64)
            vueltas, vv = preparar_vueltas(vd, datos, col, par, s17, m == "LR", list(range(1, par["pliegues"] + 1)))
            for k, ok in vv.items():
                verif_ejecucion[k] = verif_ejecucion.get(k, True) and ok
            if not all(vv.values()):
                raise salir(f"Falló una verificación de las matrices de {v} ({NOMBRE_MODELO[m]}): no se entrenó.")
            for j, c in pendientes:
                print(f"[{j}/{total}] {v}__{c['codigo']}: {mostrar_valores(c)}", flush=True)
                prob, filas, vc, _ = entrenar(c, vd, vueltas, par, s17)
                medidas = medir(y, prob, vd["pliegue"], par, s18) if vc["probabilidades"] else {}
                vc["sklearn"] = bool(medidas) and coincide_sklearn(y, prob, medidas)
                for k, ok in vc.items():
                    verif_ejecucion[k] = verif_ejecucion.get(k, True) and ok
                if not all(vc.values()):
                    raise salir(f"Falló una verificación en {v}__{c['codigo']}: no se guardó.")
                for r, a, b in zip(filas, medidas["AUPRC_vueltas"], medidas["AUROC_vueltas"]):
                    r.update(AUPRC=a, AUROC=b)
                guardar(c, vd, prob, filas, medidas, {**vv, **vc}, par, git, version, huellas)
                print(f"    AUPRC {medidas['AUPRC']:.4f} (vueltas {min(medidas['AUPRC_vueltas']):.4f} a "
                      f"{max(medidas['AUPRC_vueltas']):.4f}; error estándar {medidas['EE']:.4f}), AUROC {medidas['AUROC']:.3f}, "
                      f"pendiente {medidas['pendiente']:.2f}, {medidas['ceros']} casos en 0", flush=True)
            del vueltas
            # los reportes se rehacen al terminar cada variable, con lo que haya guardado hasta ahora (también la otra sesión)
            e = rehacer_salidas(par, version, git, args.etapa, combos, verif_ejecucion, None, inicio, s17).get((v, m))
            if e:
                print(f"{v}, {NOMBRE_MODELO[m]}: la mejor es {e['mejor']}; se elige {e['elegida']}.", flush=True)
    rehacer_salidas(par, version, git, args.etapa, combos, verif_ejecucion, None, inicio, s17)
    print(f"Listo en {(time.time() - inicio) / 60:.1f} minutos. Reporte: {REPORTE}", flush=True)


if __name__ == "__main__":
    main()
