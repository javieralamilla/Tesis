"""Prueba independiente de la importancia por período de la actividad 3.3 (script 29).

Revisa por otro camino lo que dejó el script 29, sin usar ninguna de sus funciones ni las de los scripts 23 y 24. Las candidatas, los
promedios, los puestos, los modelos y los desórdenes son los de la prueba del 23, y la votación, contada con palabras, la de la prueba
del 24, que están escritas aparte de los scripts. Los períodos, la lectura de D94 y los cambios se escriben aquí.

  1. Versión, parámetros y elegidas. Las tablas para los modelos son la versión registrada, los parámetros coinciden con una segunda
     transcripción y cada elegida es la que el script 20 marcó.
  2. Tablas. Están las 12, y ninguna más; cada una dice lo que es, con los dos períodos, y la hicieron los scripts de ahora.
  3. Los casos. Los de cada período y vuelta, y sus reingresos, contados aquí por el año del alta y la ventana de 12 meses, son los del
     registro.
  4. Qué se desordenó. En cada período, cada candidata y cada grupo de casi iguales tiene sus 25 caídas, y 0 donde no está; y al
     desordenar cambian los mismos casos en los tres modelos.
  5. Medidas. La AUPRC y el AUROC de cada período y vuelta se calculan con scikit-learn desde las predicciones del script 20; los
     promedios, los errores estándar y los puestos de 29_importancias.csv, desde las tablas.
  6. Votación. La de cada período, contada otra vez: los puestos, el segundo voto, con qué k entra cada una, el promedio, quiénes
     quedan elegidas y en cuántas vueltas.
  7. Lectura. Cada fila de 29_estabilidad.csv: las del subconjunto del script 24, las que entran y las de la hipótesis, con su lectura,
     y cuánto cambia su importancia. El reporte dice lo mismo.
  8. Repetición. La vuelta 1 de REING_7D_CDM se entrena otra vez, con los tres modelos y las respuestas de validación desordenadas: debe
     dar las probabilidades del script 20. Con esos modelos se calculan otra vez varias caídas de cada período, moviendo los valores solo
     entre sus casos y prediciéndolos a todos: deben ser las guardadas.

Solo lee. Deja reportes/pruebas_importancia_periodos.md. Si una parte se corta por un error, la prueba no pasa y el error se informa.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65), después del script 29:
    python 3.3_hiperparametros_subconjunto/pruebas/verificar_29_importancia_periodos.py

Termina con código 0 si todas las comprobaciones se cumplen y con 1 si alguna falla.
"""

import importlib.util
import json
import math
import statistics
import sys
import time
from collections import Counter
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
REPORTES = ACTIVIDAD / "reportes"
SALIDA = REPORTES / "pruebas_importancia_periodos.md"


def cargar_modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


p23 = cargar_modulo("verificar_23", ACTIVIDAD / "pruebas" / "verificar_23_importancia.py")
p24 = cargar_modulo("verificar_24", ACTIVIDAD / "pruebas" / "verificar_24_votacion.py")
comprobar, primeros, leer_csv, sha256, numero, cerca = (getattr(p23, n) for n in ("comprobar", "primeros", "leer_csv", "sha256", "numero", "cerca"))
resultados, errores = p23.resultados, p23.errores

# Segunda transcripción (no se lee de los archivos del script)
VARIABLES, MODELOS, PLIEGUES = p23.VARIABLES, p23.MODELOS, p23.PLIEGUES
PERIODOS = {"2019-2020": [2019, 2020], "2021-2024": [2021, 2022, 2023, 2024]}
TODOS, COMPLETA = "TODOS", "VENTANA COMPLETA"
RECORTES = [(p, c) for p in PERIODOS for c in (TODOS, COMPLETA)]
HIPOTESIS = ["HOSP_PREVIAS", "INDICE_COMORBILIDAD", "ESTADIA", "CDM", "EDAD"]
K = 10
VALORES_33 = {**p23.VALORES_33, "periodos_importancia": "2019-2020|2021-2024", "carpeta_importancias_periodos": "data/processed/importancias_periodos_3.3",
              "k_votacion": "10|15|20|25|30", "votos_minimos": "2"}
SCRIPTS = {**p23.SCRIPTS, "script_24": ACTIVIDAD / "scripts" / "24_votacion.py", "script_29": ACTIVIDAD / "scripts" / "29_importancia_periodos.py"}
NOMBRES = {"XGB": "XGBoost", "RF": "Random Forest", "LR": "LASSO"}


def del_recorte(t: pd.DataFrame, que: tuple) -> pd.DataFrame:
    return t[(t["PERIODO"] == que[0]) & (t["CASOS"] == que[1])]


def mascara(casos: pd.DataFrame, que: tuple) -> np.ndarray:
    """Los casos de un período, por el año del alta, y si se pide, solo los que tienen completa la ventana de 12 meses."""
    z = casos["ANIO_ALTA"].isin(PERIODOS[que[0]])
    return (z & (casos["VENTANA_CORTADA"] == 0) if que[1] == COMPLETA else z).to_numpy()


# ------------------------------------------------------------------ 1 y 2. parámetros y tablas
def revisar_parametros() -> tuple[dict, dict, str]:
    version = leer_csv(p23.REGISTRO_TABLAS)[-1]
    comprobar("Las tablas para los modelos son la versión registrada", sha256(p23.CASOS) == version["sha256_casos"]
              and sha256(p23.CODIGOS) == version["sha256_codigos"] and sha256(p23.LISTAS) == version["sha256_listas_codigos"], f"(versión {version['version']})")
    leidos = {ruta: {f["parametro"]: f["valor"].strip() for f in leer_csv(ruta)} for ruta in (p23.PARAMETROS, p23.PARAMETROS_32, p23.PARAMETROS_23)}
    distintos = {n: leidos[ruta].get(n) for ruta, valores in ((p23.PARAMETROS, VALORES_33), (p23.PARAMETROS_32, p23.VALORES_32), (p23.PARAMETROS_23, p23.VALORES_23))
                 for n, z in valores.items() if leidos[ruta].get(n) != z}
    comprobar("Los parámetros que usa el script 29 coinciden con la segunda transcripción", not distintos, f"(distintos: {distintos})" if distintos else "")
    marcadas = {(f["variable"], f["modelo"]): f["codigo"] for f in leer_csv(REPORTES / "20_ajuste.csv") if f["ELEGIDA"] == "SI"}
    elegidas = {(v, m): leidos[p23.PARAMETROS].get(f"elegida_{v}_{m}") for v in VARIABLES for m in MODELOS}
    malas = [f"{v} {m}" for (v, m), c in elegidas.items() if c is None or marcadas.get((v, m)) != c]
    comprobar("Cada elegida de los parámetros es la que el script 20 marcó ELEGIDA", not malas, primeros(malas) or "(12 variables y modelos)")
    return elegidas, p23.valores_del_20(), leidos[p23.PARAMETROS_32]["procesadores"]


def revisar_tablas(elegidas: dict, valores: dict, procesadores: str) -> tuple[dict, dict]:
    carpeta, insumos = RAIZ / VALORES_33["carpeta_importancias_periodos"], RAIZ / VALORES_33["carpeta_insumos"]
    rutas = {(v, m): carpeta / f"{v}__{m}.parquet" for v in VARIABLES for m in MODELOS}
    hay = set(carpeta.glob("*.parquet"))
    malas = [f"falta {r.name}" for r in sorted(set(rutas.values()) - hay)] + [f"sobra {r.name}" for r in sorted(hay - set(rutas.values()))]
    comprobar("Están las 12 tablas de importancias por período, y ninguna más", not malas, primeros(malas))
    fijos = {"lista": "A", "hospital": "CON", "ponderacion": "NO", "semilla": str(p23.SEMILLA), "procesadores": procesadores, "periodos": VALORES_33["periodos_importancia"],
             "version_tablas": leer_csv(p23.REGISTRO_TABLAS)[-1]["version"], "repeticiones": str(len(p23.REPETICIONES)),
             "huella_candidatas": sha256(insumos / "candidatas.parquet"), **{n: sha256(r) for n, r in SCRIPTS.items()}, **p23.VERSIONES_BIBLIOTECAS}
    tablas, metas, malas = {}, {}, []
    for (v, m), ruta in rutas.items():
        if not ruta.exists():
            continue
        tablas[(v, m)], meta = pd.read_parquet(ruta), p23.leer_meta(ruta)
        metas[(v, m)] = meta
        mal = [n for n, z in {**fijos, "variable": v, "modelo": m, "codigo": elegidas[(v, m)]}.items() if meta.get(n) != z]
        mal += [] if json.loads(meta.get("valores", "null")) == valores[elegidas[(v, m)]] else ["valores"]
        mal += [] if set(zip(tablas[(v, m)]["PERIODO"], tablas[(v, m)]["CASOS"])) == set(RECORTES) else ["los períodos medidos"]
        mal += [] if json.loads(meta.get("verificaciones", "{}")) and all(json.loads(meta["verificaciones"]).values()) else ["sus verificaciones"]
        malas += [f"{ruta.name}: {', '.join(mal)}"] if mal else []
    comprobar("Cada tabla dice lo que es: la elegida con sus valores, con hospital, los dos períodos con todos sus casos y con la ventana completa, la semilla, las "
              "repeticiones, los procesadores de la 3.2 (H47) y los scripts de ahora", not malas, primeros(malas))
    return tablas, metas


# ------------------------------------------------------------------ 3, 4 y 5. los casos, los desórdenes y las medidas
def revisar_casos(casos: pd.DataFrame, metas: dict, elegidas: dict) -> None:
    malos, malas, otros = [], [], []
    registro = {(f["variable"], f["modelo"], int(f["pliegue"]), f["periodo"], f["casos"]): f for f in leer_csv(REPORTES / "29_registro.csv")}
    if len(registro) != len(metas) * len(PLIEGUES) * len(RECORTES):
        otros.append(f"{len(registro)} filas en 29_registro.csv")
    for (v, m), meta in metas.items():
        con = casos[casos[v].notna()]
        t = pd.read_parquet(RAIZ / VALORES_33["carpeta_predicciones_ajuste"] / f"{v}__{elegidas[(v, m)]}.parquet").set_index("ID_EGRESO")["PROBABILIDAD"]
        p, y, pl = t.reindex(con["ID_EGRESO"]).to_numpy(), con[v].to_numpy(dtype=float), con["PLIEGUE"].to_numpy()
        vueltas = {(r["pliegue"], r["periodo"], r["casos"]): r for r in json.loads(meta["vueltas"])}
        if set(vueltas) != {(k, *que) for k in PLIEGUES for que in RECORTES}:
            malos.append(f"{v} {m}: las vueltas anotadas")
            continue
        for que in RECORTES:
            z = mascara(con, que)
            for k in PLIEGUES:
                aqui, r, f = z & (pl == k), vueltas[(k, *que)], registro.get((v, m, k, *que))
                nombre = f"{v} {m} {' '.join(que)}, vuelta {k}"
                if (r["casos_validacion"], r["reingresos_validacion"]) != (int(aqui.sum()), int(y[aqui].sum())):
                    malos.append(nombre)
                    continue
                if abs(average_precision_score(y[aqui], p[aqui]) - r["AUPRC"]) > 1e-9 or abs(roc_auc_score(y[aqui], p[aqui]) - r["AUROC"]) > 1e-9:
                    malas.append(nombre)
                if f is None or any(numero(f[n]) != r[n] for n in ("casos_validacion", "reingresos_validacion", "desordenes", "casos_predichos")) \
                        or not all(cerca(numero(f[n]), r[n]) for n in ("AUPRC", "AUROC")) or f["codigo"] != elegidas[(v, m)] or (m == "LR" and f["llego_a_la_solucion"] != "SI"):
                    otros.append(nombre)
    comprobar("Los casos y los reingresos de cada período y vuelta son los contados aquí por el año del alta y por si tienen completa la ventana de 12 meses", not malos, primeros(malos))
    comprobar("La AUPRC y el AUROC de cada período y vuelta, sin desordenar, son los que calcula scikit-learn desde las predicciones del script 20", not malas, primeros(malas))
    comprobar("29_registro.csv dice lo mismo que las tablas, y el LASSO llegó siempre a la solución", not otros, primeros(otros))


def revisar_desordenes(tablas: dict, metas: dict, esperadas: dict) -> None:
    malas = [f"{v} {m} {' '.join(que)}: {z}" for (v, m), t in tablas.items() for que in RECORTES for z in p23.revisar_tabla(del_recorte(t, que), esperadas[(v, "CON")][0])]
    malas += [f"candidatas de {v}" for v in VARIABLES if not esperadas[(v, "CON")][1]]
    comprobar("En cada período se desordenó cada candidata, cada grupo de casi iguales y todos los códigos juntos, cinco veces por vuelta, y lo que falta en la lista de una "
              "vuelta cae 0 en ella (D80 y D85)", not malas, primeros(malas))
    malas = []
    for v in VARIABLES:
        juntas = [t.set_index(["PERIODO", "CASOS", "CANDIDATA", "PLIEGUE", "REPETICION"])["CASOS_CAMBIADOS"].rename(m) for (w, m), t in tablas.items() if w == v]
        if not juntas:
            continue
        d = pd.concat(juntas, axis=1).astype(float)
        malas += [f"{v} {' '.join(map(str, i))}" for i in d.index[d.nunique(axis=1) > 1]]
        tope = {(r["periodo"], r["casos"], r["pliegue"]): r["casos_validacion"] for (w, _), meta in metas.items() if w == v for r in json.loads(meta["vueltas"])}
        mayor = d.max(axis=1).groupby(["PERIODO", "CASOS", "PLIEGUE"]).max()
        malas += [f"{v} {' '.join(map(str, i))}: más que sus casos" for i, n in mayor.items() if n > tope[i]]
    comprobar("Al desordenar una candidata cambian los mismos casos en los tres modelos, y nunca más que los del período", not malas, primeros(malas))


def revisar_importancias(tablas: dict) -> dict:
    """29_importancias.csv, fila por fila. Devuelve los resúmenes calculados aquí."""
    filas = {}
    for f in leer_csv(REPORTES / "29_importancias.csv"):
        filas.setdefault((f["variable"], f["modelo"], f["periodo"], f["casos"]), {})[f["candidata"]] = f
    resumenes = {(v, m, *que): p23.resumen_otra_vez(del_recorte(t, que)) for (v, m), t in tablas.items() for que in RECORTES}
    malas, malos = [f"falta o sobra {' '.join(z)}" for z in set(filas) ^ set(resumenes)], []
    for que, s in resumenes.items():
        suyas = filas.get(que, {})
        if set(suyas) != set(s):
            malas.append(f"{' '.join(que)}: candidatas")
            continue
        for n, z in s.items():
            mal = [c for c, valor in z.items() if c in suyas[n] and (suyas[n][c] != valor if c == "tipo" else not cerca(numero(suyas[n][c]), float(valor)))]
            malas += [f"{' '.join(que)} {n}: {', '.join(mal)}"] if mal else []
        malos += [] if p23.puestos_bien(suyas, s) else [" ".join(que)]
    comprobar("Los promedios, los errores estándar entre vueltas y las demás columnas de 29_importancias.csv son los calculados otra vez desde las tablas", not malas, primeros(malas))
    comprobar("El puesto de cada candidata y de cada grupo, en cada período, es el que le toca por su importancia", not malos, primeros(malos))
    return resumenes


# ------------------------------------------------------------------ 6 y 7. la votación y la lectura
def contar_votos(tablas: dict, esperadas: dict) -> dict:
    """(variable, período, casos) → la votación con todas las caídas y con las de cada vuelta, con las palabras de la prueba del 24."""
    salida = {}
    for v in VARIABLES:
        u = esperadas[(v, "CON")][0]
        nombres = sorted((n for n, z in u.items() if z[0] in ("VARIABLE", "CODIGO")), key=lambda n: u[n][1])
        grupos = sorted((z[2] for z in u.values() if z[0] == "GRUPO"), key=lambda g: u[g[0]][1])
        numeros = {n: u[n][1] for n in nombres}
        for que in RECORTES:
            de = {m: del_recorte(tablas[(v, m)], que) for m in MODELOS}
            arma = lambda k: p24.Votacion([p24.leer_jueces(de[m], nombres, grupos, numeros, k) for m in MODELOS], grupos, numeros)
            salida[(v, *que)] = (arma(None), [arma(k) for k in PLIEGUES])
    return salida


def revisar_votacion(votaciones: dict) -> dict:
    """29_votacion.csv, columna por columna. Devuelve las elegidas con k = 10 de cada período."""
    filas = {}
    for f in leer_csv(REPORTES / "29_votacion.csv"):
        filas.setdefault((f["variable"], f["periodo"], f["casos"]), {})[f["candidata"]] = f
    malos, malas, salen = [f"falta o sobra {' '.join(z)}" for z in set(filas) ^ set(votaciones)], [], {}
    for que, (votacion, por_vuelta) in votaciones.items():
        con = {k: votacion.elegidas(k) for k in p24.KS}
        salen[que] = set(con[K])
        en_vueltas = Counter(n for z in por_vuelta for n in z.elegidas(K))
        suyas = filas.get(que, {})
        if list(suyas) != sorted(votacion.numero, key=votacion.numero.get):
            malos.append(f"{' '.join(que)}: las candidatas")
            continue
        for n, f in suyas.items():
            entra = next((k for k in p24.KS if n in con[k]), None)
            como = "" if entra is None else con[entra][n]
            if [p24.numero(f[f"puesto_{m}"]) for m in MODELOS] != [j.lugar.get(n) for j in votacion.jueces] or p24.numero(f["k_de_entrada"]) != entra or f["como_entro"] != como \
                    or p24.numero(f["segundo_voto"]) != votacion.segundo_voto(n, como) or not p24.cerca(f["promedio_de_puestos"], votacion.promedio(n)):
                malos.append(f"{' '.join(que)} {n}")
            if f["elegida"] != ("SI" if n in con[K] else "NO") or numero(f["vueltas_estable"]) != en_vueltas[n]:
                malas.append(f"{' '.join(que)} {n}")
    comprobar("Los puestos, el segundo voto, con qué k entra cada una y su promedio son los de contar los votos de cada período con las palabras de D77, D78 y D86", not malos, primeros(malos))
    comprobar("Las elegidas de cada período, las 10 primeras de dos modelos, y en cuántas vueltas lo serían son las contadas aquí", not malas, primeros(malas))
    return salen


def lectura(suya: bool, primero: bool, segundo: bool) -> str:
    """La lectura de D94, escrita aquí caso por caso."""
    return {(True, True, True): "Sigue en los dos", (True, True, False): "No sigue en 2021-2024", (True, False, True): "No sigue en 2019-2020",
            (True, False, False): "No sigue en ninguno", (False, True, True): "Entra en los dos", (False, True, False): "Entra solo en 2019-2020",
            (False, False, True): "Entra solo en 2021-2024", (False, False, False): "No entra"}[(suya, primero, segundo)]


def revisar_lectura(tablas: dict, esperadas: dict, votaciones: dict, salen: dict, resumenes: dict) -> None:
    filas, suyas = {}, {}
    for f in leer_csv(REPORTES / "29_estabilidad.csv"):
        filas.setdefault(f["variable"], []).append(f)
    for f in sorted(leer_csv(REPORTES / "24_subconjuntos.csv"), key=lambda f: int(f["orden"])):
        if f["hospital"] == "CON" and f["subconjunto"] == "K10":
            suyas.setdefault(f["variable"], []).append(f["candidata"])
    reporte = (REPORTES / "29_importancia_periodos.md").read_text(encoding="utf-8")
    uno, dos = PERIODOS
    malas, malos, mal_reporte = [], [], ["hay una verificación que falló"] if "✗" in reporte else []
    for v in VARIABLES:
        u, a, b = esperadas[(v, "CON")][0], salen[(v, uno, TODOS)], salen[(v, dos, TODOS)]
        otras = sorted(((a | b) - set(suyas[v])) | (set(HIPOTESIS) - set(suyas[v])), key=lambda n: u[n][1])
        if [f["candidata"] for f in filas.get(v, [])] != suyas[v] + otras:
            malas.append(f"{v}: las candidatas")
            continue
        en_vueltas = {p: Counter(n for z in votaciones[(v, p, TODOS)][1] for n in z.elegidas(K)) for p in PERIODOS}
        for f in filas[v]:
            n = f["candidata"]
            si = lambda z: "SI" if z else "NO"
            quiero = {"tipo": u[n][0], "en_el_subconjunto": si(n in suyas[v]), f"elegida_{uno}": si(n in a), f"elegida_{dos}": si(n in b), "estable_entre_periodos": si(n in a and n in b),
                      "lectura": lectura(n in suyas[v], n in a, n in b), **{f"vueltas_{p}": str(en_vueltas[p][n]) for p in PERIODOS},
                      **{f"elegida_con_ventana_completa_{p}": si(n in salen[(v, p, COMPLETA)]) for p in PERIODOS}}
            malas += [f"{v} {n}: {c}" for c, z in quiero.items() if f[c] != z]
            for m in MODELOS:
                por = {p: [statistics.fmean(z) for _, z in del_recorte(tablas[(v, m)], (p, TODOS)).query("CANDIDATA == @n").groupby("PLIEGUE")["CAIDA_AUPRC"]] for p in PERIODOS}
                d = [y - x for x, y in zip(por[uno], por[dos])]
                numeros = {f"cambio_{m}": statistics.fmean(d), f"error_estandar_cambio_{m}": statistics.stdev(d) / math.sqrt(len(d)),
                           **{f"{c}_{m}_{p}": resumenes[(v, m, p, TODOS)][n][c] for c in ("importancia", "error_estandar") for p in PERIODOS}}
                malos += [f"{v} {n}: {c}" for c, z in numeros.items() if abs(numero(f[c]) - z) > 2e-5 * max(abs(z), 1e-4)]
        siguen = sum(n in a and n in b for n in suyas[v])
        if f"**`{v}`**: {siguen} de las {len(suyas[v])} del subconjunto siguen en los dos períodos" not in reporte:
            mal_reporte.append(f"cuántas siguen en {v}")
    comprobar("29_estabilidad.csv trae las del subconjunto del script 24, las que entran y las de la hipótesis, con la lectura de D94: estable entre períodos, solo si la votación la elige "
              "en los dos", not malas, primeros(malas))
    comprobar("La importancia de cada una en cada período y cuánto cambia, con su error estándar entre vueltas, son los calculados aquí", not malos, primeros(malos))
    comprobar("El reporte dice cuántas del subconjunto siguen en los dos períodos, y ninguna verificación falló", not mal_reporte, primeros(mal_reporte))


# ------------------------------------------------------------------ 8. repetición de la vuelta 1
def repetir(m: str, matrices: tuple, valores: dict, guardadas: pd.Series, tabla: pd.DataFrame, esperadas: dict, casos: pd.DataFrame) -> None:
    """Entrena la vuelta 1 otra vez y calcula otra vez algunas caídas de cada período."""
    par, vt, ids, cambiadas, codigos = matrices
    v = p23.VARIABLE_REPETICION
    X = vt["X_val"].tocsr()
    X.sort_indices()
    modelo = p23.modelo_propio(m, valores, X.shape[1], par["procesadores"])
    modelo.fit(vt["X_ent"], vt["y_ent"])
    p = modelo.predict_proba(X)[:, 1].astype(np.float64)
    diferencia = float(np.abs(p - guardadas.reindex(ids).to_numpy()).max())
    comprobar(f"{NOMBRES[m]}: la vuelta 1 de {v}, entrenada otra vez aquí con un modelo armado en la prueba y las respuestas de validación desordenadas, da las probabilidades del "
              "script 20", cambiadas > 0 and diferencia <= p23.TOL_PREDICCION, f"(cambiaron {cambiadas} respuestas; diferencia máxima {diferencia:.1e})")
    suyos = casos.set_index("ID_EGRESO").loc[ids]
    real = suyos[v].to_numpy(dtype=float)
    etiqueta = np.array([codigos.get(c, c) for c in vt["candidata"]], dtype=object).astype(str)
    es_codigo = np.array([str(c).startswith("codigo ") for c in vt["candidata"]], dtype=bool)
    malas, peor, cuantas = [], 0.0, 0
    for que in RECORTES:
        z = mascara(suyos, que)
        Xz, y = X[z], real[z]
        ap, auc = average_precision_score(y, p[z]), roc_auc_score(y, p[z])
        t1 = del_recorte(tabla, que)
        t1 = t1[t1["PLIEGUE"] == 1]
        guardado = t1.set_index(["CANDIDATA", "REPETICION"])
        for n in p23.elegir_unidades(t1, "CON"):
            _, num, miembros, _ = esperadas[n]
            columnas = es_codigo if n == p23.JUNTOS else np.isin(etiqueta, miembros)
            for r in (1, 5):
                M, cambian = p23.desordenada(Xz, columnas, num, r)
                q = modelo.predict_proba(M)[:, 1].astype(np.float64)
                f = guardado.loc[(n, r)]
                d = max(abs((ap - average_precision_score(y, q)) / ap - f["CAIDA_AUPRC"]), abs(auc - roc_auc_score(y, q) - f["CAIDA_AUROC"]))
                peor, cuantas = max(peor, d), cuantas + 1
                if d > p23.TOL_CAIDA[m] or cambian != f["CASOS_CAMBIADOS"]:
                    malas.append(f"{' '.join(que)} {n}, repetición {r}: {d:.1e}, {cambian} casos cambiados y no {int(f['CASOS_CAMBIADOS'])}")
    comprobar(f"{NOMBRES[m]}: las caídas de la vuelta 1 de {v} en cada período, calculadas otra vez moviendo los valores solo entre sus casos y prediciéndolos a todos, son las guardadas",
              not malas, f"({cuantas} caídas; diferencia máxima {peor:.1e})" if not malas else primeros(malas))


def repetir_la_vuelta_1(elegidas: dict, valores: dict, tablas: dict, esperadas: dict, casos: pd.DataFrame) -> None:
    v = p23.VARIABLE_REPETICION
    s20, s17, par, col, datos = p23.cargar_matrices()
    vd = s17.preparar_variable(datos, v)
    vuelta = np.flatnonzero(vd["pliegue"] == 1)
    otras = vd["y"].copy()
    otras[vuelta] = np.random.default_rng(p23.SEMILLA).permutation(otras[vuelta])
    codigos = {f"codigo {i}": tr[2] for i, tr in enumerate(datos["triples"])}
    for m in MODELOS:
        try:
            print(f"Entrenando otra vez la vuelta 1 de {v}, {NOMBRES[m]}...", flush=True)
            vt = s20.preparar_vueltas({**vd, "y": otras}, datos, col, par, s17, m == "LR", [1])[0][0]
            c = elegidas[(v, m)]
            guardadas = pd.read_parquet(RAIZ / VALORES_33["carpeta_predicciones_ajuste"] / f"{v}__{c}.parquet").set_index("ID_EGRESO")["PROBABILIDAD"]
            repetir(m, (par, vt, vd["id_egreso"][vt["valid_idx"]], int((otras != vd["y"]).sum()), codigos), valores[c], guardadas, tablas[(v, m)], esperadas[(v, "CON")][0], casos)
        except Exception as e:
            errores.append(f"repetición de {m}: {type(e).__name__}: {e}")


def principal() -> None:
    elegidas, valores, procesadores = revisar_parametros()
    tablas, metas = revisar_tablas(elegidas, valores, procesadores)
    esperadas = p23.candidatas_otra_vez(RAIZ / VALORES_33["carpeta_insumos"])
    casos = pd.read_parquet(p23.CASOS, columns=["ID_EGRESO", "PLIEGUE", "ANIO_ALTA", "VENTANA_CORTADA", *VARIABLES])
    revisar_casos(casos, metas, elegidas)
    revisar_desordenes(tablas, metas, esperadas)
    resumenes = revisar_importancias(tablas)
    votaciones = contar_votos(tablas, esperadas)
    salen = revisar_votacion(votaciones)
    revisar_lectura(tablas, esperadas, votaciones, salen, resumenes)
    repetir_la_vuelta_1(elegidas, valores, tablas, esperadas, casos)


def main() -> None:
    inicio = time.time()
    try:
        principal()
    except Exception as e:
        errores.append(f"{type(e).__name__}: {e}")
    comprobar("La prueba corrió entera, sin errores", not errores, f"({'; '.join(errores)})" if errores else "")
    bien = all(ok for _, ok in resultados)
    print(f"\nRESULTADO: {'todas las comprobaciones se cumplen' if bien else 'HAY FALLAS'} ({time.time() - inicio:.0f} s)")
    SALIDA.write_text("\n\n".join([
        "# Prueba independiente de la importancia por período (script 29)",
        f"Generado por `{ACTIVIDAD.name}/pruebas/verificar_29_importancia_periodos.py` el {date.today():%d-%m-%Y}. Revisa por otro camino lo que dejó el script 29, sin usar sus funciones: "
        "cuenta otra vez los casos de cada período, rehace los promedios, la votación y la lectura, vuelve a entrenar una vuelta con cada modelo y calcula otra vez varias caídas de cada período.",
        f"**Resultado: {'todas las comprobaciones se cumplen' if bien else 'HAY FALLAS'}** ({len(resultados)} comprobaciones, {sum(not ok for _, ok in resultados)} fallas, "
        f"{time.time() - inicio:.0f} s).",
        "\n".join(f"- {texto}: **{'sí' if ok else 'NO'}**." for texto, ok in resultados)]) + "\n", encoding="utf-8", newline="\n")
    print(f"Reporte guardado en {SALIDA}")
    sys.exit(0 if bien else 1)


if __name__ == "__main__":
    main()
