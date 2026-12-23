"""El XGBoost del script 25 con un procesador por ajuste y muchos ajustes a la vez (actividad 3.3, script 27).

El script 25 (D87) entrena XGBoost una combinación tras otra, y reparte cada ajuste entre los 50 procesadores de la 3.2. En
cada nivel de cada árbol esos 50 procesadores se esperan entre sí. Cuando otros usuarios llenan el servidor, siempre hay uno
que llega tarde, y el ajuste se frena unas 30 veces (H51). Este script hace los mismos ajustes de otra manera: cada uno en su
propio proceso y con un solo procesador, hasta 50 a la vez, como ya corre el LASSO (D83). Así ninguno espera a otro (D91).

No decide nada. Usa las combinaciones, los conjuntos, los pliegues, la semilla, las matrices y las verificaciones de los
scripts 17, 20, 21 y 25, y deja las tablas que dejaría el 25, en la misma carpeta. El 25 no se modifica: sigue calculando las
métricas, las elecciones, los veredictos y sus reportes.

  1. Control. El número de procesadores no debería cambiar las probabilidades: en el servidor, con todos los casos, XGBoost
     dio exactamente lo mismo con 50, 40 y 1, pero se midió en una sola vuelta (H47). Antes de entrenar nada se comprueba en
     20: la combinación que el script 20 eligió para cada variable con la lista A, en las cinco vueltas, entrenada aquí con un
     procesador, debe dar las probabilidades que el script 20 guardó con 50. Si alguna difiere en más de 1e-12, el control no
     pasa, y la etapa ajuste no entrena nada.
  2. Ajuste. Las combinaciones de XGBoost que le faltan al 25 en los conjuntos pedidos: todas las combinaciones y vueltas
     pendientes de una variable a la vez, las más largas primero. Cada proceso devuelve los valores de su modelo y las medidas
     de la matriz que recibió, y se comprueba que sean los de su combinación, su conjunto y su vuelta. Cada combinación se
     guarda apenas tiene sus cinco vueltas.
  3. Salida. Cada tabla queda como las del 25, y en su detalle dice además cómo se entrenó: este script y su huella, un
     procesador por ajuste, cuántos a la vez y el tiempo de procesador de cada vuelta. Su dato «procesadores» es el parámetro
     de la 3.2, el que revisan el 25 y su prueba. Quedan también las predicciones del control, fuera de Git, y
     reportes/27_control.csv y 27_xgboost_en_procesos.md, rehechos desde las tablas guardadas.

Etapas: control, ajuste (con --conjuntos y --variables) y reporte (rehace el reporte de este script). Si la ejecución se
corta, el mismo comando sigue con lo que falta. Una tabla hecha con otra combinación, otro conjunto, otra semilla u otra
versión de las tablas detiene la ejecución, como en el 25.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65 y dentro de tmux):
    python 3.3_hiperparametros_subconjunto/scripts/27_xgboost_en_procesos.py --etapa control
    python 3.3_hiperparametros_subconjunto/scripts/27_xgboost_en_procesos.py --etapa ajuste --conjuntos K10,NUCLEO,HIPOTESIS
"""

import argparse
import hashlib
import importlib.util
import json
import os
import platform
import time
import warnings
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import xgboost
from joblib import Parallel, delayed

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
SCRIPT_25 = ACTIVIDAD / "scripts" / "25_ajuste_conjuntos.py"
REPORTE = ACTIVIDAD / "reportes" / "27_xgboost_en_procesos.md"
CSV_CONTROL = ACTIVIDAD / "reportes" / "27_control.csv"

ETAPAS = ["control", "ajuste", "reporte"]
MODELO = "XGB"
UNO = 1                         # los procesadores de cada ajuste
TOLERANCIA = 1e-12              # la misma con que las pruebas de la 3.3 comparan predicciones
CARPETA_CONTROL = "control_27"  # al lado de la carpeta de predicciones del 25
CAMPOS_CONTROL = ["variable", "codigo", "pliegue", "casos_entrenamiento", "casos_comparados", "columnas", "diferencia_maxima",
                  "casos_que_cambian", "segundos_script_20", "segundos", "segundos_procesador", "memoria_gb", "fecha", "commit"]
TEXTOS = {
    "combinaciones": "Las combinaciones son las del script 20, con sus códigos y valores (D73), y las elegidas, las marcadas en 20_ajuste.csv",
    "listas": "Las listas de referencia y la sin filtro son las que usa el script 25 (D53 y D75)",
    "un_procesador": "Cada ajuste usó un solo procesador: su tiempo de procesador no pasa del de reloj",
    "tablas": "Cada tabla de este script pasó todas las verificaciones del 25: sus matrices, los valores de su modelo leídos de vuelta, la matriz que recibió cada proceso, una probabilidad por caso y sus medidas",
}


# ------------------------------------------------------------------ 1. lo que arma el 25 al empezar
def cargar_modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def preparar_contexto(inicio: float) -> dict:
    """Los scripts, los parámetros, las combinaciones, las elegidas del 20, las tablas y los conjuntos, con las funciones y en
    el orden del script 25, que no se modifica."""
    s25 = cargar_modulo("script_25", SCRIPT_25)
    s22, s21, s20, s17, s18 = s25.cargar_scripts()
    par = s25.cargar_parametros(s21, s20, s17, s18)
    col = s17.cargar_predictoras(par)
    print("Comprobando la versión de las tablas y las elegidas del script 20...", flush=True)
    version = s17.comprobar_version()
    git = s20.estado_git()
    h25, h22 = s17.sha256(SCRIPT_25), s17.sha256(s25.SCRIPT_22)
    huellas = {"27": s17.sha256(Path(__file__)), "25": h25, "21": s17.sha256(s25.SCRIPT_21), "20": s17.sha256(s21.SCRIPT_20),
               "17": s17.sha256(s20.SCRIPT_17), "18": s17.sha256(s20.SCRIPT_18),
               "metricas": hashlib.sha256(f"{h25}|{h22}".encode()).hexdigest()}
    combos = s20.todas_las_combinaciones(par)
    elegidas_20, _ = s21.comprobar_elegidas(s20, s17, par, version)
    verif = {"combinaciones": s20.verificar_combinaciones(combos, par)}
    datos = s17.cargar_datos(par, col)
    print(f"Tablas leídas: {s17.fmt(len(datos['casos']))} casos y {s17.fmt(datos['pares'])} pares caso–código "
          f"({time.time() - inicio:.0f} s).", flush=True)
    conjuntos, verif["listas"] = s25.definir_conjuntos(par, datos, col, s21)
    if not all(verif.values()):
        raise SystemExit("Las combinaciones o las listas no cumplen sus reglas: revise el script 25.")
    return {"s25": s25, "s22": s22, "s21": s21, "s20": s20, "s17": s17, "s18": s18, "par": par, "col": col, "datos": datos,
            "conjuntos": conjuntos, "combos": combos, "elegidas_20": elegidas_20, "version": version, "git": git,
            "huellas": huellas, "verif": verif}


# ------------------------------------------------------------------ 2. un ajuste, en su propio proceso
def ajustar_xgb(clave: tuple, modelo, X_ent, y_ent, X_val) -> dict:
    """Entrena sin el pliegue y predice el pliegue, con el modelo que arma el script 20 y un solo procesador (n_jobs = 1).
    Devuelve también las medidas de lo que recibió, para comprobar que es la matriz de su conjunto y su vuelta. Solo usa
    bibliotecas."""
    recibio = [*X_ent.shape, X_ent.nnz, y_ent.sum(), *X_val.shape, X_val.nnz]
    inicio, procesador = time.perf_counter(), time.process_time()
    with warnings.catch_warnings(record=True) as avisos:
        warnings.simplefilter("always")
        modelo.fit(X_ent, y_ent)
        p = modelo.predict_proba(X_val)[:, 1]
    segundos, segundos_procesador = time.perf_counter() - inicio, time.process_time() - procesador
    try:
        import resource
        memoria = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 ** 2
    except ImportError:  # Windows
        memoria = float("nan")
    return {"clave": clave, "p": p, "segundos": segundos, "segundos_procesador": segundos_procesador, "memoria_gb": memoria,
            "parametros": modelo.get_params(), "recibio": [int(x) for x in recibio],
            "avisos": sorted({f"{a.category.__name__}: {str(a.message)[:150]}" for a in avisos})}


def medidas_matriz(vt: dict) -> list[int]:
    """Lo que debe recibir el proceso de una vuelta: casos, columnas, valores y reingresos del entrenamiento, y casos,
    columnas y valores de la validación."""
    return [int(x) for x in (*vt["X_ent"].shape, vt["X_ent"].nnz, vt["y_ent"].sum(), *vt["X_val"].shape, vt["X_val"].nnz)]


def tarea(clave: tuple, c: dict, vt: dict, ctx: dict) -> tuple:
    modelo = ctx["s20"].crear_modelo(ctx["s17"], c, ctx["par"], vt["columnas"])
    modelo.set_params(n_jobs=UNO)
    return clave, modelo, vt["X_ent"], vt["y_ent"], vt["X_val"]


def trabajo(t: tuple) -> float:
    """Cuánto trabajo pide un ajuste, más o menos: árboles, niveles y valores que recorre. Solo ordena las tareas."""
    p = t[1].get_params()
    return p["n_estimators"] * p["max_depth"] * p["subsample"] * t[2].nnz


def en_procesos(tareas: list[tuple], a_la_vez: int):
    """Hasta a_la_vez ajustes a la vez, cada uno en su proceso, los más largos primero; entrega cada resultado apenas llega.
    Las matrices pasan por la memoria compartida (/dev/shm), de solo lectura y sin copiarse en cada proceso, como en el 25."""
    tareas = sorted(tareas, key=lambda t: (-trabajo(t), t[0]))
    n = max(1, min(a_la_vez, len(tareas)))
    carpeta = "/dev/shm" if os.path.isdir("/dev/shm") else None
    print(f"    {len(tareas)} ajustes de XGBoost con un procesador cada uno, {n} a la vez...", flush=True)
    for i, r in enumerate(Parallel(n_jobs=n, backend="loky", return_as="generator_unordered", temp_folder=carpeta,
                                   max_nbytes="1M", mmap_mode="r")(delayed(ajustar_xgb)(*t) for t in tareas), 1):
        nombre, codigo, k = r["clave"]
        print(f"    {nombre} {codigo}, vuelta {k}: {r['segundos']:.1f} s ({i} de {len(tareas)})", flush=True)
        yield r


def valores_y_matriz(r: dict, c: dict, vt: dict, ctx: dict) -> bool:
    """Los valores leídos de vuelta desde el modelo son los de la combinación y los fijos de la 3.2, con un procesador, y el
    proceso recibió la matriz de este conjunto y esta vuelta."""
    esperado = {**ctx["s20"].esperado(c, ctx["par"], vt["columnas"]), "n_jobs": UNO}
    return all(r["parametros"].get(k, "falta") == x for k, x in esperado.items()) and r["recibio"] == medidas_matriz(vt)


def solo_uno(segundos: float, segundos_procesador: float) -> bool:
    """Con un solo procesador, el tiempo de procesador no puede pasar del de reloj (con un margen por cómo mide el sistema)."""
    return segundos_procesador <= 1.05 * segundos + 0.5


# ------------------------------------------------------------------ 3. el control
def cientifico(x: float, decimales: int = 1) -> str:
    return f"{x:.{decimales}e}".replace(".", ",")


def ruta_control(par: dict, v: str, c: dict) -> Path:
    return par["carpeta_conjuntos"].parent / CARPETA_CONTROL / f"{v}__{c['codigo']}.parquet"


def identidad_control(ctx: dict, v: str, c: dict) -> dict:
    """Con qué se hizo el control de una variable. Si algo cambia, hay que repetirlo."""
    tabla_20 = ctx["par"]["carpeta_ajuste"] / ctx["s20"].nombre_archivo(v, c)
    return {"etapa": "control", "variable": v, "codigo": c["codigo"], "valores": json.dumps(c["valores"]),
            "lista": ctx["par"]["lista_ajuste"], "semilla": str(ctx["par"]["semilla"]), "procesadores_por_ajuste": str(UNO),
            "version_tablas": ctx["version"]["version"], "tabla_20": ctx["s25"].huella_archivo(tabla_20),
            "script_27": ctx["huellas"]["27"], "script_20": ctx["huellas"]["20"], "script_17": ctx["huellas"]["17"],
            "xgboost": xgboost.__version__}


def leer_control(ctx: dict) -> dict[str, list[dict]]:
    """variable → las vueltas del control que están al día."""
    salida = {}
    for v in ctx["par"]["variables"]:
        c = ctx["elegidas_20"][(v, MODELO)]
        ruta = ruta_control(ctx["par"], v, c)
        if ruta.exists():
            meta = ctx["s25"].leer_meta(ruta)
            if all(meta.get(k) == x for k, x in identidad_control(ctx, v, c).items()):
                salida[v] = [{**f, "fecha": meta["fecha"], "commit": meta["commit"]} for f in json.loads(meta["vueltas"])]
    return salida


def resumen_control(ctx: dict) -> dict:
    """Si están las cinco vueltas de las cuatro variables, y cuáles difieren."""
    control = leer_control(ctx)
    k5 = list(range(1, ctx["par"]["pliegues"] + 1))
    completo = all([f["pliegue"] for f in control.get(v, [])] == k5 for v in ctx["par"]["variables"])
    distintas = [f"{v} vuelta {f['pliegue']} ({cientifico(f['diferencia_maxima'])})" for v, fs in control.items() for f in fs
                 if not f["diferencia_maxima"] <= TOLERANCIA]
    return {"control": control, "completo": completo, "distintas": distintas, "pasa": completo and not distintas}


def etapa_control(ctx: dict, variables: list[str], pliegues: list[int], a_la_vez: int) -> None:
    par, s20, s17, s25 = ctx["par"], ctx["s20"], ctx["s17"], ctx["s25"]
    guardado = leer_control(ctx)
    tareas, preparadas, llegadas = [], {}, {}
    for v in variables:
        c = ctx["elegidas_20"][(v, MODELO)]
        if set(pliegues) <= {f["pliegue"] for f in guardado.get(v, [])}:
            print(f"{v} {c['codigo']}: el control ya está guardado.", flush=True)
            continue
        print(f"{v} {c['codigo']} ({s20.mostrar_valores(c)}), la elegida del script 20: armando las matrices con la lista "
              f"{par['lista_ajuste']}...", flush=True)
        vd = s17.preparar_variable(ctx["datos"], v)
        vueltas, vv = s20.preparar_vueltas(vd, ctx["datos"], ctx["col"], par, s17, False, pliegues)
        if not all(vv.values()):
            raise SystemExit(f"Falló una verificación de las matrices de {v}: no se entrenó.")
        preparadas[v] = (c, vd, vueltas)
        tareas += [tarea((v, c["codigo"], vt["pliegue"]), c, vt, ctx) for vt in vueltas]
    if not tareas:
        return
    for r in en_procesos(tareas, a_la_vez):
        v, codigo, k = r["clave"]
        llegadas.setdefault(v, {})[k] = r
        if len(llegadas[v]) == len(pliegues):
            c, vd, vueltas = preparadas.pop(v)
            guardar_control(ctx, v, c, vd, vueltas, llegadas.pop(v))


def guardar_control(ctx: dict, v: str, c: dict, vd: dict, vueltas: list[dict], resultados: dict) -> None:
    """Compara cada vuelta con la tabla del script 20, caso por caso, y guarda las predicciones y lo que dio."""
    par, s20 = ctx["par"], ctx["s20"]
    ruta_20 = par["carpeta_ajuste"] / s20.nombre_archivo(v, c)
    tabla_20 = pd.read_parquet(ruta_20).set_index("ID_EGRESO")
    segundos_20 = {f["pliegue"]: f["segundos"] for f in json.loads(s20.leer_meta(ruta_20)["vueltas"])}
    prob, filas = np.full(len(vd["idx"]), np.nan), []
    for vt in vueltas:
        k, r = vt["pliegue"], resultados[vt["pliegue"]]
        if not valores_y_matriz(r, c, vt, ctx):
            raise SystemExit(f"Control de {v}, vuelta {k}: el modelo o la matriz no son los de {c['codigo']}: no se guardó.")
        p = r["p"].astype(np.float64)
        prob[vt["valid_idx"]] = p
        antes = tabla_20.reindex(vd["id_egreso"][vt["valid_idx"]])
        if not bool((antes["PLIEGUE"] == k).all()):  # un caso que falta en la del 20 también cae aquí (NaN ≠ k)
            raise SystemExit(f"Control de {v}, vuelta {k}: la tabla del script 20 no tiene los mismos casos en ese pliegue.")
        dif = np.abs(p - antes["PROBABILIDAD"].to_numpy(np.float64))
        filas.append({"pliegue": k, "casos_entrenamiento": len(vt["y_ent"]), "casos_comparados": len(p),
                      "columnas": vt["columnas"], "diferencia_maxima": float(dif.max()), "casos_que_cambian": int((dif > 0).sum()),
                      "segundos_script_20": segundos_20[k], "segundos": round(r["segundos"], 1),
                      "segundos_procesador": round(r["segundos_procesador"], 1), "memoria_gb": round(r["memoria_gb"], 1)})
    ruta = ruta_control(par, v, c)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    con = np.isfinite(prob)  # con --vueltas, solo los casos de las vueltas pedidas
    tabla = pa.table({"ID_EGRESO": np.asarray(vd["id_egreso"])[con], "PLIEGUE": vd["pliegue"][con].astype(np.int8),
                      "PROBABILIDAD": prob[con]})
    meta = {**identidad_control(ctx, v, c), "vueltas": json.dumps(filas), "commit": ctx["git"][0],
            "cambios_sin_confirmar": ctx["git"][1], "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "numpy": np.__version__, "joblib": joblib.__version__}
    temporal = ruta.with_name(ruta.name + f".{os.getpid()}.tmp")
    pq.write_table(tabla.replace_schema_metadata(meta), temporal)
    os.replace(temporal, ruta)
    print(f"  {v} {c['codigo']}: mayor diferencia con el script 20, {cientifico(max(f['diferencia_maxima'] for f in filas))}; cambian "
          f"{sum(f['casos_que_cambian'] for f in filas)} de {sum(f['casos_comparados'] for f in filas)} casos.", flush=True)


# ------------------------------------------------------------------ 4. el ajuste
def cerrar(ctx: dict, v: str, cj: str, c: dict, vd: dict, y: np.ndarray, vueltas: list[dict], vv: dict, resultados: dict,
           a_la_vez: int) -> None:
    """Junta las vueltas de una combinación, la mide, la verifica y la guarda como el script 25 (sus funciones entrenar, del
    20, y cerrar), y agrega al detalle cómo se entrenó."""
    par, s20, s25, cjd = ctx["par"], ctx["s20"], ctx["s25"], ctx["conjuntos"][(v, cj)]
    n = len(vd["idx"])
    prob, asignadas = np.full(n, np.nan), np.zeros(n, dtype=np.int64)
    filas = []
    for vt in vueltas:
        r = resultados[vt["pliegue"]]
        if not valores_y_matriz(r, c, vt, ctx):  # se revisa antes de usar el resultado
            raise SystemExit(f"Falló una verificación en {v} {cj} {c['codigo']}, vuelta {vt['pliegue']}: el modelo o la matriz no "
                             "son los suyos; no se guardó.")
        prob[vt["valid_idx"]] = r["p"]
        asignadas[vt["valid_idx"]] += 1
        filas.append({"pliegue": vt["pliegue"], "casos_entrenamiento": len(vt["y_ent"]),
                      "reingresos_entrenamiento": int(vt["y_ent"].sum()), "casos_validacion": len(vt["valid_idx"]),
                      "columnas": vt["columnas"], "codigos": vt["codigos"], "columnas_por_pregunta": None,
                      "segundos": round(r["segundos"], 1), "memoria_gb": round(r["memoria_gb"], 1), "iteraciones": None,
                      "llego_a_la_solucion": None, "columnas_con_peso": None, "candidatas_con_peso": None,
                      "avisos": " / ".join(r["avisos"])})
    vc = {"valores": True,  # la revisión de arriba, en las cinco vueltas
          "una_por_caso": bool((asignadas == 1).all()) and not pd.Index(vd["id_egreso"]).duplicated().any(),
          "probabilidades": bool(np.isfinite(prob).all() and (prob >= 0).all() and (prob <= 1).all())}
    medidas = s20.medir(y, prob, vd["pliegue"], par, ctx["s18"]) if vc["probabilidades"] else {}
    vc["sklearn"] = bool(medidas) and s20.coincide_sklearn(y, prob, medidas)
    todas = {**vv, **vc}
    if not all(todas.values()):
        raise SystemExit(f"Falló una verificación en {v} {cj} {c['codigo']} ({', '.join(k for k, ok in todas.items() if not ok)}): "
                         "no se guardó.")
    for f, a, b in zip(filas, medidas["AUPRC_vueltas"], medidas["AUROC_vueltas"]):
        f.update(AUPRC=a, AUROC=b)
    detalle = {"base": cjd["base"], "forma": cjd["forma"], "variables": cjd["sub"]["variables"] if cjd["sub"] else None,
               "codigos_por_vuelta": [vt["codigos"] for vt in vueltas], "columnas_por_vuelta": [vt["columnas"] for vt in vueltas],
               "tramos": None,
               "entrenamiento": {"script": Path(__file__).name, "script_27": ctx["huellas"]["27"], "procesadores_por_ajuste": UNO,
                                 "ajustes_a_la_vez": a_la_vez,
                                 "segundos": [round(resultados[vt["pliegue"]]["segundos"], 1) for vt in vueltas],
                                 "segundos_procesador": [round(resultados[vt["pliegue"]]["segundos_procesador"], 1) for vt in vueltas]}}
    s25.guardar(v, cj, cjd, c, vd, prob, filas, medidas, todas, detalle, par, ctx["git"], ctx["version"], ctx["huellas"])
    print(f"    {v} {cj} {c['codigo']}: AUPRC {medidas['AUPRC']:.4f} (error estándar {medidas['EE']:.4f}), AUROC "
          f"{medidas['AUROC']:.3f}, pendiente {medidas['pendiente']:.2f}", flush=True)


def etapa_ajuste(ctx: dict, variables: list[str], pedidos: list[str], a_la_vez: int, inicio: float) -> None:
    par, s25, s20, s17 = ctx["par"], ctx["s25"], ctx["s20"], ctx["s17"]
    por_codigo = {c["codigo"]: c for c in ctx["combos"][MODELO]}
    for v in variables:
        pend = {}
        for cj in pedidos:
            d = ctx["conjuntos"][(v, cj)]
            if d["igual_a"] is not None:  # el núcleo igual al K10 no se entrena (D87)
                continue
            for c in ctx["combos"][MODELO]:
                ruta = par["carpeta_conjuntos"] / s25.nombre_archivo(v, cj, c["codigo"])
                e = s25.estado(ruta, v, cj, c, d, par, ctx["version"])
                if e == "distinta":
                    raise SystemExit(f"{ruta} se hizo con otra combinación, otro conjunto, otra semilla u otra versión de las "
                                     "tablas: muévala fuera de la carpeta antes de seguir.")
                if e == "falta":
                    pend.setdefault(cj, []).append(c)
        if not pend:
            print(f"{v}, XGBoost: ya está todo guardado en {', '.join(pedidos)}.", flush=True)
            continue
        print(f"{v}, XGBoost: " + "; ".join(f"{cj} {len(cs)}" for cj, cs in pend.items()) + " por entrenar.", flush=True)
        vd = s17.preparar_variable(ctx["datos"], v)
        y = vd["y"].astype(np.float64)
        preparadas, tareas, llegadas = {}, [], {}
        for cj, cs in pend.items():
            print(f"  {cj}: armando las matrices de las {par['pliegues']} vueltas...", flush=True)
            vueltas, vv = s25.preparar_conjunto(vd, ctx["datos"], ctx["col"], par, ctx["s21"], s20, s17, ctx["conjuntos"][(v, cj)], False)
            if not all(vv.values()):
                raise SystemExit(f"Falló una verificación de las matrices de {v} {cj}: no se entrenó.")
            preparadas[cj] = (vueltas, vv)
            tareas += [tarea((cj, c["codigo"], vt["pliegue"]), c, vt, ctx) for c in cs for vt in vueltas]
        for r in en_procesos(tareas, a_la_vez):
            cj, codigo, k = r["clave"]
            llegadas.setdefault((cj, codigo), {})[k] = r
            if len(llegadas[(cj, codigo)]) == par["pliegues"]:
                cerrar(ctx, v, cj, por_codigo[codigo], vd, y, *preparadas[cj], llegadas.pop((cj, codigo)), a_la_vez)
        del preparadas, tareas
        r25 = s25.rehacer_salidas(ctx, dict(ctx["verif"]), None, inicio, "ajuste, con XGBoost entrenado por el script 27")
        for cj in pend:
            e = r25["eleg"].get((v, cj, MODELO))
            if e:
                print(f"{v} {cj}, XGBoost: la mejor es {e['mejor']}; se elige {e['elegida']}.", flush=True)
        escribir_salidas(ctx, None, inicio, "ajuste")


# ------------------------------------------------------------------ 5. el reporte de este script
def tablas_xgb(ctx: dict) -> list[dict]:
    """Las tablas de XGBoost que hay en la carpeta del 25, con quién las entrenó."""
    s25, par = ctx["s25"], ctx["par"]
    esperado = s25.esperadas(ctx["conjuntos"], {MODELO: ctx["combos"][MODELO], "LR": [], "RF": []})
    salida = []
    for (v, cj, codigo), (c, d) in esperado.items():
        ruta = par["carpeta_conjuntos"] / s25.nombre_archivo(v, cj, codigo)
        if s25.estado(ruta, v, cj, c, d, par, ctx["version"]) == "guardada":
            meta = s25.leer_meta(ruta)
            e = json.loads(meta["detalle"]).get("entrenamiento") or {}
            salida.append({"variable": v, "conjunto": cj, "codigo": codigo, "de_este": "script_27" in e, "entrenamiento": e,
                           "verificaciones": json.loads(meta["verificaciones"])})
    return salida


def escribir_salidas(ctx: dict, fallo: str | None, inicio: float, etapa: str) -> dict:
    """Rehace 27_control.csv y el reporte desde las tablas guardadas."""
    s20, s25, par = ctx["s20"], ctx["s25"], ctx["par"]
    num, entero, tabla, vc = s20.num, s20.entero_txt, s20.tabla_md, s20.valor_csv
    rc = resumen_control(ctx)
    codigo_de = {v: ctx["elegidas_20"][(v, MODELO)]["codigo"] for v in par["variables"]}
    s20.escribir_csv(CSV_CONTROL, CAMPOS_CONTROL, [
        {**{k: vc(f[k]) for k in CAMPOS_CONTROL if k in f}, "variable": v, "codigo": codigo_de[v],
         "diferencia_maxima": cientifico(f["diferencia_maxima"], 3)} for v, fs in rc["control"].items() for f in fs])
    tablas = tablas_xgb(ctx)
    propias = [t for t in tablas if t["de_este"]]
    medidos = [(f["segundos"], f["segundos_procesador"]) for fs in rc["control"].values() for f in fs]
    medidos += [x for t in propias for x in zip(t["entrenamiento"]["segundos"], t["entrenamiento"]["segundos_procesador"])]
    verif = {**ctx["verif"], "un_procesador": all(solo_uno(a, b) for a, b in medidos),
             "tablas": all(all(t["verificaciones"].values()) for t in propias)}
    git, version = ctx["git"], ctx["version"]
    lin = ["# XGBoost con un procesador por ajuste (script 27)", "",
           f"Última ejecución: etapa `{etapa}`, el {datetime.now():%Y-%m-%d %H:%M}, en {num((time.time() - inicio) / 60, 1)} "
           f"minutos. Commit del código: `{git[0]}` (cambios sin confirmar en los scripts o las reglas de la 3.2 o la 3.3: "
           f"{git[1]}). Tablas para los modelos: versión {version['version']} del {version['fecha']}. Python "
           f"{platform.python_version()}, XGBoost {xgboost.__version__}, joblib {joblib.__version__}. Semilla {par['semilla']}.", "",
           "Entrena el XGBoost del script 25 con un procesador por ajuste y muchos ajustes a la vez, para que la carga de otros "
           "usuarios no lo frene (D91). Las combinaciones, los conjuntos, los pliegues y la semilla son los del 25, que calcula "
           "las métricas y los veredictos en `25_ajuste_conjuntos.md`. Ninguna cifra sale del conjunto de prueba.", ""]
    if fallo:
        lin += [f"**Esta ejecución se detuvo:** {fallo}", ""]
    lin += ["## 1. El control: un procesador frente a los del script 20", "",
            f"La combinación que eligió el script 20 en cada variable, con la lista {par['lista_ajuste']} y el hospital, entrenada "
            f"otra vez con un procesador y comparada caso por caso con la tabla que guardó el script 20 con {par['procesadores']}. "
            "Pasa si están las cinco vueltas de las cuatro variables y ninguna probabilidad difiere en más de 1 × 10⁻¹².", ""]
    filas = []
    for v in par["variables"]:
        fs = rc["control"].get(v, [])
        if not fs:
            filas.append([f"`{v}`", codigo_de[v], "ninguna", "", "", "", "", "", ""])
            continue
        suma = lambda k: sum(f[k] for f in fs)
        filas.append([f"`{v}`", codigo_de[v], ", ".join(str(f["pliegue"]) for f in fs), entero(suma("casos_comparados")),
                      cientifico(max(f["diferencia_maxima"] for f in fs)), entero(suma("casos_que_cambian")),
                      num(suma("segundos_script_20") / 60 / len(fs), 1), num(suma("segundos") / 60 / len(fs), 1),
                      num(suma("segundos_procesador") / 60 / len(fs), 1)])
    lin += [tabla(["Variable", "Combinación", "Vueltas", "Casos comparados", "Mayor diferencia", "Casos que cambian",
                   f"Minutos por vuelta en el script 20 ({par['procesadores']} procesadores)", "Minutos por vuelta, de reloj (uno)",
                   "Minutos por vuelta, de procesador (uno)"], filas), "",
            "**El control pasa.**" if rc["pasa"] else "**El control no pasa:** " + "; ".join(rc["distintas"]) + "."
            if rc["distintas"] else "**El control está incompleto:** la etapa ajuste no entrena nada hasta que estén las 20 vueltas.", ""]
    lin += ["## 2. Verificaciones", ""]
    lin += [f"- {'✓' if ok else '✗ FALLÓ:'} {TEXTOS[k]}" for k, ok in verif.items()]
    lin += ["", "## 3. Quién entrenó cada tabla de XGBoost", "",
            "Las tablas de los conjuntos del script 25. Las que ya había entrenado el 25 se conservan. Las horas de procesador "
            "suman las cinco vueltas de las combinaciones de este script.", ""]
    filas = []
    for (v, cj), d in ctx["conjuntos"].items():
        if d["igual_a"] or MODELO not in s25.modelos_de(cj):
            continue
        g = [t for t in tablas if (t["variable"], t["conjunto"]) == (v, cj)]
        e = [t["entrenamiento"] for t in g if t["de_este"]]
        horas = sum(sum(x["segundos_procesador"]) for x in e) / 3600
        filas.append([f"`{v}`", cj, f"{len(g)} de {len(ctx['combos'][MODELO])}", str(len(e)), str(len(g) - len(e)),
                      num(horas, 1) if e else "—", num(max(max(x["segundos"]) for x in e) / 60, 1) if e else "—"])
    lin += [tabla(["Variable", "Conjunto", "Guardadas", "De este script", "Del script 25", "Horas de procesador",
                   "El ajuste más largo (minutos de reloj)"], filas), ""]
    s20.escribir_texto(REPORTE, "\n".join(lin) + "\n")
    return {**rc, "verif": verif, "propias": len(propias), "tablas": len(tablas)}


# ------------------------------------------------------------------ principal
def leer_argumentos(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Entrena el XGBoost del script 25 con un procesador por ajuste (D91).")
    p.add_argument("--etapa", required=True, choices=ETAPAS, help="control, ajuste o reporte")
    p.add_argument("--conjuntos", help="En la etapa ajuste, solo estos conjuntos, separados por coma (por ejemplo, K10,HIPOTESIS)")
    p.add_argument("--variables", help="Solo estas variables, separadas por coma")
    p.add_argument("--vueltas", help="En la etapa control, solo estas vueltas, separadas por coma. El control pasa solo con las cinco")
    p.add_argument("--procesos", type=int, help="Cuántos ajustes a la vez; si no se dice, los procesadores de la 3.2")
    return p.parse_args(argv)


def main(argv=None) -> None:
    args = leer_argumentos(argv)
    inicio = time.time()
    print(f"Etapa {args.etapa}, XGBoost con un procesador por ajuste.", flush=True)
    ctx = preparar_contexto(inicio)
    par, s25 = ctx["par"], ctx["s25"]
    validos = [cj for cj in par["conjuntos"] if MODELO in s25.modelos_de(cj)]
    variables = args.variables.split(",") if args.variables else par["variables"]
    pedidos = args.conjuntos.split(",") if args.conjuntos else validos
    k5 = list(range(1, par["pliegues"] + 1))
    pliegues = sorted({int(k) for k in args.vueltas.split(",")}) if args.vueltas else k5
    a_la_vez = args.procesos or par["procesadores"]
    if set(variables) - set(par["variables"]) or set(pedidos) - set(validos) or set(pliegues) - set(k5) or a_la_vez < 1:
        raise SystemExit(f"Variables: {', '.join(par['variables'])}; conjuntos con XGBoost: {', '.join(validos)}; vueltas: 1 a "
                         f"{par['pliegues']}; --procesos, 1 o más.")
    if args.etapa == "control":
        etapa_control(ctx, variables, pliegues, a_la_vez)
        r = escribir_salidas(ctx, None, inicio, "control")
        if r["distintas"]:
            raise SystemExit(f"El control no pasa: {'; '.join(r['distintas'])}. Revise {REPORTE}.")
        print("El control pasa: las 20 vueltas dan las probabilidades del script 20." if r["pasa"] else
              "Las vueltas pedidas dan las probabilidades del script 20; el control pasa cuando estén las 20.", flush=True)
    elif args.etapa == "ajuste":
        rc = resumen_control(ctx)
        if not rc["pasa"]:
            raise SystemExit("No se entrena nada: antes tiene que pasar la etapa control, completa y con este mismo script ("
                             + ("distintas: " + "; ".join(rc["distintas"]) if rc["distintas"] else
                                f"hay {sum(len(fs) for fs in rc['control'].values())} de 20 vueltas") + ").")
        etapa_ajuste(ctx, variables, pedidos, a_la_vez, inicio)
        r = escribir_salidas(ctx, None, inicio, "ajuste")
    else:
        r = escribir_salidas(ctx, None, inicio, "reporte")
    if not all(r["verif"].values()):
        raise SystemExit(f"Falló una verificación: {', '.join(k for k, ok in r['verif'].items() if not ok)}. Revise {REPORTE}.")
    print(f"Listo en {(time.time() - inicio) / 60:.1f} minutos. Reporte: {REPORTE}", flush=True)


if __name__ == "__main__":
    main()
