"""Revisión de los bordes de los rangos de búsqueda (actividad 3.3, script 26).

Responde a la observación 5 de la revisión del profesor guía del 19 de diciembre de 2026 (D90 y D92): si el valor elegido de
un hiperparámetro quedó en un extremo del rango que se probó, hay que mirar más allá. Prueba esas combinaciones nuevas con el
mismo protocolo (los mismos cinco pliegues por paciente de la 3.2, D52, con el hospital y sin ponderar) y las compara con la
elegida, con una regla escrita antes de correr. Solo usa el conjunto de desarrollo; el conjunto de prueba no se toca.

  1. Partidas. En la lista A, las combinaciones del script 20 que fija bordes_partidas_A (D90 y D92). En los conjuntos del
     script 25, la elegida de cada conjunto y modelo y, si es otra, la mejor.
  2. Extremos. Una perilla está en un extremo si su valor cae en el último tramo de su rango (bordes_tolerancia, contado en
     la escala con que se sorteó) o, si son opciones, en la menor o la mayor.
  3. Combinaciones nuevas. Los valores más allá están en reglas/parametros.csv. Cada perilla de la partida que está en un
     extremo prueba, además de su valor, los de ese lado, y se prueban todas las mezclas; lo demás queda como en la partida.
  4. Entrenamiento, con las funciones de los scripts 17, 20, 21, 25 y 27. El Random Forest y el LASSO, una combinación tras
     otra. XGBoost, como en el 27 (D91): cada ajuste en su propio proceso y con un solo procesador, y todos los de una
     variable a la vez. Como agrega los árboles uno tras otro, las combinaciones que solo difieren en el número de árboles
     salen de un solo entrenamiento, el de más árboles, leído hasta cada número. Si la partida es una de ellas, su corte debe
     dar las predicciones que ya estaban guardadas (script 20, 25 o 27); si no, la ejecución se detiene.
  5. Regla (D90). La vara es la AUPRC de la elegida más un error estándar de la mejor combinación anterior (D82). Si ninguna
     nueva la pasa, el rango queda como está; si alguna la pasa, se lleva al profesor guía antes de cambiar nada. No se usa la
     pendiente para desempatar.
  6. Salida. Las predicciones de cada combinación nueva en su propia carpeta, fuera de Git, con sus valores, su partida, sus
     medidas y sus verificaciones en su información; y reportes/26_bordes.csv, 26_decisiones.csv, 26_rangos.csv (dónde cae
     cada elegida en su rango), 26_registro.csv y 26_bordes.md, rehechos desde las tablas guardadas.

Etapas: A (la lista A), conjuntos (las elegidas del script 25, cuando ya están todas) y reporte (solo rehace los reportes).
Una combinación ya guardada no se repite: si la ejecución se corta, el mismo comando sigue con lo que falta. Una tabla hecha
con otra combinación, otro conjunto, otra semilla, otra versión de las tablas u otro número de procesadores (H47) detiene la
ejecución. Usa los procesadores de la 3.2: no se corre a la vez que los scripts 20 a 25 ni el 27.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65 y dentro de tmux):
    python 3.3_hiperparametros_subconjunto/scripts/26_bordes.py --etapa A --modelos XGB
    python 3.3_hiperparametros_subconjunto/scripts/26_bordes.py --etapa conjuntos
"""

import argparse
import importlib.util
import itertools
import json
import math
import os
import platform
import time
from datetime import datetime
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import sklearn
import xgboost

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
SCRIPT_25 = ACTIVIDAD / "scripts" / "25_ajuste_conjuntos.py"
SCRIPT_27 = ACTIVIDAD / "scripts" / "27_xgboost_en_procesos.py"
PARAMETROS = ACTIVIDAD / "reglas" / "parametros.csv"
REPORTE = ACTIVIDAD / "reportes" / "26_bordes.md"
CSV_BORDES = ACTIVIDAD / "reportes" / "26_bordes.csv"
CSV_DECISIONES = ACTIVIDAD / "reportes" / "26_decisiones.csv"
CSV_RANGOS = ACTIVIDAD / "reportes" / "26_rangos.csv"
CSV_REGISTRO = ACTIVIDAD / "reportes" / "26_registro.csv"

ETAPAS = ["A", "conjuntos", "reporte"]
ORDEN_MODELOS = ["XGB", "RF", "LR"]  # XGBoost primero: con un procesador por ajuste (D91) tarda mucho menos que el Random Forest
NOMBRE_MODELO = {"LR": "LASSO", "RF": "Random Forest", "XGB": "XGBoost"}
COMPLETO = "A"  # el modelo completo: la lista A de cada vuelta (script 20)
TOLERANCIA_CONTROL = 1e-12
# Las perillas que se pueden ampliar: su parámetro con los valores más allá y cómo se nombra cada valor en el código
AMPLIABLES = {
    "RF": {"multiplicador_raiz": ("bordes_rf_multiplicador_raiz", "COL"), "max_samples": ("bordes_rf_max_samples", "CASOS")},
    "XGB": {"n_estimators": ("bordes_xgb_n_estimators", "ARB"), "max_depth": ("bordes_xgb_max_depth", "PROF")},
    "LR": {"C": ("bordes_lr_C", "C")},
}
NOMBRE_PERILLA = {"C": "C", "min_samples_leaf": "hoja mínima", "multiplicador_raiz": "columnas por pregunta (veces la raíz)",
                  "max_samples": "casos por árbol", "n_estimators": "árboles", "learning_rate": "tasa de aprendizaje",
                  "max_depth": "profundidad", "min_child_weight": "peso mínimo por hoja", "subsample": "fracción de casos",
                  "colsample_bytree": "fracción de columnas"}
SIN_MAS_ALLA = {("RF", "max_samples", "arriba"): "es el máximo posible",
                ("RF", "min_samples_leaf", "abajo"): "es el mínimo posible",
                ("XGB", "subsample", "arriba"): "el máximo posible es 1",
                ("XGB", "colsample_bytree", "arriba"): "el máximo posible es 1",
                ("LR", "C", "abajo"): "con menos C no entra ninguna variable"}
TEXTOS = {
    "combinaciones": "Las combinaciones anteriores son las del script 20 (D71 a D73), y las elegidas de la lista A, las marcadas en 20_ajuste.csv",
    "listas": "Las listas de referencia y los subconjuntos son los del script 25 (D53, D75 y D87)",
    "partidas": "Las partidas de la lista A son las de reglas/parametros.csv, están guardadas por el script 20 y tienen alguna perilla que se puede ampliar en un extremo de su rango (D90 y D92)",
    "nuevas": "Cada combinación nueva cambia, respecto de su partida, solo perillas que estaban en un extremo, con valores que quedan fuera del rango del script 20",
    "subconjunto": "Cada subconjunto entra con exactamente las columnas de sus candidatas, las mismas en las cinco vueltas (D79 y D80)",
    "tramos": "En el LASSO con tramos, cada numérica entra con los tramos del script 25 (D87)",
    "valores": "Cada modelo se entrenó con los valores de su combinación y los fijos de la 3.2, sin ponderar (D62 y D61), leídos de vuelta desde el modelo; en XGBoost, con todos sus árboles y con la matriz de su conjunto y su vuelta",
    "un_procesador": "Cada ajuste de XGBoost usó un solo procesador: su tiempo de procesador no pasa del de reloj (D91)",
    "control": "En XGBoost, el corte con los árboles de la partida da las predicciones que ya estaban guardadas: el script 26 arma y entrena igual que los anteriores",
    "sklearn": "La AUPRC y el AUROC de las predicciones juntas coinciden con las funciones de scikit-learn",
}


# ------------------------------------------------------------------ 1. scripts y parámetros
def cargar_modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def columnas_por_pregunta(multiplicador: float, columnas: int) -> int:
    """Las del script 20 (la parte entera de la raíz del número de columnas, por el multiplicador), también con la mitad de
    la raíz: su parte entera, y al menos una. Con un multiplicador entero da lo mismo que en el 20."""
    return max(1, min(columnas, int(multiplicador * int(math.sqrt(columnas)))))


def cargar_scripts():
    """El 25 trae al 21 (listas y subconjuntos), al 20 (combinaciones, entrenamiento, medidas y elección), al 17 (tablas,
    matrices y modelos) y al 18 (áreas y calibración): el 26 arma, entrena, mide y elige igual que ellos. El 27 reparte los
    ajustes de XGBoost en procesos, con su función en_procesos; aquí, además, cada modelo se lee en varios cortes."""
    s25 = cargar_modulo("script_25", SCRIPT_25)
    _, s21, s20, s17, s18 = s25.cargar_scripts()
    s20.columnas_por_pregunta = columnas_por_pregunta
    s27 = cargar_modulo("script_27", SCRIPT_27)
    s27.ajustar_xgb = partial(ajustar_cortes, s27.ajustar_xgb)  # la que en_procesos corre en cada proceso
    return s25, s21, s20, s17, s18, s27


def cargar_parametros(s25, s21, s20, s17, s18) -> dict:
    """Los de la 3.2, los del ajuste (20) y los de los scripts 21 y 25, más los del 26."""
    par = s25.cargar_parametros(s21, s20, s17, s18)
    filas = {f["parametro"]: f["valor"].strip() for f in s17.leer_csv(PARAMETROS)}

    def leer(nombre: str) -> str:
        if nombre not in filas:
            raise SystemExit(f"Falta el parámetro '{nombre}' en {PARAMETROS}.")
        return filas[nombre]

    def numero(texto: str, nombre: str) -> float | int:
        try:
            x = float(texto.replace(",", "."))
        except ValueError:
            raise SystemExit(f"El parámetro '{nombre}' tiene un valor que no es un número: '{texto}'.") from None
        return int(x) if x == int(x) else x

    mas_alla = {}
    for m, perillas in AMPLIABLES.items():
        for p, (nombre, _) in perillas.items():
            valores = [numero(x, nombre) for x in s17.separar(leer(nombre))]
            a, b, _ = rango(m, p, par)
            enteros = p in ("n_estimators", "max_depth")
            if (not valores or len(set(valores)) != len(valores) or any(x <= 0 or a <= x <= b for x in valores)
                    or (enteros and not all(isinstance(x, int) for x in valores))):
                raise SystemExit(f"'{nombre}' debe traer valores positivos distintos, todos fuera del rango del script 20 "
                                 f"({a} a {b})" + (", y enteros." if enteros else "."))
            mas_alla[(m, p)] = sorted(float(x) if p in ("max_samples", "C") else x for x in valores)
    if any(x > 1 for x in mas_alla[("RF", "max_samples")]):
        raise SystemExit("bordes_rf_max_samples debe traer fracciones menores que 1.")
    partidas = {}
    for trozo in s17.separar(leer("bordes_partidas_A")):
        v, _, codigos = trozo.partition(":")
        partidas[v.strip()] = [c.strip() for c in codigos.split(",") if c.strip()]
    if (not partidas or set(partidas) - set(par["variables"])
            or any(not c or len(set(c)) != len(c) for c in partidas.values())):
        raise SystemExit("bordes_partidas_A debe ser variable:código,código|variable:código…, con variables objetivo y códigos "
                         "del script 20 sin repetir.")
    tolerancia = numero(leer("bordes_tolerancia"), "bordes_tolerancia")
    if not 0 <= tolerancia < 0.5:
        raise SystemExit("bordes_tolerancia debe ir de 0 a menos de 0,5.")
    par.update(mas_alla=mas_alla, partidas_A=partidas, tolerancia=float(tolerancia),
               carpeta_bordes=RAIZ / leer("carpeta_predicciones_bordes"))
    if par["carpeta_bordes"] in {par["carpeta_ajuste"], par["carpeta_listas"], par["carpeta_pred_subconjuntos"],
                                 par["carpeta_conjuntos"]}:
        raise SystemExit("carpeta_predicciones_bordes no puede ser la carpeta de otro script.")
    return par


# ------------------------------------------------------------------ 2. rangos, extremos y combinaciones nuevas
def rango(modelo: str, perilla: str, par: dict) -> tuple[float, float, str]:
    """El menor y el mayor valor que probó el script 20 y la escala con que se sorteó. Todos los casos por árbol es 1."""
    a = par["ajuste"][modelo]
    if modelo == "LR":
        return a["C_min"], a["C_max"], "LOG"
    e = a["perillas"][perilla]
    if isinstance(e, tuple):
        return e
    valores = [1.0 if x is None else x for x in e]  # opciones
    return min(valores), max(valores), "LINEAL"


def como_numero(perilla: str, x) -> float:
    return 1.0 if perilla == "max_samples" and x is None else float(x)


def posicion(modelo: str, perilla: str, x, par: dict) -> float:
    """Dónde cae el valor en su rango, de 0 (el mínimo) a 1 (el máximo), en la escala con que se sorteó."""
    a, b, escala = rango(modelo, perilla, par)
    x = como_numero(perilla, x)
    return math.log(x / a) / math.log(b / a) if escala == "LOG" else (x - a) / (b - a)


def extremo(modelo: str, perilla: str, x, par: dict) -> str:
    q = posicion(modelo, perilla, x, par)
    return "abajo" if q <= par["tolerancia"] + 1e-12 else "arriba" if q >= 1 - par["tolerancia"] - 1e-12 else ""


def valores_mas_alla(modelo: str, perilla: str, x, par: dict) -> list:
    """Los valores que se prueban más allá del extremo en que está x (ninguno, si no está en uno o no se puede ampliar)."""
    lado = extremo(modelo, perilla, x, par)
    a, b, _ = rango(modelo, perilla, par)
    return [z for z in par["mas_alla"].get((modelo, perilla), [])
            if (lado == "abajo" and z < a) or (lado == "arriba" and z > b)]


def nombre_valor(modelo: str, perilla: str, z) -> str:
    """COL4, COL05, CASOS25, ARB3000, PROF12 o C2_15: lo que cambia respecto de la partida."""
    prefijo = AMPLIABLES[modelo][perilla][1]
    if perilla == "max_samples":
        return f"{prefijo}{round(z * 100)}"
    return prefijo + f"{z:g}".replace(".", "_" if perilla == "C" else "")


def extender(partida: dict, par: dict) -> list[dict]:
    """Las combinaciones nuevas de una partida: todas las mezclas de su valor y los de más allá, en cada perilla suya que está
    en un extremo, sin la partida misma. Cada una anota qué perillas cambia y cuáles quedaron en el valor más lejano."""
    m, v = partida["modelo"], partida["valores"]
    perillas = list(AMPLIABLES[m])
    nuevos = {p: valores_mas_alla(m, p, v[p], par) for p in perillas}
    salida = []
    for mezcla in itertools.product(*[[None] + nuevos[p] for p in perillas]):
        cambia = {p: z for p, z in zip(perillas, mezcla) if z is not None}
        if not cambia:
            continue
        lejanos = [p for p, z in cambia.items()
                   if z == (min(nuevos[p]) if extremo(m, p, v[p], par) == "abajo" else max(nuevos[p]))]
        salida.append({"modelo": m, "codigo": "_".join([partida["codigo"]] + [nombre_valor(m, p, z) for p, z in cambia.items()]),
                       "valores": {**v, **cambia}, "partida": partida["codigo"], "cambia": list(cambia), "lejanos": lejanos})
    return salida


def verificar_nuevas(casos: dict, por_codigo: dict, par: dict) -> bool:
    ok = True
    for d in casos.values():
        claves = [tuple(c["valores"].values()) for c in d["nuevas"]]
        ok = ok and len(set(claves)) == len(claves) and len({c["codigo"] for c in d["nuevas"]}) == len(claves)
        for c in d["nuevas"]:
            antes = por_codigo[c["partida"]]["valores"]
            distintas = [p for p in antes if antes[p] != c["valores"][p]]
            ok = ok and list(antes) == list(c["valores"]) and sorted(distintas) == sorted(c["cambia"]) and bool(distintas)
            for p in distintas:
                a, b, _ = rango(c["modelo"], p, par)
                z, lado = como_numero(p, c["valores"][p]), extremo(c["modelo"], p, antes[p], par)
                ok = ok and ((z < a and lado == "abajo") or (z > b and lado == "arriba"))
    return bool(ok)


def mostrar_valores(c: dict, s20) -> str:
    if c["modelo"] != "RF":
        return s20.mostrar_valores(c)
    x = c["valores"]["multiplicador_raiz"]
    texto = s20.mostrar_valores({**c, "valores": {**c["valores"], "multiplicador_raiz": 1}})
    return texto.replace("raíz × 1", "la mitad de la raíz" if x == 0.5 else "raíz × " + f"{x:g}".replace(".", ","))


# ------------------------------------------------------------------ 3. lo anterior (scripts 20 y 25) y los casos a revisar
def conjunto_completo(v: str, par: dict, datos: dict, s21) -> dict:
    """La lista A de cada vuelta, con la misma firma que usa el script 25 para el modelo completo."""
    k5 = range(1, par["pliegues"] + 1)
    por_vuelta = [datos["lista_de"][(v, par["lista_ajuste"], k)] for k in k5]
    textos = [f"{k}:" + ",".join(sorted("|".join(datos["triples"][i]) for i in tr)) for k, tr in zip(k5, por_vuelta)]
    return {"lista": par["lista_ajuste"], "sub": None, "firma": s21.firma(textos), "base": COMPLETO, "forma": "LINEAL",
            "conjunto": COMPLETO, "igual_a": None}


def leer_anteriores(ctx: dict) -> dict:
    """(variable, conjunto, modelo) → la elección anterior y las medidas de cada combinación, desde la información de las
    tablas de los scripts 20 (la lista A) y 25 (los demás conjuntos). Solo están los que tienen todas sus combinaciones."""
    par, s25, s20, combos = ctx["par"], ctx["s25"], ctx["s20"], ctx["combos"]
    salida = {}
    filas, _ = s20.leer_guardadas(par, combos, ctx["version"])
    for (v, m), e in s20.elecciones(filas, combos, par).items():
        salida[(v, COMPLETO, m)] = {"e": e, "por": {f["codigo"]: f for f in filas if (f["variable"], f["modelo"]) == (v, m)}}
    del_25 = {k: d for k, d in ctx["conjuntos"].items() if k[1] != COMPLETO}
    filas, _ = s25.leer_guardadas(par, s25.esperadas(del_25, combos), ctx["version"])
    for (v, cj, m), e in s25.elecciones(filas, del_25, combos, par, s20).items():
        salida[(v, cj, m)] = {"e": e, "por": {f["codigo"]: f for f in filas
                                              if (f["variable"], f["conjunto"], f["modelo"]) == (v, cj, m)}}
    return salida


def definir_casos(ctx: dict) -> dict:
    """(variable, conjunto, modelo) → sus partidas y sus combinaciones nuevas (puede no haber ninguna)."""
    par, por_codigo = ctx["par"], ctx["por_codigo"]
    casos = {}
    for v, codigos in par["partidas_A"].items():
        for codigo in codigos:
            if codigo not in por_codigo:
                raise SystemExit(f"bordes_partidas_A: {codigo} no es una combinación del script 20.")
            casos.setdefault((v, COMPLETO, por_codigo[codigo]["modelo"]), {"partidas": []})["partidas"].append(codigo)
    for (v, cj, m), d in ctx["anteriores"].items():
        if cj != COMPLETO:
            casos[(v, cj, m)] = {"partidas": list(dict.fromkeys([d["e"]["elegida"], d["e"]["mejor"]]))}
    for d in casos.values():
        d["nuevas"] = [c for codigo in d["partidas"] for c in extender(por_codigo[codigo], par)]
    return casos


def ordenar(casos, par: dict) -> list[tuple]:
    """La lista A primero; después, cada conjunto en el orden de conjuntos_25, por variable y modelo."""
    conjuntos = [COMPLETO] + par["conjuntos"]
    return sorted(casos, key=lambda k: (conjuntos.index(k[1]), par["variables"].index(k[0]), ORDEN_MODELOS.index(k[2])))


# ------------------------------------------------------------------ 4. entrenamiento
def por_ajuste(modelo: str, par: dict) -> int:
    """Los procesadores de cada ajuste: los de la 3.2 en el Random Forest, y uno en XGBoost (D91) y en el LASSO."""
    return par["procesadores"] if modelo == "RF" else 1


def grupos_xgb(nuevas: list[dict], por_codigo: dict) -> list[dict]:
    """Las combinaciones que solo difieren en el número de árboles se entrenan juntas: basta la de más árboles (larga). Si la
    partida es una de ellas, entra como control."""
    def resto(c: dict) -> tuple:
        return tuple(z for p, z in c["valores"].items() if p != "n_estimators")

    grupos = {}
    for c in nuevas:
        partida = por_codigo[c["partida"]]
        control = partida if resto(partida) == resto(c) else None
        grupos.setdefault((c["partida"], resto(c)), {"combos": [], "control": control})["combos"].append(c)
    for g in grupos.values():
        g["larga"] = max(g["combos"], key=lambda c: c["valores"]["n_estimators"])
        g["cortes"] = sorted({c["valores"]["n_estimators"] for c in g["combos"] + ([g["control"]] if g["control"] else [])})
    return list(grupos.values())


def ruta_anterior(v: str, cj: str, c: dict, par: dict, s25, s20) -> Path:
    return (par["carpeta_ajuste"] / s20.nombre_archivo(v, c) if cj == COMPLETO
            else par["carpeta_conjuntos"] / s25.nombre_archivo(v, cj, c["codigo"]))


def predicciones_guardadas(ruta: Path, vd: dict) -> np.ndarray:
    t = pq.read_table(ruta, columns=["ID_EGRESO", "PROBABILIDAD"])
    return pd.Series(t["PROBABILIDAD"].to_numpy(), index=t["ID_EGRESO"].to_numpy()).reindex(vd["id_egreso"]).to_numpy()


def ajustar_cortes(ajustar, clave: tuple, modelo, X_ent, y_ent, X_val, cortes: list[int]) -> dict:
    """Un ajuste del script 27 (ajustar: entrena en este proceso, con un procesador, y mide el tiempo y lo que recibió) que
    además predice el pliegue con los primeros árboles de cada corte: los primeros N árboles de un modelo son el modelo de N
    árboles."""
    r = ajustar(clave, modelo, X_ent, y_ent, X_val)
    r["p"] = {n: modelo.predict_proba(X_val, iteration_range=(0, n))[:, 1] for n in cortes}
    r["arboles"] = modelo.get_booster().num_boosted_rounds()
    return r


def armar_grupo(g: dict, vd: dict, vueltas: list[dict], resultados: dict, ctx: dict) -> dict:
    """Junta las vueltas de un entrenamiento de XGBoost. Devuelve, por código, lo mismo que entrenar del script 20: las
    probabilidades, las filas del registro y las verificaciones. Si una vuelta trae otro modelo u otra matriz, no se usa."""
    s27, larga = ctx["s27"], g["larga"]
    todas = g["combos"] + ([g["control"]] if g["control"] else [])
    n = len(vd["idx"])
    prob = {c["codigo"]: np.full(n, np.nan) for c in todas}
    asignadas = np.zeros(n, dtype=np.int64)
    filas, valores_ok, uno_ok = {c["codigo"]: [] for c in todas}, True, True
    for vt in vueltas:
        r = resultados[vt["pliegue"]]
        bien = s27.valores_y_matriz(r, larga, vt, ctx) and r["arboles"] == larga["valores"]["n_estimators"]
        valores_ok = valores_ok and bien
        uno_ok = uno_ok and s27.solo_uno(r["segundos"], r["segundos_procesador"])
        asignadas[vt["valid_idx"]] += 1
        for c in todas:
            if bien:
                prob[c["codigo"]][vt["valid_idx"]] = r["p"][c["valores"]["n_estimators"]]
            una_vez = 1 if c is larga else 0  # el entrenamiento se cuenta una sola vez, en la de más árboles
            filas[c["codigo"]].append({
                "pliegue": vt["pliegue"], "casos_entrenamiento": len(vt["y_ent"]),
                "reingresos_entrenamiento": int(vt["y_ent"].sum()), "casos_validacion": len(vt["valid_idx"]),
                "columnas": vt["columnas"], "codigos": vt["codigos"], "columnas_por_pregunta": None,
                "segundos": round(r["segundos"], 1) * una_vez, "segundos_procesador": round(r["segundos_procesador"], 1) * una_vez,
                "memoria_gb": round(r["memoria_gb"], 1), "iteraciones": None, "llego_a_la_solucion": None,
                "columnas_con_peso": None, "candidatas_con_peso": None, "avisos": " / ".join(r["avisos"])})
    una = bool((asignadas == 1).all()) and not pd.Index(vd["id_egreso"]).duplicated().any()
    return {k: (p, filas[k], {"valores": valores_ok, "un_procesador": uno_ok, "una_por_caso": una,
                              "probabilidades": bool(np.isfinite(p).all() and (p >= 0).all() and (p <= 1).all())})
            for k, p in prob.items()}


# ------------------------------------------------------------------ 5. guardar y leer
def nombre_archivo(variable: str, conjunto: str, codigo: str) -> str:
    return f"{variable}__{conjunto}__{codigo}.parquet"


def estado(ruta: Path, v: str, cj: str, c: dict, cjd: dict, ctx: dict) -> str:
    if not ruta.exists():
        return "falta"
    meta, par = ctx["s20"].leer_meta(ruta), ctx["par"]
    igual = (meta.get("etapa") == "bordes" and meta.get("variable") == v and meta.get("conjunto") == cj
             and meta.get("modelo") == c["modelo"] and meta.get("codigo") == c["codigo"] and meta.get("partida") == c["partida"]
             and json.loads(meta.get("valores", "null")) == c["valores"] and meta.get("firma") == cjd["firma"]
             and meta.get("semilla") == str(par["semilla"]) and meta.get("version_tablas") == ctx["version"]["version"]
             and meta.get("procesadores") == str(par["procesadores"])  # H47
             and meta.get("procesadores_por_ajuste") == str(por_ajuste(c["modelo"], par)))
    return "guardada" if igual else "distinta"


def guardar(v: str, cj: str, cjd: dict, c: dict, vd: dict, prob, filas, medidas, verif, entrenada_con: str, control, ctx) -> None:
    """Escribe con otro nombre y renombra al final: si se corta, no queda una tabla a medias."""
    par, git, h = ctx["par"], ctx["git"], ctx["huellas"]
    par["carpeta_bordes"].mkdir(parents=True, exist_ok=True)
    ruta = par["carpeta_bordes"] / nombre_archivo(v, cj, c["codigo"])
    tabla = pa.table({"ID_EGRESO": vd["id_egreso"], "PLIEGUE": vd["pliegue"].astype(np.int8), "PROBABILIDAD": prob})
    meta = {"etapa": "bordes", "variable": v, "conjunto": cj, "base": cjd["base"], "forma": cjd["forma"],
            "modelo": c["modelo"], "codigo": c["codigo"], "partida": c["partida"], "valores": json.dumps(c["valores"]),
            "firma": cjd["firma"], "entrenada_con": entrenada_con, "control": "" if control is None else repr(control),
            "hospital": "CON", "ponderacion": "NO", "semilla": str(par["semilla"]), "procesadores": str(par["procesadores"]),
            "procesadores_por_ajuste": str(por_ajuste(c["modelo"], par)),
            "version_tablas": ctx["version"]["version"], "commit": git[0], "cambios_sin_confirmar": git[1],
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"), "script_27": h["27"], "script_26": h["26"], "script_25": h["25"],
            "script_21": h["21"], "script_20": h["20"], "script_17": h["17"], "numpy": np.__version__,
            "scikit_learn": sklearn.__version__, "xgboost": xgboost.__version__, "medidas": json.dumps(medidas),
            "vueltas": json.dumps(filas, ensure_ascii=False), "verificaciones": json.dumps(verif)}
    temporal = ruta.with_name(ruta.name + f".{os.getpid()}.tmp")
    pq.write_table(tabla.replace_schema_metadata(meta), temporal)
    os.replace(temporal, ruta)


def leer_guardadas(ctx: dict) -> tuple[list[dict], list[str]]:
    par, conjuntos = ctx["par"], ctx["conjuntos"]
    esperado = {(v, cj, c["codigo"]): c for (v, cj, _), d in ctx["casos"].items() for c in d["nuevas"]}
    filas, ajenas = [], []
    carpeta = par["carpeta_bordes"]
    for ruta in sorted(carpeta.glob("*.parquet")) if carpeta.exists() else []:
        clave = tuple(ruta.stem.split("__"))
        c = esperado.get(clave)
        if c is None or estado(ruta, clave[0], clave[1], c, conjuntos[clave[:2]], ctx) != "guardada":
            ajenas.append(ruta.name)
            continue
        meta = ctx["s20"].leer_meta(ruta)
        filas.append({"variable": clave[0], "conjunto": clave[1], **c, "entrenada_con": meta["entrenada_con"],
                      "control": meta["control"], **json.loads(meta["medidas"]), "vueltas": json.loads(meta["vueltas"]),
                      "verificaciones": json.loads(meta["verificaciones"]), "fecha": meta["fecha"], "commit": meta["commit"]})
    return filas, ajenas


# ------------------------------------------------------------------ 6. la regla de D90
def decidir(caso: dict, anterior: dict, filas: list[dict], n_ee: float) -> dict:
    """filas: las nuevas guardadas de ese conjunto y modelo. La vara es la AUPRC de la elegida más n_ee errores estándar de la
    mejor combinación anterior; decide la mejor AUPRC nueva, cuando ya están todas."""
    e, por = anterior["e"], anterior["por"]
    elegida, mejor = por[e["elegida"]], por[e["mejor"]]
    d = {"elegida": e["elegida"], "AUPRC_elegida": elegida["AUPRC"], "mejor_anterior": e["mejor"],
         "AUPRC_mejor_anterior": mejor["AUPRC"], "EE_mejor_anterior": mejor["EE"],
         "vara": elegida["AUPRC"] + n_ee * mejor["EE"], "nuevas": len(caso["nuevas"]), "guardadas": len(filas),
         "nueva": None, "pasa": None}
    if not caso["nuevas"]:
        return {**d, "decision": "Ninguna perilla que ampliar"}
    if len(filas) < len(caso["nuevas"]):
        return {**d, "decision": f"Faltan {len(caso['nuevas']) - len(filas)} combinaciones"}
    nueva = max(filas, key=lambda f: f["AUPRC"])
    pasa = nueva["AUPRC"] > d["vara"]
    d.update(nueva=nueva, pasa=pasa, cambio=nueva["AUPRC"] / elegida["AUPRC"] - 1,
             en_ee=(nueva["AUPRC"] - elegida["AUPRC"]) / mejor["EE"], cambio_mejor=nueva["AUPRC"] / mejor["AUPRC"] - 1,
             gana=sum(x > y for x, y in zip(nueva["AUPRC_vueltas"], elegida["AUPRC_vueltas"])))
    return {**d, "decision": "Pasa la vara: al profesor guía antes de cambiar nada" if pasa
            else "No pasa la vara: el rango queda como está"}


# ------------------------------------------------------------------ 7. reportes
def escribir_csvs(ctx: dict, filas: list[dict], decisiones: dict) -> None:
    par, s20, casos = ctx["par"], ctx["s20"], ctx["casos"]
    vc = s20.valor_csv
    perillas = ["C"] + [p for m in ("RF", "XGB") for p, _, _ in s20.PERILLAS[m]]
    claves = ordenar(casos, par)
    lugar = {(k[0], k[1], c["codigo"]): (i, j) for i, k in enumerate(claves) for j, c in enumerate(casos[k]["nuevas"])}
    medidas_1 = ["casos", "reingresos", "prevalencia", "AUPRC", "AUPRC_promedio_vueltas", "EE"]
    medidas_2 = ["AUROC", "Brier", "intercepto", "pendiente", "ceros", "reingresos_ceros", "unos"]
    por_vuelta = [f"AUPRC_vuelta_{i}" for i in range(1, par["pliegues"] + 1)]
    del_registro = ["pliegue", "casos_entrenamiento", "reingresos_entrenamiento", "casos_validacion", "columnas", "codigos",
                    "columnas_por_pregunta", "segundos", "segundos_procesador", "memoria_gb", "iteraciones",
                    "llego_a_la_solucion", "columnas_con_peso", "candidatas_con_peso"]
    salida, registro = [], []
    for f in sorted(filas, key=lambda f: lugar[(f["variable"], f["conjunto"], f["codigo"])]):
        d = decisiones[(f["variable"], f["conjunto"], f["modelo"])]
        base = {k: f[k] for k in ("variable", "conjunto", "modelo", "codigo")}
        salida.append({**base, "partida": f["partida"], "cambia": "|".join(f["cambia"]),
                       **{p: s20.valor_perilla(p, f["valores"][p]) if p in f["valores"] else "" for p in perillas},
                       **{x: vc(f[x]) for x in medidas_1 + medidas_2}, **{n: vc(x) for n, x in zip(por_vuelta, f["AUPRC_vueltas"])},
                       "cambio_frente_a_la_elegida": vc(f["AUPRC"] / d["AUPRC_elegida"] - 1),
                       "en_errores_estandar": vc((f["AUPRC"] - d["AUPRC_elegida"]) / d["EE_mejor_anterior"]),
                       "PASA_LA_VARA": vc(f["AUPRC"] > d["vara"]), "entrenada_con": f["entrenada_con"],
                       "control": f"{float(f['control']):.1e}".replace(".", ",") if f["control"] else "",
                       "minutos": vc(sum(r["segundos"] for r in f["vueltas"]) / 60)})
        for r, prc, roc in zip(f["vueltas"], f["AUPRC_vueltas"], f["AUROC_vueltas"]):
            registro.append({**base, **{x: vc(r.get(x)) for x in del_registro}, "AUPRC": vc(prc), "AUROC": vc(roc),
                             "fecha": f["fecha"], "commit": f["commit"], "avisos": r["avisos"]})
    clave_4 = ["variable", "conjunto", "modelo", "codigo"]
    s20.escribir_csv(CSV_BORDES, clave_4 + ["partida", "cambia"] + perillas + medidas_1 + por_vuelta + medidas_2
                     + ["cambio_frente_a_la_elegida", "en_errores_estandar", "PASA_LA_VARA", "entrenada_con", "control", "minutos"],
                     salida)
    s20.escribir_csv(CSV_REGISTRO, clave_4 + del_registro + ["AUPRC", "AUROC", "fecha", "commit", "avisos"], registro)
    campos = ["variable", "conjunto", "modelo", "partidas", "nuevas", "guardadas", "elegida", "AUPRC_elegida", "mejor_anterior",
              "AUPRC_mejor_anterior", "EE_mejor_anterior", "vara", "mejor_nueva", "AUPRC_mejor_nueva", "EE_mejor_nueva",
              "cambio_frente_a_la_elegida", "en_errores_estandar", "cambio_frente_a_la_mejor", "vueltas_en_que_gana",
              "pendiente_mejor_nueva", "ceros_mejor_nueva", "SIGUE_EN_EL_BORDE", "PASA_LA_VARA", "decision"]
    salida = []
    for k in claves:
        d, n = decisiones[k], decisiones[k]["nueva"]
        f = {"variable": k[0], "conjunto": k[1], "modelo": k[2], "partidas": "|".join(casos[k]["partidas"]),
             **{x: vc(d[x]) for x in ["nuevas", "guardadas", "elegida", "AUPRC_elegida", "mejor_anterior", "AUPRC_mejor_anterior",
                                      "EE_mejor_anterior", "vara", "decision"]}}
        if n:
            f.update(mejor_nueva=n["codigo"], AUPRC_mejor_nueva=vc(n["AUPRC"]), EE_mejor_nueva=vc(n["EE"]),
                     cambio_frente_a_la_elegida=vc(d["cambio"]), en_errores_estandar=vc(d["en_ee"]),
                     cambio_frente_a_la_mejor=vc(d["cambio_mejor"]), vueltas_en_que_gana=vc(d["gana"]),
                     pendiente_mejor_nueva=vc(n["pendiente"]), ceros_mejor_nueva=vc(n["ceros"]),
                     SIGUE_EN_EL_BORDE=vc(bool(n["lejanos"])), PASA_LA_VARA=vc(d["pasa"]))
        salida.append({x: f.get(x, "") for x in campos})
    s20.escribir_csv(CSV_DECISIONES, campos, salida)
    s20.escribir_csv(CSV_RANGOS, ["variable", "conjunto", "modelo", "elegida", "perilla", "valor", "minimo", "maximo", "escala",
                                  "posicion", "extremo", "mas_alla"], rangos_de_las_elegidas(ctx))


def rangos_de_las_elegidas(ctx: dict) -> list[dict]:
    """Dónde cae cada elegida (de la lista A y de cada conjunto) en el rango de cada perilla, y qué se prueba más allá."""
    par, s20 = ctx["par"], ctx["s20"]
    salida = []
    for clave in ordenar(ctx["anteriores"], par):
        m = clave[2]
        c = ctx["por_codigo"][ctx["anteriores"][clave]["e"]["elegida"]]
        for p, x in c["valores"].items():
            a, b, escala = rango(m, p, par)
            lado, mas = extremo(m, p, x, par), valores_mas_alla(m, p, x, par)
            salida.append({"variable": clave[0], "conjunto": clave[1], "modelo": m, "elegida": c["codigo"], "perilla": p,
                           "valor": s20.valor_perilla(p, x), "minimo": s20.valor_perilla(p, a),
                           "maximo": "TODOS" if p == "max_samples" and b == 1 else s20.valor_perilla(p, b), "escala": escala,
                           "posicion": s20.num(posicion(m, p, x, par), 4), "extremo": lado,
                           "mas_alla": "|".join(s20.valor_perilla(p, z) for z in mas) if mas
                           else (SIN_MAS_ALLA.get((m, p, lado), "no se amplía (D92)") if lado else "")})
    return salida


def escribir_reporte(ctx: dict, filas: list[dict], ajenas: list[str], decisiones: dict, verif: dict, fallo: str | None,
                     duracion: float, etapa: str) -> None:
    par, s20, s17, casos = ctx["par"], ctx["s20"], ctx["s17"], ctx["casos"]
    num, tabla, entero = s20.num, s20.tabla_md, s20.entero_txt
    git, version, claves = ctx["git"], ctx["version"], ordenar(casos, par)

    def pct(x: float) -> str:
        return num(x * 100, 2, True) + " %"

    def de_quien(k: tuple) -> list[str]:
        return [f"`{k[0]}`", "lista A" if k[1] == COMPLETO else k[1], NOMBRE_MODELO[k[2]]]

    lin = ["# Revisión de los bordes de los rangos de búsqueda (script 26)", "",
           f"Última ejecución: etapa `{etapa}`, el {datetime.now():%Y-%m-%d %H:%M}, en {num(duracion / 60, 1)} minutos. Commit "
           f"del código: `{git[0]}` (cambios sin confirmar en los scripts o las reglas de la 3.2 o la 3.3: {git[1]}). Tablas "
           f"para los modelos: versión {version['version']} del {version['fecha']}. Python {platform.python_version()}, numpy "
           f"{np.__version__}, scikit-learn {sklearn.__version__}, XGBoost {xgboost.__version__}. Semilla {par['semilla']}. Cada "
           f"ajuste usa {par['procesadores']} procesadores en el Random Forest y uno en XGBoost (D91) y en el LASSO. Con hospital y "
           "sin ponderar, en los cinco pliegues por paciente (D52).", "",
           "Responde a la observación 5 de la revisión del profesor guía del 19 de diciembre de 2026 (D90 y D92): si el valor "
           "elegido de un hiperparámetro quedó en un extremo del rango que se probó, se prueba más allá con el mismo protocolo. "
           "Ninguna cifra sale del conjunto de prueba. LASSO es la regresión logística con penalización L1.", ""]
    if fallo:
        lin += [f"**Esta ejecución se detuvo:** {fallo}", ""]
    agregadas = dict(verif)
    for f in filas:
        for k, ok in f["verificaciones"].items():
            agregadas[k] = agregadas.get(k, True) and ok
    textos = {**s17.TEXTOS_VUELTA, **s17.TEXTOS_COMBINACION, **TEXTOS}
    total = sum(len(d["nuevas"]) for d in casos.values())
    lin += ["## 1. Verificaciones", ""]
    lin += [f"- {'✓' if ok else '✗ FALLÓ:'} {textos.get(k, k)}" for k, ok in agregadas.items()]
    lin += ["", f"Combinaciones nuevas guardadas: {len(filas)} de {total}. Una combinación se guarda solo si pasa todas las "
            "verificaciones de su vuelta y de sus predicciones."]
    if ajenas:
        lin += ["", f"Tablas de la carpeta que no corresponden a lo que se espera ahora (no se usan): {', '.join(ajenas[:20])}"
                + (" …" if len(ajenas) > 20 else "") + "."]

    n_ee = par["errores_estandar"]
    lin += ["", "## 2. La regla y el resultado", "",
            f"La **vara** es la AUPRC de la elegida más {num(n_ee, 0) if n_ee == int(n_ee) else num(n_ee, 2)} error estándar de la "
            "mejor combinación anterior de esa variable y modelo (D82 y D90). Si ninguna combinación nueva la pasa, el rango queda "
            "como está; si alguna la pasa, se lleva al profesor guía antes de cambiar nada, porque cambiar una elegida obliga a "
            "rehacer los scripts 21 a 25. La pendiente no desempata aquí. Las cifras salen de los mismos pliegues con que se "
            "elige: son algo optimistas (D70).", ""]
    filas_d = []
    for k in claves:
        d, n = decisiones[k], decisiones[k]["nueva"]
        filas_d.append(de_quien(k) + [f"{d['elegida']}: {num(d['AUPRC_elegida'], 4)}", num(d["vara"], 4),
                                      f"{d['guardadas']} de {d['nuevas']}", f"{n['codigo']}: {num(n['AUPRC'], 4)}" if n else "—",
                                      f"{pct(d['cambio'])} ({num(d['en_ee'], 2, True)})" if n else "—", d["decision"]])
    lin += [tabla(["Variable", "Conjunto", "Modelo", "Elegida", "Vara", "Nuevas", "La mejor nueva",
                   "Cambio de la AUPRC (en errores estándar)", "Resultado"], filas_d), ""]
    pasan = [k for k in claves if decisiones[k]["pasa"]]
    faltan = [k for k in claves if decisiones[k]["nuevas"] and decisiones[k]["pasa"] is None]
    if pasan:
        lin += ["**Pasan la vara:** " + "; ".join(", ".join(de_quien(k)) + f" ({decisiones[k]['nueva']['codigo']})" for k in pasan)
                + ". Se lleva al profesor guía antes de cambiar nada (D90).", ""]
    elif not faltan:
        lin += ["Ninguna combinación nueva pasa la vara: los rangos de D71 a D73 quedan como están (D90).", ""]
    if faltan:
        lin += [f"Faltan combinaciones en {len(faltan)} de los casos: su resultado todavía no se puede dar.", ""]

    con_nueva = [k for k in claves if decisiones[k]["nueva"]]
    lin += ["## 3. La mejor combinación nueva de cada caso", "",
            "Frente a la mejor anterior (que no siempre es la elegida: en los árboles, la elegida es la de pendiente más cercana a "
            "1 entre las que quedan a menos de un error estándar), en cuántas de las vueltas supera a la elegida, y si su valor "
            "nuevo es el más lejano que se probó: si lo es y pasa la vara, habría que mirar todavía más allá.", ""]
    filas_d = []
    for k in con_nueva:
        d, n = decisiones[k], decisiones[k]["nueva"]
        filas_d.append(de_quien(k) + [n["codigo"], mostrar_valores(n, s20), f"{pct(d['cambio_mejor'])} ({d['mejor_anterior']})",
                                      f"{d['gana']} de {par['pliegues']}", num(n["pendiente"], 2), entero(n["ceros"]),
                                      "sí" if n["lejanos"] else "no"])
    lin += [tabla(["Variable", "Conjunto", "Modelo", "Combinación", "Valores", "Frente a la mejor anterior", "Vueltas en que gana",
                   "Pendiente", "Casos en 0", "¿El valor más lejano?"], filas_d) if filas_d else "Todavía ninguna.", ""]

    por = {(f["variable"], f["conjunto"], f["codigo"]): f for f in filas}
    filas_n = []
    for k in claves:
        for c in casos[k]["nuevas"]:
            f = por.get((k[0], k[1], c["codigo"]))
            filas_n.append(de_quien(k)[:2] + [c["codigo"], mostrar_valores(c, s20)] + ([
                num(f["AUPRC"], 4), num(f["EE"], 4), pct(f["AUPRC"] / decisiones[k]["AUPRC_elegida"] - 1), num(f["AUROC"], 3),
                num(f["pendiente"], 2), entero(f["ceros"]), num(sum(r["segundos"] for r in f["vueltas"]) / 60, 1)]
                if f else ["falta"] + [""] * 6))
    lin += ["## 4. Las combinaciones nuevas", "",
            "El código dice de qué combinación parte y qué cambia: COL, las columnas por pregunta (veces la raíz; COL05 es la "
            "mitad); CASOS, los casos por árbol (%); ARB, los árboles; PROF, la profundidad; C, el C. En XGBoost, las que solo "
            "difieren en el número de árboles salen del mismo entrenamiento, que se cuenta una sola vez, en la de más árboles. Los "
            "minutos suman los cinco ajustes de cada combinación, que en XGBoost corren a la vez.", "",
            tabla(["Variable", "Conjunto", "Combinación", "Valores", "AUPRC", "Error estándar", "Frente a la elegida", "AUROC",
                   "Pendiente", "Casos en 0", "Minutos"], filas_n) if filas_n else "Ninguna.", ""]

    en_extremo = [r for r in rangos_de_las_elegidas(ctx) if r["extremo"]]
    lin += ["## 5. Dónde cae cada elegida en su rango", "",
            f"Las perillas que quedaron en un extremo: en el {num(par['tolerancia'] * 100, 0)} % final de su rango, en la escala "
            "con que se sorteó (D92). La posición va de 0 (el mínimo) a 1 (el máximo). Todas las perillas de todas las elegidas "
            "están en `26_rangos.csv`.", "",
            tabla(["Variable", "Conjunto", "Elegida", "Perilla", "Valor", "Rango", "Posición", "Más allá"],
                  [de_quien((r["variable"], r["conjunto"], r["modelo"]))[:2]
                   + [r["elegida"], NOMBRE_PERILLA[r["perilla"]], r["valor"], f"{r['minimo']} a {r['maximo']}", r["posicion"],
                      r["mas_alla"].replace("|", " y ")] for r in en_extremo]) if en_extremo else "Ninguna.", ""]
    s20.escribir_texto(REPORTE, "\n".join(lin) + "\n")


def rehacer_salidas(ctx: dict, fallo: str | None = None) -> dict:
    """Rehace los cinco reportes desde las tablas guardadas y devuelve la decisión de cada caso."""
    filas, ajenas = leer_guardadas(ctx)
    decisiones = {k: decidir(d, ctx["anteriores"][k], [f for f in filas if (f["variable"], f["conjunto"], f["modelo"]) == k],
                             ctx["par"]["errores_estandar"]) for k, d in ctx["casos"].items()}
    escribir_csvs(ctx, filas, decisiones)
    escribir_reporte(ctx, filas, ajenas, decisiones, ctx["verif"], fallo, time.time() - ctx["inicio"], ctx["etapa"])
    return decisiones


# ------------------------------------------------------------------ 8. entrenar lo que falta
def salir(ctx: dict, fallo: str) -> SystemExit:
    """Rehace los reportes con lo que falló; quien la llama detiene la ejecución."""
    rehacer_salidas(ctx, fallo)
    return SystemExit(f"{fallo} Revise {REPORTE}.")


def anotar(ctx: dict, verificaciones: dict) -> None:
    for k, ok in verificaciones.items():
        ctx["verif"][k] = ctx["verif"].get(k, True) and ok


def por_entrenar(ctx: dict, clave: tuple) -> set[str]:
    """Los códigos de las combinaciones nuevas de un caso que faltan. Una tabla hecha con otra cosa detiene la ejecución."""
    v, cj, m = clave
    caso, faltan = ctx["casos"][clave], set()
    for c in caso["nuevas"]:
        ruta = ctx["par"]["carpeta_bordes"] / nombre_archivo(v, cj, c["codigo"])
        e = estado(ruta, v, cj, c, ctx["conjuntos"][(v, cj)], ctx)
        if e == "distinta":
            raise salir(ctx, f"{ruta} se hizo con otra combinación, otro conjunto, otra semilla, otra versión de las tablas u "
                             "otro número de procesadores (H47): muévala fuera de la carpeta antes de seguir.")
        if e == "falta":
            faltan.add(c["codigo"])
    print(f"{v}, {cj}, {NOMBRE_MODELO[m]}: parte de {' y '.join(caso['partidas'])}; combinaciones nuevas: "
          f"{len(caso['nuevas'])}, por entrenar: {len(faltan)}.", flush=True)
    return faltan


def matrices(ctx: dict, clave: tuple, vd: dict) -> tuple[list[dict], dict]:
    """Las matrices de las cinco vueltas de un caso y sus verificaciones, con las funciones del script 25."""
    v, cj, m = clave
    vueltas, vv = ctx["s25"].preparar_conjunto(vd, ctx["datos"], ctx["col"], ctx["par"], ctx["s21"], ctx["s20"], ctx["s17"],
                                               ctx["conjuntos"][(v, cj)], m == "LR")
    anotar(ctx, vv)
    if not all(vv.values()):
        raise salir(ctx, f"Falló una verificación de las matrices de {v} {cj}: no se entrenó.")
    return vueltas, vv


def cerrar(ctx: dict, clave: tuple, c: dict, vd: dict, prob, filas: list[dict], vc: dict, entrenada_con: str, control) -> None:
    """Mide una combinación, la verifica y la guarda. Si algo falla, no se guarda y la ejecución se detiene."""
    v, cj, m = clave
    s20, y = ctx["s20"], vd["y"].astype(np.float64)
    medidas = s20.medir(y, prob, vd["pliegue"], ctx["par"], ctx["s18"]) if vc["probabilidades"] else {}
    vc = {**vc, "sklearn": bool(medidas) and s20.coincide_sklearn(y, prob, medidas)}
    anotar(ctx, vc)
    if not all(vc.values()):
        raise salir(ctx, f"Falló una verificación en {v} {cj} {c['codigo']} ({', '.join(k for k, ok in vc.items() if not ok)}): "
                         "no se guardó.")
    guardar(v, cj, ctx["conjuntos"][(v, cj)], c, vd, prob, filas, medidas, vc, entrenada_con, control, ctx)
    antes = ctx["anteriores"][clave]
    elegida = antes["por"][antes["e"]["elegida"]]
    print(f"    {v} {cj} {c['codigo']}: AUPRC {medidas['AUPRC']:.6f} (la elegida, {elegida['codigo']}: {elegida['AUPRC']:.6f}), "
          f"AUROC {medidas['AUROC']:.3f}, pendiente {medidas['pendiente']:.2f}, {medidas['ceros']} casos en 0", flush=True)


def entrenar_uno(ctx: dict, clave: tuple) -> list[tuple]:
    """Un caso del Random Forest o del LASSO: una combinación tras otra, como en el script 20."""
    faltan = por_entrenar(ctx, clave)
    if not faltan:
        return []
    v, cj, _ = clave
    vd = ctx["s17"].preparar_variable(ctx["datos"], v)
    vueltas, vv = matrices(ctx, clave, vd)
    for c in ctx["casos"][clave]["nuevas"]:
        if c["codigo"] in faltan:
            print(f"  [{v} {cj}] {c['codigo']}: {mostrar_valores(c, ctx['s20'])}", flush=True)
            prob, filas, vc = ctx["s20"].entrenar(c, vd, vueltas, ctx["par"], ctx["s17"])[:3]
            cerrar(ctx, clave, c, vd, prob, filas, {**vv, **vc}, c["codigo"], None)
    return [clave]


def entrenar_xgb(ctx: dict, claves: list[tuple], a_la_vez: int) -> list[tuple]:
    """Los casos de XGBoost de una variable: todos los entrenamientos que faltan, a la vez, cada uno en su proceso y con un
    procesador (D91). Cada uno se guarda apenas llegan sus cinco vueltas. Devuelve los casos en que entrenó algo."""
    s27, vd, grupos, tareas, llegadas, hechos = ctx["s27"], None, {}, [], {}, []
    for clave in claves:
        faltan = por_entrenar(ctx, clave)
        if not faltan:
            continue
        v, cj, _ = clave
        vd = vd or ctx["s17"].preparar_variable(ctx["datos"], v)
        vueltas, vv = matrices(ctx, clave, vd)
        for g in grupos_xgb(ctx["casos"][clave]["nuevas"], ctx["por_codigo"]):
            del_grupo = [c for c in g["combos"] if c["codigo"] in faltan]
            if not del_grupo:
                continue
            for c in del_grupo:
                print(f"  [{v} {cj}] {c['codigo']}: {mostrar_valores(c, ctx['s20'])}", flush=True)
            nombre = (cj, g["larga"]["codigo"])
            grupos[nombre] = {**g, "clave": clave, "vueltas": vueltas, "vv": vv, "faltan": del_grupo}
            tareas += [(*s27.tarea((*nombre, vt["pliegue"]), g["larga"], vt, ctx), g["cortes"]) for vt in vueltas]
        hechos.append(clave)
    for r in s27.en_procesos(tareas, a_la_vez) if tareas else []:
        cj, codigo, k = r["clave"]
        llegadas.setdefault((cj, codigo), {})[k] = r
        if len(llegadas[(cj, codigo)]) == ctx["par"]["pliegues"]:
            cerrar_grupo(ctx, grupos.pop((cj, codigo)), vd, llegadas.pop((cj, codigo)))
    return hechos


def cerrar_grupo(ctx: dict, g: dict, vd: dict, resultados: dict) -> None:
    """Un entrenamiento de XGBoost con sus cinco vueltas: compara el corte de la partida con lo que ya estaba guardado, si es
    parte del grupo, y cierra las combinaciones que faltaban."""
    v, cj, _ = g["clave"]
    hechas, control, vc_control = armar_grupo(g, vd, g["vueltas"], resultados, ctx), None, {}
    if g["control"]:
        p = g["control"]
        guardada = predicciones_guardadas(ruta_anterior(v, cj, p, ctx["par"], ctx["s25"], ctx["s20"]), vd)
        control = float(np.max(np.abs(hechas[p["codigo"]][0] - guardada)))
        vc_control = {"control": bool(control <= TOLERANCIA_CONTROL)}
        print(f"    control: {v} {cj}, con {p['valores']['n_estimators']} árboles, la diferencia con lo guardado de {p['codigo']} "
              f"es {control:.1e}", flush=True)
    for c in g["faltan"]:
        prob, filas, vc = hechas[c["codigo"]]
        cerrar(ctx, g["clave"], c, vd, prob, filas, {**g["vv"], **vc, **vc_control}, g["larga"]["codigo"], control)


# ------------------------------------------------------------------ principal
def leer_argumentos(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Revisa los bordes de los rangos de búsqueda de la 3.3 (D90 y D92).")
    p.add_argument("--etapa", required=True, choices=ETAPAS, help="A, conjuntos o reporte")
    p.add_argument("--modelos", help="Solo estos modelos, en este orden, separados por coma (por ejemplo, RF o XGB,LR)")
    p.add_argument("--conjuntos", help="Solo estos conjuntos del script 25, separados por coma (etapa conjuntos)")
    p.add_argument("--variables", help="Solo estas variables, separadas por coma")
    p.add_argument("--procesos", type=int, help="Cuántos ajustes de XGBoost a la vez; si no se dice, los procesadores de la 3.2")
    return p.parse_args(argv)


def preparar_contexto(etapa: str, inicio: float) -> dict:
    """Los scripts, los parámetros, las tablas, los conjuntos, lo que dejaron los scripts 20 y 25 y los casos a revisar."""
    s25, s21, s20, s17, s18, s27 = cargar_scripts()
    par = cargar_parametros(s25, s21, s20, s17, s18)
    col = s17.cargar_predictoras(par)
    print("Comprobando la versión de las tablas y las elegidas del script 20...", flush=True)
    version = s17.comprobar_version()
    combos = s20.todas_las_combinaciones(par)
    s21.comprobar_elegidas(s20, s17, par, version)
    verif = {"combinaciones": s20.verificar_combinaciones(combos, par)}
    datos = s17.cargar_datos(par, col)
    print(f"Tablas leídas: {s17.fmt(len(datos['casos']))} casos y {s17.fmt(datos['pares'])} pares caso–código "
          f"({time.time() - inicio:.0f} s).", flush=True)
    conjuntos, verif["listas"] = s25.definir_conjuntos(par, datos, col, s21)
    conjuntos.update({(v, COMPLETO): conjunto_completo(v, par, datos, s21) for v in par["variables"]})
    ctx = {"par": par, "col": col, "datos": datos, "s25": s25, "s21": s21, "s20": s20, "s17": s17, "s18": s18, "s27": s27,
           "conjuntos": conjuntos, "combos": combos, "version": version, "git": s20.estado_git(), "verif": verif,
           "etapa": etapa, "inicio": inicio, "por_codigo": {c["codigo"]: c for cs in combos.values() for c in cs},
           "huellas": {"27": s17.sha256(SCRIPT_27), "26": s17.sha256(Path(__file__)), "25": s17.sha256(SCRIPT_25),
                       "21": s17.sha256(s25.SCRIPT_21), "20": s17.sha256(s21.SCRIPT_20), "17": s17.sha256(s20.SCRIPT_17)}}
    ctx["anteriores"] = leer_anteriores(ctx)
    ctx["casos"] = casos = definir_casos(ctx)
    sin_eleccion = sorted(f"{v} {m}" for (v, cj, m) in casos if (v, cj, m) not in ctx["anteriores"])
    if sin_eleccion:
        raise SystemExit(f"El script 20 no tiene guardadas todas las combinaciones de {', '.join(sin_eleccion)}.")
    de_a = [ctx["por_codigo"][x] for (_, cj, _), d in casos.items() if cj == COMPLETO for x in d["partidas"]]
    verif["partidas"] = bool(de_a) and all(extender(c, par) for c in de_a)
    verif["nuevas"] = verificar_nuevas(casos, ctx["por_codigo"], par)
    return ctx


def main(argv=None) -> None:
    args = leer_argumentos(argv)
    print(f"Etapa {args.etapa}.", flush=True)
    ctx = preparar_contexto(args.etapa, time.time())
    par, casos, s25 = ctx["par"], ctx["casos"], ctx["s25"]
    modelos = args.modelos.split(",") if args.modelos else ORDEN_MODELOS
    variables = args.variables.split(",") if args.variables else par["variables"]
    pedidos = args.conjuntos.split(",") if args.conjuntos else par["conjuntos"]
    a_la_vez = args.procesos or par["procesadores"]
    if (set(modelos) - set(ORDEN_MODELOS) or set(variables) - set(par["variables"]) or set(pedidos) - set(par["conjuntos"])
            or a_la_vez < 1):
        raise SystemExit(f"Modelos posibles: {', '.join(ORDEN_MODELOS)}; variables: {', '.join(par['variables'])}; conjuntos: "
                         f"{', '.join(par['conjuntos'])} (conjuntos_25); --procesos, 1 o más.")
    if not all(ctx["verif"].values()):
        raise salir(ctx, "Las combinaciones, las partidas o los conjuntos no cumplen sus reglas.")
    if args.etapa == "conjuntos":
        faltan = [f"{v} {cj} {m}" for v in variables for cj in pedidos for m in s25.modelos_de(cj)
                  if m in modelos and ctx["conjuntos"][(v, cj)]["igual_a"] is None and (v, cj, m) not in ctx["anteriores"]]
        if faltan:
            raise salir(ctx, f"El script 25 todavía no tiene todas las combinaciones de {len(faltan)} conjuntos y modelos (por "
                             f"ejemplo, {', '.join(faltan[:3])}): la etapa conjuntos viene después.")
    if args.etapa != "reporte":
        en_etapa = [k for k in ordenar(casos, par) if k[0] in variables
                    and (k[1] == COMPLETO if args.etapa == "A" else k[1] in pedidos)]
        for m in modelos:
            claves = [k for k in en_etapa if k[2] == m]
            tandas = [[k for k in claves if k[0] == v] for v in variables] if m == "XGB" else [[k] for k in claves]
            for tanda in tandas:
                hechos = entrenar_xgb(ctx, tanda, a_la_vez) if m == "XGB" else entrenar_uno(ctx, *tanda)
                decisiones = rehacer_salidas(ctx) if hechos else {}
                for k in hechos:
                    d = decisiones[k]
                    if d["nueva"]:
                        print(f"{k[0]}, {k[1]}, {NOMBRE_MODELO[m]}: la mejor nueva es {d['nueva']['codigo']} "
                              f"({d['nueva']['AUPRC']:.6f}); la vara, {d['vara']:.6f}. {d['decision']}.", flush=True)
    rehacer_salidas(ctx)
    print(f"Listo en {(time.time() - ctx['inicio']) / 60:.1f} minutos. Reporte: {REPORTE}", flush=True)


if __name__ == "__main__":
    main()
