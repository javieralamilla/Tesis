"""Entrenamiento con los valores elegidos (actividad 3.3, script 21).

Pasos 2 y 4 de D69. Entrena los tres modelos con la combinación que eligió el script 20 en cada variable y modelo (D74
y la pausa de D80), con los mismos cinco pliegues por paciente de la 3.2 (D52) y con el hospital, en dos etapas:

  listas        Paso 2 (D74 y D75): la lista sin filtro (la de todo el desarrollo en las cinco vueltas, D53), las de
                referencia del script 19 (las más frecuentes y cinco al azar, cada una del tamaño de la A en cada vuelta)
                y la lista sin códigos, en las cuatro variables: 8 listas por variable y modelo, 96 combinaciones. La A no
                se vuelve a entrenar: sus predicciones son las de la elegida del script 20 (D80).
  subconjuntos  Paso 4 (D79): cada subconjunto que deja el script 24, con las mismas columnas en las cinco vueltas (D80).

  1. Elegidas. Lee de reglas/parametros.csv el código de la combinación elegida de cada variable y modelo, rehace sus
     valores con las funciones del script 20 y comprueba que sea la que el 20 marcó como elegida y que su tabla esté
     guardada.
  2. Listas y subconjuntos. Las listas de referencia salen de la tabla del script 19 y se agregan a las del script 14,
     con su vuelta, para que las matrices salgan de las mismas funciones de los scripts 17 y 20. Un subconjunto es una
     lista fija con sus códigos, y de la matriz quedan solo las columnas de sus candidatas.
  3. Entrenamiento. XGBoost y el Random Forest, una combinación tras otra, con los procesadores de la 3.2. El LASSO, con
     todas las vueltas de todas las listas (o subconjuntos) de una variable a la vez, cada ajuste en su propio proceso de
     un procesador: liblinear usa un generador de números al azar común a todo el proceso, así que en hilos daría otras
     probabilidades; en procesos aparte da las mismas que uno tras otro.
  4. Medidas. Las del script 20 (D63, D43 y D67), solo para mirar: las comparaciones y sus veredictos los da el script 22
     con los 1.000 remuestreos por paciente.
  5. Salida. Una tabla de predicciones por variable, modelo y lista (o subconjunto), fuera de Git, con sus valores, el
     número de procesadores, sus medidas, su registro y sus verificaciones en su información; reportes/21_resultados.csv,
     21_registro.csv y 21_entrenamiento.md, rehechos desde las tablas guardadas.

Si se corta, el mismo comando sigue con lo que falta. Una tabla hecha con otra combinación, otra lista, otra semilla, otra
versión de las tablas u otro número de procesadores (H47) detiene la ejecución. XGBoost y el Random Forest usan los
procesadores de la 3.2; el LASSO, hasta procesos_lasso procesos a la vez: no se corren las dos cosas al mismo tiempo.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65 y dentro de tmux):
    python 3.3_hiperparametros_subconjunto/scripts/21_entrenamiento.py --etapa listas
    python 3.3_hiperparametros_subconjunto/scripts/21_entrenamiento.py --etapa subconjuntos
"""

import argparse
import hashlib
import importlib.util
import json
import os
import re
import time
import warnings
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import sklearn
import xgboost
from joblib import Parallel, delayed
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
SCRIPT_20 = ACTIVIDAD / "scripts" / "20_ajuste.py"
PARAMETROS = ACTIVIDAD / "reglas" / "parametros.csv"
REPORTE = ACTIVIDAD / "reportes" / "21_entrenamiento.md"
CSV_RESULTADOS = ACTIVIDAD / "reportes" / "21_resultados.csv"
CSV_REGISTRO = ACTIVIDAD / "reportes" / "21_registro.csv"

ETAPAS = ["listas", "subconjuntos", "reporte"]
ORDEN_MODELOS = ["XGB", "LR", "RF"]  # XGBoost primero, para ver antes si algo sale raro (D80); el más largo, al final
NOMBRE_MODELO = {"LR": "LASSO", "RF": "Random Forest", "XGB": "XGBoost"}
SIN_CODIGOS = "SIN_CODIGOS"
PREFIJO_SUBCONJUNTO = "SUB_"
NOMBRE_VALIDO = re.compile(r"^[A-Z0-9_]{1,40}$")
TEXTOS = {
    "elegidas": "Cada variable y modelo usa la combinación que el script 20 eligió y guardó, con sus valores rehechos desde reglas/parametros.csv (D74)",
    "listas": "Las listas de referencia tienen en cada vuelta los códigos de la A de esa vuelta, salen de la sin filtro y son las del script 19 (D75); la sin filtro es la de todo el desarrollo (D53) y la sin códigos no tiene ninguno",
    "subconjunto": "Cada subconjunto entra con exactamente las columnas de sus candidatas, las mismas en las cinco vueltas (D79 y D80)",
    "valores": "Cada modelo se entrenó con los valores de la elegida y los fijos de la 3.2, sin ponderar (D62 y D61), leídos de vuelta desde el modelo",
    "sklearn": "La AUPRC y el AUROC de las predicciones juntas coinciden con las funciones de scikit-learn",
}


# ------------------------------------------------------------------ 1. scripts, parámetros y elegidas
def cargar_modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cargar_scripts():
    """El script 20 trae las del 17 (tablas, matrices y modelos) y las del 18 (áreas y calibración), y las suyas: las
    combinaciones, las matrices de cada vuelta, el entrenamiento y las medidas. Así el 21 entrena y mide igual."""
    s20 = cargar_modulo("script_20", SCRIPT_20)
    s17, s18 = s20.cargar_scripts()
    return s20, s17, s18


def cargar_parametros(s20, s17, s18) -> dict:
    """Los de la 3.2 y los del ajuste (script 20), más los del 21 y las combinaciones elegidas (la pausa de D80)."""
    par = s20.cargar_parametros(s17, s18)
    filas = {f["parametro"]: f["valor"].strip() for f in s17.leer_csv(PARAMETROS)}

    def leer(nombre: str) -> str:
        if nombre not in filas:
            raise SystemExit(f"Falta el parámetro '{nombre}' en {PARAMETROS}.")
        return filas[nombre]

    faltan = [f"elegida_{v}_{m}" for v in par["variables"] for m in ORDEN_MODELOS if f"elegida_{v}_{m}" not in filas]
    if faltan:
        raise SystemExit(f"Faltan las combinaciones elegidas en {PARAMETROS.name} ({', '.join(faltan)}): se escriben "
                         "en la pausa de D80, cuando termina el script 20 y la persona a cargo las aprueba.")
    try:
        procesos = int(leer("procesos_lasso"))
    except ValueError:
        raise SystemExit("procesos_lasso debe ser un número entero.") from None
    listas = s17.separar(leer("listas_paso_2"))
    par.update(listas_paso_2=listas, procesos_lasso=procesos, lista_elegida=leer("lista_elegida"),
               carpeta_insumos=RAIZ / leer("carpeta_insumos"),
               carpeta_listas=RAIZ / leer("carpeta_predicciones_listas"),
               carpeta_pred_subconjuntos=RAIZ / leer("carpeta_predicciones_subconjuntos"),
               carpeta_subconjuntos=RAIZ / leer("carpeta_subconjuntos"),
               elegidas={(v, m): leer(f"elegida_{v}_{m}") for v in par["variables"] for m in ORDEN_MODELOS})
    if not 1 <= procesos <= par["procesadores"]:
        raise SystemExit(f"procesos_lasso debe ir de 1 a {par['procesadores']} (los procesadores de la 3.2, D80).")
    fijas = [x for x in listas if x in par["listas_fijas"]]
    if (len(set(listas)) != len(listas) or fijas != ["SIN_FILTRO"] or SIN_CODIGOS not in listas
            or set(listas) & set(par["listas_por_pliegue"]) or any(not NOMBRE_VALIDO.match(x) for x in listas)):
        raise SystemExit("listas_paso_2 debe traer, sin repetir, la SIN_FILTRO, la SIN_CODIGOS y las de referencia del "
                         "script 19, y ninguna lista del script 14 calculada por pliegue (la A no se vuelve a "
                         "entrenar: D80).")
    if par["lista_elegida"] != par["lista_ajuste"]:
        raise SystemExit("lista_elegida ya no es la lista con que se ajustó (la A): el paso 4 compara cada subconjunto "
                         "con la elegida del script 20, que se entrenó con la A. Revisar antes con el profesor guía (D64).")
    return par


def comprobar_elegidas(s20, s17, par: dict, version: dict) -> tuple[dict, dict]:
    """La combinación de cada variable y modelo, con sus valores rehechos como en el script 20, debe ser la que el 20
    marcó como ELEGIDA en reportes/20_ajuste.csv, y su tabla debe estar guardada. Devuelve las combinaciones y las medidas
    de la A (las de esa tabla), que son la referencia del paso 2."""
    combos = s20.todas_las_combinaciones(par)
    por_codigo = {c["codigo"]: c for cs in combos.values() for c in cs}
    if not s20.CSV_AJUSTE.exists():
        raise SystemExit(f"No está {s20.CSV_AJUSTE}: el script 20 todavía no termina (D80).")
    marcadas = {(f["variable"], f["modelo"]): f["codigo"] for f in s17.leer_csv(s20.CSV_AJUSTE) if f["ELEGIDA"] == "SI"}
    elegidas, medidas_a = {}, {}
    for (v, m), codigo in par["elegidas"].items():
        c = por_codigo.get(codigo)
        if c is None or c["modelo"] != m:
            raise SystemExit(f"elegida_{v}_{m} = {codigo}: no es una combinación de {NOMBRE_MODELO[m]} del script 20.")
        if marcadas.get((v, m)) != codigo:
            raise SystemExit(f"elegida_{v}_{m} = {codigo}, pero el script 20 eligió {marcadas.get((v, m), 'nada todavía')} "
                             f"en {s20.CSV_AJUSTE.name}.")
        ruta = par["carpeta_ajuste"] / s20.nombre_archivo(v, c)
        if s20.estado_archivo(ruta, v, c, par, version) != "guardada":
            raise SystemExit(f"{ruta} no está, o no es la del script 20 con estos valores, esta semilla, esta versión de "
                             "las tablas y estos procesadores.")
        elegidas[(v, m)] = c
        medidas_a[(v, m)] = json.loads(s20.leer_meta(ruta)["medidas"])
    return elegidas, medidas_a


# ------------------------------------------------------------------ 2. listas de referencia y subconjuntos
def firma(textos: list[str]) -> str:
    return hashlib.sha256("\n".join(textos).encode("utf-8")).hexdigest()[:16]


def agregar_listas_referencia(par: dict, datos: dict) -> dict:
    """Agrega a las listas del script 14 las de referencia del script 19, por variable, lista y vuelta, y la lista sin
    códigos (D75). Devuelve, por variable y lista, cuántos códigos tiene en cada vuelta y su firma."""
    ruta = par["carpeta_insumos"] / "listas_referencia.parquet"
    if not ruta.exists():
        raise SystemExit(f"No está {ruta}: hay que correr antes el script 19 (D80).")
    meta = {k.decode(): v.decode() for k, v in (pq.read_schema(ruta).metadata or {}).items()}
    if meta.get("semilla") != str(par["semilla"]) or meta.get("lista_comparada") != par["lista_ajuste"]:
        raise SystemExit(f"{ruta.name} no se hizo con la semilla {par['semilla']} y la lista {par['lista_ajuste']}.")
    t = pd.read_parquet(ruta)
    referencias = [x for x in par["listas_paso_2"] if x not in ("SIN_FILTRO", SIN_CODIGOS)]
    if sorted(t["LISTA"].unique()) != sorted(referencias):
        raise SystemExit(f"Las listas de {ruta.name} ({', '.join(sorted(t['LISTA'].unique()))}) no son las de "
                         f"listas_paso_2 ({', '.join(referencias)}).")
    indice = {tr: i for i, tr in enumerate(datos["triples"])}
    for (v, lista, k), g in t.groupby(["VARIABLE", "LISTA", "PLIEGUE"]):
        g = g.sort_values("ORDEN")
        pos = [indice.get(tr) for tr in zip(g["BLOQUE"], g["NIVEL"], g["CODIGO"])]
        if any(p is None for p in pos):
            raise SystemExit(f"La lista {lista} de {v} (vuelta {k}) trae códigos que no están en las listas del script 14.")
        datos["lista_de"][(v, lista, int(k))] = np.array(pos, dtype=np.int64)
    for v in par["variables"]:
        for k in range(1, par["pliegues"] + 1):
            datos["lista_de"][(v, SIN_CODIGOS, k)] = np.array([], dtype=np.int64)
    par["listas_por_pliegue"] = par["listas_por_pliegue"] + referencias + [SIN_CODIGOS]
    info = {}
    for v in par["variables"]:
        for lista in par["listas_paso_2"]:
            por_vuelta = []
            for k in range(1, par["pliegues"] + 1):
                pl = k if lista in par["listas_por_pliegue"] else 0
                if (v, lista, pl) not in datos["lista_de"]:
                    raise SystemExit(f"No hay lista {lista} de {v} para la vuelta {k}.")
                por_vuelta.append(datos["lista_de"][(v, lista, pl)])
            textos = [f"{k}:" + ",".join(sorted("|".join(datos["triples"][i]) for i in tr))
                      for k, tr in enumerate(por_vuelta, start=1)]
            info[(v, lista)] = {"codigos": [len(tr) for tr in por_vuelta], "firma": firma(textos)}
    return info


def comprobar_listas(par: dict, datos: dict, info: dict) -> bool:
    """D75: cada lista de referencia tiene en la vuelta k tantos códigos como la A de la vuelta k, todos de la sin
    filtro, y la lista de una vuelta más chica está dentro de la de una más grande (un solo sorteo u orden). D53: la sin
    filtro es la de todo el desarrollo. La sin códigos no tiene ninguno."""
    ok = True
    for v in par["variables"]:
        universo = set(datos["lista_de"][(v, "SIN_FILTRO", 0)].tolist())
        tam_a = [len(datos["lista_de"][(v, par["lista_ajuste"], k)]) for k in range(1, par["pliegues"] + 1)]
        for lista in par["listas_paso_2"]:
            if lista == "SIN_FILTRO":
                ok = ok and info[(v, lista)]["codigos"] == [len(universo)] * par["pliegues"]
            elif lista == SIN_CODIGOS:
                ok = ok and info[(v, lista)]["codigos"] == [0] * par["pliegues"]
            else:
                vueltas = [datos["lista_de"][(v, lista, k)] for k in range(1, par["pliegues"] + 1)]
                ok = ok and [len(x) for x in vueltas] == tam_a and all(set(x.tolist()) <= universo for x in vueltas)
                mas_larga = max(vueltas, key=len).tolist()
                ok = ok and all(x.tolist() == mas_larga[:len(x)] for x in vueltas)
    return bool(ok)


def cargar_subconjuntos(par: dict, datos: dict) -> dict:
    """Los subconjuntos del script 24: una fila por variable, subconjunto y candidata. Cada código entra como una lista
    fija (la misma en las cinco vueltas, D80); cada variable, con todas sus columnas (D76). Las candidatas y sus columnas
    salen de la tabla del script 19, con hospital (D79)."""
    ruta = par["carpeta_subconjuntos"] / "subconjuntos.parquet"
    if not ruta.exists():
        raise SystemExit(f"No está {ruta}: el paso 4 viene después de la votación (script 24, D78 y D79).")
    t = pd.read_parquet(ruta)
    if set(t.columns) < {"VARIABLE", "SUBCONJUNTO", "CANDIDATA"} or t.empty:
        raise SystemExit(f"{ruta.name} debe tener las columnas VARIABLE, SUBCONJUNTO y CANDIDATA, con filas.")
    cand = pd.read_parquet(par["carpeta_insumos"] / "candidatas.parquet")
    cand = cand[cand["HOSPITAL"] == "CON"]
    indice = {tr: i for i, tr in enumerate(datos["triples"])}
    subs = {}
    for (v, s), g in t.groupby(["VARIABLE", "SUBCONJUNTO"], sort=False):
        if v not in par["variables"] or not NOMBRE_VALIDO.match(str(s)):
            raise SystemExit(f"{ruta.name}: variable {v} o subconjunto «{s}» no válido (letras mayúsculas, números y _).")
        nombres = list(dict.fromkeys(g["CANDIDATA"].astype(str)))
        cv = cand[cand["VARIABLE"] == v].set_index("CANDIDATA")
        if set(nombres) - set(cv.index):
            raise SystemExit(f"{ruta.name}: {v} {s} trae candidatas que no son de la variable: "
                             f"{', '.join(sorted(set(nombres) - set(cv.index)))}.")
        filas = cv.loc[nombres]
        variables = [n for n in nombres if filas.loc[n, "TIPO"] == "VARIABLE"]
        codigos = [n for n in nombres if filas.loc[n, "TIPO"] == "CODIGO"]
        pos = [indice.get((filas.loc[n, "BLOQUE"], filas.loc[n, "NIVEL"], filas.loc[n, "CODIGO"])) for n in codigos]
        if any(p is None for p in pos):
            raise SystemExit(f"{v} {s}: un código no está en las listas del script 14.")
        nombre = PREFIJO_SUBCONJUNTO + str(s)
        datos["lista_de"][(v, nombre, 0)] = np.array(pos, dtype=np.int64)  # fija: la misma en las cinco vueltas
        subs[(v, str(s))] = {"nombre_lista": nombre, "variables": variables, "codigos": codigos,
                             "columnas": int(filas["COLUMNAS"].sum()), "firma": firma(sorted(nombres))}
    return subs


# ------------------------------------------------------------------ 3. matrices y entrenamiento
def preparar(vd, datos, col, par, s20, s17, lista: str, para_lr: bool, sub: dict | None = None):
    """Las matrices de las cinco vueltas con las funciones del script 20 (que usa las del 17), con la lista pedida. En
    un subconjunto, la lista es la de sus códigos y de la matriz quedan solo las columnas de sus candidatas: como cada
    columna se transforma sola (D60), da lo mismo recortar antes o después."""
    vueltas, verif = s20.preparar_vueltas(vd, datos, col, {**par, "lista_ajuste": lista}, s17, para_lr,
                                          list(range(1, par["pliegues"] + 1)))
    if sub is not None:
        quedan = set(sub["variables"])
        ok = True
        for vt in vueltas:
            usar = np.array([c in quedan or str(c).startswith("codigo ") for c in vt["candidata"]], dtype=bool)
            vt["X_ent"], vt["X_val"] = vt["X_ent"][:, usar], vt["X_val"][:, usar]
            vt["candidata"], vt["columnas"] = vt["candidata"][usar], int(usar.sum())
            variables_vistas = {c for c in vt["candidata"] if not str(c).startswith("codigo ")}
            ok = (ok and vt["columnas"] == sub["columnas"] and variables_vistas == quedan
                  and vt["codigos"] == len(sub["codigos"]))
        verif["subconjunto"] = ok
    return vueltas, verif


def ajustar_lasso(clave: tuple, X_ent, y_ent, X_val, parametros: dict) -> dict:
    """Un ajuste del LASSO en su propio proceso (D80: el LASSO usa un procesador). Solo usa bibliotecas, para que el
    proceso no tenga que leer nada más."""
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


def entrenar_lasso(trabajos: list[tuple], par: dict, s20, s17) -> dict:
    """trabajos: (clave, combinación, vuelta). Todos los ajustes a la vez, hasta procesos_lasso procesos, los más
    pesados primero. Las matrices pasan a los procesos por memoria compartida (/dev/shm), sin copiarse en el disco."""
    tareas = []
    for clave, c, vt in trabajos:
        # La escala de las sí/no (escalar_si_no del 17) deja los índices de columna sin ordenar, y fit los ordena en
        # su lugar (np.max). En los procesos la matriz es de solo lectura: se ordena aquí, una vez. Es lo mismo que
        # hace fit en el 20; X_val no se toca, como en el 20.
        vt["X_ent"].sum_duplicates()
        modelo = s20.crear_modelo(s17, c, par, vt["columnas"])
        tareas.append((clave, vt["X_ent"], vt["y_ent"], vt["X_val"], modelo.get_params()))
    tareas.sort(key=lambda t: (-t[1].nnz, t[0]))
    n = max(1, min(par["procesos_lasso"], len(tareas)))
    carpeta = "/dev/shm" if os.path.isdir("/dev/shm") else None
    print(f"    {len(tareas)} ajustes del LASSO, {n} a la vez...", flush=True)
    resultados = {}
    for r in Parallel(n_jobs=n, backend="loky", return_as="generator_unordered", temp_folder=carpeta,
                      max_nbytes="1M", mmap_mode="r")(delayed(ajustar_lasso)(*t) for t in tareas):
        resultados[r["clave"]] = r
        nombre, k = r["clave"]
        print(f"    {nombre}, vuelta {k}: {r['segundos']:.1f} s, {r['iteraciones']} pasadas "
              f"({len(resultados)} de {len(tareas)})", flush=True)
    return resultados


def armar_lasso(c: dict, vd: dict, vueltas: list[dict], resultados: dict, nombre: str, par: dict, s20) -> tuple:
    """Junta las vueltas de una lista o subconjunto, como lo hace la función entrenar del script 20."""
    n = len(vd["idx"])
    prob, asignadas = np.full(n, np.nan), np.zeros(n, dtype=np.int64)
    filas, valores_ok = [], True
    for vt in vueltas:
        r = resultados[(nombre, vt["pliegue"])]
        valores_ok = valores_ok and all(r["parametros"].get(k, "falta") == x
                                        for k, x in s20.esperado(c, par, vt["columnas"]).items())
        prob[vt["valid_idx"]] = r["p"]
        asignadas[vt["valid_idx"]] += 1
        filas.append({"pliegue": vt["pliegue"], "casos_entrenamiento": len(vt["y_ent"]),
                      "reingresos_entrenamiento": int(vt["y_ent"].sum()), "casos_validacion": len(vt["valid_idx"]),
                      "columnas": vt["columnas"], "codigos": vt["codigos"], "columnas_por_pregunta": None,
                      "segundos": round(r["segundos"], 1), "memoria_gb": round(r["memoria_gb"], 1),
                      "iteraciones": r["iteraciones"],
                      "llego_a_la_solucion": "SI" if r["iteraciones"] < par["lr"]["max_iter"] and not r["convergencia"] else "NO",
                      "columnas_con_peso": int(r["con_peso"].sum()),
                      "candidatas_con_peso": len(set(vt["candidata"][r["con_peso"]].tolist())),
                      "avisos": " / ".join(r["avisos"])})
    verif = {"valores": valores_ok,
             "una_por_caso": bool((asignadas == 1).all()) and not pd.Index(vd["id_egreso"]).duplicated().any(),
             "probabilidades": bool(np.isfinite(prob).all() and (prob >= 0).all() and (prob <= 1).all())}
    return prob, filas, verif


# ------------------------------------------------------------------ 4. guardar y leer
def carpeta_de(etapa: str, par: dict) -> Path:
    return par["carpeta_listas"] if etapa == "listas" else par["carpeta_pred_subconjuntos"]


def nombre_archivo(variable: str, modelo: str, nombre: str) -> str:
    return f"{variable}__{modelo}__{nombre}.parquet"


def estado(ruta: Path, etapa: str, variable: str, c: dict, nombre: str, la_firma: str, par: dict, version: dict) -> str:
    if not ruta.exists():
        return "falta"
    meta = {k.decode(): v.decode() for k, v in (pq.read_schema(ruta).metadata or {}).items()}
    igual = (meta.get("etapa") == etapa and meta.get("variable") == variable and meta.get("modelo") == c["modelo"]
             and meta.get("nombre") == nombre and meta.get("codigo") == c["codigo"]
             and json.loads(meta.get("valores", "null")) == c["valores"] and meta.get("firma") == la_firma
             and meta.get("semilla") == str(par["semilla"]) and meta.get("version_tablas") == version["version"]
             and meta.get("procesadores") == str(par["procesadores"]))  # H47
    return "guardada" if igual else "distinta"


def guardar(etapa, nombre, la_firma, detalle, c, vd, prob, filas, medidas, verif, par, git, version, huellas) -> None:
    """Escribe con otro nombre y renombra al final: si se corta, no queda una tabla a medias."""
    carpeta = carpeta_de(etapa, par)
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / nombre_archivo(vd["variable"], c["modelo"], nombre)
    tabla = pa.table({"ID_EGRESO": vd["id_egreso"], "PLIEGUE": vd["pliegue"].astype(np.int8), "PROBABILIDAD": prob})
    meta = {"etapa": etapa, "variable": vd["variable"], "modelo": c["modelo"], "nombre": nombre, "codigo": c["codigo"],
            "valores": json.dumps(c["valores"]), "firma": la_firma, "detalle": json.dumps(detalle, ensure_ascii=False),
            "hospital": "CON", "ponderacion": "NO", "semilla": str(par["semilla"]),
            "procesadores": str(par["procesadores"]), "procesos_lasso": str(par["procesos_lasso"]),
            "version_tablas": version["version"], "commit": git[0], "cambios_sin_confirmar": git[1],
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"), "script_21": huellas["21"],
            "script_20": huellas["20"], "script_17": huellas["17"], "numpy": np.__version__,
            "scikit_learn": sklearn.__version__, "xgboost": xgboost.__version__, "joblib": joblib.__version__,
            "medidas": json.dumps(medidas), "vueltas": json.dumps(filas, ensure_ascii=False),
            "verificaciones": json.dumps(verif)}
    temporal = ruta.with_name(ruta.name + f".{os.getpid()}.tmp")
    pq.write_table(tabla.replace_schema_metadata(meta), temporal)
    os.replace(temporal, ruta)


def esperadas(par: dict, elegidas: dict, info: dict, subs: dict | None) -> dict:
    """Lo que debería haber en cada carpeta: (etapa, variable, modelo, nombre) → (combinación, firma)."""
    salida = {}
    for (v, m), c in elegidas.items():
        for lista in par["listas_paso_2"]:
            salida[("listas", v, m, lista)] = (c, info[(v, lista)]["firma"])
        for (vs, s), sub in (subs or {}).items():
            if vs == v:
                salida[("subconjuntos", v, m, s)] = (c, sub["firma"])
    return salida


def leer_guardadas(par: dict, esperado: dict, version: dict) -> tuple[list[dict], list[str]]:
    filas, ajenas = [], []
    for etapa in ("listas", "subconjuntos"):
        carpeta = carpeta_de(etapa, par)
        for ruta in sorted(carpeta.glob("*.parquet")) if carpeta.exists() else []:
            partes = ruta.stem.split("__")
            clave = (etapa, *partes) if len(partes) == 3 else None
            if clave not in esperado or estado(ruta, etapa, partes[0], esperado[clave][0], partes[2], esperado[clave][1],
                                               par, version) != "guardada":
                ajenas.append(f"{carpeta.name}/{ruta.name}")
                continue
            meta = {k.decode(): v.decode() for k, v in (pq.read_schema(ruta).metadata or {}).items()}
            filas.append({"etapa": etapa, "variable": partes[0], "modelo": partes[1], "nombre": partes[2],
                          "codigo": meta["codigo"], "detalle": json.loads(meta["detalle"]), **json.loads(meta["medidas"]),
                          "vueltas": json.loads(meta["vueltas"]), "verificaciones": json.loads(meta["verificaciones"]),
                          "fecha": meta["fecha"], "commit": meta["commit"]})
    return filas, ajenas


# ------------------------------------------------------------------ 5. reportes
def escribir_resultados_y_registro(filas: list[dict], par: dict, s20) -> None:
    vc = s20.valor_csv
    k = par["pliegues"]
    orden = lambda f: (f["etapa"], par["variables"].index(f["variable"]), ORDEN_MODELOS.index(f["modelo"]), f["nombre"])
    campos = (["etapa", "variable", "modelo", "nombre", "codigo", "codigos_por_vuelta", "columnas", "casos", "reingresos",
               "prevalencia", "AUPRC", "AUPRC_promedio_vueltas", "EE"] + [f"AUPRC_vuelta_{i}" for i in range(1, k + 1)]
              + ["AUROC", "Brier", "intercepto", "pendiente", "ceros", "reingresos_ceros", "candidatas_con_peso", "minutos"])
    salida = []
    for f in sorted(filas, key=orden):
        lr = f["modelo"] == "LR"
        salida.append({"etapa": f["etapa"], "variable": f["variable"], "modelo": f["modelo"], "nombre": f["nombre"],
                       "codigo": f["codigo"], "codigos_por_vuelta": "|".join(str(r["codigos"]) for r in f["vueltas"]),
                       "columnas": "|".join(str(r["columnas"]) for r in f["vueltas"]),
                       **{x: vc(f[x]) for x in ["casos", "reingresos", "prevalencia", "AUPRC", "AUPRC_promedio_vueltas", "EE",
                                                 "AUROC", "Brier", "intercepto", "pendiente", "ceros", "reingresos_ceros"]},
                       **{f"AUPRC_vuelta_{i + 1}": vc(a) for i, a in enumerate(f["AUPRC_vueltas"])},
                       "candidatas_con_peso": vc(float(np.mean([r["candidatas_con_peso"] for r in f["vueltas"]]))) if lr else "",
                       "minutos": vc(sum(r["segundos"] for r in f["vueltas"]) / 60)})
    s20.escribir_csv(CSV_RESULTADOS, campos, salida)
    campos_r = ["etapa", "variable", "modelo", "nombre", "pliegue", "casos_entrenamiento", "reingresos_entrenamiento",
                "casos_validacion", "columnas", "codigos", "columnas_por_pregunta", "segundos", "memoria_gb", "iteraciones",
                "llego_a_la_solucion", "columnas_con_peso", "candidatas_con_peso", "AUPRC", "AUROC", "fecha", "commit", "avisos"]
    registro = []
    for f in sorted(filas, key=orden):
        for i, r in enumerate(f["vueltas"]):
            registro.append({"etapa": f["etapa"], "variable": f["variable"], "modelo": f["modelo"], "nombre": f["nombre"],
                             **{x: vc(r[x]) for x in campos_r[4:17]}, "AUPRC": vc(f["AUPRC_vueltas"][i]),
                             "AUROC": vc(f["AUROC_vueltas"][i]), "fecha": f["fecha"], "commit": f["commit"],
                             "avisos": r["avisos"]})
    s20.escribir_csv(CSV_REGISTRO, campos_r, registro)


def escribir_reporte(par, version, git, etapa, elegidas, medidas_a, info, subs, filas, ajenas, verif, fallo, duracion,
                     s20, s17) -> None:
    num, tabla_md = s20.num, s20.tabla_md
    lin = ["# Entrenamiento con los valores elegidos (script 21)", "",
           f"Generado el {datetime.now():%Y-%m-%d %H:%M} con el commit {git[0]} (cambios sin confirmar en los scripts o "
           f"las reglas: {git[1]}), en la etapa {etapa}. Tablas para los modelos, versión {version['version']}. "
           f"{len(filas)} tablas guardadas. Duración: {duracion / 60:.1f} minutos.", ""]
    if fallo:
        lin += [f"**Se detuvo:** {fallo}", ""]
    lin += ["## 1. Verificaciones", ""]
    agregadas = dict(verif)
    for f in filas:
        for k2, ok in f["verificaciones"].items():
            agregadas[k2] = agregadas.get(k2, True) and ok
    textos = {**s17.TEXTOS_VUELTA, **s17.TEXTOS_COMBINACION, **TEXTOS}
    lin += [f"- {'✓' if ok else '✗ FALLÓ'} {textos.get(k2, k2)}" for k2, ok in agregadas.items()]
    if ajenas:
        lin += ["", f"Tablas que no corresponden a lo que se espera ahora (otra combinación, otra lista, otro subconjunto u "
                    f"otros procesadores): {', '.join(ajenas)}. No se usan."]
    lin += ["", "## 2. Las elegidas", "",
            "Las del script 20 (D70 a D73), con los valores de cada una. La AUPRC es la de la lista A, la de la "
            "referencia del paso 2.", ""]
    filas_e = [[v, NOMBRE_MODELO[m], c["codigo"], s20.mostrar_valores(c), num(medidas_a[(v, m)]["AUPRC"], 4),
                num(medidas_a[(v, m)]["pendiente"], 2)] for (v, m), c in sorted(
                    elegidas.items(), key=lambda x: (par["variables"].index(x[0][0]), ORDEN_MODELOS.index(x[0][1])))]
    lin += [tabla_md(["Variable", "Modelo", "Código", "Valores", "AUPRC con la A", "Pendiente con la A"], filas_e), ""]
    lin += ["## 3. Paso 2: las listas", "",
            "Caída de la A: (AUPRC de la lista − AUPRC de la A) / AUPRC de la lista, como en D67: si es positiva, la A "
            "queda bajo esa lista. Es solo para mirar: los veredictos, con los 1.000 remuestreos por paciente y los "
            "márgenes de D64 y D75, los da el script 22.", ""]
    hechas = {(f["variable"], f["modelo"], f["nombre"]): f for f in filas if f["etapa"] == "listas"}
    for v in par["variables"]:
        lin += [f"### {v}", ""]
        for m in ORDEN_MODELOS:
            if (v, m) not in elegidas:
                continue
            a = medidas_a[(v, m)]
            filas_t = [[par["lista_ajuste"] + " (script 20)", "—", num(a["AUPRC"], 4), "—", num(a["AUROC"], 3),
                        num(a["pendiente"], 2), s20.entero_txt(a["ceros"]), "—"]]
            for lista in par["listas_paso_2"]:
                f = hechas.get((v, m, lista))
                cods = ", ".join(str(x) for x in info[(v, lista)]["codigos"]) if (v, lista) in info else "—"
                if f is None:
                    filas_t.append([lista, cods, "falta", "", "", "", "", ""])
                    continue
                caida = (f["AUPRC"] - a["AUPRC"]) / f["AUPRC"] * 100 if f["AUPRC"] else float("nan")
                filas_t.append([lista, cods, num(f["AUPRC"], 4), num(caida, 1, signo=True) + " %", num(f["AUROC"], 3),
                                num(f["pendiente"], 2), s20.entero_txt(f["ceros"]),
                                num(sum(r["segundos"] for r in f["vueltas"]) / 60, 1)])
            lin += [f"**{NOMBRE_MODELO[m]}** ({elegidas[(v, m)]['codigo']})", "",
                    tabla_md(["Lista", "Códigos en las vueltas 1 a 5", "AUPRC", "Caída de la A", "AUROC", "Pendiente",
                              "Casos en 0", "Minutos"], filas_t), ""]
    lin += ["## 4. Paso 4: los subconjuntos", ""]
    sub_hechas = [f for f in filas if f["etapa"] == "subconjuntos"]
    if not subs:
        lin += ["Todavía no hay subconjuntos: los deja el script 24 (D78 y D79).", ""]
    else:
        for v in par["variables"]:
            nombres = [s for (vs, s) in subs if vs == v]
            if not nombres:
                continue
            lin += [f"### {v}", ""]
            for m in ORDEN_MODELOS:
                a = medidas_a.get((v, m))
                if a is None:
                    continue
                filas_t = [["Modelo completo (la A, script 20)", "—", "—", num(a["AUPRC"], 4), "—", num(a["pendiente"], 2)]]
                for s in nombres:
                    sub = subs[(v, s)]
                    f = next((x for x in sub_hechas if (x["variable"], x["modelo"], x["nombre"]) == (v, m, s)), None)
                    n_cand = len(sub["variables"]) + len(sub["codigos"])
                    if f is None:
                        filas_t.append([s, str(n_cand), str(sub["columnas"]), "falta", "", ""])
                        continue
                    caida = (a["AUPRC"] - f["AUPRC"]) / a["AUPRC"] * 100
                    filas_t.append([s, str(n_cand), str(sub["columnas"]), num(f["AUPRC"], 4),
                                    num(caida, 1, signo=True) + " %", num(f["pendiente"], 2)])
                lin += [f"**{NOMBRE_MODELO[m]}**", "",
                        tabla_md(["Subconjunto", "Candidatas", "Columnas", "AUPRC", "Caída frente al completo",
                                  "Pendiente"], filas_t), ""]
    faltan = []
    for (v, m) in elegidas:
        faltan += [f"{v} {m} {x}" for x in par["listas_paso_2"] if (v, m, x) not in hechas]
    lin += ["## 5. Lo que falta", "",
            ("Nada en el paso 2." if not faltan else f"Paso 2: faltan {len(faltan)} de {len(elegidas) * len(par['listas_paso_2'])}: "
             + ", ".join(faltan[:30]) + (" …" if len(faltan) > 30 else "") + "."), ""]
    s20.escribir_texto(REPORTE, "\n".join(lin))


def rehacer_salidas(par, version, git, etapa, elegidas, medidas_a, info, subs, verif, fallo, inicio, s20, s17) -> None:
    filas, ajenas = leer_guardadas(par, esperadas(par, elegidas, info, subs), version)
    escribir_resultados_y_registro(filas, par, s20)
    escribir_reporte(par, version, git, etapa, elegidas, medidas_a, info, subs, filas, ajenas, verif, fallo,
                     time.time() - inicio, s20, s17)


# ------------------------------------------------------------------ 6. principal
def leer_argumentos(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Entrena con los valores elegidos (actividad 3.3, pasos 2 y 4 de D69).")
    p.add_argument("--etapa", required=True, choices=ETAPAS, help="listas, subconjuntos o reporte")
    p.add_argument("--modelos", help="Solo estos modelos, en este orden, separados por coma (por ejemplo, XGB,RF)")
    p.add_argument("--variables", help="Solo estas variables, separadas por coma")
    return p.parse_args(argv)


def main(argv=None) -> None:
    args = leer_argumentos(argv)
    inicio = time.time()
    s20, s17, s18 = cargar_scripts()
    par = cargar_parametros(s20, s17, s18)
    col = s17.cargar_predictoras(par)
    modelos = args.modelos.split(",") if args.modelos else ORDEN_MODELOS
    variables = args.variables.split(",") if args.variables else par["variables"]
    if set(modelos) - set(ORDEN_MODELOS) or set(variables) - set(par["variables"]):
        raise SystemExit(f"Modelos posibles: {', '.join(ORDEN_MODELOS)}; variables: {', '.join(par['variables'])}.")
    print(f"Etapa {args.etapa}. Comprobando la versión de las tablas y las elegidas del script 20...", flush=True)
    version = s17.comprobar_version()
    git = s20.estado_git()
    huellas = {"21": s17.sha256(Path(__file__)), "20": s17.sha256(SCRIPT_20), "17": s17.sha256(s20.SCRIPT_17)}
    elegidas, medidas_a = comprobar_elegidas(s20, s17, par, version)
    verif = {"elegidas": True}
    datos = s17.cargar_datos(par, col)
    print(f"Tablas leídas: {s17.fmt(len(datos['casos']))} casos y {s17.fmt(datos['pares'])} pares caso–código "
          f"({time.time() - inicio:.0f} s).", flush=True)
    info = agregar_listas_referencia(par, datos)
    verif["listas"] = comprobar_listas(par, datos, info)
    subs = cargar_subconjuntos(par, datos) if args.etapa == "subconjuntos" or (
        par["carpeta_subconjuntos"] / "subconjuntos.parquet").exists() else None

    def salir(fallo: str) -> SystemExit:
        rehacer_salidas(par, version, git, args.etapa, elegidas, medidas_a, info, subs, verif, fallo, inicio, s20, s17)
        return SystemExit(f"{fallo} Revise {REPORTE}.")

    if not verif["listas"]:
        raise salir("Las listas de referencia no cumplen D75.")
    if args.etapa == "reporte":
        rehacer_salidas(par, version, git, args.etapa, elegidas, medidas_a, info, subs, verif, None, inicio, s20, s17)
        print(f"Listo. Reporte: {REPORTE}", flush=True)
        return

    etapa = args.etapa
    for m in modelos:
        for v in variables:
            c = elegidas[(v, m)]
            if etapa == "listas":
                nombres = {x: (x, info[(v, x)]["firma"], {"codigos_por_vuelta": info[(v, x)]["codigos"]}, None)
                           for x in par["listas_paso_2"]}
            else:
                nombres = {s: (sub["nombre_lista"], sub["firma"],
                               {"variables": sub["variables"], "codigos": sub["codigos"], "columnas": sub["columnas"]}, sub)
                           for (vs, s), sub in subs.items() if vs == v}
            pendientes = []
            for nombre, (lista, la_firma, _, _) in nombres.items():
                ruta = carpeta_de(etapa, par) / nombre_archivo(v, m, nombre)
                e = estado(ruta, etapa, v, c, nombre, la_firma, par, version)
                if e == "distinta":
                    raise salir(f"{ruta} se hizo con otra combinación, otra lista, otra semilla, otra versión de las tablas "
                                "u otro número de procesadores (H47): muévala fuera de la carpeta antes de seguir.")
                if e == "falta":
                    pendientes.append(nombre)
            if not pendientes:
                print(f"{v}, {NOMBRE_MODELO[m]}: ya está todo guardado.", flush=True)
                continue
            print(f"{v}, {NOMBRE_MODELO[m]} ({c['codigo']}: {s20.mostrar_valores(c)}): {len(pendientes)} por entrenar.",
                  flush=True)
            vd = s17.preparar_variable(datos, v)
            y = vd["y"].astype(np.float64)

            def cerrar(nombre, prob, filas_v, vc, vv):
                lista, la_firma, detalle, _ = nombres[nombre]
                medidas = s20.medir(y, prob, vd["pliegue"], par, s18) if vc["probabilidades"] else {}
                vc["sklearn"] = bool(medidas) and s20.coincide_sklearn(y, prob, medidas)
                for k2, ok in {**vv, **vc}.items():
                    verif[k2] = verif.get(k2, True) and ok
                if not all({**vv, **vc}.values()):
                    raise salir(f"Falló una verificación en {v} {m} {nombre}: no se guardó.")
                for r, a, b in zip(filas_v, medidas["AUPRC_vueltas"], medidas["AUROC_vueltas"]):
                    r.update(AUPRC=a, AUROC=b)
                guardar(etapa, nombre, la_firma, detalle, c, vd, prob, filas_v, medidas, {**vv, **vc}, par, git, version,
                        huellas)
                print(f"    {nombre}: AUPRC {medidas['AUPRC']:.4f} (error estándar {medidas['EE']:.4f}), AUROC "
                      f"{medidas['AUROC']:.3f}, pendiente {medidas['pendiente']:.2f}, {medidas['ceros']} casos en 0",
                      flush=True)

            if m == "LR":
                trabajos, preparadas = [], {}
                for nombre in pendientes:
                    lista, _, _, sub = nombres[nombre]
                    vueltas, vv = preparar(vd, datos, col, par, s20, s17, lista, True, sub)
                    if not all(vv.values()):
                        raise salir(f"Falló una verificación de las matrices de {v} {nombre}: no se entrenó.")
                    preparadas[nombre] = (vueltas, vv)
                    trabajos += [((nombre, vt["pliegue"]), c, vt) for vt in vueltas]
                resultados = entrenar_lasso(trabajos, par, s20, s17)
                for nombre in pendientes:
                    vueltas, vv = preparadas[nombre]
                    prob, filas_v, vc = armar_lasso(c, vd, vueltas, resultados, nombre, par, s20)
                    cerrar(nombre, prob, filas_v, vc, vv)
                del trabajos, preparadas, resultados
            else:
                for nombre in pendientes:
                    lista, _, _, sub = nombres[nombre]
                    print(f"  {nombre}", flush=True)
                    vueltas, vv = preparar(vd, datos, col, par, s20, s17, lista, False, sub)
                    if not all(vv.values()):
                        raise salir(f"Falló una verificación de las matrices de {v} {nombre}: no se entrenó.")
                    prob, filas_v, vc, _ = s20.entrenar(c, vd, vueltas, par, s17)
                    cerrar(nombre, prob, filas_v, vc, vv)
                    del vueltas
            rehacer_salidas(par, version, git, etapa, elegidas, medidas_a, info, subs, verif, None, inicio, s20, s17)
    rehacer_salidas(par, version, git, etapa, elegidas, medidas_a, info, subs, verif, None, inicio, s20, s17)
    print(f"Listo en {(time.time() - inicio) / 60:.1f} minutos. Reporte: {REPORTE}", flush=True)


if __name__ == "__main__":
    main()
