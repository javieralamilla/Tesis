"""Insumos de la actividad 3.3 (script 19): listas de referencia, candidatas y grupos de candidatas casi iguales.

Va antes de entrenar (D80). Prepara lo que leen los scripts 20 a 24 y que debe quedar fijo antes de ver cualquier
resultado. No mira el reingreso: de cada variable de reingreso usa solo qué casos tienen dato, nunca si reingresaron.

  1. Entradas. Comprueba que las tablas para los modelos sean la versión registrada (D57) y las lee con las funciones
     del script 17, para que las categorías y los códigos queden numerados igual que en los modelos.
  2. Listas de referencia (D75). En cada variable de reingreso, con los códigos de la lista sin filtro de todo el
     desarrollo (los que tienen al menos 100 casos con dato): las más frecuentes, con los casos contados entre los que
     tienen dato en la variable y los empates en orden alfabético, y cinco al azar, la r-ésima sorteada con la semilla
     [semilla del proyecto, r]. En la vuelta k cada lista tiene tantos códigos como la lista A de esa vuelta: los
     primeros de su orden. La lista sin códigos no necesita tabla: es la lista vacía.
  3. Candidatas (D80). Las 30 variables (29 sin hospital) y los códigos de la lista elegida de todo el desarrollo
     (PLIEGUE = 0), cada código con las vueltas cuya lista lo trae.
  4. Grupos (D77). Con todos los casos con dato en la variable, los pares de candidatas que se parecen 0,7 o más: la
     correlación de rangos de Spearman entre las numéricas y las sí/no, la V de Cramér entre las categorías y phi entre
     los códigos. Un grupo son las candidatas unidas por esos pares, con hospital y sin él. Los parecidos entre familias
     (un código con un valor de una categoría, una numérica con una categoría y un código con una numérica) se informan
     aparte y no forman grupo.
  5. Salida. Si todas las verificaciones se cumplen, data/processed/insumos_3.3/listas_referencia.parquet y
     candidatas.parquet (fuera de Git), y reportes/19_listas_referencia.csv y reportes/19_pares.csv; siempre,
     reportes/19_insumos.md. Con las mismas tablas y los mismos parámetros, cada ejecución deja lo mismo.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65):
    python 3.3_hiperparametros_subconjunto/scripts/19_insumos.py
"""

import csv
import importlib.util
import os
import platform
import subprocess
import time
from collections import deque
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import scipy
import scipy.sparse as sp
from scipy.stats import rankdata

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
DIR_DATOS = RAIZ / "data" / "processed"
CASOS = DIR_DATOS / "modelos_casos.parquet"      # una fila por caso de estudio de desarrollo (script 16)
CODIGOS = DIR_DATOS / "modelos_codigos.parquet"  # una fila por caso y código (script 16)
LISTAS = DIR_DATOS / "listas_codigos.parquet"    # los códigos de cada lista, variable y pliegue (script 14)
REGISTRO_TABLAS = RAIZ / "docs" / "version_tablas_modelos.csv"
SCRIPT_17 = RAIZ / "3.2_entrenamiento_modelos" / "scripts" / "17_entrenar_modelos.py"
PARAMETROS_31 = RAIZ / "3.1_filtro_dimensionalidad" / "reglas" / "parametros.csv"  # el mínimo de casos del filtro
PARAMETROS = ACTIVIDAD / "reglas" / "parametros.csv"
REPORTE = ACTIVIDAD / "reportes" / "19_insumos.md"
CSV_LISTAS = ACTIVIDAD / "reportes" / "19_listas_referencia.csv"
CSV_PARES = ACTIVIDAD / "reportes" / "19_pares.csv"

FRECUENTES = "FRECUENTES"
SIN_CODIGOS = "SIN_CODIGOS"  # la lista vacía, solo las 30 variables (D75): no tiene filas
FAMILIAS = {  # familia: (medida, si forma grupo)
    "NUMERICAS": ("Spearman", True),
    "CATEGORIAS": ("V de Cramér", True),
    "CODIGOS": ("phi", True),
    "CODIGO_Y_VALOR": ("phi", False),
    "NUMERICA_Y_CATEGORIA": ("eta", False),
    "CODIGO_Y_NUMERICA": ("Spearman", False),
}
NOMBRE_FAMILIA = {"NUMERICAS": "numéricas y sí/no entre sí", "CATEGORIAS": "categorías entre sí",
                  "CODIGOS": "códigos entre sí", "CODIGO_Y_VALOR": "un código con un valor de una categoría",
                  "NUMERICA_Y_CATEGORIA": "una numérica o sí/no con una categoría",
                  "CODIGO_Y_NUMERICA": "un código con una numérica o sí/no"}
TEXTOS = {
    "tamanos": "Cada lista de referencia tiene, en cada variable y vuelta, tantos códigos como la lista A de esa vuelta, sin repetir ninguno (D75)",
    "universo": "Todos los códigos de las listas de referencia son de la lista sin filtro de todo el desarrollo (D75)",
    "frecuentes": "Las más frecuentes: los casos de cada código, contados otra vez por otro camino, son los guardados, y ningún código que quedó fuera tiene más casos que uno que entró (los empates, en orden alfabético)",
    "azar": "Las listas al azar son distintas entre sí, y en cada una la lista de una vuelta está contenida en la de cualquier vuelta con más códigos",
    "candidatas": "Las candidatas son las 30 variables (29 sin hospital) y los códigos de la lista elegida de todo el desarrollo, sin nombres repetidos (D80)",
    "grupos": "Las dos candidatas de cada par que se parece 0,7 o más quedan en el mismo grupo, y cada grupo está unido por esos pares (D77)",
}


# ------------------------------------------------------------------ utilidades
def fmt(n) -> str:
    return f"{int(n):,}".replace(",", ".")


def dec(x, decimales: int = 2) -> str:
    return "—" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{decimales}f}".replace(".", ",")


def tabla_md(encabezados: list[str], filas: list[list]) -> str:
    lineas = ["| " + " | ".join(encabezados) + " |", "|" + "---|" * len(encabezados)]
    lineas += ["| " + " | ".join(str(x) for x in f) + " |" for f in filas]
    return "\n".join(lineas)


def estado_git() -> tuple[str, str]:
    """El commit del código y si los scripts o las reglas de esta actividad tienen cambios sin confirmar."""
    try:
        commit = subprocess.run(["git", "-C", str(RAIZ), "rev-parse", "--short", "HEAD"], capture_output=True,
                                text=True, timeout=30).stdout.strip()
        cambios = subprocess.run(["git", "-C", str(RAIZ), "status", "--porcelain", "--",
                                  f"{ACTIVIDAD.name}/scripts", f"{ACTIVIDAD.name}/reglas"], capture_output=True,
                                 text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "sin git", "—"
    return (commit or "sin git"), ("SI" if cambios else "NO")


# ------------------------------------------------------------------ 1. entradas
def cargar_script_17():
    """El script 17 lee las tablas y los parámetros de la 3.2 (variables, columnas de cada tipo, listas, semilla y
    pliegues), así que las categorías y los códigos quedan numerados igual que en los modelos."""
    spec = importlib.util.spec_from_file_location("script_17", SCRIPT_17)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for nombre in ["CASOS", "CODIGOS", "LISTAS", "REGISTRO_TABLAS"]:
        setattr(m, nombre, globals()[nombre])  # el script 17 lee las mismas tablas que este
    return m


def cargar_parametros(s17) -> dict:
    par = s17.cargar_parametros()
    filas = {f["parametro"]: f["valor"].strip() for f in s17.leer_csv(PARAMETROS)}
    p31 = {f["parametro"]: f["valor"].strip() for f in s17.leer_csv(PARAMETROS_31)}

    def leer(nombre: str, tabla: dict = filas, archivo: Path = PARAMETROS) -> str:
        if nombre not in tabla:
            raise SystemExit(f"Falta el parámetro '{nombre}' en {archivo}.")
        return tabla[nombre]

    par.update(lista_comparada=leer("lista_comparada"), lista_elegida=leer("lista_elegida"),
               lista_universo=leer("lista_universo"), listas_azar=int(leer("listas_azar")),
               umbral=float(leer("umbral_casi_iguales").replace(",", ".")),
               carpeta_insumos=RAIZ / leer("carpeta_insumos"),
               casos_minimos=int(leer("casos_minimos", p31, PARAMETROS_31)))
    if par["lista_comparada"] not in par["listas_por_pliegue"]:
        raise SystemExit("lista_comparada debe ser una lista calculada sin cada pliegue (listas_por_pliegue de la 3.2).")
    if par["lista_universo"] not in par["listas_fijas"]:
        raise SystemExit("lista_universo debe ser una lista que no mira el reingreso (listas_fijas de la 3.2, D75).")
    if par["lista_elegida"] not in par["listas_por_pliegue"] + par["listas_fijas"]:
        raise SystemExit("lista_elegida debe ser una de las listas de la 3.2.")
    if not 0 < par["umbral"] <= 1 or par["listas_azar"] < 1:
        raise SystemExit("umbral_casi_iguales debe estar entre 0 y 1, y listas_azar debe ser al menos 1.")
    return par


def nombres_listas(par: dict) -> list[str]:
    return [FRECUENTES] + [f"AZAR_{r}" for r in range(1, par["listas_azar"] + 1)]


def pliegues(par: dict) -> list[int]:
    return list(range(1, par["pliegues"] + 1))


def comprobar_listas(datos: dict, par: dict) -> None:
    for v in par["variables"]:
        claves = ([(v, par["lista_comparada"], k) for k in pliegues(par)] + [(v, par["lista_universo"], 0)]
                  + [(v, par["lista_elegida"], k) for k in [0] + pliegues(par)
                     if k == 0 or par["lista_elegida"] in par["listas_por_pliegue"]])
        for clave in claves:
            if clave not in datos["lista_de"]:
                raise SystemExit(f"No hay lista {clave[1]} de {v} con PLIEGUE = {clave[2]} en {LISTAS.name}.")


# ------------------------------------------------------------------ 2. y 3. listas de referencia y candidatas
def listas_de_referencia(v: str, datos: dict, par: dict, casos_cod: np.ndarray, rango_texto: np.ndarray):
    """El orden de cada lista de referencia dentro del universo y su tamaño en cada vuelta (D75)."""
    universo = datos["lista_de"][(v, par["lista_universo"], 0)]
    universo = universo[np.argsort(rango_texto[universo], kind="stable")]  # en orden alfabético
    ordenes = {FRECUENTES: universo[np.lexsort((rango_texto[universo], -casos_cod[universo]))]}
    for r in range(1, par["listas_azar"] + 1):
        ordenes[f"AZAR_{r}"] = universo[np.random.default_rng([par["semilla"], r]).permutation(len(universo))]
    tamanos = {k: len(datos["lista_de"][(v, par["lista_comparada"], k)]) for k in pliegues(par)}
    if max(tamanos.values()) > len(universo):
        raise SystemExit(f"En {v} la lista {par['lista_comparada']} tiene más códigos que el universo.")
    filas = []
    for lista, orden in ordenes.items():
        for k in pliegues(par):
            elegidos = orden[:tamanos[k]]
            filas.append(pd.DataFrame({
                "VARIABLE": v, "LISTA": lista, "PLIEGUE": np.int8(k),
                "BLOQUE": [datos["triples"][t][0] for t in elegidos], "NIVEL": [datos["triples"][t][1] for t in elegidos],
                "CODIGO": [datos["triples"][t][2] for t in elegidos],
                "ORDEN": np.arange(1, len(elegidos) + 1, dtype=np.int32), "CASOS": casos_cod[elegidos].astype(np.int64)}))
    return pd.concat(filas, ignore_index=True), universo, tamanos


def candidatas_base(v: str, datos: dict, par: dict, col: dict, casos_cod: np.ndarray, rango_texto: np.ndarray):
    """Las 30 variables y los códigos de la lista elegida de todo el desarrollo, con las vueltas cuya lista trae cada
    código (D80)."""
    elegida = datos["lista_de"][(v, par["lista_elegida"], 0)]
    elegida = elegida[np.argsort(rango_texto[elegida], kind="stable")]
    por_pliegue = par["lista_elegida"] in par["listas_por_pliegue"]
    en = {k: np.isin(elegida, datos["lista_de"][(v, par["lista_elegida"], k if por_pliegue else 0)])
          for k in pliegues(par)}
    filas = []
    for c in col["predictoras"]:
        clase = "NUMERICA" if c in col["numericas"] else "SI_NO" if c in col["si_no"] else "CATEGORIA"
        filas.append({"CANDIDATA": c, "TIPO": "VARIABLE", "CLASE": clase, "BLOQUE": None, "NIVEL": None, "CODIGO": None,
                      "COLUMNAS": len(datos["niveles"][c]) if clase == "CATEGORIA" else 1, "CASOS": None,
                      **{f"EN_PLIEGUE_{k}": True for k in pliegues(par)}})
    for i, t in enumerate(elegida):
        bloque, nivel, codigo = datos["triples"][t]
        filas.append({"CANDIDATA": codigo, "TIPO": "CODIGO", "CLASE": bloque, "BLOQUE": bloque, "NIVEL": nivel,
                      "CODIGO": codigo, "COLUMNAS": 1, "CASOS": int(casos_cod[t]),
                      **{f"EN_PLIEGUE_{k}": bool(en[k][i]) for k in pliegues(par)}})
    base = pd.DataFrame(filas)
    base["CASOS"] = base["CASOS"].astype("Int64")
    base["VUELTAS"] = base[[f"EN_PLIEGUE_{k}" for k in pliegues(par)]].sum(axis=1).astype(np.int8)
    union = np.unique(np.concatenate([datos["lista_de"][(v, par["lista_elegida"], k if por_pliegue else 0)]
                                      for k in pliegues(par)]))
    solo_vueltas = int(np.setdiff1d(union, elegida).size)
    return base, elegida, solo_vueltas


# ------------------------------------------------------------------ 4. parecidos y grupos
def rangos(X: np.ndarray) -> np.ndarray:
    """Rangos promedio de cada columna. Un dato faltante recibe el rango promedio de su columna (solo para los
    parecidos que se informan aparte)."""
    R = np.empty(X.shape, dtype=np.float64)
    for j in range(X.shape[1]):
        ok = ~np.isnan(X[:, j])
        R[ok, j] = rankdata(X[ok, j])
        R[~ok, j] = (ok.sum() + 1) / 2
    return R


def spearman(X: np.ndarray, R: np.ndarray) -> np.ndarray:
    """Correlación de rangos de cada par de columnas con los casos que tienen los dos datos: si a una columna le falta
    algún dato, los rangos del par se calculan de nuevo con esos casos."""
    k = X.shape[1]
    validos = ~np.isnan(X)
    completa = validos.all(axis=0)
    S = np.full((k, k), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        idx = np.flatnonzero(completa)
        if len(idx) > 1:
            S[np.ix_(idx, idx)] = np.corrcoef(R[:, idx], rowvar=False)
        for a in range(k):
            for b in range(a + 1, k):
                if not (completa[a] and completa[b]):
                    ok = validos[:, a] & validos[:, b]
                    S[a, b] = S[b, a] = np.corrcoef(rankdata(X[ok, a]), rankdata(X[ok, b]))[0, 1]
    return S


def cramer(a: np.ndarray, b: np.ndarray, na: int, nb: int) -> float:
    """V de Cramér, con el chi-cuadrado de Pearson sin corrección de Yates (como el filtro, D45) y sin los valores que
    no tienen casos."""
    t = np.bincount(a * nb + b, minlength=na * nb).reshape(na, nb).astype(np.float64)
    t = t[t.sum(axis=1) > 0][:, t.sum(axis=0) > 0]
    q = min(t.shape) - 1
    if q < 1:
        return float("nan")
    n = t.sum()
    chi2 = n * ((t ** 2 / np.outer(t.sum(axis=1), t.sum(axis=0))).sum() - 1)
    return float(np.sqrt(max(chi2, 0.0) / (n * q)))


def phi(conjunta: np.ndarray, pa_: np.ndarray, pb: np.ndarray) -> np.ndarray:
    """phi entre indicadores sí/no, desde la proporción de casos con los dos y la de cada uno."""
    with np.errstate(invalid="ignore", divide="ignore"):
        return (conjunta - np.outer(pa_, pb)) / np.sqrt(np.outer(pa_ * (1 - pa_), pb * (1 - pb)))


def eta(r: np.ndarray, g: np.ndarray, ng: int) -> float:
    """Razón de correlación entre los rangos de una numérica y los valores de una categoría: la raíz de la parte de la
    variación de los rangos que explican los valores."""
    d = r - r.mean()
    total = float((d ** 2).sum())
    n_g = np.bincount(g, minlength=ng)
    s_g = np.bincount(g, weights=d, minlength=ng)
    usar = n_g > 0
    return float(np.sqrt((s_g[usar] ** 2 / n_g[usar]).sum() / total)) if total > 0 else float("nan")


def tabla_pares(familia: str, nombres_1, nombres_2, M: np.ndarray, triangulo: bool = False) -> pd.DataFrame:
    if triangulo:
        i, j = np.triu_indices(len(nombres_1), 1)
    else:
        i, j = (x.ravel() for x in np.indices(M.shape))
    return pd.DataFrame({"FAMILIA": familia, "CANDIDATA_1": np.asarray(nombres_1, dtype=object)[i],
                         "CANDIDATA_2": np.asarray(nombres_2, dtype=object)[j], "VALOR": M[i, j]})


def parecidos(m: np.ndarray, datos: dict, col: dict, codigos: np.ndarray, umbral: float) -> tuple[pd.DataFrame, dict]:
    """Todos los parecidos de D77 con los casos con dato en la variable (máscara m). Devuelve los pares que llegan al
    umbral y, de cada familia, el más parecido que no llega."""
    n = int(m.sum())
    nombres_num = col["numericas"] + col["si_no"]
    X = datos["numeros"][m]
    R = rangos(X)
    partes = [tabla_pares("NUMERICAS", nombres_num, nombres_num, spearman(X, R), triangulo=True)]
    cats = col["categorias"]
    g = {c: datos["cat_codigos"][c][m] for c in cats}
    L = {c: len(datos["niveles"][c]) for c in cats}
    V = np.full((len(cats), len(cats)), np.nan)
    for i, a in enumerate(cats):
        for j in range(i + 1, len(cats)):
            V[i, j] = cramer(g[a], g[cats[j]], L[a], L[cats[j]])
    partes.append(tabla_pares("CATEGORIAS", cats, cats, V, triangulo=True))
    E = np.array([[eta(R[:, i], g[c], L[c]) for c in cats] for i in range(len(nombres_num))])
    partes.append(tabla_pares("NUMERICA_Y_CATEGORIA", nombres_num, cats, E))
    # una columna sí/no por código de la lista elegida, con los casos con dato; un caso cuenta una vez por código
    posicion = np.full(len(m), -1, dtype=np.int64)
    posicion[np.flatnonzero(m)] = np.arange(n)
    columna = np.full(datos["n_triples"], -1, dtype=np.int64)
    columna[codigos] = np.arange(len(codigos))
    f = posicion[datos["fila_codigo"]]
    j = columna[datos["triple_codigo"]]
    sel = (f >= 0) & (j >= 0)
    C = sp.csr_matrix((np.ones(int(sel.sum())), (f[sel], j[sel])), shape=(n, len(codigos)))
    C.data[:] = 1.0
    p = np.asarray(C.mean(axis=0)).ravel()
    nombres_cod = [datos["triples"][t][2] for t in codigos]
    partes.append(tabla_pares("CODIGOS", nombres_cod, nombres_cod, phi((C.T @ C).toarray() / n, p, p), triangulo=True))
    coo = C.tocoo()
    for c in cats:
        conjunta = np.bincount(coo.col * L[c] + g[c][coo.row], minlength=len(codigos) * L[c]).reshape(len(codigos), L[c])
        valores = [f"{c} = {nivel}" for nivel in datos["niveles"][c]]
        partes.append(tabla_pares("CODIGO_Y_VALOR", nombres_cod, valores,
                                  phi(conjunta / n, p, np.bincount(g[c], minlength=L[c]) / n)))
    with np.errstate(invalid="ignore", divide="ignore"):
        S_cn = (np.asarray(C.T @ R) / n - np.outer(p, R.mean(axis=0))) / np.sqrt(np.outer(p * (1 - p), R.var(axis=0)))
    partes.append(tabla_pares("CODIGO_Y_NUMERICA", nombres_cod, nombres_num, S_cn))
    todos = pd.concat(partes, ignore_index=True)
    fuerte = todos["VALOR"].abs() >= umbral  # un valor sin calcular (NaN) no llega
    debajo = todos[~fuerte & todos["VALOR"].notna()]
    maximos = {fam: tuple(g_.loc[g_["VALOR"].abs().idxmax(), ["CANDIDATA_1", "CANDIDATA_2", "VALOR"]])
               for fam, g_ in debajo.groupby("FAMILIA")}
    return todos[fuerte].reset_index(drop=True), maximos


def aristas(pares: pd.DataFrame, candidatas: list[str]) -> list[tuple[str, str]]:
    """Los pares que unen candidatas en un grupo (D77): los de las tres familias que forman grupo, entre las candidatas
    dadas."""
    dentro = set(candidatas)
    sel = pares[pares["FAMILIA"].map(lambda f: FAMILIAS[f][1])]
    return [(a, b) for a, b in zip(sel["CANDIDATA_1"], sel["CANDIDATA_2"]) if a in dentro and b in dentro]


def grupos(candidatas: list[str], uniones: list[tuple[str, str]]) -> dict[str, int]:
    """El número de grupo de cada candidata que tiene alguno. Un grupo son las candidatas unidas por los pares; se
    numeran en el orden de su primera candidata."""
    padre = {c: c for c in candidatas}

    def raiz(x):
        while padre[x] != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x

    for a, b in uniones:
        ra, rb = raiz(a), raiz(b)
        if ra != rb:
            padre[rb] = ra
    miembros = {}
    for c in candidatas:
        miembros.setdefault(raiz(c), []).append(c)
    numero, siguiente = {}, 1
    for c in candidatas:
        if len(miembros[raiz(c)]) > 1 and c not in numero:
            for x in miembros[raiz(c)]:
                numero[x] = siguiente
            siguiente += 1
    return numero


# ------------------------------------------------------------------ todo, en memoria
def calcular_insumos(datos: dict, par: dict, col: dict) -> dict:
    """Las listas de referencia, las candidatas y los pares parecidos de cada variable. Del reingreso usa solo qué
    casos tienen dato: con las respuestas desordenadas deja exactamente lo mismo."""
    con_dato = {v: datos["casos"][v].notna().to_numpy() for v in par["variables"]}
    rango_texto = np.empty(datos["n_triples"], dtype=np.int64)
    rango_texto[sorted(range(datos["n_triples"]), key=lambda t: datos["triples"][t])] = np.arange(datos["n_triples"])
    listas, candidatas, pares, resumen = [], [], [], {}
    for v in par["variables"]:
        inicio = time.time()
        m = con_dato[v]
        en = m[datos["fila_codigo"]]  # filas de la tabla de códigos de los casos con dato en v
        casos_cod = np.bincount(datos["triple_codigo"][en], minlength=datos["n_triples"])
        tabla_listas, universo, tamanos = listas_de_referencia(v, datos, par, casos_cod, rango_texto)
        base, elegida, solo_vueltas = candidatas_base(v, datos, par, col, casos_cod, rango_texto)
        fuertes, maximos = parecidos(m, datos, col, elegida, par["umbral"])
        fuertes.insert(0, "VARIABLE", v)
        for h in (True, False):
            tabla = base[base["CANDIDATA"] != par["col_hospital"]] if not h else base
            tabla = tabla.copy()
            numero = grupos(tabla["CANDIDATA"].tolist(), aristas(fuertes, tabla["CANDIDATA"].tolist()))
            tabla.insert(0, "VARIABLE", v)
            tabla.insert(1, "HOSPITAL", "CON" if h else "SIN")
            tabla.insert(2, "ORDEN", np.arange(1, len(tabla) + 1, dtype=np.int16))
            tabla["GRUPO"] = pd.array([numero.get(c) for c in tabla["CANDIDATA"]], dtype="Int64")
            candidatas.append(tabla)
        completos = np.array([t[1] == "COMPLETO" for t in datos["triples"]])
        en_universo = np.zeros(datos["n_triples"], dtype=bool)
        en_universo[universo] = True
        resumen[v] = {"casos": int(m.sum()), "universo": len(universo), "tamanos": tamanos, "maximos": maximos,
                      "solo_vueltas": solo_vueltas, "en": en,
                      "universo_bajo_minimo": int((casos_cod[universo] < par["casos_minimos"]).sum()),
                      "fuera_universo": int((completos & ~en_universo & (casos_cod >= par["casos_minimos"])).sum())}
        listas.append(tabla_listas)
        pares.append(fuertes)
        print(f"  {v}: {fmt(m.sum())} casos con dato, universo de {fmt(len(universo))} códigos, "
              f"{len(base)} candidatas, {len(fuertes)} pares que llegan a {dec(par['umbral'], 1)} "
              f"({time.time() - inicio:.0f} s)", flush=True)
    pares = pd.concat(pares, ignore_index=True)
    pares.insert(2, "MEDIDA", pares["FAMILIA"].map(lambda f: FAMILIAS[f][0]))
    pares["FORMA_GRUPO"] = np.where(pares["FAMILIA"].map(lambda f: FAMILIAS[f][1]), "SI", "NO")
    return {"listas": pd.concat(listas, ignore_index=True), "candidatas": pd.concat(candidatas, ignore_index=True),
            "pares": pares, "resumen": resumen}


# ------------------------------------------------------------------ verificaciones
def conectado(miembros: list[str], uniones: list[tuple[str, str]]) -> bool:
    vecinos = {c: set() for c in miembros}
    for a, b in uniones:
        if a in vecinos and b in vecinos:
            vecinos[a].add(b)
            vecinos[b].add(a)
    vistos, cola = {miembros[0]}, deque([miembros[0]])
    while cola:
        for w in vecinos[cola.popleft()] - vistos:
            vistos.add(w)
            cola.append(w)
    return len(vistos) == len(miembros)


def verificar(ins: dict, datos: dict, par: dict, col: dict) -> dict[str, bool]:
    """Lo que debe cumplirse antes de escribir las tablas. Los casos de cada código se cuentan otra vez con pandas."""
    v_ok = {k: True for k in TEXTOS}
    L, C, P = ins["listas"], ins["candidatas"], ins["pares"]
    esperadas = set(nombres_listas(par))
    for v in par["variables"]:
        lv = L[L["VARIABLE"] == v]
        universo = {datos["triples"][t] for t in datos["lista_de"][(v, par["lista_universo"], 0)]}
        conteo = pd.Series(datos["triple_codigo"][ins["resumen"][v]["en"]]).value_counts()
        indice = {t: i for i, t in enumerate(datos["triples"])}
        casos_de = {t: int(conteo.get(indice[t], 0)) for t in universo}
        texto = sorted(universo)
        rango = {t: i for i, t in enumerate(texto)}
        if set(lv["LISTA"]) != esperadas or set(lv["PLIEGUE"]) != set(pliegues(par)):
            v_ok["tamanos"] = False
        anteriores = {}
        for (lista, k), g in lv.groupby(["LISTA", "PLIEGUE"]):
            claves = list(zip(g["BLOQUE"], g["NIVEL"], g["CODIGO"]))
            tam = len(datos["lista_de"][(v, par["lista_comparada"], k)])
            v_ok["tamanos"] &= (len(claves) == tam and len(set(claves)) == tam
                                and g["ORDEN"].tolist() == list(range(1, tam + 1)))
            v_ok["universo"] &= set(claves) <= universo
            if not set(claves) <= universo:
                continue
            if lista == FRECUENTES:
                v_ok["frecuentes"] &= all(casos_de[t] == c for t, c in zip(claves, g["CASOS"]))
                fuera = universo - set(claves)
                peor_dentro = max((-casos_de[t], rango[t]) for t in claves)
                v_ok["frecuentes"] &= not fuera or peor_dentro < min((-casos_de[t], rango[t]) for t in fuera)
            else:
                anteriores.setdefault(lista, []).append(claves)
        for lista, por_vuelta in anteriores.items():
            for a in por_vuelta:
                for b in por_vuelta:
                    if len(a) <= len(b):
                        v_ok["azar"] &= b[:len(a)] == a
        primeras = [tuple(lv[(lv["LISTA"] == l) & (lv["PLIEGUE"] == 1)]["CODIGO"]) for l in esperadas - {FRECUENTES}]
        v_ok["azar"] &= len(set(primeras)) == len(primeras)
        codigos = {datos["triples"][t][2] for t in datos["lista_de"][(v, par["lista_elegida"], 0)]}
        for h in ("CON", "SIN"):
            cv = C[(C["VARIABLE"] == v) & (C["HOSPITAL"] == h)]
            variables = set(col["predictoras"]) - (set() if h == "CON" else {par["col_hospital"]})
            v_ok["candidatas"] &= (set(cv.loc[cv["TIPO"] == "VARIABLE", "CANDIDATA"]) == variables
                                   and set(cv.loc[cv["TIPO"] == "CODIGO", "CANDIDATA"]) == codigos
                                   and not cv["CANDIDATA"].duplicated().any()
                                   and len(cv) == len(variables) + len(codigos))
            uniones = aristas(P[P["VARIABLE"] == v], cv["CANDIDATA"].tolist())
            grupo = dict(zip(cv["CANDIDATA"], cv["GRUPO"]))
            v_ok["grupos"] &= all(pd.notna(grupo[a]) and grupo[a] == grupo[b] for a, b in uniones)
            for _, g in cv[cv["GRUPO"].notna()].groupby("GRUPO"):
                miembros = g["CANDIDATA"].tolist()
                v_ok["grupos"] &= len(miembros) > 1 and conectado(miembros, uniones)
    return {k: bool(x) for k, x in v_ok.items()}


# ------------------------------------------------------------------ 5. salida
def escribir_parquet(tabla: pd.DataFrame, ruta: Path, meta: dict) -> None:
    """Escribe primero un archivo temporal y lo renombra al final: si se corta, no queda una tabla a medias."""
    t = pa.Table.from_pandas(tabla, preserve_index=False)
    t = t.replace_schema_metadata({**(t.schema.metadata or {}), **{k.encode(): str(v).encode() for k, v in meta.items()}})
    temporal = ruta.with_name(ruta.name + ".tmp")
    pq.write_table(t, temporal)
    os.replace(temporal, ruta)


def guardar(ins: dict, par: dict, version: dict, git: tuple[str, str]) -> dict[str, Path]:
    carpeta = par["carpeta_insumos"]
    carpeta.mkdir(parents=True, exist_ok=True)
    meta = {"script": "19_insumos.py", "commit": git[0], "version_tablas": version["version"], "semilla": par["semilla"],
            "lista_comparada": par["lista_comparada"], "lista_elegida": par["lista_elegida"],
            "lista_universo": par["lista_universo"], "listas_azar": par["listas_azar"], "umbral": par["umbral"]}
    rutas = {"listas": carpeta / "listas_referencia.parquet", "candidatas": carpeta / "candidatas.parquet"}
    escribir_parquet(ins["listas"], rutas["listas"], meta)
    escribir_parquet(ins["candidatas"], rutas["candidatas"], meta)
    CSV_LISTAS.parent.mkdir(parents=True, exist_ok=True)
    L = ins["listas"]
    compacta = (L.groupby(["VARIABLE", "LISTA", "ORDEN", "BLOQUE", "CODIGO", "CASOS"], sort=False)["PLIEGUE"]
                .apply(lambda s: "|".join(str(k) for k in sorted(s))).reset_index(name="VUELTAS"))
    compacta.to_csv(CSV_LISTAS, sep=";", index=False, encoding="utf-8-sig")
    pares = ins["pares"].copy()
    pares["VALOR"] = pares["VALOR"].map(lambda x: f"{x:.4f}".replace(".", ","))
    pares.to_csv(CSV_PARES, sep=";", index=False, encoding="utf-8-sig")
    return rutas


def escribir_reporte(par: dict, version: dict, git: tuple[str, str], ins: dict | None, verif: dict, datos: dict,
                     duracion: float, rutas: dict | None, sha) -> None:
    lineas = ["# Insumos de la actividad 3.3 (script 19)", "",
              f"Última ejecución: el {datetime.now().strftime('%Y-%m-%d %H:%M')}, en {duracion / 60:.1f} minutos. "
              f"Commit del código: `{git[0]}` (cambios sin confirmar en los scripts o las reglas: {git[1]}). "
              f"Tablas para los modelos: versión {version['version']} del {version['fecha']}. "
              f"Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, scipy {scipy.__version__}. "
              f"Semilla {par['semilla']}. Lista comparada: {par['lista_comparada']}; lista elegida: {par['lista_elegida']}; "
              f"universo: {par['lista_universo']}; {par['listas_azar']} listas al azar; umbral de parecido {dec(par['umbral'], 1)}.",
              "", "Del reingreso, este script usa solo qué casos tienen dato en cada variable, nunca si reingresaron.", "",
              "## 1. Verificaciones", ""]
    lineas += [f"- {'✓' if verif.get(k) else '✗ FALLÓ:'} {texto}" for k, texto in TEXTOS.items()]
    R = ins["resumen"]
    bajo = ", ".join(v + " " + str(R[v]["universo_bajo_minimo"]) for v in par["variables"])
    fuera = ", ".join(v + " " + str(R[v]["fuera_universo"]) for v in par["variables"])
    lineas += ["", f"Códigos del universo con menos de {par['casos_minimos']} casos con dato: {bajo}. Códigos completos "
               f"con al menos {par['casos_minimos']} casos que no están en el universo: {fuera}. Códigos de las listas "
               f"que ningún caso de la tabla tiene: {datos['codigos_sin_casos']}. Con las tablas completas los tres deben "
               "ser 0, porque la lista sin filtro son justamente los códigos con al menos ese mínimo de casos (D45 y D53).", ""]
    L, C, P = ins["listas"], ins["candidatas"], ins["pares"]
    lineas += ["## 2. Listas de referencia (D75)", "",
               "En la vuelta k cada lista tiene tantos códigos como la lista A de esa vuelta: los primeros de su orden. "
               f"La lista sin códigos ({SIN_CODIGOS}) es la vacía: solo las 30 variables. «En común con la A» cuenta "
               "los códigos que cada lista comparte con la A de la misma vuelta.", ""]
    filas = []
    for v in par["variables"]:
        lv = L[L["VARIABLE"] == v]
        comunes = {}
        for (lista, k), g in lv.groupby(["LISTA", "PLIEGUE"]):
            a = {datos["triples"][t] for t in datos["lista_de"][(v, par["lista_comparada"], k)]}
            comunes.setdefault(lista, []).append(len(set(zip(g["BLOQUE"], g["NIVEL"], g["CODIGO"])) & a))
        azar = [x for l, xs in comunes.items() if l != FRECUENTES for x in xs]
        frec = lv[(lv["LISTA"] == FRECUENTES) & (lv["PLIEGUE"] == 1)]["CASOS"]
        al_azar = lv[(lv["LISTA"] != FRECUENTES) & (lv["PLIEGUE"] == 1)]["CASOS"]
        filas.append([v, fmt(R[v]["casos"]), fmt(R[v]["universo"]), ", ".join(str(R[v]["tamanos"][k]) for k in pliegues(par)),
                      f"{min(comunes[FRECUENTES])} a {max(comunes[FRECUENTES])}", f"{min(azar)} a {max(azar)}",
                      fmt(frec.median()), fmt(al_azar.median())])
    lineas += [tabla_md(["Variable", "Casos con dato", "Universo (códigos)", "Tamaño de la A en las vueltas 1 a 5",
                         "Frecuentes: en común con la A", "Al azar: en común con la A",
                         "Mediana de casos: frecuentes", "Mediana de casos: al azar"], filas), "",
               "Los diez primeros códigos de cada orden (casos con dato en la variable):", ""]
    filas = []
    for v in par["variables"]:
        for lista in [FRECUENTES, "AZAR_1"]:
            g = L[(L["VARIABLE"] == v) & (L["LISTA"] == lista) & (L["PLIEGUE"] == 1)].head(10)
            filas.append([v, lista, ", ".join(f"{c} ({fmt(n)})" for c, n in zip(g["CODIGO"], g["CASOS"]))])
    lineas += [tabla_md(["Variable", "Lista", "Primeros códigos"], filas), ""]
    lineas += ["## 3. Candidatas (D80)", "",
               "Compiten las 30 variables y los códigos de la lista elegida de todo el desarrollo (PLIEGUE = 0). Un código "
               "que falta en la lista de una vuelta tiene importancia 0 en esa vuelta; los que solo están en listas de "
               "vueltas siguen en el modelo de su vuelta, pero no compiten.", ""]
    filas = []
    for v in par["variables"]:
        cv = C[(C["VARIABLE"] == v) & (C["HOSPITAL"] == "CON")]
        cod = cv[cv["TIPO"] == "CODIGO"]
        filas.append([v, int((cv["TIPO"] == "VARIABLE").sum()), len(cod), int((cod["VUELTAS"] == par["pliegues"]).sum()),
                      int((cod["VUELTAS"] < par["pliegues"]).sum()), R[v]["solo_vueltas"]])
    lineas += [tabla_md(["Variable", "Variables", "Códigos de la lista elegida", "En la lista de las cinco vueltas",
                         "Faltan en alguna vuelta", "Solo en listas de vueltas (no compiten)"], filas), "",
               "Códigos de la lista elegida que faltan en alguna vuelta (entre paréntesis, en cuántas de las cinco están):", ""]
    for v in par["variables"]:
        cod = C[(C["VARIABLE"] == v) & (C["HOSPITAL"] == "CON") & (C["TIPO"] == "CODIGO") & (C["VUELTAS"] < par["pliegues"])]
        lineas.append(f"- {v}: " + (", ".join(f"{c} ({n})" for c, n in zip(cod["CANDIDATA"], cod["VUELTAS"])) or "ninguno") + ".")
    lineas += ["", "## 4. Candidatas casi iguales (D77)", "",
               f"Dos candidatas van en el mismo grupo si se parecen {dec(par['umbral'], 1)} o más, en valor absoluto: la "
               "correlación de rangos de Spearman entre las numéricas y las sí/no, la V de Cramér entre las categorías y "
               "phi entre los códigos, con todos los casos con dato en la variable. Un grupo son las candidatas unidas "
               "por esos pares. Las candidatas siguen compitiendo solas; cada grupo se desordena además entero (D77).", ""]
    filas, sin_hospital = [], []
    for v in par["variables"]:
        pv = P[(P["VARIABLE"] == v) & (P["FORMA_GRUPO"] == "SI")]
        de = {h: [g["CANDIDATA"].tolist() for _, g in
                  C[(C["VARIABLE"] == v) & (C["HOSPITAL"] == h) & C["GRUPO"].notna()].groupby("GRUPO")]
              for h in ("CON", "SIN")}
        for numero, miembros in enumerate(de["CON"], 1):
            une = pv[pv["CANDIDATA_1"].isin(miembros) & pv["CANDIDATA_2"].isin(miembros)]
            filas.append([v, numero, ", ".join(miembros),
                          "; ".join(f"{a} y {b} {dec(x)} ({m})" for a, b, x, m in
                                    zip(une["CANDIDATA_1"], une["CANDIDATA_2"], une["VALOR"], une["MEDIDA"]))])
        quedan = [[c for c in g if c != par["col_hospital"]] for g in de["CON"]]
        disueltos = [" y ".join(g) for g, q in zip(de["CON"], quedan) if len(q) < 2]
        if sorted(sorted(q) for q in quedan if len(q) > 1) == sorted(sorted(g) for g in de["SIN"]):
            sin_hospital.append(f"- {v}: los mismos grupos, sin {par['col_hospital']}"
                                + (f"; deja de haber grupo en {', '.join(disueltos)}." if disueltos else "."))
        else:
            sin_hospital.append(f"- {v}: " + "; ".join(", ".join(g) for g in de["SIN"]) + ".")
    lineas += [tabla_md(["Variable", "Grupo", "Candidatas", "Pares que las unen"], filas) if filas
               else "Ningún grupo.", "", "Sin hospital (las mismas candidatas, salvo HOSPITAL):", ""] + sin_hospital + ["",
               "### Parecidos entre familias, que se informan y no forman grupo", "",
               "Un código con un valor de una categoría no forma grupo con la categoría entera, porque la categoría dice "
               "mucho más que ese valor (D77); lo mismo una numérica con una categoría y un código con una numérica.", ""]
    aparte = P[P["FORMA_GRUPO"] == "NO"]
    filas = [[v, NOMBRE_FAMILIA[f], f"{a} y {b}", m, dec(x)] for v, f, a, b, m, x in
             zip(aparte["VARIABLE"], aparte["FAMILIA"], aparte["CANDIDATA_1"], aparte["CANDIDATA_2"], aparte["MEDIDA"], aparte["VALOR"])]
    lineas += [tabla_md(["Variable", "Familia", "Par", "Medida", "Valor"], filas) if filas else "Ninguno.", "",
               "### El par más parecido que no llega al umbral, en cada familia", "",
               "Muestra cuánto falta para el umbral: si el más parecido queda lejos, el umbral no está cortando un grupo por poco.", ""]
    filas = [[v, NOMBRE_FAMILIA[f], f"{R[v]['maximos'][f][0]} y {R[v]['maximos'][f][1]}", FAMILIAS[f][0],
              dec(R[v]["maximos"][f][2])] for v in par["variables"] for f in FAMILIAS if f in R[v]["maximos"]]
    lineas += [tabla_md(["Variable", "Familia", "Par", "Medida", "Valor"], filas), "", "## 5. Archivos", ""]
    if rutas:
        lineas += [f"- `{rutas['listas'].relative_to(RAIZ).as_posix()}`: {fmt(len(L))} filas, una por variable, lista, vuelta y código. "
                   f"SHA-256 `{sha(rutas['listas'])}`.",
                   f"- `{rutas['candidatas'].relative_to(RAIZ).as_posix()}`: {fmt(len(C))} filas, una por variable, hospital "
                   f"(con y sin) y candidata, con su grupo. SHA-256 `{sha(rutas['candidatas'])}`.",
                   f"- `reportes/{CSV_LISTAS.name}`: el orden de cada lista de referencia y las vueltas en que entra cada código.",
                   f"- `reportes/{CSV_PARES.name}`: los {fmt(len(P))} pares que llegan al umbral, con su familia y si forman grupo."]
    else:
        lineas += ["No se escribió ninguna tabla, porque falló una verificación."]
    REPORTE.parent.mkdir(parents=True, exist_ok=True)
    REPORTE.write_text("\n".join(lineas) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ principal
def main() -> None:
    inicio = time.time()
    s17 = cargar_script_17()
    par = cargar_parametros(s17)
    col = s17.cargar_predictoras(par)
    print("Comprobando la versión de las tablas...", flush=True)
    version = s17.comprobar_version()
    git = estado_git()
    datos = s17.cargar_datos(par, col)
    comprobar_listas(datos, par)
    print(f"Tablas leídas: {fmt(len(datos['casos']))} casos y {fmt(datos['pares'])} pares caso–código "
          f"({time.time() - inicio:.0f} s).", flush=True)
    ins = calcular_insumos(datos, par, col)
    verif = verificar(ins, datos, par, col)
    rutas = guardar(ins, par, version, git) if all(verif.values()) else None
    escribir_reporte(par, version, git, ins, verif, datos, time.time() - inicio, rutas, s17.sha256)
    if not rutas:
        raise SystemExit(f"Falló una verificación: no se escribió ninguna tabla. Revise {REPORTE}.")
    print(f"Listo en {(time.time() - inicio) / 60:.1f} minutos. Reporte: {REPORTE}", flush=True)


if __name__ == "__main__":
    main()
