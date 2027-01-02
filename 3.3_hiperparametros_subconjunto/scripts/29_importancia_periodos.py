"""La importancia de cada variable por período (actividad 3.3, script 29).

Responde a la revisión del profesor guía del 30 de diciembre de 2026 (D94): un subconjunto «estable» debería serlo también entre
años. Mide otra vez la importancia por permutación (D76 y D85) con los mismos modelos de la votación, pero por separado en las
altas de 2019 a 2020 y en las de 2021 a 2024, y vota en cada período con la misma regla (D78). Todo con el conjunto de desarrollo
y con el hospital; el conjunto de prueba no se toca.

  1. Modelos. Los 60 de la votación: la combinación elegida de cada variable y modelo (H48), entrenada en cada vuelta con sus cuatro
     pliegues, de todos los años. Se entrenan otra vez porque no se guardaron (D63), y sus predicciones deben ser las que guardó el
     script 20; si no, se detiene. XGBoost va con un procesador por ajuste y sus cinco vueltas a la vez (D91); el LASSO y el Random
     Forest, como en el script 23.
  2. Qué casos. Los del pliegue de validación, separados por el año del alta en los dos períodos de reglas/parametros.csv. Cada
     período se mide con todos sus casos y, aparte, solo con los que tienen completa la ventana de 12 meses (VENTANA_CORTADA = 0).
  3. La caída, con las funciones del script 23. Cada candidata se desordena solo entre los casos que se miden, cinco veces por
     vuelta, y se mira cuánto cae la AUPRC de esos casos. Antes, en cada vuelta, tres caídas medidas con todo el pliegue deben ser las
     que guardó el script 23.
  4. La votación, con las funciones del script 24, en cada período: las 10 primeras de al menos dos de los tres modelos.
  5. La lectura, escrita antes de ver resultados (D94). Una candidata es estable entre períodos si la votación la elige en los dos, con
     todos sus casos. El subconjunto de la tesis no cambia por este resultado: se informa cuáles de las suyas siguen en los dos
     períodos, cuáles no, y las que entran sin ser suyas. La ventana completa no decide nada: ayuda a distinguir si una variable de la
     historia pesa menos por el período o porque le faltan datos.
  6. Salida. Una tabla por variable y modelo con cada caída, fuera de Git, y reportes/29_importancias.csv, 29_registro.csv,
     29_votacion.csv, 29_estabilidad.csv y 29_importancia_periodos.md, rehechos desde las tablas guardadas.

Necesita las tablas del script 23 y los subconjuntos del 24. Si se corta, el mismo comando sigue con lo que falta. Usa los
procesadores de la 3.2: no se corre a la vez que otro script de la 3.3, y sin OMP_NUM_THREADS en el ambiente, porque con 1 XGBoost
predeciría con un solo procesador. Nunca abre el conjunto de prueba.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65 y dentro de tmux):
    python 3.3_hiperparametros_subconjunto/scripts/29_importancia_periodos.py
    python 3.3_hiperparametros_subconjunto/scripts/29_importancia_periodos.py --solo-reporte
"""

import argparse
import importlib.util
import json
import os
import time
import warnings
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from joblib import Parallel, delayed

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
SCRIPT_23 = ACTIVIDAD / "scripts" / "23_importancia.py"
SCRIPT_24 = ACTIVIDAD / "scripts" / "24_votacion.py"
PARAMETROS = ACTIVIDAD / "reglas" / "parametros.csv"
REPORTES = ACTIVIDAD / "reportes"
SUBCONJUNTOS_24 = REPORTES / "24_subconjuntos.csv"
REPORTE = REPORTES / "29_importancia_periodos.md"
CSV_IMPORTANCIAS, CSV_REGISTRO = REPORTES / "29_importancias.csv", REPORTES / "29_registro.csv"
CSV_VOTACION, CSV_ESTABILIDAD = REPORTES / "29_votacion.csv", REPORTES / "29_estabilidad.csv"

CON = "CON"                                     # solo con hospital: es la versión que se evalúa (D88)
TODOS, COMPLETA = "TODOS", "VENTANA COMPLETA"   # los casos de cada período que se miden; lo segundo solo explica
UNO = 1                                         # los procesadores de cada ajuste de XGBoost (D91)
TOLERANCIA_23 = 1e-9                            # las caídas del 23 salen de sus mismas funciones, con los mismos desórdenes
HISTORIA = ["HOSP_PREVIAS", "HOSP_PREVIAS_NO_PLANIF", "DIAS_ULTIMA_HOSP", "CMA_PREVIAS", "SESIONES_PREVIAS", "VENTANA_CORTADA"]
TEXTOS = {
    "periodos": "Cada caso de desarrollo está en un solo período, el de su año de alta, y todos dicen si su ventana de 12 meses está completa",
    "con_reingresos": "En cada vuelta, cada período tiene casos con reingreso y sin él, también con la ventana completa",
    "un_procesador": "Cada ajuste de XGBoost usó un solo procesador (D91)",
    "igual_al_23": "En cada vuelta, tres caídas medidas con todo el pliegue son las que guardó el script 23",
    "mismo_subconjunto": "Con las caídas del script 23, de todos los años, la votación de aquí da el subconjunto estable del script 24",
    "completa": "Cada candidata, grupo o conjunto tiene todas sus repeticiones en las cinco vueltas de cada período, también con la ventana completa",
}


# ------------------------------------------------------------------ 1. scripts, parámetros y entradas
def cargar_modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def leer_periodos(texto: str, s17) -> dict[str, tuple[int, int]]:
    """«2019-2020|2021-2024» → cada período con su primer y su último año."""
    periodos = {}
    for p in s17.separar(texto):
        extremos = p.split("-")
        if len(extremos) != 2 or not all(e.isdigit() for e in extremos) or int(extremos[0]) > int(extremos[1]):
            raise SystemExit(f"periodos_importancia: «{p}» no es un período, como 2019-2020.")
        periodos[p] = (int(extremos[0]), int(extremos[1]))
    if len(periodos) != 2:
        raise SystemExit("periodos_importancia debe traer dos períodos: la estabilidad se lee entre los dos (D94).")
    return periodos


def preparar() -> dict:
    """Lo que arma el script 23 (scripts, parámetros, versión de las tablas, elegidas, casos y candidatas), más los parámetros de la
    votación y los de este script."""
    s23, s24 = cargar_modulo("script_23", SCRIPT_23), cargar_modulo("script_24", SCRIPT_24)
    x = s23.preparar()
    par, s17 = x["par"], x["s17"]
    de_la_votacion = s24.cargar_parametros(s23, s23.cargar_modulo("script_21", s23.SCRIPT_21), x["s20"], s17, x["s18"])
    par.update({n: z for n, z in de_la_votacion.items() if n not in par})
    filas = {f["parametro"]: f["valor"].strip() for f in s17.leer_csv(PARAMETROS)}
    faltan = [n for n in ("periodos_importancia", "carpeta_importancias_periodos") if n not in filas]
    if faltan:
        raise SystemExit(f"Faltan parámetros en {PARAMETROS}: {', '.join(faltan)}.")
    par.update(periodos=leer_periodos(filas["periodos_importancia"], s17), carpeta_periodos=RAIZ / filas["carpeta_importancias_periodos"])
    x["huellas"].update({"29": s17.sha256(Path(__file__)), "24": s17.sha256(SCRIPT_24)})
    x.update(s23=s23, s24=s24, cand={v: c for (v, h), c in s24.cargar_candidatas(par).items() if h == CON})
    x["recortes"] = definir_recortes(x)
    return x


def definir_recortes(x: dict) -> dict:
    """(período, casos) → cuáles de los casos de desarrollo se miden juntos: los del período, por el año del alta, y de ellos, los que
    tienen completa la ventana de 12 meses."""
    casos = x["datos"]["casos"]
    t = pd.read_parquet(x["s17"].CASOS, columns=["ID_EGRESO", "ANIO_ALTA"])
    anio, cortada = t["ANIO_ALTA"].to_numpy(), casos["VENTANA_CORTADA"].to_numpy(dtype=np.float64)
    del_periodo = {p: (anio >= desde) & (anio <= hasta) for p, (desde, hasta) in x["par"]["periodos"].items()}
    x["verif"]["periodos"] = bool(np.array_equal(t["ID_EGRESO"].to_numpy(), casos["ID_EGRESO"].to_numpy())
                                  and (sum(z.astype(int) for z in del_periodo.values()) == 1).all() and np.isin(cortada, [0, 1]).all())
    recortes = {(p, c): z & (cortada == 0) if c == COMPLETA else z for p, z in del_periodo.items() for c in (TODOS, COMPLETA)}
    x["anios"] = {r: sorted(int(a) for a in np.unique(anio[z])) for r, z in recortes.items()}
    return recortes


def leer_del_23_y_24(x: dict) -> None:
    """Las caídas del script 23 con todos los años, para comprobar cada modelo, y el subconjunto estable del 24. Con esas caídas, la
    votación de aquí debe dar ese subconjunto."""
    par, s17 = x["par"], x["s17"]
    guardadas, _ = x["s23"].leer_guardadas(par, x["elegidas"], x["version"], x["git"], x["huellas"], x["s20"])
    x["del_23"] = {(v, m): t for (v, m, h), (t, meta) in guardadas.items() if h == CON and meta["script_23"] == x["huellas"]["23"]}
    faltan = [f"{v} {m}" for (v, m) in x["elegidas"] if (v, m) not in x["del_23"]]
    if faltan:
        raise SystemExit(f"Faltan importancias del script 23 de ahora, con hospital: {', '.join(faltan)}.")
    if not SUBCONJUNTOS_24.exists():
        raise SystemExit(f"No está {SUBCONJUNTOS_24}: hay que correr antes el script 24.")
    filas = [f for f in s17.leer_csv(SUBCONJUNTOS_24) if (f["hospital"], f["subconjunto"]) == (CON, x["s24"].ESTABLE)]
    x["subconjunto"] = {v: [f["candidata"] for f in sorted(filas, key=lambda f: int(f["orden"])) if f["variable"] == v] for v in par["variables"]}
    x["verif"]["mismo_subconjunto"] = all(
        elegidas(x, v, votar(x, v, {m: x["del_23"][(v, m)] for m in x["s24"].MODELOS})["r"]) == x["subconjunto"][v] for v in par["variables"])


# ------------------------------------------------------------------ 2. los modelos
def ajustar_xgb(k: int, modelo, X_ent, y_ent) -> dict:
    """Un ajuste de XGBoost en su propio proceso, con un solo procesador (D91), que devuelve el modelo. Solo usa bibliotecas."""
    inicio, procesador = time.perf_counter(), time.process_time()
    with warnings.catch_warnings(record=True) as avisos:
        warnings.simplefilter("always")
        modelo.fit(X_ent, y_ent)
    return {"pliegue": k, "modelo": modelo, "segundos": time.perf_counter() - inicio, "segundos_procesador": time.process_time() - procesador,
            "convergencia": False, "avisos": sorted({f"{a.category.__name__}: {str(a.message)[:150]}" for a in avisos})}


def entrenar_xgb(vueltas: list[dict], c: dict, x: dict) -> dict:
    """Las cinco vueltas a la vez, cada una en su proceso. Después, el modelo predice con todos los procesadores."""
    tareas = []
    for vt in vueltas:
        modelo = x["s20"].crear_modelo(x["s17"], c, x["par"], vt["columnas"])
        tareas.append((vt["pliegue"], modelo.set_params(n_jobs=UNO), vt["X_ent"], vt["y_ent"]))
    n = max(1, min(x["par"]["procesadores"], len(tareas)))
    print(f"    {len(tareas)} ajustes de XGBoost con un procesador cada uno, {n} a la vez...", flush=True)
    carpeta = "/dev/shm" if os.path.isdir("/dev/shm") else None
    salida = {}
    for r in Parallel(n_jobs=n, backend="loky", return_as="generator_unordered", temp_folder=carpeta, max_nbytes="1M",
                      mmap_mode="r")(delayed(ajustar_xgb)(*t) for t in tareas):
        r["un_procesador"] = r["modelo"].get_params()["n_jobs"] == UNO and r["segundos_procesador"] <= 1.05 * r["segundos"] + 0.5
        r["modelo"].set_params(n_jobs=x["par"]["procesadores"])
        salida[r["pliegue"]] = r
        print(f"    vuelta {r['pliegue']}: {x['s20'].num(r['segundos'], 1)} s ({len(salida)} de {len(tareas)})", flush=True)
    return salida


def entrenar(x: dict, m: str, c: dict, vueltas: list[dict]) -> dict:
    """pliegue → su modelo ya entrenado. El Random Forest no va aquí: se entrena vuelta por vuelta, con todos los procesadores."""
    if m == "XGB":
        return entrenar_xgb(vueltas, c, x)
    if m == "LR":
        trabajos = [((CON, vt["pliegue"]), vt) for vt in vueltas]
        return {k: r for (_, k), r in x["s23"].entrenar_lasso(trabajos, c, x["par"], x["s20"], x["s17"]).items()}
    return {}


# ------------------------------------------------------------------ 3. las caídas
def frente_al_23(x: dict, v: str, m: str, modelo, vt: dict, y: np.ndarray) -> float:
    """La mayor diferencia entre tres caídas medidas aquí con todo el pliegue (una variable, un código y un grupo de casi iguales,
    distintos en cada vuelta) y las que guardó el script 23."""
    s23, k = x["s23"], vt["pliegue"]
    donde = s23.ubicar_columnas(vt["candidata"])
    estan = [u for u in x["unidades"][(v, CON)] if s23.bloques_de(u, donde)]
    tres = [de_tipo[(7 * k) % len(de_tipo)] for de_tipo in ([u for u in estan if u["tipo"] == t] for t in ("VARIABLE", "CODIGO", "GRUPO")) if de_tipo]
    filas, _, _ = s23.medir_vuelta(modelo, vt, y, tres, x["par"], x["s18"], 1)
    g = x["del_23"][(v, m)]
    g = g[(g["PLIEGUE"] == k) & (g["REPETICION"] == 1)].set_index("CANDIDATA")
    nuevas = pd.DataFrame(filas, columns=s23.COLUMNAS_TABLA).set_index("CANDIDATA")[["CASOS_CAMBIADOS", "CAIDA_AUPRC", "CAIDA_AUROC"]].astype(float)
    return float((nuevas - g.loc[nuevas.index, nuevas.columns].astype(float)).abs().to_numpy().max())


def medir_vuelta(x: dict, v: str, m: str, c: dict, vd: dict, y: np.ndarray, guardada: np.ndarray, vt: dict, r: dict) -> tuple[list, list, dict]:
    """Una vuelta: comprueba que el modelo sea el de la elegida y mide todas las caídas en cada recorte de sus casos de validación."""
    par, s23, s20 = x["par"], x["s23"], x["s20"]
    k, modelo, val = vt["pliegue"], r["modelo"], vt["valid_idx"]
    pasadas = int(np.max(modelo.n_iter_)) if m == "LR" else None
    del_20 = float(np.abs(modelo.predict_proba(vt["X_val"])[:, 1] - guardada[val]).max())
    dentro = {que: z[vd["idx"][val]] for que, z in x["recortes"].items()}
    verif = {"valores": s23.valores_bien(modelo, c, par, vt["columnas"], s20), "igual_al_20": del_20 <= s23.TOLERANCIA,
             "con_reingresos": all(0 < y[val][z].sum() < z.sum() for z in dentro.values()), **({"un_procesador": r["un_procesador"]} if m == "XGB" else {})}
    if not all(verif.values()):
        print(f"    vuelta {k}: no se mide (frente al script 20, {del_20})", flush=True)
        return [], [], verif
    del_23 = frente_al_23(x, v, m, modelo, vt, y[val])
    verif["igual_al_23"] = del_23 <= TOLERANCIA_23
    comun = {"columnas": vt["columnas"], "codigos": vt["codigos"], "segundos_entrenar": round(r["segundos"], 1),
             "procesadores_del_ajuste": UNO if m != "RF" else par["procesadores"], "pasadas": pasadas,
             "llego_a_la_solucion": None if pasadas is None else "SI" if pasadas < par["lr"]["max_iter"] and not r["convergencia"] else "NO",
             "diferencia_con_el_20": del_20, "diferencia_con_el_23": del_23, "avisos": " / ".join(r["avisos"])}
    filas, registro = [], []
    for (p, casos), z in dentro.items():
        inicio = time.perf_counter()
        suyas, info, otras = s23.medir_vuelta(modelo, {**vt, "X_val": vt["X_val"][z]}, y[val][z], x["unidades"][(v, CON)], par, x["s18"], par["repeticiones"])
        filas += [(p, casos, *f) for f in suyas]
        verif.update({n: verif.get(n, True) and bool(ok) for n, ok in otras.items()})
        registro.append({"pliegue": k, "periodo": p, "casos": casos, "casos_validacion": int(z.sum()), "reingresos_validacion": int(y[val][z].sum()),
                         "AUPRC": info["AUPRC"], "AUROC": info["AUROC"], "desordenes": info["desordenes"], "casos_predichos": info["casos_predichos"],
                         "segundos_desordenar": round(time.perf_counter() - inicio, 1), **comun, "memoria_gb": round(x["s17"].memoria_gb(), 1)})
    print(f"    vuelta {k}: {s20.num(r['segundos'], 1)} s de entrenar; {s20.entero_txt(sum(f['desordenes'] for f in registro))} desórdenes en "
          f"{s20.num(sum(f['segundos_desordenar'] for f in registro), 1)} s; frente al script 20, {s20.valor_csv(del_20)}; frente al 23, "
          f"{s20.valor_csv(del_23)}", flush=True)
    return filas, registro, verif


def medir_modelo(x: dict, m: str, v: str) -> None:
    """Las cinco vueltas de una variable y un modelo; lo que ya está guardado no se repite."""
    par, s20, s17, s23 = x["par"], x["s20"], x["s17"], x["s23"]
    c, ruta = x["elegidas"][(v, m)], ruta_tabla(par, v, m)
    info = informacion(x, v, c)
    hay = estado(ruta, info, x)
    if hay == "distinta":
        raise salir(x, f"{ruta} se hizo con otra combinación, otros períodos, otra semilla, otras candidatas, otra versión de las tablas u otro "
                       "número de procesadores (H47): muévala fuera de la carpeta antes de seguir.")
    if hay == "guardada":
        print(f"{v}, {x['s24'].NOMBRE_MODELO[m]}: ya está guardado.", flush=True)
        return
    print(f"{v}, {x['s24'].NOMBRE_MODELO[m]} ({c['codigo']}: {s20.mostrar_valores(c)})", flush=True)
    vd = s17.preparar_variable(x["datos"], v)
    vueltas, verif = s20.preparar_vueltas(vd, x["datos"], x["col"], par, s17, m == "LR", list(range(1, par["pliegues"] + 1)))
    if not all(verif.values()):
        raise salir(x, f"Falló una verificación de las matrices de {v}: no se entrenó.", verif)
    t = pq.read_table(par["carpeta_ajuste"] / s20.nombre_archivo(v, c))
    if not np.array_equal(t["ID_EGRESO"].to_numpy(), vd["id_egreso"]):
        raise salir(x, f"La tabla del script 20 de {v} {c['codigo']} no tiene los mismos casos, en el mismo orden.")
    y, guardada = vd["y"].astype(np.float64), t["PROBABILIDAD"].to_numpy()
    modelos, filas, registro = entrenar(x, m, c, vueltas), [], []
    while vueltas:  # cada vuelta suelta sus matrices y su modelo al terminar
        vt = vueltas.pop(0)
        r = modelos.pop(vt["pliegue"]) if modelos else s23.entrenar_arboles(c, vt, par, s20, s17)
        suyas, suyo, otras = medir_vuelta(x, v, m, c, vd, y, guardada, vt, r)
        verif.update({n: verif.get(n, True) and ok for n, ok in otras.items()})
        if not all(verif.values()):
            raise salir(x, f"Falló una verificación en {v} {m}, vuelta {vt['pliegue']} ({', '.join(n for n, ok in verif.items() if not ok)}): "
                           "no se guardó.", verif)
        filas, registro = filas + suyas, registro + suyo
        del r
    tabla = pd.DataFrame(filas, columns=["PERIODO", "CASOS"] + s23.COLUMNAS_TABLA)
    verif["completa"] = esta_completa(x, v, tabla)
    if not verif["completa"]:
        raise salir(x, f"A la tabla de {v} {m} le faltan caídas: no se guardó.", verif)
    tabla = tabla.astype({"NUMERO": np.int16, "PLIEGUE": np.int8, "REPETICION": np.int8, "CASOS_CAMBIADOS": np.int32})
    s23.escribir(pa.Table.from_pandas(tabla, preserve_index=False),
                 {**info, "vueltas": json.dumps(registro, ensure_ascii=False), "verificaciones": json.dumps(verif)}, ruta)
    rehacer_salidas(x)


def esta_completa(x: dict, v: str, tabla: pd.DataFrame) -> bool:
    """Cada recorte tiene todas las candidatas, los grupos y los códigos juntos, con todas sus repeticiones."""
    cuantas = tabla.groupby(["PERIODO", "CASOS", "CANDIDATA"]).size()
    esperadas = {(*que, u["nombre"]) for que in x["recortes"] for u in x["unidades"][(v, CON)]}
    return bool(set(cuantas.index) == esperadas and (cuantas == x["par"]["pliegues"] * x["par"]["repeticiones"]).all()
                and np.isfinite(tabla[["CAIDA_AUPRC", "CAIDA_AUROC"]].to_numpy()).all())


# ------------------------------------------------------------------ 4. guardar y leer
def ruta_tabla(par: dict, v: str, m: str) -> Path:
    return par["carpeta_periodos"] / f"{v}__{m}.parquet"


def informacion(x: dict, v: str, c: dict) -> dict:
    """Lo que dice cada tabla de sí misma: lo mismo que las del script 23, más los períodos y los scripts 24 y 29."""
    return {**x["s23"].informacion(v, c, CON, x["par"], x["version"], x["git"], x["huellas"]), "periodos": "|".join(x["par"]["periodos"]),
            "script_24": x["huellas"]["24"], "script_29": x["huellas"]["29"]}


def estado(ruta: Path, info: dict, x: dict) -> str:
    hay = x["s23"].estado(ruta, info, x["s20"])
    return "distinta" if hay == "guardada" and x["s20"].leer_meta(ruta).get("periodos") != info["periodos"] else hay


def leer_guardadas(x: dict) -> tuple[dict, list[str]]:
    """(variable, modelo) → (tabla, información), y las tablas que no son de lo que se pide ahora."""
    guardadas, ajenas = {}, []
    rutas = {ruta_tabla(x["par"], v, m): (v, m) for (v, m) in x["elegidas"]}
    for ruta, (v, m) in rutas.items():
        hay = estado(ruta, informacion(x, v, x["elegidas"][(v, m)]), x)
        if hay == "guardada":
            guardadas[(v, m)] = (pd.read_parquet(ruta), x["s20"].leer_meta(ruta))
        ajenas += [ruta.name] if hay == "distinta" else []
    return guardadas, ajenas + [r.name for r in sorted(x["par"]["carpeta_periodos"].glob("*.parquet")) if r not in rutas]


# ------------------------------------------------------------------ 5. la votación y la lectura
def votar(x: dict, v: str, tablas: dict) -> dict:
    """La votación del script 24 con las caídas de una tabla por modelo, y en cuántas vueltas sería estable cada candidata si se votara
    solo con esa vuelta."""
    s24, par, c = x["s24"], x["par"], x["cand"][v]
    e = [s24.leer_importancias(tablas[m], c) for m in s24.MODELOS]
    una = lambda pares: s24.votar([p[0] for p in pares], [p[1] for p in pares], c["grupos"], par["ks"], par["votos_minimos"])
    vueltas = sum((una([z["por_vuelta"][i] for z in e])["k"] == par["ks"][0]).astype(int) for i in range(par["pliegues"]))
    return {"r": una([(z["candidatas"], z["grupos"]) for z in e]), "entradas": e, "vueltas": vueltas}


def elegidas(x: dict, v: str, r: dict) -> list[str]:
    """Las candidatas que la votación elige con el menor k (10), en su orden."""
    return [x["cand"][v]["nombres"][i] for i in x["s24"].en_orden(r, np.flatnonzero(r["k"] <= x["par"]["ks"][0]).tolist())]


def lectura(del_subconjunto: bool, en: list[str], periodos: list[str]) -> str:
    """Qué le pasa a una candidata entre los períodos (D94). en: aquellos en que la votación la elige."""
    if del_subconjunto:
        return "Sigue en los dos" if len(en) == 2 else "No sigue en ninguno" if not en else f"No sigue en {next(p for p in periodos if p not in en)}"
    return "Entra en los dos" if len(en) == 2 else "No entra" if not en else f"Entra solo en {en[0]}"


def leer_estabilidad(x: dict, v: str, votos: dict, resumenes: dict) -> list[dict]:
    """Una fila por candidata: las del subconjunto, en su orden; las que entran en algún período, y las demás de la hipótesis. El cambio de
    la importancia es el promedio de las diferencias de cada vuelta entre los períodos, con su error estándar entre vueltas."""
    s24, periodos, suyas = x["s24"], list(x["par"]["periodos"]), x["subconjunto"][v]
    lugar, tipo = x["cand"][v]["lugar"], x["cand"][v]["tipo"]
    salen = {que: set(elegidas(x, v, votos[(v, *que)]["r"])) for que in x["recortes"]}
    otras = [n for n in x["cand"][v]["nombres"] if n not in suyas and (any(n in salen[(p, TODOS)] for p in periodos) or n in s24.HIPOTESIS)]
    de = {(m, p): t[(t["PERIODO"] == p) & (t["CASOS"] == TODOS)] for m in s24.MODELOS for p in periodos for t in [x["guardadas"][(v, m)][0]]}
    por_vuelta = {que: t.groupby(["CANDIDATA", "PLIEGUE"])["CAIDA_AUPRC"].mean().unstack() for que, t in de.items()}
    filas = []
    for n in suyas + otras:
        en = [p for p in periodos if n in salen[(p, TODOS)]]
        f = {"variable": v, "candidata": n, "tipo": tipo[lugar[n]], "en_el_subconjunto": n in suyas, **{f"elegida_{p}": p in en for p in periodos},
             "estable_entre_periodos": len(en) == 2, "lectura": lectura(n in suyas, en, periodos),
             **{f"vueltas_{p}": int(votos[(v, p, TODOS)]["vueltas"][lugar[n]]) for p in periodos},
             **{f"elegida_con_ventana_completa_{p}": n in salen[(p, COMPLETA)] for p in periodos}}
        for m in s24.MODELOS:
            s = {p: resumenes[(v, m, p, TODOS)].loc[n] for p in periodos}
            f.update({f"{que}_{m}_{p}": s[p][col] for que, col in (("importancia", "IMPORTANCIA"), ("error_estandar", "EE"), ("puesto", "PUESTO")) for p in periodos})
            d = (por_vuelta[(m, periodos[1])].loc[n] - por_vuelta[(m, periodos[0])].loc[n]).to_numpy()  # las mismas vueltas y los mismos modelos
            f.update({f"cambio_{m}": float(d.mean()), f"error_estandar_cambio_{m}": float(d.std(ddof=1) / np.sqrt(len(d)))})
        filas.append(f)
    return filas


# ------------------------------------------------------------------ 6. reportes
def rehacer_salidas(x: dict, fallo: str | None = None) -> dict:
    """Los reportes desde las tablas guardadas. La votación, solo en las variables que ya tienen los tres modelos."""
    s24 = x["s24"]
    x["guardadas"], ajenas = leer_guardadas(x)
    de = lambda t, que: t[(t["PERIODO"] == que[0]) & (t["CASOS"] == que[1])]
    resumenes = {(v, m, *que): x["s23"].resumir(de(t, que)) for (v, m), (t, _) in x["guardadas"].items() for que in x["recortes"]}
    listas = [v for v in x["par"]["variables"] if all((v, m) in x["guardadas"] for m in s24.MODELOS)]
    votos = {(v, *que): votar(x, v, {m: de(x["guardadas"][(v, m)][0], que) for m in s24.MODELOS}) for v in listas for que in x["recortes"]}
    if votos:  # las listas de cada modelo, armadas otra vez con las palabras de D77 y D78
        nombre = lambda que: " ".join(que)
        x["verif"].update(s24.verificar_votacion({(v, nombre(que)): z["r"] for (v, *que), z in votos.items()}, {(v, nombre(que)): x["cand"][v] for (v, *que) in votos},
                                                 {(v, nombre(que), m): e for (v, *que), z in votos.items() for m, e in zip(s24.MODELOS, z["entradas"])}, x["par"]))
    estabilidad = {v: leer_estabilidad(x, v, votos, resumenes) for v in listas}
    escribir_csvs(x, resumenes, votos, estabilidad)
    escribir_reporte(x, resumenes, votos, estabilidad, ajenas, fallo)
    return estabilidad


def salir(x: dict, fallo: str, verif: dict | None = None) -> SystemExit:
    """Rehace los reportes con lo que falló; quien la llama detiene la ejecución."""
    x["verif"].update({n: x["verif"].get(n, True) and ok for n, ok in (verif or {}).items()})
    rehacer_salidas(x, fallo)
    return SystemExit(f"{fallo} Revise {REPORTE}.")


def escribir_csvs(x: dict, resumenes: dict, votos: dict, estabilidad: dict) -> None:
    s20, s24, par = x["s20"], x["s24"], x["par"]
    txt = lambda filas: [{n: s20.valor_csv(z) for n, z in f.items()} for f in filas]
    orden = lambda z: (par["variables"].index(z[0]), s24.MODELOS.index(z[1]), *(list(x["recortes"]).index(z[2:]),))
    de_la_tabla = [("tipo", "TIPO"), ("numero", "NUMERO"), ("vueltas_en_la_lista", "VUELTAS"), ("importancia", "IMPORTANCIA"), ("error_estandar", "EE"),
                   ("vueltas_positivas", "VUELTAS_POSITIVAS"), ("importancia_AUROC", "IMPORTANCIA_AUROC"), ("error_estandar_AUROC", "EE_AUROC"),
                   ("casos_cambiados", "CASOS_CAMBIADOS"), ("puesto", "PUESTO")]
    filas = [{"variable": v, "modelo": m, "periodo": p, "casos": casos, "candidata": n, **{a: f[b] for a, b in de_la_tabla}}
             for v, m, p, casos in sorted(resumenes, key=orden) for n, f in resumenes[(v, m, p, casos)].sort_values("NUMERO").iterrows()]
    s20.escribir_csv(CSV_IMPORTANCIAS, ["variable", "modelo", "periodo", "casos", "candidata"] + [a for a, _ in de_la_tabla], txt(filas))
    filas = [{"variable": v, "modelo": m, "codigo": x["guardadas"][(v, m)][1]["codigo"], **r, "fecha": x["guardadas"][(v, m)][1]["fecha"],
              "commit": x["guardadas"][(v, m)][1]["commit"]} for v in par["variables"] for m in s24.MODELOS if (v, m) in x["guardadas"]
             for r in json.loads(x["guardadas"][(v, m)][1]["vueltas"])]
    campos = ["variable", "modelo", "codigo", "pliegue", "periodo", "casos", "casos_validacion", "reingresos_validacion", "AUPRC", "AUROC", "desordenes",
              "casos_predichos", "segundos_desordenar", "columnas", "codigos", "segundos_entrenar", "procesadores_del_ajuste", "pasadas", "llego_a_la_solucion",
              "diferencia_con_el_20", "diferencia_con_el_23", "memoria_gb", "fecha", "commit", "avisos"]
    s20.escribir_csv(CSV_REGISTRO, campos, txt(filas))
    campos = (["variable", "periodo", "casos", "candidata", "tipo", "numero"] + [f"puesto_{m}" for m in s24.MODELOS]
              + ["segundo_voto", "k_de_entrada", "como_entro", "promedio_de_puestos", "elegida", "vueltas_estable"])
    entero = lambda z: int(z) if np.isfinite(z) else None
    filas = []
    for (v, p, casos), z in votos.items():
        r, c = z["r"], x["cand"][v]
        filas += [{"variable": v, "periodo": p, "casos": casos, "candidata": n, "tipo": c["tipo"][i], "numero": c["numero"][i],
                   **{f"puesto_{m}": entero(r["propio"][q, i]) for q, m in enumerate(s24.MODELOS)}, "segundo_voto": entero(r["segundo"][i]),
                   "k_de_entrada": entero(r["k"][i]), "como_entro": str(r["como"][i]), "promedio_de_puestos": float(r["promedio"][i]),
                   "elegida": bool(r["k"][i] <= par["ks"][0]), "vueltas_estable": int(z["vueltas"][i])} for i, n in enumerate(c["nombres"])]
    s20.escribir_csv(CSV_VOTACION, campos, txt(filas))
    filas = [f for v in estabilidad for f in estabilidad[v]]
    if filas:
        s20.escribir_csv(CSV_ESTABILIDAD, list(filas[0]), txt(filas))


def resumen_estabilidad(filas: list[dict], periodos: list[str], s24) -> str:
    """La frase de una variable: cuántas del subconjunto siguen en los dos períodos, cuáles no y cuáles entran."""
    suyas = [f for f in filas if f["en_el_subconjunto"]]
    nombres = lambda fs: s24.con_y([s24.pintar(f["candidata"], f["tipo"]) for f in fs])
    siguen = sum(f["estable_entre_periodos"] for f in suyas)
    partes = [f"{siguen} de las {len(suyas)} del subconjunto siguen en los dos períodos"]
    for texto, fs in [(f"no sigue{{}} en {p}", [f for f in suyas if f["lectura"] == f"No sigue en {p}"]) for p in periodos] + [
            ("no sigue{} en ninguno", [f for f in suyas if f["lectura"] == "No sigue en ninguno"]), ("entra{} en los dos", [f for f in filas if f["lectura"] == "Entra en los dos"])] + [
            (f"entra{{}} solo en {p}", [f for f in filas if f["lectura"] == f"Entra solo en {p}"]) for p in periodos]:
        if fs:
            partes.append(f"{texto.format('n' if len(fs) > 1 else '')} {nombres(fs)}")
    return "; ".join(partes) + "."


def escribir_reporte(x: dict, resumenes: dict, votos: dict, estabilidad: dict, ajenas: list[str], fallo: str | None) -> None:
    par, s20, s24 = x["par"], x["s20"], x["s24"]
    num, tabla, entero, modelos = s20.num, s20.tabla_md, s20.entero_txt, s24.MODELOS
    periodos, k = list(par["periodos"]), par["ks"][0]
    pinta = lambda f: s24.pintar(f["candidata"], f["tipo"])
    lin = ["# La importancia de cada variable por período (script 29)", "",
           f"Generado el {datetime.now():%Y-%m-%d %H:%M} con el commit `{x['git'][0]}` (cambios sin confirmar en los scripts o las reglas: {x['git'][1]}), en "
           f"{num((time.time() - x['inicio']) / 60, 1)} minutos. Tablas para los modelos: versión {x['version']['version']}. {len(x['guardadas'])} de "
           f"{len(x['elegidas'])} tablas guardadas.", "",
           "Con los mismos modelos de la votación, con hospital, cada candidata se desordena solo entre los casos de validación de un período, y se mira cuánto cae la AUPRC "
           f"de esos casos. Después se vota en cada período con la regla de siempre: las {k} primeras de al menos {par['votos_minimos']} de los tres modelos (D78). La "
           "importancia dice cuánto usa un modelo una candidata, no que cause el reingreso.", "",
           "**La lectura, escrita antes de ver resultados (D94):** una candidata es estable entre períodos si la votación la elige en los dos. El subconjunto de la tesis no "
           "cambia por este resultado. La medición con la ventana de 12 meses completa no decide nada.", ""]
    if fallo:
        lin += [f"**Se detuvo:** {fallo}", ""]
    juntas = dict(x["verif"])
    for _, meta in x["guardadas"].values():
        juntas.update({n: juntas.get(n, True) and ok for n, ok in json.loads(meta["verificaciones"]).items()})
    textos = {**x["s17"].TEXTOS_VUELTA, **x["s17"].TEXTOS_COMBINACION, **s24.TEXTOS, **x["s23"].TEXTOS, **TEXTOS}
    lin += ["## 1. Verificaciones", ""] + [f"- {'✓' if ok else '✗ FALLÓ'} {textos.get(n, n)}" for n, ok in juntas.items()]
    if ajenas:
        lin += ["", f"Tablas que no corresponden a lo que se pide ahora, y que no se usan: {', '.join(ajenas)}."]
    registro = {(v, m): pd.DataFrame(json.loads(meta["vueltas"])) for (v, m), (_, meta) in x["guardadas"].items()}
    filas = []
    for v in par["variables"]:
        for p, casos in x["recortes"]:
            r = {m: z[(z["periodo"] == p) & (z["casos"] == casos)] for m in modelos if (v, m) in registro for z in [registro[(v, m)]]}
            if r:
                uno = next(iter(r.values()))
                n, si = int(uno["casos_validacion"].sum()), int(uno["reingresos_validacion"].sum())
                filas.append([f"`{v}`", p, casos.lower(), s24.con_y([str(a) for a in x["anios"][(p, casos)]]), entero(n), entero(si), f"{num(100 * si / n, 2)} %"]
                             + [num(float(r[m]["AUPRC"].mean()), 4) if m in r else "—" for m in modelos])
    lin += ["", "## 2. Los casos de cada período", "", "La AUPRC es la de esos casos sin desordenar nada, en el promedio de las cinco vueltas.", "",
            tabla(["Variable", "Período", "Casos", "Años de alta que tiene", "Casos medidos", "Con reingreso", "Tasa"] + [f"AUPRC, {s24.NOMBRE_MODELO[m]}" for m in modelos], filas), ""]
    lin += ["## 3. ¿El subconjunto es estable entre períodos?", "", f"El segundo voto es el puesto con que cada candidata junta sus dos votos: queda elegida si no pasa de {k}. Las vueltas son en "
            f"cuántas de las {par['pliegues']} saldría elegida si se votara solo con esa vuelta. Debajo de las del subconjunto van las que entran en algún período y las demás variables de la hipótesis.", ""]
    for v, fs in estabilidad.items():
        segundo = lambda p, f: votos[(v, p, TODOS)]["r"]["segundo"][x["cand"][v]["lugar"][f["candidata"]]]
        celda = lambda p, f: ("Sí" if f[f"elegida_{p}"] else "No") + (f" ({int(segundo(p, f))}.º)" if np.isfinite(segundo(p, f)) else "")
        lin += [f"**`{v}`**: {resumen_estabilidad(fs, periodos, s24)}", "",
                tabla(["Candidata", "En el subconjunto"] + [f"Elegida en {p} (segundo voto)" for p in periodos] + ["Lectura"] + [f"Vueltas, {p}" for p in periodos],
                      [[pinta(f), "Sí" if f["en_el_subconjunto"] else "No"] + [celda(p, f) for p in periodos] + [f["lectura"]] + [f[f"vueltas_{p}"] for p in periodos] for f in fs]), ""]
    if estabilidad:
        filas = []
        for v in estabilidad:
            a, b = (set(elegidas(x, v, votos[(v, p, TODOS)]["r"])) for p in periodos)
            suyas = set(x["subconjunto"][v])
            filas.append([f"`{v}`", len(suyas), len(a), len(b)] + [f"{len(s & t)} de {len(s | t)} ({num(s24.jaccard(s, t), 2)})" for s, t in ((a, b), (suyas, a), (suyas, b))])
        lin += ["Cuánto se parecen: las comunes, de las que están en alguna de las dos listas (índice de Jaccard).", "",
                tabla(["Variable", "En el subconjunto"] + [f"Elegidas en {p}" for p in periodos] + ["Entre los dos períodos"] + [f"El subconjunto y {p}" for p in periodos], filas), ""]
    lin += ["## 4. La importancia de cada una por período", "", "Cuánto cae la AUPRC de los casos del período al desordenarla, en %, y su puesto en ese modelo.", ""]
    for v, fs in estabilidad.items():
        celda = lambda f, m, p: f"{num(100 * f[f'importancia_{m}_{p}'], 1)} ({int(f[f'puesto_{m}_{p}'])}.º)"
        lin += [f"**`{v}`**", "", tabla(["Candidata"] + [f"{s24.NOMBRE_MODELO[m]}, {p}" for m in modelos for p in periodos],
                                        [[pinta(f)] + [celda(f, m, p) for m in modelos for p in periodos] for f in fs]), ""]
    lin += ["## 5. Cuánto cambia la importancia entre períodos", "", f"La de {periodos[1]} menos la de {periodos[0]}, en puntos porcentuales, vuelta por vuelta con los mismos modelos; entre "
            f"paréntesis, su error estándar entre las {par['pliegues']} vueltas. Solo informa.", ""]
    for v, fs in estabilidad.items():
        lin += [f"**`{v}`**", "", tabla(["Candidata"] + [s24.NOMBRE_MODELO[m] for m in modelos],
                                        [[pinta(f)] + [f"{num(100 * f[f'cambio_{m}'], 1, True)} ({num(100 * f[f'error_estandar_cambio_{m}'], 1)})" for m in modelos] for f in fs]), ""]
    lin += ["## 6. Las variables de la historia con la ventana completa", "", "Con la ventana cortada, los conteos de los 12 meses anteriores pueden salir más bajos de lo que fueron. Aquí se ve si pesan "
            "distinto en los casos que la tienen completa. Cuidado: con la ventana completa no quedan los mismos años (sección 2). Cada celda trae la importancia en XGBoost, el Random Forest y el "
            "LASSO, en %, y si la votación la elige. Solo informa.", ""]
    for v in estabilidad:
        def celda_h(n, que):
            i = x["cand"][v]["lugar"][n]
            return " / ".join(num(100 * resumenes[(v, m, *que)].loc[n, "IMPORTANCIA"], 1) for m in modelos) + (", elegida" if votos[(v, *que)]["r"]["k"][i] <= k else "")
        lin += [f"**`{v}`**", "", tabla(["Variable de la historia"] + [f"{p}, {'todos' if casos == TODOS else 'ventana completa'}" for p, casos in x["recortes"]],
                                        [[f"`{n}`"] + [celda_h(n, que) for que in x["recortes"]] for n in HISTORIA]), ""]
    faltan = [f"{v} {m}" for (v, m) in x["elegidas"] if (v, m) not in x["guardadas"]]
    lin += ["## 7. Lo que falta", "", "Nada." if not faltan else f"{len(faltan)} tablas: {', '.join(faltan)}.", ""]
    s20.escribir_texto(REPORTE, "\n".join(lin))


# ------------------------------------------------------------------ principal
def main(argv=None) -> None:
    p = argparse.ArgumentParser(description="Importancia por permutación de cada candidata en cada período (D94).")
    p.add_argument("--modelos", help="Solo estos modelos, en este orden, separados por coma (por ejemplo, XGB,RF)")
    p.add_argument("--variables", help="Solo estas variables, separadas por coma")
    p.add_argument("--solo-reporte", action="store_true", help="Rehace los reportes desde las tablas guardadas, sin medir nada")
    args = p.parse_args(argv)
    x = preparar()
    orden, todas = x["s23"].ORDEN_MODELOS, x["par"]["variables"]
    modelos = args.modelos.split(",") if args.modelos else orden
    variables = args.variables.split(",") if args.variables else todas
    if set(modelos) - set(orden) or set(variables) - set(todas):
        raise SystemExit(f"Modelos posibles: {', '.join(orden)}; variables: {', '.join(todas)}.")
    leer_del_23_y_24(x)
    if not all(x["verif"].values()):
        raise salir(x, f"No calza lo que se necesita antes de medir ({', '.join(n for n, ok in x['verif'].items() if not ok)}).")
    if not args.solo_reporte:
        for m in modelos:
            for v in variables:
                medir_modelo(x, m, v)
    estabilidad = rehacer_salidas(x)
    for v, fs in estabilidad.items():
        print(f"{v}: {resumen_estabilidad(fs, list(x['par']['periodos']), x['s24'])}", flush=True)
    if not all(x["verif"].values()):
        raise SystemExit(f"Falló una verificación de la votación. Revise {REPORTE}.")
    print(f"Listo en {(time.time() - x['inicio']) / 60:.1f} minutos. Reporte: {REPORTE}", flush=True)


if __name__ == "__main__":
    main()
